# BLOCKERS

Read-only audit, 2026-12-24 (UTC). State: `origin/main` = `49633f8a879384337abcc40682b173998ece16b1`; PR #65 head = `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`; PR #64 head = `774dd1794eae4e1d9776a64684bb58df0b4fa27b`; `integration/proof-merge-v4` = `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c`.
Nothing was committed, pushed or merged.

## 1. Merge blockers for PR #65 → `main`

**None open.** Every item from the previous snapshot (`7159caf`) is resolved at `4e6d37f`:

| Previous item | Status at `4e6d37f` | Evidence |
|---|---|---|
| B1 — `test_benchmark_configs_enable_pdf` read untracked `benchmark/` configs | fixed | `564d41af133da23a63b44b935b9a6108415cdfd0` (`fix: use tracked benchmark fixtures and refresh scanner reports`) adds `tests/fixtures/benchmark_configs/{cometbft,cosmos-sdk,hermes,sp1}.yaml`; `tests/test_stage6_reporting.py:242` reads `tests/fixtures/benchmark_configs/*.yaml` and still asserts `len(configs) == 4`; CI run `51624819215` step 7 `success`, log `1820 passed in 278.31s (0:04:38)` |
| B2 — committed reports did not match the generator in a clean clone | fixed | CI run `51624819215` step 10 «Committed reports match the scanner» `success`, log `отчёты соответствуют генератору: 8 файлов, 41 находок`; commits `4c1a9bc50caeefa294f5e967db406b56aed33817` and `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` in `scripts/check_reports.py` |
| B6 — 63 skipped tests locally (no bubblewrap/toolchains) | covered by CI | CI run `51624819215` steps 5 and 6 `success` (toolchains installed and required), step 7 `success` with `1820 passed` (no skipped/failed counts in the log line) |

Pre-merge gates verified at `4e6d37f`:

- `git merge-base --is-ancestor origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` → exit 0 (fast-forward possible).
- `git merge-tree --write-tree origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` → exit 0 (no conflicts).
- PR #65: `state=open`, `mergeable=true`, `mergeable_state=clean`, `rebaseable=false`, head `4e6d37fa22eb`, base `main` `49633f8a8793`.
- Constraint, not a blocker: `rebaseable=false` because the branch contains 33 merge commits; merge with a merge commit or fast-forward (`git rev-list --count --merges origin/main..4e6d37f` = 33).

## 2. Open items that do not block the merge

### O1 — PR #64 is open and redundant

- `state=open`, `mergeable=true`, `mergeable_state=clean`, base `integration/proof-merge-v4` `4a8ff4decdad`, head `feat/detector-backlog` `774dd1794eae`; 8 commits, 31 files, +1076/−400; CI at head: `scan` success (run `51371982035`).
- `git merge-base --is-ancestor 774dd1794eae4e1d9776a64684bb58df0b4fa27b 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` exits 0: its 8 commits are included in PR #65. Decision: close #64 as superseded (see `INTEGRATION_PLAN.md` Step 3).

### O2 — `docs/MASTER_COMPLETION_AUDIT.md` is stale

- At `4e6d37f`, lines 99–101 still say `Всего PR 43…` and `Открытых PR нет`; the actual state is 65 PRs (40 merged, 23 closed without merge, 2 open: #64, #65). Documentation-only; update in a separate change.

### O3 — `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage` are superseded

- PRs #15–#17 closed without merge; each branch is 1 commit from `main`. Their doc files were rewritten and the `batch-verification` test is present at `4e6d37f` (`tests/test_misuse.py:1286-1287`). Deleting these remote refs is optional and destructive (owner approval).

### O4 — PR #57 `docs/master-audit-refresh` (branch deleted on remote)

- Closed without merge; head `dd799772cd8f…` is not in PR #65 and only touches `docs/MASTER_COMPLETION_AUDIT.md`. Superseded; nothing to do.

### O5 — Optional remote-branch cleanup after PR #65 merges

- 50 remote branches' heads become ancestors of `main` after the merge (`IN MAIN` 7 + `IN PR #65 (ancestor)` 43). Bulk deletion of remote refs is destructive and needs explicit approval; never delete the 4 not-merged branches (`integration/proof-merge-v4`, `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`).

### O6 — Local workspace state (not part of PR #65)

- Modified tracked files: `.mlai/CONVENTIONS.md`, `pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`; untracked: `SP1_CRYPTO_FINDINGS_VERIFICATION.md`, `SP1_END_TO_END_EXPLOITABILITY_AUDIT.md`, `benchmark/`, `docs/AUDIT_BACKLOG.md`, `docs/audit-50e51d4-reports.patch`, `docs/audit-50e51d4.md`, `docs/benchmark/`, `docs/master-technical-specification.md`, `docs/pqreadiness-doc-contract-audit.md`, `examples/branch-audit-2026-12-24/`, `examples/pqreadiness-out/`. None of these belongs to PR #65; do not add them to a merge commit.
- Local branches differ from their remotes: `docs/master-completion-audit` +1 (`02f18c3` — already an ancestor of `4e6d37f`, so not unique work), `feat/threat-model` +1 (local = `49633f8`, the PR #12 merge on `main`), `integration/proof-merge-v4` behind 18 (`b857e46` vs `4a8ff4d`); `fix/finding-id-consistency` has no upstream configured. This audit uses `origin/*` refs only.

### O7 — Historical CI failure on `fix/final-remediation`

- Tip `42af9f3cb559`: `scan` = `failure` (run `49398995458`, 2026-12-14). That tip is the merge commit of PR #7 and is already an ancestor of `main`; later commits on `main` replaced it. Not a blocker.

## 3. Not verified in this audit

- Local pytest/build was not re-run for this snapshot; test evidence is CI run `51624819215` on the exact head `4e6d37f` (log line `1820 passed in 278.31s (0:04:38)`).
- GitHub branch-protection and merge-queue rules were not queried; `mergeable_state=clean` is the API value.
- Only tip check-runs for the 54 branches were fetched; full CI history of the 40 merged PRs was not re-downloaded.
- `git cherry` compares patch ids of non-merge commits only (243 of 276); the 33 merge commits were verified by ancestry/tree equality instead.
- No HTML/PDF visual inspection of `pqreadiness-out/` was performed.
