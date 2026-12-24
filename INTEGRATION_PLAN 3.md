# INTEGRATION_PLAN

Read-only audit, 2026-12-24 (UTC). Recommended sequence for landing remote-branch work into `main`, with SHA and file evidence.
No commit, push, merge or branch deletion was performed by this audit; branch deletion (Step 7) is destructive and needs the owner's explicit approval.

**State:** `origin/main` = `49633f8a879384337abcc40682b173998ece16b1`; PR #65 head `origin/feat/stage6-dependency-reporting` = `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`; PR #64 head `origin/feat/detector-backlog` = `774dd1794eae4e1d9776a64684bb58df0b4fa27b`; `origin/integration/proof-merge-v4` = `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c` (merge of PR #63; tree equals `2e39ffd6e1f9bb9707970fa5b926f77a0712d0ca`).

## Recommendation

**Merge PR #65 only** (`feat/stage6-dependency-reporting` → `main`), then close PR #64 as superseded. PR #65 already contains the work of 50 of the 54 remote branches, including PR #64's 8 commits.
The remaining 4 branches carry no content that needs a merge: `integration/proof-merge-v4` has a tree identical to PR #65's ancestor `2e39ffd`, and `docs/section1-inventory` / `docs/section2-architecture` / `docs/section3-detector-coverage` were reimplemented by `2ab31c4` (an ancestor of PR #65).

### Why one PR is enough

