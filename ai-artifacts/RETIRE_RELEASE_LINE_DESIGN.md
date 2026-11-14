# Retiring a release line (design, draft 4, 2026-11-15, accepted)

Draft 3 and the SKILL text went through the focused re-review round 3 (wf_723d590a-2aa, its record in
/var/tmp/claude-review-retire/round3/: four concerns, three author fixes, nothing for the owner, no further round);
draft 4 makes them, marked where they stand: step 4's "no MLML setting or tool names it" (the proofread had widened
it to "file"), fact 2 and cost 3 on the copies under `~/ci-work`, and three sentences of sections 2, 5 and 6.

Draft 1 was reviewed (wf_b0fa4b29-eab: ten concerns, two accepted, seven partly accepted, one rejected; one question
for the owner). Draft 2 applied the rulings and the owner's answers and went through the focused re-review (round 2,
its record in /var/tmp/claude-review-retire/round2/): five fixes D1-D5 for the author, none reopening an owner
decision; the judge: accepted once they are made, no further review round. Draft 3 makes them (the owner, asked
about them: "需要跟我讨论吗？如果不需要的话不用我批准"), with the facts of section 2 measured again on 2026-11-13.

## 1. What the owner decided

- 2026-11-02: "我们不需要再支持 2025-2"; "cslh19 要全部推进到 2026".
- 2026-11-02, asked whether switching the trees on cslh19 is written down: the author answered that putting a line's
  trees on a machine is (SKILL 3.1) and that taking a line off is not (no step removes a tree, and SKILL section 2
  forbids removing one outside such a step), and proposed this section; the owner: "好".
- 2026-11-02, on the review's question: one order to retire `<R>` covers, on each machine, the checks and the deletion
  of that line's feature trees (steps 1 and 3; step 2 runs on the order of its commit); only the shared tree and its
  user directory need an order for each machine (step 4): "是的，就覆盖 localhost 上的'检查 + 删这条线的 feature 树'；只有删这条线的共用树和它的用户目录。
  你之前的理解是对的".
- 2026-11-02, on the review's optional relaxation (the retirement order also ordering each unregistration commit and
  push): "不批准". Commit and push stay separately ordered.
- 2026-11-02, on the costs of section 6 (after asking what step 3 does on each machine): "按你建议来吧".
- Standing rulings that apply: only the costs a change brings to the process need the owner's approval, the rest is
  the author's ("我只想知道你给整个流程带来的代价，需要我批准"); be flexible, everything here is trusted; features may
  form a graph, never assume a chain; no new terms; commit and push only on the owner's order, each ordered
  separately.
