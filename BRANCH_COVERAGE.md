# BRANCH_COVERAGE

Coverage of all **54** remote branches against `main` (`49633f8a879384337abcc40682b173998ece16b1`) and PR #65 head (`4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`), plus `integration/proof-merge-v4` (`4a8ff4decdadb669e38b9c13dbd82fab88e4d25c`).
Read-only audit, 2026-12-24 (UTC); definitions of evidence are in `BRANCH_INVENTORY.md`.

## How coverage was established

- **IN MAIN** — branch head is an ancestor of `origin/main` (`git merge-base --is-ancestor <head> origin/main` = 0).
- **IN PR #65 (ancestor)** — branch head is an ancestor of `origin/feat/stage6-dependency-reporting` (`4e6d37fa22eb…`): its commits are literally in PR #65 history, not a patch copy (`git cherry` found 0 patch-equivalent duplicates against `main` for every branch).
- **IN PR #65 (content-equal)** — the branch tip itself is not an ancestor of PR #65, but `git rev-parse <tip>^{tree}` equals the tree of an ancestor of PR #65 (`git diff --stat` is empty).
- **SUPERSEDED (reimplemented)** — the branch tip is not an ancestor of PR #65 and its files differ; the same paths exist in PR #65 with rewritten content introduced by an explicit migration commit (`2ab31c4`).

## Summary

| Coverage | Branches | What it means |
|---|---:|---|
| `IN MAIN` | 7 | already merged into `main` |
| `IN PR #65 (ancestor)` | 43 | head reachable from `4e6d37f`; lands in `main` when PR #65 merges |
| `IN PR #65 (content-equal)` | 1 | `integration/proof-merge-v4`: tree equals `2e39ffd`; only merge commit `4a8ff4d` is absent from PR #65 history |
| `SUPERSEDED (reimplemented)` | 3 | `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`; docs/test reimplemented by `2ab31c4` |
| **Total** | **54** | |

Commit-level proof of no lost work:

