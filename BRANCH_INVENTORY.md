# BRANCH_INVENTORY

Read-only audit of every remote branch of `vladimirkiyan1256-design/pqreadiness`, snapshot **2026-12-24 (UTC)**.
Nothing was committed, pushed or merged. The only files written by this audit are the five reports in
`examples/branch-audit-2026-12-24/` (`BRANCH_INVENTORY.md`, `BRANCH_COVERAGE.md`, `UNIQUE_CHANGES.md`,
`INTEGRATION_PLAN.md`, `BLOCKERS.md`); they are untracked audit output, not part of any branch.

## Key refs

| Ref | SHA | Meaning |
|---|---|---|
| `origin/main` | `49633f8a879384337abcc40682b173998ece16b1` | base branch |
| `origin/feat/stage6-dependency-reporting` | `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` | PR #65 head (open → `main`) |
| `origin/feat/detector-backlog` | `774dd1794eae4e1d9776a64684bb58df0b4fa27b` | PR #64 head (open → `integration/proof-merge-v4`) |
| `origin/integration/proof-merge-v4` | `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c` | integration branch; merge commit of PR #63 |
| integration content base | `2e39ffd6e1f9bb9707970fa5b926f77a0712d0ca` | PR #63 head = second parent of `4a8ff4d`; `tree(4a8ff4d)` equals its tree |

## Method

- `git fetch --prune origin`; remote heads from `git for-each-ref refs/remotes/origin` (55 heads: `main` + 54 branches).
- Per branch: `git merge-base`, `git rev-list --count`, `git cherry`, `git diff --name-status`, `git merge-tree --write-tree`, `git log -1`, `git for-each-ref`.
- GitHub REST API on 2026-12-24: `/repos/vladimirkiyan1256-design/pqreadiness/pulls?state=all` (65 PRs), `/commits/{sha}/check-runs?per_page=100`, `/actions/runs/51624819215/jobs`.
- Commit subjects were not used as evidence of content: what is in `main` or in PR #65 was established by commit reachability (`merge-base --is-ancestor`), tree equality and blob comparison.

## Summary