- Not decided here: whether and how far to apply this to Isabelle2025-2 (the owner's open question D). This design
  is the general procedure; section 7 lists what applying it to Isabelle2025-2 would touch.

## 2. Facts this design rests on (measured 2026-11-02; measured again 2026-11-13, where they changed it says so)

1. **A registration** is, in the feature repository H, two sections of `.gitmodules` (`worktrees/<R>-<F>` with
   `branch` and `base`, and `worktrees/<R>-<F>-stock`) and the two gitlinks. Each tree is a submodule with a `.git`
   file; its git data is in H's git directory under `modules/worktrees/<R>-<F>`.
   `git -C <H> rev-parse --path-format=absolute --git-path modules/worktrees/<R>-<F>` names it, also when H is
   itself a submodule of MLML (light_locale: `MLML/.git/modules/contrib/light_locale/modules/worktrees/...`;
   isabelle-base-features: `contrib/isabelle-base-features/.git/modules/worktrees/...`); checked equal to the tree's
   own `rev-parse --absolute-git-dir` for both.
2. **Sizes.** A tree: about 0.1 GB (Isabelle2025-2-light_locale: 86 MB working tree, 20 MB git data). Its heaps
   live in `~/.isabelle/<tree directory name>` (SKILL section 1): 0.4-0.6 GB each here. The 18 Isabelle2025-2 trees
   here: 1.5 GB of working trees, 0.6 GB of git data, 2.5 GB of heaps (the same on 2026-11-13). `~/.isabelle/<R>`
   is the shared tree's user directory (settings and heaps): 14 GB here for Isabelle2025-2, and
   `contrib/Isabelle2025-2/bin/isabelle getenv -b ISABELLE_HOME_USER` prints it. Another installation shares it only
   if its `ISABELLE_HOME_USER` is that directory. Here the feature trees and the conda `isabelle` package's
   installations have their own (`~/.isabelle/<tree directory name>`, `~/.isabelle/<R>-conda-<env>...`). The
   unmodified copies under `~/ci-work` print this directory from a clean shell, so step 4's test keeps it while they
   exist, but every script there runs them with a fake HOME [round 2, D4: draft 2 said every installation of `<R>`
   shares it; round 3, commands-2: draft 3 had said none here prints it].
3. **`git rm` of a registered tree pair** (toy repositories; git 2.43 here, 2.49 on cslh19, 2.56 from conda-forge;
   identical results):
   - without `-f` it refuses ("has local modifications") and changes nothing while either tree has an untracked file,
     an uncommitted change, or a HEAD other than the commit H records for it (the gitlink). H records a tree's commit
     only at registration and at a release (new_tree.py:178, make_patches.py:234-241), and init.sh moves the stock
     tree after a merge of the base, so the last case is the normal state after any work since then (light_locale's
     Isabelle2026 private tree is in it today; the 18 Isabelle2025-2 trees here are not);
   - `git rm -f` deletes both tree directories with whatever is in them, both `.gitmodules` sections and both
     gitlinks;
   - either way it keeps the git data under `modules/` and the `submodule.<name>.*` sections of H's `.git/config`;
     commits not on GitHub survive in that git data.
4. **On another clone of H,** `git pull --ff-only` bringing that commit leaves both tree directories in place (the
   warning `unable to rmdir 'worktrees/<R>-<F>': Directory not empty` appears only on that one pull); afterwards
   `git status` lists the tree directories as untracked; the trees still work as repositories.
5. **The tools.** Only `new-tree` and `make-patches` read registrations, and only those present in `.gitmodules`;
   new-tree ignores directories under `worktrees/` that `.gitmodules` does not name. The release workflow and the
   renderer work from tags: the renderer reads `patches/<R>/` at the release tag it builds. MLML's `init.sh` takes the
   lines from the feature repositories' `.gitmodules`, so a new machine no longer downloads a retired line. The
   feature repositories have no CI of their own.
6. **Order between repositories does not matter.** A tree's base is read from GitHub's `<R>/<base>` branch (new-tree
   computes the stock tree's merge base from `origin/<R>/<base>` in the private tree), never from another
   repository's registration. So the repositories that register a line may retire it in any order.
7. **It can be undone.** 3.9 steps 1 and 3 (with `<R>` for `<R2>`) register a feature again from its GitHub branch,
   as long as the branch is on GitHub. On a machine whose `contrib/<R>` went in step 4, 3.1 step 3 comes first:
   new-tree otherwise refuses, naming the missing shared tree, and rerunning it once the shared tree is back completes
   the registration (the review's defense ran this with both git versions and both layouts of H).
8. **Today here** (2026-11-13, after `git fetch` in each tree): all 18 Isabelle2025-2 trees (7 repositories, 9
   features) have nothing uncommitted or untracked and no commit that is not on GitHub, and each sits at its gitlink.
   In four feature repositories an Isabelle2026 registration is staged and waits for its commit (3.9 step 3):
   local_datatype, local_type_abbrev, localized_record, qiyuan_dev_patches (light_locale's, staged on 2026-11-02, is
   committed since); dot_syntax has a commit (b8f3070) not on GitHub.
9. **What else uses `contrib/Isabelle2025-2`:** MLML files name it (among them evaluation/autocorrode.py,
   tools/mathbench_repl.py, tools/missing_lemma_loop/watcher.py, tools/Build_AFP_Image/gen_build_targets.py; the
   migration plan's phase 2 inventory lists them); the SKILL missing-lemma-loop runs heaps from it on the MBZUAI
   cluster; on cslh19 the Isabelle_RPC session ran a baseline build in it on 2026-11-02.

## 3. Design

### 3.1 In one paragraph

Retiring a line `<R>` means: every feature repository that registers `<R>` stops registering it (one commit per
repository, each ordered and pushed on its own order), and every machine that had the trees deletes them, their git
data and their heaps, right after checking there that nothing in them is uncommitted or missing from GitHub. One
order to retire `<R>` covers this on every machine. GitHub's `<R>/*` branches and tags, the packages built from them
and each package's `patches/<R>/` stay; nothing is deleted on GitHub or on the channel. A machine's shared tree
`contrib/<R>` and the user directory `~/.isabelle/<R>` go separately, on the owner's order for that machine, once
nothing there uses them. No tool changes.

### 3.2 The SKILL (new section 3.10, after 3.9)

The text, after the three-reader proofread wf_6bdaaa13-73e (2026-11-13; its record in
/var/tmp/claude-review-retire/proofread/): the SKILL's own placeholders `<tree>` and `<feature repository>` in
step 1, written as two blocks; "notify every session" and "must exit 0" as elsewhere in the SKILL; "sequence" for
the one place that meant a sequence, so that "order" always means the owner's; step 3 says where the trees come
from on another machine and that step 1 comes first; step 4 gives its commands, and its `getenv` runs from a
shell without inherited Isabelle settings (with one, every installation prints the caller's directory: measured);
the 3.2 sentence names no `git status` output (plain `git status` prints no `??`):

> ### 3.10 Retiring a release line (on the owner's order)
>
> Retiring `<R>` removes the private and stock trees of `<R>` from every machine, with their git data and heaps;
> the shared tree `contrib/<R>` goes separately (step 4). GitHub's `<R>/*` branches and tags, the packages built
> from them and each `<package dir>/patches/<R>/` stay, so a feature can be registered on `<R>` again by 3.9
> steps 1 and 3, with `<R>` for `<R2>`. Each feature repository does step 2 on its own, in any sequence with the
> others. The owner's order to retire `<R>` covers steps 1 and 3 on every machine; step 2's commit and its push
> each need their own order, and step 4 needs an order for each machine.
>
> 1. **Check, on each machine, right before step 2 or 3 deletes trees there.** First notify every session on the
>    machine that may run these trees. Then, for each private and stock tree `<tree>` of `<R>` in the feature
>    repository:
>
>        git -C <tree> fetch
>        git -C <tree> status --porcelain                       # must print nothing
>        git -C <tree> log --branches --not --remotes --oneline # must print nothing
>
>    and for the feature repository itself:
>
>        git -C <feature repository> fetch
>        git -C <feature repository> log --branches --not --remotes --oneline # must print nothing
>
>    If a `status` or `log` command prints something, stop and ask the owner.
> 2. **Unregister, once per feature repository, on one machine, when the owner orders its commit.**
>    `git -C <feature repository> diff --cached --quiet --ignore-submodules=none` must exit 0. Otherwise something
>    is already staged there (for example a registration waiting for 3.9 step 3): ask the owner; it is committed
>    and pushed first, each on its own order. Then step 1, then:
>
>        git -C <feature repository> rm -f worktrees/<R>-<F> worktrees/<R>-<F>-stock ...   # both trees of every <F> it registers on <R>
>        git -C <feature repository> commit -m "Retire <R>"
>
>    The commit takes everything staged, which is only what `git rm -f` staged. The `-f` is safe after step 1, and
>    it is needed: without it git refuses a tree whose commit has moved since the feature repository recorded it
>    (at registration or at a release), which is normal. Push on order.
> 3. **Remove what is left, on every machine that had the trees:** on the machine where step 2 ran, right after
>    it; on another machine, once a pull of the feature repository has brought step 2's commit, after step 1. For
>    each tree, `<name>` being `<R>-<F>` or `<R>-<F>-stock` (on another machine: each directory
>    `<feature repository>/worktrees/<R>-<F>` or `<R>-<F>-stock` that `.gitmodules` no longer names):
>
>        rm -rf <feature repository>/worktrees/<name> ~/.isabelle/<name> \
>               "$(git -C <feature repository> rev-parse --path-format=absolute --git-path modules/worktrees/<name>)"
>        git -C <feature repository> config --remove-section submodule.worktrees/<name>
>
> 4. **Remove the shared tree `contrib/<R>`, on the owner's order for that machine,** once nothing on the machine
>    uses it: no feature repository there registers `<R>` (`grep -l 'branch = <R>/' contrib/*/.gitmodules` prints
>    nothing), and no MLML setting or tool names it (for example `envir.sh`, section 2). Notify every session that may run
>    it, check it as in step 1, then `rm -rf contrib/<R>`. Remove its user directory too (`rm -rf ~/.isabelle/<R>`,
>    section 1), unless another Isabelle installation on the machine still uses it: that installation's own
>    `bin/isabelle getenv -b ISABELLE_HOME_USER`, run from a shell where `env | grep ^ISABELLE_` prints nothing,
>    prints this directory.

### 3.3 Small edits elsewhere in the SKILL

- 3.2, right after its pull block, one sentence: "If the feature repository's pull warns `unable to rmdir
  'worktrees/<R>-<F>'`, or `<feature repository>/worktrees/` holds a directory `<R>-<F>` that its `.gitmodules`
  does not name, the line `<R>` was retired there and its trees were left on this machine: remove them by 3.10
  steps 1 and 3; the owner's order that retired `<R>` covers them." Nothing is added to 3.1.
- The description line (front matter) ends: "..., open a feature, change its bases, upgrade it to a new Isabelle
  release, or retire a release line."
- Section 2's rule "never add, move or remove a tree, except in the steps of section 3 that do so" stays as it is;
  3.10 is such a step.

### 3.4 Not proposed

- A tool command or an `init.sh` addition that finds and removes unregistered trees: step 1's checks are the guard,
  they are a few plain commands, and a line is retired rarely.
- Deleting `<R>/*` branches or tags on GitHub, or packages on the channel: the released packages name their tags as
  their sources (README), and keeping them is what lets a feature come back. `patches/<R>/` on `main` also stays:
  nothing reads it there (the renderer reads it at the tags), and removing it would be one more commit for nothing.
- Retiring one feature on a line while other features stay on it: not asked for; a feature that others use as their
  base on that line could not leave alone.

## 4. Documents

- SKILL `isabelle-patch-feature`: section 3.10 (3.2 above) and the edits of 3.3.
- Patch tool plan (`ai-artifacts/ISABELLE_PATCH_CONTROL_PLAN.md`): a new §0 item recording the owner's decisions
  and pointing here.
- MLML migration plan: the resume block records this design and, once the owner decides, how it is applied to
  Isabelle2025-2.
- Nothing else names the steps of section 3 by number in a way that changes (RELEASE.md cites 3.4; 3.9 keeps its
  number).

## 5. Testing

No code changes. A toy script (in the author's scratchpad, not committed) runs the final command text of 3.10 with
git 2.43 and 2.56, for both layouts of H (a submodule of a superproject, like light_locale in MLML; a repository with
its own `.git` directory, like isabelle-base-features), with `HOME` pointed into the toy so that `~/.isabelle` is the
toy's:
- a private tree moved past its gitlink by a pushed commit, and a stock tree moved after a merge of the base: step 1
  passes, step 2's `rm -f` and the plain commit succeed, step 3 leaves nothing;
- a registration staged in H: step 2's precondition stops;
- a release commit and tag made but not pushed: step 1 stops;
- a second clone with the trees, their git data and heaps: it pulls step 2's commit, then steps 1 and 3 leave
  nothing, and `git status` of H is clean;
- as isabelle-base-features: two features on the line and a registration on another line whose private tree has
  moved: step 2's plain commit changes `.gitmodules` and the four trees of the line only, HEAD's gitlinks are
  exactly the paths of HEAD's `.gitmodules`, the other line's gitlinks and sections are unchanged, nothing is left
  staged, step 3 leaves nothing of the line, and a fresh clone's `git submodule update --init` succeeds.

The stock tree's move is the real one: a commit on the base, pushed, merged into the private tree and pushed, then
the stock tree checked out at the new base (round 2, D5). Observed on 2026-11-13: 26 checks passed, 0 failed, in
each of the four runs (git 2.43.0 and 2.56.0; both layouts). With step 2's commit given the paths of one feature
only, the last case fails 5 checks, among them the fresh clone's `git submodule update --init`.

## 6. Costs for the owner (approved 2026-11-02: "按你建议来吧")

1. **Nothing is deleted on GitHub or on the channel.** A retired line's branches, tags and packages stay visible;
   in exchange its released packages keep their sources and a feature can come back.
2. **Every machine that had the trees does steps 1 and 3 by hand,** under the one order to retire the line, because
   git leaves the trees behind on a pull: for each tree, tell the sessions, run the checks, then two commands that
   delete the tree, its git data, its heaps and its `.git/config` section. A machine that skips it breaks nothing;
   the trees keep their disk space (for Isabelle2025-2 here: 18 trees, about 4.6 GB) and show as untracked in the
   feature repository's `git status`.
3. **The shared tree and its user directory are a separate per-machine decision,** on the owner's order for that
   machine, once nothing there uses them. The user directory holds the shared tree's settings and heaps (14 GB here
   for Isabelle2025-2; here the copies under `~/ci-work` also print it, though they run with a fake HOME, fact 2)
   [round 2, D4; round 3, commands-2; the cost only got smaller].
4. **One commit per feature repository and its push,** each on its own order, then the usual MLML pointer bump, on
   order. A repository with something else staged or not yet pushed has that done first, on its own order.

## 7. Applying it to Isabelle2025-2 (the owner's question D; not part of this design)

- Repositories: dot_syntax, isabelle-base-features (expose_foreign, future_assign_interrupt, fast_abbrev_printing),
  light_locale, local_datatype, local_type_abbrev, localized_record, qiyuan_dev_patches: 9 features, 18 trees, all
  clean and on GitHub here (fact 8).
- Before step 2 in those repositories: the four staged Isabelle2026 registrations are committed and pushed (3.9
  step 3) and dot_syntax's b8f3070 is pushed, each on its own order (fact 8).
- expose_foreign and future_assign_interrupt exist only on Isabelle2025-2 (Isabelle2026 does not carry them), so
  isabelle-base-features would register no tree for them at all; their branches, tags `.../1` and package directories
  stay.
- light_locale has never been released on Isabelle2025-2 ("light_locale 还不 ready"); its 2025-2 branch stays on
  GitHub.
- No Isabelle2025-2 feature package is on the channel; the tags expose_foreign/1, fast_abbrev_printing/1 and
  future_assign_interrupt/1 exist.
- Machines:
  - here: steps 1 to 3 for 18 trees; step 4 waits until the MLML files of fact 9 no longer name the tree;
  - cslh19: none of the feature trees is checked out, so nothing for steps 1 and 3; its `contrib/Isabelle2025-2` is
    step 4, on the owner's order, after asking the Isabelle_RPC session;
  - the MBZUAI cluster: its MLML runs heaps from `contrib/Isabelle2025-2` (fact 9), so step 4 there waits for that;
    whether it has feature trees is not known to the author;
  - any other machine: not known to the author.