| Coverage class | Branches | Evidence (from `BRANCH_COVERAGE.md`) |
|---|---:|---|
| `IN MAIN` | 7 | heads are ancestors of `origin/main` (PRs #6–#12 already merged) |
| `IN PR #65 (ancestor)` | 43 | `git rev-list --count origin/<branch> --not 4e6d37f` = 0 for every branch |
| `IN PR #65 (content-equal)` | 1 | `integration/proof-merge-v4`: `4a8ff4d` parents `b857e465f3…`, `2e39ffd6e1…`; `tree(4a8ff4d) == tree(2e39ffd)`; `git diff --stat 2e39ffd 4a8ff4d` empty |
| `SUPERSEDED (reimplemented)` | 3 | `docs/section1..3`: 1 commit each; files and test reimplemented by `2ab31c463b5f` (`Phase 1: baseline after PR #42 and migrate docs/tests from #15-#17`), an ancestor of `4e6d37f` |

## Step-by-step sequence

### Step 1 — Pre-merge gate: re-verify PR #65 against the current `main`

Commands (results are from this audit; re-run if `origin/main` moves before merging):

```bash
git fetch origin
git merge-base --is-ancestor origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492 && echo ff-ok
# this audit: exit 0 (ff-ok)
git merge-tree --write-tree origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492 >/dev/null && echo no-conflicts
# this audit: exit 0 (no-conflicts)
git rev-list --count origin/main..4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
# this audit: 276
git diff --shortstat origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
# this audit: 172 files changed, 46761 insertions(+), 543 deletions(-)
```

### Step 2 — Merge PR #65 into `main`

- PR #65 (https://github.com/vladimirkiyan1256-design/pqreadiness/pull/65): `state=open`, `mergeable=true`, `mergeable_state=clean`, `base=main` `49633f8a8793`, `head=feat/stage6-dependency-reporting` `4e6d37fa22eb`; `commits=276`, `changed_files=172`, `additions=46761`, `deletions=543` (GitHub API, 2026-12-24).
- `rebaseable=false`: the history contains **33 merge commits** (`git rev-list --count --merges origin/main..4e6d37f`). Merge with a merge commit or fast-forward (`origin/main` is an ancestor of the head); do not rebase.
- CI on the exact head `4e6d37fa22eb`: run [51624819215](https://github.com/vladimirkiyan1256-design/pqreadiness/actions/runs/51624819215) (`Crypto readiness`, event `pull_request`): `completed / success`, 2026-12-24T16:28:02Z → 2026-12-24T17:38:29Z. Job `159569379554` `success`:

| Step | Name | Result | Window (UTC) | Log line verified from the job log |
|---:|---|---|---|---|
| 5 | Install bubblewrap sandbox and language toolchains | success | 2026-12-24T16:28:27Z → 2026-12-24T17:31:20Z | — |
| 6 | Require a working bubblewrap sandbox and all toolchains | success | 2026-12-24T17:31:20Z → 2026-12-24T17:31:40Z | — |
| 7 | Run the test suite | success | 2026-12-24T17:31:40Z → 2026-12-24T17:36:37Z | `1820 passed in 278.31s (0:04:38)` |
| 10 | Committed reports match the scanner | success | 2026-12-24T17:36:37Z → 2026-12-24T17:37:26Z | `отчёты соответствуют генератору: 8 файлов, 41 находок` |

- check-runs on `4e6d37f`: `scan` success (workflow run `51624819215`), `pqreadiness` success.
- Effect: after the merge, `main` carries the tree of `4e6d37f`; the 50 branch heads classified `IN MAIN` / `IN PR #65 (ancestor)` are reachable from `main`, including PR #64 head `774dd1794eae`.

### Step 3 — Close PR #64 as superseded (no merge needed)

- PR #64 (https://github.com/vladimirkiyan1256-design/pqreadiness/pull/64): `state=open`, `mergeable=true`, `mergeable_state=clean`, `base=integration/proof-merge-v4` `4a8ff4decdad`, `head=feat/detector-backlog` `774dd1794eae`; `commits=8`, `changed_files=31`, `additions=1076`, `deletions=400`.
- `git merge-base --is-ancestor 774dd1794eae4e1d9776a64684bb58df0b4fa27b 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` exits 0: PR #64's 8 commits are already in PR #65. CI at `774dd1794eae`: `scan` success (run `51371982035`).
- Closing #64 loses nothing. Merging #64 into `integration/proof-merge-v4` would only advance the integration branch to `774dd1794eae`; it does not change `main`.

### Step 4 — `integration/proof-merge-v4`: no merge into `main` needed (optional archiving)

- Tip `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c` is the merge commit of PR #63 (`Merge pull request #63 from vladimirkiyan1256-design/feat/detector-backlog`); its tree equals `tree(2e39ffd)` — `2e39ffd` is an ancestor of PR #65 head. `git rev-list --count 4a8ff4d --not 4e6d37f` = 1 (the empty merge commit).
- No PR targets `main` from this branch. After Step 2 it can be kept as a read-only mirror or deleted by the owner; deletion is optional and destructive.

### Step 5 — `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`: no merge

- PRs #15–#17 are closed without merge; each branch is 1 commit from `main` (adds/edits docs and one test).
- PR #65 head already contains the three doc files and the Go `AggregateVerify` test assertion (`tests/test_misuse.py:1286-1287`) through `2ab31c463b5f` (`Phase 1: baseline after PR #42 and migrate docs/tests from #15-#17`, 2026-12-16) and later edits.
- The branch versions of the three docs differ from the current versions (124→57, 76→171, 70→91 lines); they were rewritten, not copied verbatim. No code is lost. Archiving the refs is optional and needs owner approval.

### Step 6 — PR #57 `docs/master-audit-refresh`: nothing to do

- PR #57 is closed without merge and its branch is already deleted on the remote; its single commit `dd799772cd8f…` (documentation only) is not in PR #65 and is superseded by the current `docs/MASTER_COMPLETION_AUDIT.md`.

### Step 7 — After the merge: verify and (optional) clean up

```bash
# all 50 heads listed as IN MAIN / IN PR #65 (ancestor) must now be ancestors of origin/main
for b in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin | grep -v '^origin/main$' | grep -v '^origin/integration/proof-merge-v4$' | grep -v '^origin/docs/section'); do
  git merge-base --is-ancestor "$b" origin/main || echo "NOT MERGED: $b"
done
```

- Expected output after Step 2: none (`NOT MERGED` only for `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`, which are filtered out above, and for `integration/proof-merge-v4`).
- Remote branch deletion of the merged branches (optional; destructive) needs explicit approval. Do not bulk-delete the 4 excluded branches.

## Required checks — summary

| Gate | Command / source | Result in this audit |
|---|---|---|
| Fast-forward possible | `git merge-base --is-ancestor origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` | exit 0 |
| No conflicts | `git merge-tree --write-tree origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` | exit 0 |
| Commit count | `git rev-list --count origin/main..4e6d37f` | 276 |
| Diff size | `git diff --shortstat origin/main 4e6d37f` | 172 files changed, 46761 insertions(+), 543 deletions(-) |
| GitHub merge state | `GET /repos/.../pulls/65` | `state=open`, `mergeable=true`, `mergeable_state=clean`, `rebaseable=false` |
| CI workflow on the head | run `51624819215`, job `159569379554` | `completed / success`; steps 5, 6, 7, 10 `success` |
| Tip check-runs | `/commits/4e6d37f…/check-runs` | `scan` success (51624819215), `pqreadiness` success |
| PR #64 already included | `git merge-base --is-ancestor 774dd1794eae 4e6d37fa22` | exit 0 |
| Exceptions have no unique content | `git diff --stat 2e39ffd 4a8ff4d`; `git diff --name-status 2ab31c4^ 2ab31c4 -- docs/` | empty diff / docs added |

## Out of scope of this plan (needs a decision or separate work)

- Updating the stale PR inventory in `docs/MASTER_COMPLETION_AUDIT.md` (`BLOCKERS.md` O2).
- Deleting remote branches (destructive; owner approval).
- Changing CI, tests or code of PR #65.