- Remote heads: **55** = `main` + **54 branches**.
- Classes: integration **1**, feature **41**, fix **4**, docs/audit **6**, chore/test **2**.
- PRs on GitHub (65 total): **40 merged** (12 → `main`: #1–#12; 27 → `integration/proof-merge-v4`: #36–#56, #58–#63; 1 → `feat/unified-finding-model`: #14), **23 closed without merge** (#13, #15–#35, #57), **2 open** (#64, #65).
- Branch heads that are ancestors of `main`: **7** (`chore/reports-freshness-check`, `feat/corpus-gost-sm`, `feat/reports-integrity`, `feat/threat-model`, `fix/corpus-nsa-verify`, `fix/fail-on-new-info`, `fix/final-remediation`).
- Branch heads that are ancestors of PR #65 head `4e6d37fa22`: **50** (7 in `main` + 43 with unique commits).
- Branch heads NOT reachable from PR #65 head: **4** — `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`, `integration/proof-merge-v4` (disposition in `BRANCH_COVERAGE.md`).
- Branches with ≥ 1 unique commit vs `main`: **47**; with 0 unique commits (already in `main`): **7**.
- Merge conflicts with `main`: **0** — `git merge-tree --write-tree origin/main <head>` exited 0 for all 54 branches.
- Branches that delete files vs their merge-base: **0**; renames: **0** (`git diff --name-status <merge-base>...<head>` for all 54).
- Patch-equivalent duplicates vs `main` (`git cherry origin/main origin/<branch>` lines starting with `-`): **0** for every branch.
- Local tracking (`refs/heads` → `refs/remotes/origin/*`): 48 remote branches have a local branch tracking them; `fix/finding-id-consistency` has a local branch with no upstream; 5 remote branches have no local branch (`chore/reports-freshness-check`, `feat/corpus-gost-sm`, `feat/stage4-verification`, `fix/corpus-nsa-verify`, `fix/fail-on-new-info`). Every `refs/remotes/origin/*` has an empty upstream (`git for-each-ref` `%(upstream:short)`).
- Tip CI (`check-runs` on the tip commit): **53 of 54** tips have all check runs `success`; **1** has a failure — `fix/final-remediation` tip `42af9f3cb559`, `scan` = `failure` (run `49398995458`, 2026-12-14). That tip is the merge commit of PR #7 already in `main`; the failure is historical (see `BLOCKERS.md`).

## Branch table

Legend:

- **HEAD** — tip of `refs/remotes/origin/<branch>` (12 hex chars).
- **Local upstream** — local branch state from `git for-each-ref refs/heads`: `tracked (local)` = local branch with `upstream = origin/<branch>`; `local, no upstream`; `—` = no local branch.
- **PR** — PR whose `head.sha` equals HEAD; `state → base` from GitHub API. `closed, not merged` = closed without merge (its content can still be in `main` or PR #65 via another branch — see `BRANCH_COVERAGE.md`).
- **merge-base with main** — `git merge-base origin/main origin/<branch>`; `main \`49633f8a87\`` = based on current `main`; `= HEAD` = the branch head is already an ancestor of `main`.
- **Unique** — `git rev-list --count origin/<branch> --not origin/main`.
- **Behind** — `git rev-list --count origin/main --not origin/<branch>`.
- **Files vs main** — `A/M/D/R` counts from `git diff --name-status <merge-base>...<head>`.
- **Tip CI** — check-runs on HEAD: `name ✓` success, `name ✗` failure; workflow run id in parentheses.
- **Tip date** — committer date of HEAD.

Footnotes:

- `†` `fix/final-remediation`: HEAD `42af9f3cb559` is the merge commit of PR #7 (PR #7 head `322718c0d228`); PRs #1–#7 were also opened from the head ref `fix/final-remediation` and merged into `main`.
- `‡` PR closed without merge on GitHub; the commit is nevertheless on the `integration/proof-merge-v4` lineage and reachable from PR #65 head (chain steps in `UNIQUE_CHANGES.md`).

### integration (1)

| Branch | HEAD | Local upstream | PR | merge-base with main | Unique | Behind | Files vs main | Tip CI | Tip date |
|---|---|---|---|---|---:|---:|---|---|---|
| `integration/proof-merge-v4` | `4a8ff4decdad` | tracked (local) | — (no PR; destination branch of PRs #36–#63) | main `49633f8a87` | 254 | 0 | +120 ~43 −0 R0 | scan ✓ (50861802025) | 2026-12-21 |

### feature (41)

| Branch | HEAD | Local upstream | PR | merge-base with main | Unique | Behind | Files vs main | Tip CI | Tip date |
|---|---|---|---|---|---:|---:|---|---|---|
| `feat/aead-nonce-reuse` | `365581a7d328` | tracked (local) | #18 closed, not merged → main ‡ | main `49633f8a87` | 1 | 0 | +0 ~11 −0 R0 | scan ✓ (49597538664) | 2026-12-15 |
| `feat/ast-analysis` | `c86ab9908cf1` | tracked (local) | #31 closed, not merged → feat/language-tiers ‡ | main `49633f8a87` | 16 | 0 | +8 ~14 −0 R0 | scan ✓ (49653087005) | 2026-12-15 |
| `feat/bls-validation` | `afa724c1c0de` | tracked (local) | #21 closed, not merged → feat/sigverify-bypass ‡ | main `49633f8a87` | 4 | 0 | +0 ~11 −0 R0 | scan ✓ (49618713249) | 2026-12-15 |
| `feat/call-graph` | `077a7e6c0ce0` | tracked (local) | #32 closed, not merged → feat/ast-analysis ‡ | main `49633f8a87` | 18 | 0 | +10 ~14 −0 R0 | scan ✓ (49655672948) | 2026-12-15 |
| `feat/corpus-gost-sm` | `54751ae0ee97` | — | #10 closed, merged → main | = HEAD | 0 | 14 | +0 ~0 −0 R0 | pqreadiness ✓; scan ✓ (49414288633) | 2026-12-14 |
| `feat/cross-module-graph` | `93e2b71e2877` | tracked (local) | #14 closed, merged → feat/unified-finding-model | main `49633f8a87` | 8 | 0 | +11 ~18 −0 R0 | scan ✓ (49571758728) | 2026-12-15 |
| `feat/data-flow` | `2c06f80286e3` | tracked (local) | #33 closed, not merged → feat/call-graph ‡ | main `49633f8a87` | 20 | 0 | +12 ~14 −0 R0 | scan ✓ (49658203864) | 2026-12-15 |
| `feat/detector-backlog` | `774dd1794eae` | tracked (local) | #64 open → integration/proof-merge-v4 | main `49633f8a87` | 261 | 0 | +120 ~46 −0 R0 | scan ✓ (51371982035) | 2026-12-23 |
| `feat/domain-separation` | `8cd7d25b7a22` | tracked (local) | #22 closed, not merged → feat/bls-validation ‡ | main `49633f8a87` | 5 | 0 | +0 ~12 −0 R0 | scan ✓ (49623531226) | 2026-12-15 |
| `feat/ecdsa-nonce-security` | `402a7b618628` | tracked (local) | #19 closed, not merged → feat/aead-nonce-reuse ‡ | main `49633f8a87` | 2 | 0 | +0 ~11 −0 R0 | scan ✓ (49611488384) | 2026-12-15 |
| `feat/fs-statement` | `c1c87bdae714` | tracked (local) | #23 closed, not merged → feat/domain-separation ‡ | main `49633f8a87` | 6 | 0 | +0 ~12 −0 R0 | scan ✓ (49625875128) | 2026-12-15 |
| `feat/hkdf-info` | `7523fd9108f3` | tracked (local) | #24 closed, not merged → feat/fs-statement ‡ | main `49633f8a87` | 7 | 0 | +0 ~12 −0 R0 | scan ✓ (49628310591) | 2026-12-15 |
| `feat/jwt-token-rules` | `edf3e4410287` | tracked (local) | #25 closed, not merged → feat/hkdf-info ‡ | main `49633f8a87` | 8 | 0 | +0 ~12 −0 R0 | scan ✓ (49631146067) | 2026-12-15 |
| `feat/language-tiers` | `81db7385256f` | tracked (local) | #30 closed, not merged → docs/detector-backlog ‡ | main `49633f8a87` | 14 | 0 | +4 ~13 −0 R0 | scan ✓ (49650056040) | 2026-12-15 |
| `feat/llm-discovery` | `34225a7e14be` | tracked (local) | #35 closed, not merged → feat/state-analysis ‡ | main `49633f8a87` | 23 | 0 | +18 ~15 −0 R0 | pqreadiness ✓; scan ✓ (49665733639) | 2026-12-15 |
| `feat/mac-verify-key` | `0c8fc292e48a` | tracked (local) | #26 closed, not merged → feat/jwt-token-rules ‡ | main `49633f8a87` | 9 | 0 | +0 ~12 −0 R0 | scan ✓ (49634072878) | 2026-12-15 |
| `feat/phase10-reporting-v2` | `daefdd6a71a8` | tracked (local) | #53 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 156 | 0 | +85 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50390739886) | 2026-12-18 |
| `feat/phase11-final-integration` | `6b50ed159f0d` | tracked (local) | #54 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 161 | 0 | +86 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50399582281) | 2026-12-18 |
| `feat/phase2-fix-reliability` | `8fb5328c3df2` | tracked (local) | #45 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 84 | 0 | +63 ~31 −0 R0 | pqreadiness ✓; scan ✓ (49991465070) | 2026-12-17 |
| `feat/phase3-semantic-analysis` | `24144c468815` | tracked (local) | #46 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 94 | 0 | +65 ~33 −0 R0 | pqreadiness ✓; scan ✓ (50033939035) | 2026-12-17 |
| `feat/phase4-cross-module` | `379b48ccb298` | tracked (local) | #47 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 106 | 0 | +67 ~33 −0 R0 | pqreadiness ✓; scan ✓ (50099272948) | 2026-12-17 |
| `feat/phase6-llm-discovery` | `78bd7c8e4a14` | tracked (local) | #48 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 110 | 0 | +73 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50126659022) | 2026-12-17 |
| `feat/phase7-verification` | `f398e5e05bbe` | tracked (local) | #49 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 114 | 0 | +74 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50130059056) | 2026-12-17 |
| `feat/phase8-research` | `8b498552cf9b` | tracked (local) | #50 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 129 | 0 | +77 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50273353903) | 2026-12-18 |
| `feat/phase9-correlation-risk` | `17b1b110ab60` | tracked (local) | #52 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 151 | 0 | +82 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50368185466); scan ✓ (50368179079) | 2026-12-18 |
| `feat/plan-v4-gaps` | `0df3d84132bc` | tracked (local) | #42 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 64 | 0 | +51 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49831507980) | 2026-12-16 |
| `feat/remediation-phase7-8` | `3746a7ead762` | tracked (local) | #51 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 141 | 0 | +79 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50324068542) | 2026-12-18 |
| `feat/reports-integrity` | `397305691c1b` | tracked (local) | #11 closed, merged → main | = HEAD | 0 | 5 | +0 ~0 −0 R0 | pqreadiness ✓; scan ✓ (49508998111) | 2026-12-15 |
| `feat/secret-exception` | `bad064dd8898` | tracked (local) | #28 closed, not merged → feat/secret-logged ‡ | main `49633f8a87` | 11 | 0 | +0 ~12 −0 R0 | scan ✓ (49644066791) | 2026-12-15 |
| `feat/secret-logged` | `69232c710b78` | tracked (local) | #27 closed, not merged → feat/mac-verify-key ‡ | main `49633f8a87` | 10 | 0 | +0 ~12 −0 R0 | scan ✓ (49636660588) | 2026-12-15 |
| `feat/sigverify-bypass` | `584c34a004b2` | tracked (local) | #20 closed, not merged → feat/ecdsa-nonce-security ‡ | main `49633f8a87` | 3 | 0 | +0 ~11 −0 R0 | scan ✓ (49614196644) | 2026-12-15 |
| `feat/stage1-unified-finding` | `fc2fd2b61aa6` | tracked (local) | #36 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 36 | 0 | +29 ~23 −0 R0 | pqreadiness ✓; scan ✓ (49765711652) | 2026-12-16 |
| `feat/stage2-semantic-analysis` | `0d973ae7c73a` | tracked (local) | #37 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 41 | 0 | +31 ~23 −0 R0 | pqreadiness ✓; scan ✓ (49783908858) | 2026-12-16 |
| `feat/stage3-llm-discovery` | `13809ee9bc29` | tracked (local) | #38 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 46 | 0 | +33 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49793425760) | 2026-12-16 |
| `feat/stage4-verification` | `8c07df67db38` | — | #39 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 49 | 0 | +38 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49798864423) | 2026-12-16 |
| `feat/stage5-xmodule` | `6a181971b669` | tracked (local) | #40 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 53 | 0 | +43 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49803212407) | 2026-12-16 |
| `feat/stage6-dependency-reporting` | `4e6d37fa22eb` | tracked (local) | #65 open → main | main `49633f8a87` | 276 | 0 | +126 ~46 −0 R0 | pqreadiness ✓; scan ✓ (51624819215) | 2026-12-24 |
| `feat/stage6-research` | `0e339c1bccf5` | tracked (local) | #41 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 57 | 0 | +49 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49814941595) | 2026-12-16 |
| `feat/state-analysis` | `9f131df9bb4a` | tracked (local) | #34 closed, not merged → feat/data-flow ‡ | main `49633f8a87` | 22 | 0 | +14 ~14 −0 R0 | scan ✓ (49661088734) | 2026-12-15 |
| `feat/threat-model` | `1edcf8f69b83` | tracked (local) | #12 closed, merged → main | = HEAD | 0 | 1 | +0 ~0 −0 R0 | pqreadiness ✓; scan ✓ (49538211145) | 2026-12-15 |
| `feat/unified-finding-model` | `70bc39e7b3f4` | tracked (local) | #13 closed, not merged → main ‡ | main `49633f8a87` | 9 | 0 | +11 ~18 −0 R0 | scan ✓ (49577147390) | 2026-12-15 |

### fix (4)

| Branch | HEAD | Local upstream | PR | merge-base with main | Unique | Behind | Files vs main | Tip CI | Tip date |
|---|---|---|---|---|---:|---:|---|---|---|
| `fix/corpus-nsa-verify` | `28334c855d60` | — | #6 closed, merged → main | = HEAD | 0 | 33 | +0 ~0 −0 R0 | scan ✓ (49339246607) | 2026-12-14 |
| `fix/fail-on-new-info` | `030677ff3aa3` | — | #8 closed, merged → main | = HEAD | 0 | 18 | +0 ~0 −0 R0 | pqreadiness ✓; scan ✓ (49400795512) | 2026-12-14 |
| `fix/final-remediation` | `42af9f3cb559` | tracked (local) | #7 closed, merged → main † | = HEAD | 0 | 19 | +0 ~0 −0 R0 | scan ✗ (49398995458) | 2026-12-14 |
| `fix/finding-id-consistency` | `cae1b651665e` | local, no upstream | #58 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 206 | 0 | +90 ~40 −0 R0 | pqreadiness ✓; scan ✓ (50623612754); scan ✓ (50623611125) | 2026-12-20 |

### docs/audit (6)

| Branch | HEAD | Local upstream | PR | merge-base with main | Unique | Behind | Files vs main | Tip CI | Tip date |
|---|---|---|---|---|---:|---:|---|---|---|
| `docs/audit-actualization` | `df215bcb6e93` | tracked (local) | #55 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 163 | 0 | +86 ~34 −0 R0 | pqreadiness ✓; scan ✓ (50413727497) | 2026-12-18 |
| `docs/detector-backlog` | `8bd6415e69cc` | tracked (local) | #29 closed, not merged → feat/secret-exception ‡ | main `49633f8a87` | 12 | 0 | +1 ~13 −0 R0 | scan ✓ (49646621095) | 2026-12-15 |
| `docs/master-completion-audit` | `9bea6481191b` | tracked (local) | #43 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 69 | 0 | +55 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49864493634) | 2026-12-16 |
| `docs/section1-inventory` | `565f54c62917` | tracked (local) | #15 closed, not merged → main ‡ | main `49633f8a87` | 1 | 0 | +1 ~0 −0 R0 | scan ✓ (49580645922) | 2026-12-15 |
| `docs/section2-architecture` | `2ad42d16e575` | tracked (local) | #16 closed, not merged → main ‡ | main `49633f8a87` | 1 | 0 | +1 ~0 −0 R0 | scan ✓ (49584638238) | 2026-12-15 |
| `docs/section3-detector-coverage` | `e16aae260a88` | tracked (local) | #17 closed, not merged → main ‡ | main `49633f8a87` | 1 | 0 | +1 ~1 −0 R0 | scan ✓ (49589473382) | 2026-12-15 |

### chore/test (2)

| Branch | HEAD | Local upstream | PR | merge-base with main | Unique | Behind | Files vs main | Tip CI | Tip date |
|---|---|---|---|---|---:|---:|---|---|---|
| `chore/reports-freshness-check` | `1c4f1f5e62c2` | — | #9 closed, merged → main | = HEAD | 0 | 16 | +0 ~0 −0 R0 | pqreadiness ✓; scan ✓ (49405997449) | 2026-12-14 |
| `test/integration-smoke` | `00ca7c8e050c` | tracked (local) | #44 closed, merged → integration/proof-merge-v4 | main `49633f8a87` | 75 | 0 | +61 ~24 −0 R0 | pqreadiness ✓; scan ✓ (49903663314) | 2026-12-16 |

