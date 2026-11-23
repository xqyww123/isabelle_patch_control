"""check-signatures [-C <dir>] <base rev> <rev> <additions file>

The signature gate of make-patches: for every .ML file that differs between <base rev> and <rev>,
every entry of the signature sections of the base version is still present unchanged in <rev>
or is listed as changed in <additions file>, and the entries added have exactly the heads listed
there.  Both revisions are resolved, and the files read, in the repository of <dir> (default: the
current directory).

A signature section is Isabelle style: `signature NAME =` ... `end` at column 0.  An entry starts
at a specification keyword (val, type, eqtype, datatype, exception, structure, include, sharing);
its continuation lines are joined, comments dropped (also nested ones and ones over several
lines), white space squeezed.  A head is `<path> <NAME> <keyword> <name>` (neither the type nor
its type parameters are part of it: `datatype 'a state = ...` has the head `... datatype state`).
The additions file lists one head per line; `#` lines and blank lines are ignored.  A line
`changed <head>` lists an entry of the base version that <rev> has with the same head and another
text; an entry that <rev> has no more cannot be listed.
"""
# This docstring is what `check-signatures --help` prints; make-patches runs the same check as its gate 4.
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from .dev import git, run

KEYWORDS = {"val", "type", "eqtype", "datatype", "exception", "structure", "include", "sharing"}
SECTION = re.compile(r"^signature ([A-Z_0-9]+) *=")
END = re.compile(r"^end;?\s*$")
TYPE_PARAMS = re.compile(r"^(type|eqtype|datatype) ('\S+ |\(\s*'[^)]*\) ?)")  # `'a ` or `('a, 'b)`
CHANGED = "changed "


def uncomment(line: str, depth: int) -> tuple[str, int]:
    """The line with a blank for each ML comment, and the nesting depth of comments at its end;
    depth is that at its start."""
    kept = []
    i = 0
    while i < len(line):
        if line.startswith("(*", i):
            depth += 1
            i += 2
        elif depth and line.startswith("*)", i):
            depth -= 1
            i += 2
            if not depth:
                kept.append(" ")
        else:
            if not depth:
                kept.append(line[i])
            i += 1
    return "".join(kept), depth


def entries(text: str) -> Counter:
    """`NAME: entry` for every entry of every signature section of an ML file."""
    found = Counter()
    name = None
    entry = None
    inside = False
    depth = 0

    def flush():
        nonlocal entry
        if entry:
            found[f"{name}: " + " ".join(entry.split())] += 1
        entry = None

    for line in text.splitlines():
        if not depth and (m := SECTION.match(line)):
            flush()
            name, inside = m.group(1), True
            continue
        if not inside:
            continue
        commented = depth
        line, depth = uncomment(line, depth)
        if not commented and END.match(line):
            flush()
            inside, depth = False, 0  # comments are followed inside the sections only
            continue
        words = line.split()
        if words and words[0] in KEYWORDS:
            flush()
            entry = line
        elif entry is not None:
            entry += " " + line
    flush()
    return found


def passed(heads: list[str]) -> str:
    """The end of the sentence that reports a passed gate: what the list held."""
    changes = sum(h.startswith(CHANGED) for h in heads)
    return (f" but {changes} listed as changed" if changes else "") + f", {len(heads) - changes} additions as listed"


def head(path: str, entry: str) -> str:
    name, _, body = entry.partition(": ")
    body = TYPE_PARAMS.sub(r"\1 ", body)
    return f"{path} {name} " + re.sub(r" *(:|=| of ).*", "", body)


def show(repo: Path, rev: str, path: str) -> str:
    """The file's content at rev; empty when it does not exist there (a new or deleted file)."""
    if run(["git", "cat-file", "-e", f"{rev}:{path}"], cwd=repo, check=False).returncode:
        return ""
    return run(["git", "show", f"{rev}:{path}"], cwd=repo).stdout


def check(repo: Path, base: str, rev: str, heads: list[str], source: str) -> list[str]:
    """The problems found (empty = the gate passes); `heads` are the lines read from `source`."""
    listed_changed = Counter(h[len(CHANGED):].strip() for h in heads if h.startswith(CHANGED))
    listed_added = [h for h in heads if not h.startswith(CHANGED)]
    problems = []
    added = []
    changed = Counter()
    for path in git("diff-tree", "-r", "--name-only", "--no-renames", base, rev, cwd=repo).split("\n"):
        if not path.endswith(".ML"):
            continue
        before = entries(show(repo, base, path))
        after = entries(show(repo, rev, path))
        new = Counter(head(path, e) for e in (after - before).elements())
        removed = []
        for e in sorted((before - after).elements()):
            h = head(path, e)
            if new[h] and changed[h] < listed_changed[h]:  # the same head with another text, as listed
                new[h] -= 1
                changed[h] += 1
            else:
                removed.append(e)
        if removed:
            problems.append(f"signature entries of {path} changed or disappeared:\n  " + "\n  ".join(removed))
        added += new.elements()
    unchanged = sorted((listed_changed - changed).elements())
    if sorted(added) != sorted(listed_added) or unchanged:
        extra = sorted((Counter(added) - Counter(listed_added)).elements())
        missing = sorted((Counter(listed_added) - Counter(added)).elements())
        problems.append(f"the signature additions differ from {source}:"
                        + "".join(f"\n  not listed: {h}" for h in extra)
                        + "".join(f"\n  listed but not added: {h}" for h in missing)
                        + "".join(f"\n  listed as changed but not changed: {h}" for h in unchanged))
    return problems
