# isabelle-patch-control

For users and AI agents that meet `isabelle-patch-control` in a conda environment;
`isabelle-patch-control help` prints this file. More on the commands, options, exit codes and
messages: reference.md in the tool's repository
<https://github.com/xqyww123/isabelle_patch_control>. To work on the tool itself, read develop.md
there first; to develop or release a feature, read the SKILL
`.claude/skills/isabelle-patch-feature/SKILL.md` there.

## What this is

`isabelle-patch-control` applies the Isabelle *feature packages* installed in a conda environment
to that environment's Isabelle, the directory `<prefix>/isa`, reverses them when they are removed,
and reports the state of every feature. `<prefix>` is the environment's directory
(`$CONDA_PREFIX` once the environment is activated; `conda env list` shows it). The tool carries no
patches itself: each feature package (below, `<package>` stands for the name of one) ships its own,
and conda runs the tool from the package's install and removal hooks. So in normal use nobody runs
`apply` or `unapply` by hand: installing, updating or removing packages does it.

A feature is built on Isabelle itself or on other features, whose packages conda installs with it.
The features it is built on, the ones those are built on, and so on are *below* it; it is *above*
each of them.

## Read the state first

```
isabelle-patch-control status        # changes nothing; the exit code says whether all is applied
isabelle-patch-control status -v     # ... plus every file each feature changes
```

`status` prints one sentence per feature; its last lines say what to do, with the exact commands
for this environment. Do that. The next section adds what the tool's messages do not say.

## What to do in each situation

- **conda printed `Rolling back transaction`, in a command that was installing, updating or
  removing a feature package.** The rollback can take a feature package back out and leave its
  changes in the sources, where `status` may not see them (it checks only the installed features).
  Reinstall `isabelle`:
  `conda install -p <prefix> -c https://conda.qiyuan.me -c conda-forge --force-reinstall isabelle`.
  This deletes this environment's Isabelle user directory (the heaps built there, `etc/settings`,
  preferences, and components registered by hand): an AI agent asks the user before running it.
  Then run `isabelle-patch-control status`.
- **A feature `cannot be applied`.** Do what the last lines of `status` say; usually that is the
  reinstall of the first item, which an AI agent asks the user about first. Do not run `unapply`:
  it cannot undo a file that something else changed.
- **A message says that two packages `cannot be installed together`.** Remove the one of the two
  that was installed last (if both came in one command, either), then run
  `isabelle-patch-control status`. That package was never applied, so its removal prints
  `was not undone`: this is expected, and the `conda remove` command in that message is not to be
  run.
- **Updating the environment.** Run `conda install -p <prefix> --update-all "isabelle==<version>"
  -c https://conda.qiyuan.me -c conda-forge`, where `<version>` is the version that
  `conda list -p <prefix> --full-name isabelle` shows, such as `2026`; then run
  `isabelle-patch-control status`. Do not use `conda update --all`: once the channel has a newer
  Isabelle release, it moves the environment to it. When the update brings a new `isabelle` build,
  it deletes this environment's Isabelle user directory, as every reinstall of `isabelle` does: an
  AI agent asks the user before running it.
- **conda refuses an install with `the constraint python 1.6.* cannot be fulfilled`** (or another
  old python): run `conda install -p <prefix> -c https://conda.qiyuan.me -c conda-forge "python>=3.12"`.
- **A removal said `could not be fully undone`.** Do what that message says, right away; when it
  says to reinstall `isabelle`, an AI agent asks the user first. Nothing will find those files
  later: with no feature package installed, `status` checks no file and says
  `No feature packages are installed` (exit 0).
- **A feature package was removed with mamba 2.x, micromamba or pixi.** They do not run the removal
  step and print no message, so the feature's changes are still in the sources. Reinstall
  `isabelle` as in the first item; that does not delete the files the removed feature created.

## Removing, re-installing, and what conda does on its own

- The tool's messages are the paragraphs of conda's output that start with `isabelle-patch-control`.
  After installing, updating or removing packages, run `apply` only when one of them asks you to,
  or when `status` says so.
- `conda remove <package>` reverses the feature's changes and deletes the files it created. conda
  also removes the feature packages above it (they depend on it), and the tool reverses those too;
  and it removes every package that was installed only as a dependency and that nothing you asked
  for still needs: the feature packages below it, `isabelle-patch-control`, and `isabelle` itself
  if you never named it (`conda env export -p <prefix> --from-history` then does not list it). With
  `isabelle` goes this environment's Isabelle user directory: an AI agent asks the user before
  running such a removal. `conda install isabelle` beforehand does not prevent it: installing a
  package that is already installed changes nothing.

## Rules to keep

- Do not change files under `<prefix>/isa` by hand, except to delete a file when a message of the
  tool says so, and never run `git` inside it; the tool refuses a tree that has a `.git`.
- Only conda applies and reverses features correctly: mamba 2.x and micromamba skip the removal
  step, and pixi by default skips the install step too.
- The tool never builds heaps; Isabelle rebuilds them on first use. An AI agent runs
  `isabelle build -b HOL` (several minutes) only when the user asks for it.

## Commands

```
isabelle-patch-control [--isabelle-home DIR] [--features-dir DIR] [-v|-q] <command>

  status   [--feature F]               one line per feature; exit 0 when F and every feature below it (or everything) is applied
  apply    [--feature F] [--dry-run]   put the installed features' changes in place, up to F (or all)
  unapply  [--feature F] [--dry-run]   take them out again, from F upwards (or all of them)
  help                                 what to do when a feature cannot be applied, and in other situations
```

`F` is a feature's name or its package's name. `--isabelle-home` and `--features-dir` are for a
tree other than this environment's. The rest: `isabelle-patch-control --help` and reference.md.

**Exit codes** (check these, do not parse the lines): `0` `status` found everything asked for
applied, `apply`/`unapply` found nothing in its way, or no feature package is installed; `1`
something is not applied, a file could not be moved, or the lock is busy; `2` no Isabelle tree
where expected, `git` missing or older than 2.43, or a wrong command line; `3` the tool refused,
and its message says why.