- `git rev-list --count origin/main..4e6d37f` = **276** commits (all non-`main` commits of PR #65).
- Branches with commits not reachable from PR #65 head: **4** — `docs/section1-inventory` (1), `docs/section2-architecture` (1), `docs/section3-detector-coverage` (1), `integration/proof-merge-v4` (1). All four are handled below; no other branch has a commit outside PR #65 history.
- Every one of the 50 `IN MAIN` / `IN PR #65 (ancestor)` branches has `Not in PR #65 = 0`.

## Branch-by-branch coverage (all 54)

Legend: `Unique vs main` = commits of the branch not reachable from `main`; `Not in PR #65` = commits of the branch not reachable from PR #65 head `4e6d37f`; `In integration` = head reachable from `4a8ff4d`; `Where` = where the branch's work lands (`chain step N` = first step of the integration first-parent chain, listed in `UNIQUE_CHANGES.md` §4, that contains the branch head).

| Branch | HEAD | Unique vs main | In main | In PR #65 | Not in PR #65 | In integration | Where |
|---|---|---:|---|---|---:|---|---|
| `chore/reports-freshness-check` | `1c4f1f5e62c2` | 0 | yes | yes | 0 | yes | IN MAIN — PR #9 merged 2026-12-14 |
| `docs/audit-actualization` | `df215bcb6e93` | 163 | no | yes | 0 | yes | IN PR #65 — chain step 43 `d74030068b7f` |
| `docs/detector-backlog` | `8bd6415e69cc` | 12 | no | yes | 0 | yes | IN PR #65 — chain step 12 `8bd6415e69cc` |
| `docs/master-completion-audit` | `9bea6481191b` | 69 | no | yes | 0 | yes | IN PR #65 — chain step 33 `d76609842d9a` |
| `docs/section1-inventory` | `565f54c62917` | 1 | no | no | 1 | no | SUPERSEDED — reimplemented by `2ab31c4` |
| `docs/section2-architecture` | `2ad42d16e575` | 1 | no | no | 1 | no | SUPERSEDED — reimplemented by `2ab31c4` |
| `docs/section3-detector-coverage` | `e16aae260a88` | 1 | no | no | 1 | no | SUPERSEDED — reimplemented by `2ab31c4` |
| `feat/aead-nonce-reuse` | `365581a7d328` | 1 | no | yes | 0 | yes | IN PR #65 — chain step 1 `365581a7d328` |
| `feat/ast-analysis` | `c86ab9908cf1` | 16 | no | yes | 0 | yes | IN PR #65 — chain step 16 `c86ab9908cf1` |
| `feat/bls-validation` | `afa724c1c0de` | 4 | no | yes | 0 | yes | IN PR #65 — chain step 4 `afa724c1c0de` |
| `feat/call-graph` | `077a7e6c0ce0` | 18 | no | yes | 0 | yes | IN PR #65 — chain step 18 `077a7e6c0ce0` |
| `feat/corpus-gost-sm` | `54751ae0ee97` | 0 | yes | yes | 0 | yes | IN MAIN — PR #10 merged 2026-12-14 |
| `feat/cross-module-graph` | `93e2b71e2877` | 8 | no | yes | 0 | yes | IN PR #65 — chain step 24 `e603148efd3a` |
| `feat/data-flow` | `2c06f80286e3` | 20 | no | yes | 0 | yes | IN PR #65 — chain step 20 `2c06f80286e3` |
| `feat/detector-backlog` | `774dd1794eae` | 261 | no | yes | 0 | no | IN PR #65 — PR #64 head `774dd17` (8 commits after `2e39ffd`) |
| `feat/domain-separation` | `8cd7d25b7a22` | 5 | no | yes | 0 | yes | IN PR #65 — chain step 5 `8cd7d25b7a22` |
| `feat/ecdsa-nonce-security` | `402a7b618628` | 2 | no | yes | 0 | yes | IN PR #65 — chain step 2 `402a7b618628` |
| `feat/fs-statement` | `c1c87bdae714` | 6 | no | yes | 0 | yes | IN PR #65 — chain step 6 `c1c87bdae714` |
| `feat/hkdf-info` | `7523fd9108f3` | 7 | no | yes | 0 | yes | IN PR #65 — chain step 7 `7523fd9108f3` |
| `feat/jwt-token-rules` | `edf3e4410287` | 8 | no | yes | 0 | yes | IN PR #65 — chain step 8 `edf3e4410287` |
| `feat/language-tiers` | `81db7385256f` | 14 | no | yes | 0 | yes | IN PR #65 — chain step 14 `81db7385256f` |
| `feat/llm-discovery` | `34225a7e14be` | 23 | no | yes | 0 | yes | IN PR #65 — chain step 23 `34225a7e14be` |
| `feat/mac-verify-key` | `0c8fc292e48a` | 9 | no | yes | 0 | yes | IN PR #65 — chain step 9 `0c8fc292e48a` |
| `feat/phase10-reporting-v2` | `daefdd6a71a8` | 156 | no | yes | 0 | yes | IN PR #65 — chain step 41 `b34dd751847b` |
| `feat/phase11-final-integration` | `6b50ed159f0d` | 161 | no | yes | 0 | yes | IN PR #65 — chain step 42 `86982525a404` |
| `feat/phase2-fix-reliability` | `8fb5328c3df2` | 84 | no | yes | 0 | yes | IN PR #65 — chain step 35 `f73ef27eb2eb` |
| `feat/phase3-semantic-analysis` | `24144c468815` | 94 | no | yes | 0 | yes | IN PR #65 — chain step 36 `3aa7914e9de8` |
| `feat/phase4-cross-module` | `379b48ccb298` | 106 | no | yes | 0 | yes | IN PR #65 — chain step 37 `73ab0d688040` |
| `feat/phase6-llm-discovery` | `78bd7c8e4a14` | 110 | no | yes | 0 | yes | IN PR #65 — chain step 38 `f4cc89819aca` |
| `feat/phase7-verification` | `f398e5e05bbe` | 114 | no | yes | 0 | yes | IN PR #65 — chain step 38 `f4cc89819aca` |
| `feat/phase8-research` | `8b498552cf9b` | 129 | no | yes | 0 | yes | IN PR #65 — chain step 38 `f4cc89819aca` |
| `feat/phase9-correlation-risk` | `17b1b110ab60` | 151 | no | yes | 0 | yes | IN PR #65 — chain step 40 `22b714feceba` |
| `feat/plan-v4-gaps` | `0df3d84132bc` | 64 | no | yes | 0 | yes | IN PR #65 — chain step 32 `45459215a084` |
| `feat/remediation-phase7-8` | `3746a7ead762` | 141 | no | yes | 0 | yes | IN PR #65 — chain step 39 `d43b1efd5cb2` |
| `feat/reports-integrity` | `397305691c1b` | 0 | yes | yes | 0 | yes | IN MAIN — PR #11 merged 2026-12-15 |
| `feat/secret-exception` | `bad064dd8898` | 11 | no | yes | 0 | yes | IN PR #65 — chain step 11 `bad064dd8898` |
| `feat/secret-logged` | `69232c710b78` | 10 | no | yes | 0 | yes | IN PR #65 — chain step 10 `69232c710b78` |
| `feat/sigverify-bypass` | `584c34a004b2` | 3 | no | yes | 0 | yes | IN PR #65 — chain step 3 `584c34a004b2` |
| `feat/stage1-unified-finding` | `fc2fd2b61aa6` | 36 | no | yes | 0 | yes | IN PR #65 — chain step 26 `29dc177e9ca7` |
| `feat/stage2-semantic-analysis` | `0d973ae7c73a` | 41 | no | yes | 0 | yes | IN PR #65 — chain step 27 `c60c36b98b2c` |
| `feat/stage3-llm-discovery` | `13809ee9bc29` | 46 | no | yes | 0 | yes | IN PR #65 — chain step 28 `44ae257c947f` |
| `feat/stage4-verification` | `8c07df67db38` | 49 | no | yes | 0 | yes | IN PR #65 — chain step 29 `ad7f57b16ea0` |
| `feat/stage5-xmodule` | `6a181971b669` | 53 | no | yes | 0 | yes | IN PR #65 — chain step 30 `1ae8b6ae13ae` |
| `feat/stage6-dependency-reporting` | `4e6d37fa22eb` | 276 | no | yes | 0 | no | IN PR #65 — PR #65 head `4e6d37f` |
| `feat/stage6-research` | `0e339c1bccf5` | 57 | no | yes | 0 | yes | IN PR #65 — chain step 31 `85007f1df6cb` |
| `feat/state-analysis` | `9f131df9bb4a` | 22 | no | yes | 0 | yes | IN PR #65 — chain step 22 `9f131df9bb4a` |
| `feat/threat-model` | `1edcf8f69b83` | 0 | yes | yes | 0 | yes | IN MAIN — PR #12 merged 2026-12-15 |
| `feat/unified-finding-model` | `70bc39e7b3f4` | 9 | no | yes | 0 | yes | IN PR #65 — chain step 24 `e603148efd3a` |
| `fix/corpus-nsa-verify` | `28334c855d60` | 0 | yes | yes | 0 | yes | IN MAIN — PR #6 merged 2026-12-14 |
| `fix/fail-on-new-info` | `030677ff3aa3` | 0 | yes | yes | 0 | yes | IN MAIN — PR #8 merged 2026-12-14 |
| `fix/final-remediation` | `42af9f3cb559` | 0 | yes | yes | 0 | yes | IN MAIN — PR #7 merged 2026-12-14 |
| `fix/finding-id-consistency` | `cae1b651665e` | 206 | no | yes | 0 | yes | IN PR #65 — chain step 46 `6043ac22ddaf` |
| `integration/proof-merge-v4` | `4a8ff4decdad` | 254 | no | no | 1 | yes | IN PR #65 by tree — `tree(4a8ff4d) == tree(2e39ffd)` |
| `test/integration-smoke` | `00ca7c8e050c` | 75 | no | yes | 0 | yes | IN PR #65 — chain step 34 `21cc39237a05` |

## Exceptions (not reachable from PR #65 head)

### 1. `integration/proof-merge-v4` — content-equal to `2e39ffd` (in PR #65)

- HEAD `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c`; subject: `Merge pull request #63 from vladimirkiyan1256-design/feat/detector-backlog`.
- Parents: `b857e465f319e30deb88fb395f9502ee65e098ed 2e39ffd6e1f9bb9707970fa5b926f77a0712d0ca`.
- `git rev-list --count 4a8ff4d --not 4e6d37f` = **1** (only the merge commit `4a8ff4d`); `git rev-list --count 4e6d37f --not 4a8ff4d` = **23** (8 PR #64 commits + 15 Stage 6 commits, already in PR #65).
- `git rev-parse 4a8ff4d^{tree}` = `670c448afe3e837478f96afba8e345113c1f09e4`; `git rev-parse 2e39ffd^{tree}` = `670c448afe3e837478f96afba8e345113c1f09e4`; `git diff --stat 2e39ffd 4a8ff4d` is empty. `2e39ffd` is an ancestor of `4e6d37f`.
- CI at `4a8ff4d`: `scan` success (run `50861802025`, 2026-12-21).
- Conclusion: **no unique content**; the integration branch only adds an empty merge commit on top of PR #63 head `2e39ffd`. It has no PR to `main`; PR #64 is open against it.

### 2. `docs/section1-inventory` — superseded / reimplemented

- Head `565f54c629178e1ae7078d3dfafa6b8293f4d96e`, 1 commit (`§1.1: инвентаризация 11 компонентов по HEAD`); PR #15 closed without merge.
- Adds `docs/component-inventory.md` (124 lines, blob `62b89489d090`).
- In PR #65: `docs/component-inventory.md` exists with blob `945f6c22014e` (57 lines) and is introduced by `2ab31c4` `Phase 1: baseline after PR #42 and migrate docs/tests from #15-#17` (2026-12-16), an ancestor of `4e6d37f`.
- Not byte-identical (documentation rewritten/condensed and updated to the later code state). No code change in this branch.

### 3. `docs/section2-architecture` — superseded / reimplemented

- Head `2ad42d16e57540d797286c8a6a570b55c8bf89a2`, 1 commit (`§2: архитектурный контракт — 16 компонентов, единая модель находки, разделение оценок`); PR #16 closed without merge.
- Adds `docs/architecture-contract.md` (76 lines, blob `f3202937f259`).
- In PR #65: `docs/architecture-contract.md` blob `40c9ede33ddf` (171 lines); first added by `2ab31c4` (66 lines), later extended by commits in the PR #65 chain.
- Not byte-identical (documentation rewritten/expanded). No code change in this branch.

### 4. `docs/section3-detector-coverage` — superseded / reimplemented

- Head `e16aae260a88cff76ad098949136f2befc5e1042`, 1 commit (`§3.1: покрытие bounty-детекторов и тест на batch-verification`); PR #17 closed without merge.
- Adds `docs/detector-coverage.md` (70 lines, blob `b1e0952872eb`) and modifies `tests/test_misuse.py` (+5 lines: a test for Go `AggregateVerify` → `batch-verification`).
- In PR #65: `docs/detector-coverage.md` blob `bb226282886a` (91 lines) first added by `2ab31c4`; the test assertion is present at `4e6d37f` in `tests/test_misuse.py:1286-1287` (`def test_go_aggregate_verify_is_flagged_as_batch_verification`): `assert "batch-verification" in keys("AggregateVerify(sig, msgs, pks)\n", "go")`.
- Not byte-identical for the doc; the test is covered at PR #65 head. No other code change in this branch.

### 5. PR #57 `docs/master-audit-refresh` — branch deleted on remote (not one of the 54 heads)

- PR #57: closed without merge; head `dd799772cd8f828e81c14e497e5a509b686bf650`, base `integration/proof-merge-v4`; branch `docs/master-audit-refresh` is no longer on the remote.
- The head commit was fetched from `refs/pull/57/head` for inspection: 1 commit, `docs/MASTER_COMPLETION_AUDIT.md` (+127/−14) — documentation only.
- The file in PR #65 head is a later, longer version (495 lines) introduced in the integration chain; `git rev-list --count dd79977 --not 4e6d37f` = 1, i.e. the refresh commit itself is not in PR #65.

## Regressions and conflicts

- **Merge conflicts with `main`:** none. `git merge-tree --write-tree origin/main <head>` returned 0 for all 54 branches.
- **Deleted or renamed files vs `main`:** none in any branch (`files_deleted = 0`, `files_renamed = 0` for all 54).
- **Files reverted to `main` state in PR #65:** none among the 47 branches with unique commits. For every file such a branch changes vs `main`, the blob at `4e6d37f` differs from both the `main` blob and the branch snapshot (`evolved` in `content_class.json`; `reverted_to_main` appears only for 6 of the 7 branches already in `main`, where `main` moved ahead of the old branch and the `main` blob is the newer state).
- **Commits of `main` missing from a branch:** only the 7 `IN MAIN` branches are behind `main` (1–33 commits) because they are ancestors of `main`; the other 47 branches contain all of `main` (`behind = 0`).
- **Patch-equivalent duplicates vs `main`:** 0 for every branch.
- **Stacked branches with closed PRs (#13, #15–#35):** closed without merge on GitHub, but their commits are ancestors of PR #65 head (chain steps 1–26 in `UNIQUE_CHANGES.md`), so their work is not lost — it reaches `main` with PR #65.
