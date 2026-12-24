# UNIQUE_CHANGES

All changes that exist on a remote branch and are **not** in `main` (`49633f8a879384337abcc40682b173998ece16b1`), snapshot **2026-12-24 (UTC)**.
The non-`main` set is `origin/main..4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (PR #65 head): **276 commits, 172 files**.
Commits outside PR #65 history are listed in §5; they are documentation/merge-only (see `BRANCH_COVERAGE.md`).

## 1. What is not in main

```text
$ git rev-list --count origin/main..4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
276
$ git diff --shortstat origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
172 files changed, 46761 insertions(+), 543 deletions(-)
$ git rev-list --count --merges origin/main..4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
33
$ git cherry origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492 | cut -c1 | sort | uniq -c
    243 +
```

`git cherry` lists the 243 non-merge commits; every line is `+` (no patch-equivalent commit exists in `main`). The remaining 33 commits are merge commits (not listed by `git cherry`).

| Segment | Range | Commits | Merges | Files changed | `git diff --shortstat <a> <b>` |
|---|---|---:|---:|---:|---|
| A. integration base (PR #36–#63 chain and stacked branches) | `main..2e39ffd` | 253 | 33 | 163 | 163 files changed, 43637 insertions(+), 502 deletions(-) |
| B. PR #64 — `feat/detector-backlog` | `2e39ffd..774dd17` | 8 | 0 | 31 | 31 files changed, 1076 insertions(+), 400 deletions(-) |
| C. Stage 6 — PR #65 proper | `774dd17..4e6d37f` | 15 | 0 | 36 | 36 files changed, 2676 insertions(+), 269 deletions(-) |
| **Total (A+B+C)** | `main..4e6d37f` | **276** | **33** | **172** | 172 files changed, 46761 insertions(+), 543 deletions(-) |

File counts of segments overlap and do not add up (same paths touched in several segments); the total is the exact number of files differing between `main` and PR #65 head.
Segment C (15 commits) is the Stage 6 deliverable itself; segment B (8 commits) is PR #64, which is open against `integration/proof-merge-v4` and already included in PR #65; segment A is the integration history that PR #65 is based on.

## 2. Segment B — PR #64, `feat/detector-backlog` (8 commits, 31 files, 31 files changed, 1076 insertions(+), 400 deletions(-))

PR #64: open, base `integration/proof-merge-v4` (`4a8ff4d`), head `774dd1794eae4e1d9776a64684bb58df0b4fa27b` (branch `feat/detector-backlog`), 8 commits, 31 files, +1076/−400 (GitHub API). All 8 commits are ancestors of PR #65 head (`git merge-base --is-ancestor 774dd1794eae 4e6d37fa22` = 0).

### 1. `76cd44c415cfc8279b6c778c6edcffc0effc646c` — 2026-12-21 — fix: collect probe results over framed stdout and keep worker observations advisory (AUD-01)

Files (`git show --name-status --no-renames 76cd44c415cf`, 24):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`
- `M` `pqreadiness/harness.py`
- `M` `pqreadiness/report.py`
- `M` `pqreadiness/reporting.py`
- `M` `pqreadiness/verification/dossier.py`
- `M` `pqreadiness/verification/engine.py`
- `M` `pqreadiness/verification/evidence.py`
- `M` `pqreadiness/verify.py`
- `M` `pqreadiness/xmodule/integration.py`
- `M` `pqreadiness/xmodule/languages.py`
- `M` `pqreadiness/xmodule/properties.py`
- `M` `tests/test_languages.py`
- `M` `tests/test_phase4_review.py`
- `M` `tests/test_phase7_verification.py`
- `M` `tests/test_phase9_correlation_risk.py`
- `M` `tests/test_stage4_verification.py`
- `M` `tests/test_stage5_xmodule.py`

### 2. `e2e6884f23d1db8ec2dc6a88142b312e29146306` — 2026-12-21 — chore: regenerate committed reports for 76cd44c

Files (`git show --name-status --no-renames e2e6884f23d1`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 3. `2c4fb5101f6b020b1a4aef8fb5efc4476cb93c61` — 2026-12-21 — fix: preserve observation verdicts and pin trust boundary

Files (`git show --name-status --no-renames 2c4fb5101f6b`, 9):

- `M` `pqreadiness/harness.py`
- `M` `pqreadiness/report.py`
- `M` `pqreadiness/verification/engine.py`
- `M` `pqreadiness/xmodule/integration.py`
- `M` `tests/test_integration_smoke.py`
- `M` `tests/test_phase11_final_integration.py`
- `M` `tests/test_phase7_verification.py`
- `M` `tests/test_stage4_verification.py`
- `M` `tests/test_xmodule_integration.py`

### 4. `681e84a2a8e2f9fe962bdc7571a8eaa86032d412` — 2026-12-21 — chore: regenerate committed reports for 2c4fb51

Files (`git show --name-status --no-renames 681e84a2a8e2`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 5. `0bc1815fe4d950a7d5581aaa326919080b784335` — 2026-12-22 — fix: build evidence dossier only for promoted findings

Files (`git show --name-status --no-renames 0bc1815fe4d9`, 3):

- `M` `pqreadiness/verification/dossier.py`
- `M` `pqreadiness/verification/engine.py`
- `M` `tests/test_stage4_verification.py`

### 6. `758983a01f5f7fcf6aed76d7f57b576f0d9d9643` — 2026-12-23 — chore: regenerate committed reports for 0bc1815

Files (`git show --name-status --no-renames 758983a01f5f`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 7. `5c5a66a36127082c37361b23a0b1146f86a7b064` — 2026-12-23 — fix: harden cargo advisories, untrusted verdicts and xmodule docs

Files (`git show --name-status --no-renames 5c5a66a36127`, 8):

- `M` `pqreadiness/detect/backlog.py`
- `M` `pqreadiness/ecosystems.py`
- `M` `pqreadiness/report.py`
- `M` `pqreadiness/xmodule/integration.py`
- `M` `pqreadiness/xmodule/languages.py`
- `M` `tests/test_ecosystems.py`
- `M` `tests/test_report_details.py`
- `M` `tests/test_xmodule_integration.py`

### 8. `774dd1794eae4e1d9776a64684bb58df0b4fa27b` — 2026-12-23 — chore: refresh committed scanner reports

Files (`git show --name-status --no-renames 774dd1794eae`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

## 3. Segment C — Stage 6 proper, `774dd17..4e6d37f` (15 commits, 36 files, 36 files changed, 2676 insertions(+), 269 deletions(-))

Commits of `feat/stage6-dependency-reporting` above PR #64 head; they belong to PR #65 only.

### 1. `18eaaa5013daaa06c71937b68a31bed5968ac680` — 2026-12-23 — feat: complete stage 6 dependency reporting

Files (`git show --name-status --no-renames 18eaaa5013da`, 10):

- `M` `pqreadiness/canonical.py`
- `M` `pqreadiness/cli.py`
- `M` `pqreadiness/pdf/document.py`
- `M` `pqreadiness/report.py`
- `M` `pqreadiness/reporting.py`
- `M` `pqreadiness/vex.py`
- `M` `scripts/check_reports.py`
- `M` `tests/test_check_reports.py`
- `M` `tests/test_phase11_final_integration.py`
- `A` `tests/test_stage6_reporting.py`

### 2. `a4cadcf5d57903085ab9a5844b1bdf051cf4b1da` — 2026-12-23 — chore: refresh stage 6 scanner reports

Files (`git show --name-status --no-renames a4cadcf5d579`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 3. `af4f993cf68d65f11759d1a6dcd70b5caa19e110` — 2026-12-23 — fix: isolate Python verification probes behind trusted supervisor

Files (`git show --name-status --no-renames af4f993cf68d`, 3):

- `M` `pqreadiness/harness.py`
- `M` `tests/test_phase7_verification.py`
- `A` `tests/test_python_supervisor.py`

### 4. `196109ce5255d30f1c4cc7fee2758e9f056e7c9b` — 2026-12-23 — fix: wire trusted relay into execution and compiler probes

Files (`git show --name-status --no-renames 196109ce5255`, 8):

- `M` `pqreadiness/report.py`
- `M` `pqreadiness/verification/engine.py`
- `M` `pqreadiness/xmodule/integration.py`
- `M` `pqreadiness/xmodule/languages.py`
- `M` `tests/test_languages.py`
- `M` `tests/test_phase7_verification.py`
- `M` `tests/test_report_details.py`
- `M` `tests/test_xmodule_integration.py`

### 5. `6384a5415a8c4e0f30d7acb646739cfac94ef789` — 2026-12-23 — fix: correct kotlin probe template escaping and catch clause

Files (`git show --name-status --no-renames 6384a5415a8c`, 1):

- `M` `pqreadiness/xmodule/languages.py`

### 6. `414a9766fe9db5b994b3905957b8146e33d57b56` — 2026-12-23 — fix: block prlimit64 in untrusted probe child

Files (`git show --name-status --no-renames 414a9766fe9d`, 2):

- `M` `pqreadiness/harness.py`
- `M` `tests/test_python_supervisor.py`

### 7. `e238dd708e1187b1879605f9f5ae47ddd496164c` — 2026-12-23 — chore: refresh scanner reports after trust boundary fixes

Files (`git show --name-status --no-renames e238dd708e11`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 8. `7ee72433dd96a2f99d91252f71e583b503c69376` — 2026-12-23 — fix: let probes cap their own limits and flag supervisor errors

Files (`git show --name-status --no-renames 7ee72433dd96`, 11):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`
- `M` `pqreadiness/harness.py`
- `M` `tests/test_integration_smoke.py`
- `M` `tests/test_python_supervisor.py`

### 9. `8d5dd00ffbab52e9d2a4bddc60616b1140dba953` — 2026-12-24 — fix: validate filter arch and fail closed on launcher limits

Files (`git show --name-status --no-renames 8d5dd00ffbab`, 2):

- `M` `pqreadiness/harness.py`
- `M` `tests/test_python_supervisor.py`

### 10. `16b696658a1c1141ec34390edf263e09400684b7` — 2026-12-24 — chore: refresh scanner reports after launcher hardening

Files (`git show --name-status --no-renames 16b696658a1c`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 11. `e470f59a96dd4286a156975d4ee510fd05db5d32` — 2026-12-24 — fix: fail closed on supervisor hardening and align backlog suppression window

Files (`git show --name-status --no-renames e470f59a96dd`, 7):

- `M` `pqreadiness/detect/backlog.py`
- `M` `pqreadiness/detect/misuse.py`
- `M` `pqreadiness/harness.py`
- `M` `pqreadiness/xmodule/languages.py`
- `M` `tests/test_detector_backlog.py`
- `M` `tests/test_misuse.py`
- `M` `tests/test_python_supervisor.py`

### 12. `7159caf3be497365efe31ad2d9406fc38ad55dc9` — 2026-12-24 — chore: refresh scanner reports after hardening fixes

Files (`git show --name-status --no-renames 7159caf3be49`, 8):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`

### 13. `564d41af133da23a63b44b935b9a6108415cdfd0` — 2026-12-24 — fix: use tracked benchmark fixtures and refresh scanner reports

Files (`git show --name-status --no-renames 564d41af133d`, 12):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`
- `A` `tests/fixtures/benchmark_configs/cometbft.yaml`
- `A` `tests/fixtures/benchmark_configs/cosmos-sdk.yaml`
- `A` `tests/fixtures/benchmark_configs/hermes.yaml`
- `A` `tests/fixtures/benchmark_configs/sp1.yaml`
- `M` `tests/test_stage6_reporting.py`

### 14. `4c1a9bc50caeefa294f5e967db406b56aed33817` — 2026-12-24 — fix: compare report commit against source revision instead of HEAD

Files (`git show --name-status --no-renames 4c1a9bc50cae`, 10):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`
- `M` `scripts/check_reports.py`
- `M` `tests/test_check_reports.py`

### 15. `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` — 2026-12-24 — fix: verify report commit against full source SHA prefix

Files (`git show --name-status --no-renames 4e6d37fa22eb`, 10):

- `M` `pqreadiness-out/cbom.json`
- `M` `pqreadiness-out/report.html`
- `M` `pqreadiness-out/report.md`
- `M` `pqreadiness-out/report.pdf`
- `M` `pqreadiness-out/sarif.json`
- `M` `pqreadiness-out/scan.json`
- `M` `pqreadiness-out/snapshot.json`
- `M` `pqreadiness-out/vex.json`
- `M` `scripts/check_reports.py`
- `M` `tests/test_check_reports.py`

## 4. Segment A — integration base, `main..2e39ffd` (253 commits)

Between `main` and `2e39ffd` there are **66 first-parent steps** on the integration lineage (25 merge commits and 41 direct commits).
The `Commits introduced` column is `git rev-list --count <step> --not <step^1>`; the 66 introduced sets are disjoint and add up to 253 (`git rev-list --count origin/main..2e39ffd`).
`Branch heads first reachable here` lists remote branches whose HEAD commit appears for the first time at this step (a branch's own commit for the stacked branches of PR #13–#35, or the PR merge commit for stage/phase branches).
Every one of the 253 commits is listed with its files in Appendix A.

| Step | SHA | Date | Subject (`%first line`) | Commits introduced | Branch heads first reachable here |
|---:|---|---|---|---:|---|
| 1 | `365581a7d328` | Tue Dec 15 | §3.2-A: правило aead-nonce-reuse (P0) — константный и предсказуемый nonce в AEAD | 1 | `feat/aead-nonce-reuse` |
| 2 | `402a7b618628` | Tue Dec 15 | §3.2-B: правила ecdsa-nonce-reuse и ecdsa-nonce-weak (P0) — константный и предсказуемый nonce в ECDSA | 1 | `feat/ecdsa-nonce-security` |
| 3 | `584c34a004b2` | Tue Dec 15 | §3.2-C: правила sigverify-result-ignored и sigverify-fail-open (P0) — обход проверки подписи | 1 | `feat/sigverify-bypass` |
| 4 | `afa724c1c0de` | Tue Dec 15 | §3.2-D: правила bls-infinity-point и bls-empty-aggregate (P0) — валидация BLS | 1 | `feat/bls-validation` |
| 5 | `8cd7d25b7a22` | Tue Dec 15 | §3.2-E: правила hash-domain-separation и fiat-shamir-transcript-tag (P1) — разделение доменов | 1 | `feat/domain-separation` |
| 6 | `c1c87bdae714` | Tue Dec 15 | §3.2-F: правило fs-challenge-missing-statement (P1) — Fiat–Shamir без statement | 1 | `feat/fs-statement` |
| 7 | `7523fd9108f3` | Tue Dec 15 | §3.2-G: правило hkdf-missing-info (P1) — HKDF без info при разделении ключей | 1 | `feat/hkdf-info` |
| 8 | `edf3e4410287` | Tue Dec 15 | §3.2-H: правила JWT-путаницы (P1) — непроверенная подпись, alg из заголовка, kid в пути | 1 | `feat/jwt-token-rules` |
| 9 | `0c8fc292e48a` | Tue Dec 15 | §3.2-I: правило mac-verify-key-mismatch (P1) — MAC проверяется чужим ключом | 1 | `feat/mac-verify-key` |
| 10 | `69232c710b78` | Tue Dec 15 | §3.2-J: правило secret-logged (P2) — секрет или приватный ключ в логах | 1 | `feat/secret-logged` |
| 11 | `bad064dd8898` | Tue Dec 15 | §3.2-J: правило secret-in-exception (P2) — секрет в тексте исключения | 1 | `feat/secret-exception` |
| 12 | `8bd6415e69cc` | Tue Dec 15 | §3.3: backlog классов детекторов — обоснование, сигналы и план тестов | 1 | `docs/detector-backlog` |
| 13 | `493a8a156462` | Tue Dec 15 | §4.6: языковые уровни поддержки — документ из кода, тест соответствия | 1 | — |
| 14 | `81db7385256f` | Tue Dec 15 | §4.6: пересборка отчётов на коммите с новыми файлами | 1 | `feat/language-tiers` |
| 15 | `a909ff1a5320` | Tue Dec 15 | §4.2: модель AST-фронтендов и ограничений; алиасы и затенение в Python-фронтенде | 1 | — |
| 16 | `c86ab9908cf1` | Tue Dec 15 | §4.2: пересборка отчётов на коммите с новыми файлами | 1 | `feat/ast-analysis` |
| 17 | `2a458c515893` | Tue Dec 15 | §4.3: граф вызовов Python — межмодульные вызовы, методы, callbacks, unresolved | 1 | — |
| 18 | `077a7e6c0ce0` | Tue Dec 15 | §4.3: пересборка отчётов на коммите с новыми файлами | 1 | `feat/call-graph` |
| 19 | `62845fdf4f0b` | Tue Dec 15 | §4.4: taint-анализ Python — sources, sinks, sanitizers, validators поверх графа вызовов | 1 | — |
| 20 | `2c06f80286e3` | Tue Dec 15 | §4.4: пересборка отчётов на коммите с новыми файлами | 1 | `feat/data-flow` |
| 21 | `5b53568c899f` | Tue Dec 15 | §4.5: анализ состояний Python — nonce-счётчик, RNG, контекст шифра, состояние проверки | 1 | — |
| 22 | `9f131df9bb4a` | Tue Dec 15 | §4.5: пересборка отчётов на коммите с новыми файлами | 1 | `feat/state-analysis` |
| 23 | `34225a7e14be` | Tue Dec 15 | §5: LLM Discovery Engine — контекст, схема гипотезы, агент, безопасность | 1 | `feat/llm-discovery` |
| 24 | `e603148efd3a` | Tue Dec 15 | Merge branch 'feat/unified-finding-model' into integration/proof-merge-v4 | 10 | `feat/cross-module-graph`, `feat/unified-finding-model` |
| 25 | `91b332350a82` | Tue Dec 15 | integration: regenerate language tiers after proof-merge | 1 | — |
| 26 | `29dc177e9ca7` | Wed Dec 16 | Merge PR #36: §2.2 unified Finding contract (Stage 1) | 3 | `feat/stage1-unified-finding` |
| 27 | `c60c36b98b2c` | Wed Dec 16 | Merge PR #37: Stage 2 semantic analysis into integration/proof-merge-v4 | 5 | `feat/stage2-semantic-analysis` |
| 28 | `44ae257c947f` | Wed Dec 16 | Merge PR #38: Stage 3 LLM Discovery | 5 | `feat/stage3-llm-discovery` |
| 29 | `ad7f57b16ea0` | Wed Dec 16 | Merge PR #39: Stage 4 Verification Engine | 3 | `feat/stage4-verification` |
| 30 | `1ae8b6ae13ae` | Wed Dec 16 | Merge PR #40: Stage 5 Cross-Module Fuzzing, Properties and Attack Paths | 5 | `feat/stage5-xmodule` |
| 31 | `85007f1df6cb` | Wed Dec 16 | Merge pull request #41 from vladimirkiyan1256-design/feat/stage6-research | 3 | `feat/stage6-research` |
| 32 | `45459215a084` | Wed Dec 16 | Merge pull request #42 from vladimirkiyan1256-design/feat/plan-v4-gaps | 7 | `feat/plan-v4-gaps` |
| 33 | `d76609842d9a` | Wed Dec 16 | Merge pull request #43 from vladimirkiyan1256-design/docs/master-completion-audit | 5 | `docs/master-completion-audit` |
| 34 | `21cc39237a05` | Wed Dec 16 | Merge pull request #44 from vladimirkiyan1256-design/test/integration-smoke | 7 | `test/integration-smoke` |
| 35 | `f73ef27eb2eb` | Thu Dec 17 | Merge pull request #45 from vladimirkiyan1256-design/feat/phase2-fix-reliability | 8 | `feat/phase2-fix-reliability` |
| 36 | `3aa7914e9de8` | Thu Dec 17 | Merge pull request #46 from vladimirkiyan1256-design/feat/phase3-semantic-analysis | 10 | `feat/phase3-semantic-analysis` |
| 37 | `73ab0d688040` | Thu Dec 17 | Merge pull request #47 from vladimirkiyan1256-design/feat/phase4-cross-module | 12 | `feat/phase4-cross-module` |
| 38 | `f4cc89819aca` | Fri Dec 18 | Merge pull request #50 from vladimirkiyan1256-design/feat/phase8-research | 23 | `feat/phase6-llm-discovery`, `feat/phase7-verification`, `feat/phase8-research` |
| 39 | `d43b1efd5cb2` | Fri Dec 18 | Merge pull request #51 | 12 | `feat/remediation-phase7-8` |
| 40 | `22b714feceba` | Fri Dec 18 | Merge pull request #52: Phase 9 correlation and risk | 10 | `feat/phase9-correlation-risk` |
| 41 | `b34dd751847b` | Fri Dec 18 | Merge pull request #53 from vladimirkiyan1256-design/feat/phase10-reporting-v2 | 5 | `feat/phase10-reporting-v2` |
| 42 | `86982525a404` | Sat Dec 19 | Merge pull request #54 from vladimirkiyan1256-design/feat/phase11-final-integration | 5 | `feat/phase11-final-integration` |
| 43 | `d74030068b7f` | Sat Dec 19 | Merge pull request #55: docs: актуализация MASTER_COMPLETION_AUDIT после Phase 11 | 2 | `docs/audit-actualization` |
| 44 | `5f7197c6c61e` | Sat Dec 19 | Merge pull request #56 from vladimirkiyan1256-design/feat/detector-backlog | 8 | — |
| 45 | `9039c6faa5bb` | Sat Dec 19 | Merge pull request #59 from vladimirkiyan1256-design/feat/detector-backlog | 29 | — |
| 46 | `6043ac22ddaf` | Sun Dec 20 | Merge pull request #58 from vladimirkiyan1256-design/fix/finding-id-consistency | 6 | `fix/finding-id-consistency` |
| 47 | `02816a4c07c5` | Sun Dec 20 | Merge pull request #60 from vladimirkiyan1256-design/feat/detector-backlog | 21 | — |
| 48 | `2fbd5f77ad9b` | Sun Dec 20 | Merge pull request #61: test: make Phase 9 unsandboxed harness refusal deterministic | 3 | — |
| 49 | `b857e465f319` | Sun Dec 20 | Merge pull request #62 from vladimirkiyan1256-design/feat/detector-backlog | 5 | — |
| 50 | `ff2547d68e4d` | Sun Dec 20 | feat: language program probes, TypeScript/Kotlin runners and TP/FP benchmark matrix | 1 | — |
| 51 | `d0683505e31e` | Sun Dec 20 | chore: resync report artifacts with ff2547d | 1 | — |
| 52 | `00c2403e2888` | Mon Dec 21 | feat: cross-ecosystem benchmark matrix, language probe tests and runner hardening | 1 | — |
| 53 | `cfc861992652` | Mon Dec 21 | test: fail missing language probe toolchain instead of skipping | 1 | — |
| 54 | `e16eb253910f` | Mon Dec 21 | fix: unwrap Kotlin reflection errors and repair probe test fixtures | 1 | — |
| 55 | `dcb119b7c4d2` | Mon Dec 21 | chore: resync report artifacts with e16eb25 | 1 | — |
| 56 | `a78d77782358` | Mon Dec 21 | fix: correct Java probe fixture string literal | 1 | — |
| 57 | `1102d96a1b32` | Mon Dec 21 | chore: resync report artifacts with a78d777 | 1 | — |
| 58 | `d9670991103c` | Mon Dec 21 | feat: structured probe evidence v2 with engine-side property verdicts | 1 | — |
| 59 | `daf474573b3b` | Mon Dec 21 | chore: resync report artifacts with d967099 | 1 | — |
| 60 | `6fdb5fe7d8e5` | Mon Dec 21 | fix: complete probe evidence v2 migration in sandbox paths and tests | 1 | — |
| 61 | `060f6a051ca7` | Mon Dec 21 | chore: resync report artifacts with 6fdb5fe | 1 | — |
| 62 | `836e17e2b07f` | Mon Dec 21 | fix: bind trusted probe generators at decoration and require signed engine provenance | 1 | — |
| 63 | `50e51d4e302e` | Mon Dec 21 | fix: repair CI verification failures (probe provenance, fuzzing records, language probe fixtures) | 1 | — |
| 64 | `86abe5ec2f83` | Mon Dec 21 | chore: resync report artifacts with 50e51d4 | 1 | — |
| 65 | `136f9f34fc4e` | Mon Dec 21 | fix: read test-assisted records from hypotheses in CLI verify test | 1 | — |
| 66 | `2e39ffd6e1f9` | Mon Dec 21 | chore: resync report artifacts with 136f9f3 | 1 | — |

## 5. Commits not in `main` and not in PR #65

These commits are reachable from a remote branch head but not from `4e6d37f`; `git rev-list --count <head> --not 4e6d37f` = 1 for each branch below.

- **`docs/section1-inventory`** — `565f54c629178e1ae7078d3dfafa6b8293f4d96e` (PR #15 closed, not merged). Adds `docs/component-inventory.md` (+124 lines, blob `62b89489d090`). Reimplemented/rewritten by `2ab31c4` (PR #65 head has 57 lines, blob `945f6c22014e`).
- **`docs/section2-architecture`** — `2ad42d16e57540d797286c8a6a570b55c8bf89a2` (PR #16 closed, not merged). Adds `docs/architecture-contract.md` (+76 lines, blob `f3202937f259`). Reimplemented/expanded by `2ab31c4` and later commits (PR #65 head: 171 lines, blob `40c9ede33ddf`).
- **`docs/section3-detector-coverage`** — `e16aae260a88cff76ad098949136f2befc5e1042` (PR #17 closed, not merged). Adds `docs/detector-coverage.md` (+70 lines) and `tests/test_misuse.py` (+5 lines). Doc rewritten by `2ab31c4` (PR #65 head: 91 lines); the test assertion is present at PR #65 head in `tests/test_misuse.py:1286-1287` (`test_go_aggregate_verify_is_flagged_as_batch_verification`).
- **`integration/proof-merge-v4`** — `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c` (merge commit of PR #63; no PR to main). Parents `b857e465f3…` (first) and `2e39ffd6e1…` (second). `git diff --stat 2e39ffd 4a8ff4d` is empty; `tree(4a8ff4d)` = `670c448afe3e837478f96afba8e345113c1f09e4` = `tree(2e39ffd)`. No unique content.
- **`docs/master-audit-refresh (PR #57, branch deleted on remote)`** — `dd799772cd8f828e81c14e497e5a509b686bf650` (PR #57 closed, not merged). Modifies `docs/MASTER_COMPLETION_AUDIT.md` (+127/−14). Not in PR #65; the file in PR #65 head is a later 495-line version.

No other remote branch has commits outside PR #65 history.

## 6. All 172 files changed between `main` and PR #65 head

`git diff --name-status origin/main 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` and `git diff --numstat`:

| # | Status | Path | + | − |
|---:|---|---|---:|---:|
| 1 | M | `.github/workflows/crypto-readiness.yml` | 101 | 3 |
| 2 | M | `.pqreadiness.yaml` | 4 | 0 |
| 3 | M | `README.md` | 32 | 1 |
| 4 | A | `benchmarks/dataset.json` | 56 | 0 |
| 5 | A | `benchmarks/report.json` | 278 | 0 |
| 6 | A | `benchmarks/report.md` | 82 | 0 |
| 7 | A | `docs/MASTER_COMPLETION_AUDIT.md` | 495 | 0 |
| 8 | A | `docs/architecture-contract.md` | 171 | 0 |
| 9 | A | `docs/ast-frontends.md` | 101 | 0 |
| 10 | A | `docs/audit-uncommitted-2026-12-21.md` | 119 | 0 |
| 11 | A | `docs/component-inventory.md` | 57 | 0 |
| 12 | A | `docs/detector-backlog.md` | 163 | 0 |
| 13 | A | `docs/detector-coverage.md` | 91 | 0 |
| 14 | A | `docs/language-tiers.md` | 85 | 0 |
| 15 | A | `docs/llm-discovery.md` | 115 | 0 |
| 16 | M | `pqreadiness-out/cbom.json` | 566 | 24 |
| 17 | M | `pqreadiness-out/report.html` | 735 | 9 |
| 18 | M | `pqreadiness-out/report.md` | 905 | 22 |
| 19 | M | `pqreadiness-out/report.pdf` | - | - |
| 20 | M | `pqreadiness-out/sarif.json` | 927 | 91 |
| 21 | M | `pqreadiness-out/scan.json` | 3703 | 137 |
| 22 | M | `pqreadiness-out/snapshot.json` | 186 | 4 |
| 23 | M | `pqreadiness-out/vex.json` | 443 | 17 |
| 24 | A | `pqreadiness/benchmark.py` | 324 | 0 |
| 25 | M | `pqreadiness/canonical.py` | 153 | 36 |
| 26 | M | `pqreadiness/cbom.py` | 29 | 17 |
| 27 | M | `pqreadiness/cli.py` | 684 | 24 |
| 28 | M | `pqreadiness/context.py` | 7 | 0 |
| 29 | A | `pqreadiness/correlation.py` | 208 | 0 |
| 30 | A | `pqreadiness/detect/ast_frontends.py` | 192 | 0 |
| 31 | A | `pqreadiness/detect/backlog.py` | 496 | 0 |
| 32 | A | `pqreadiness/detect/library_models.py` | 154 | 0 |
| 33 | M | `pqreadiness/detect/misuse.py` | 765 | 16 |
| 34 | M | `pqreadiness/detect/patterns.py` | 13 | 0 |
| 35 | A | `pqreadiness/detect/py_callgraph.py` | 466 | 0 |
| 36 | A | `pqreadiness/detect/py_state.py` | 463 | 0 |
| 37 | A | `pqreadiness/detect/py_taint.py` | 554 | 0 |
| 38 | M | `pqreadiness/detect/python_ast.py` | 80 | 6 |
| 39 | M | `pqreadiness/detect/reach_lite.py` | 34 | 17 |
| 40 | A | `pqreadiness/detect/semantic.py` | 364 | 0 |
| 41 | M | `pqreadiness/ecosystems.py` | 32 | 5 |
| 42 | A | `pqreadiness/finding.py` | 772 | 0 |
| 43 | M | `pqreadiness/git.py` | 20 | 0 |
| 44 | A | `pqreadiness/harness.py` | 1496 | 0 |
| 45 | M | `pqreadiness/identity.py` | 16 | 0 |
| 46 | M | `pqreadiness/llm/__init__.py` | 78 | 0 |
| 47 | M | `pqreadiness/llm/client.py` | 88 | 12 |
| 48 | A | `pqreadiness/llm/context.py` | 290 | 0 |
| 49 | A | `pqreadiness/llm/discovery.py` | 598 | 0 |
| 50 | A | `pqreadiness/llm/evals.py` | 511 | 0 |
| 51 | A | `pqreadiness/llm/hypothesis.py` | 518 | 0 |
| 52 | A | `pqreadiness/llm/pipeline.py` | 167 | 0 |
| 53 | M | `pqreadiness/models.py` | 215 | 27 |
| 54 | M | `pqreadiness/pdf/__init__.py` | 4 | 2 |
| 55 | M | `pqreadiness/pdf/document.py` | 107 | 10 |
| 56 | M | `pqreadiness/planning.py` | 2 | 2 |
| 57 | M | `pqreadiness/policy.py` | 124 | 2 |
| 58 | M | `pqreadiness/registry.py` | 416 | 2 |
| 59 | M | `pqreadiness/report.py` | 229 | 10 |
| 60 | A | `pqreadiness/reporting.py` | 593 | 0 |
| 61 | A | `pqreadiness/research/__init__.py` | 4 | 0 |
| 62 | A | `pqreadiness/research/candidates.py` | 99 | 0 |
| 63 | A | `pqreadiness/research/conflicts.py` | 231 | 0 |
| 64 | A | `pqreadiness/research/connectors.py` | 459 | 0 |
| 65 | A | `pqreadiness/research/extract.py` | 83 | 0 |
| 66 | A | `pqreadiness/research/gate.py` | 375 | 0 |
| 67 | A | `pqreadiness/research/sources.py` | 578 | 0 |
| 68 | A | `pqreadiness/risk.py` | 414 | 0 |
| 69 | M | `pqreadiness/sarif.py` | 51 | 5 |
| 70 | M | `pqreadiness/snapshot.py` | 22 | 5 |
| 71 | A | `pqreadiness/timestamps.py` | 51 | 0 |
| 72 | A | `pqreadiness/verification/__init__.py` | 18 | 0 |
| 73 | A | `pqreadiness/verification/dossier.py` | 87 | 0 |
| 74 | A | `pqreadiness/verification/engine.py` | 611 | 0 |
| 75 | A | `pqreadiness/verification/evidence.py` | 649 | 0 |
| 76 | A | `pqreadiness/verification/methods.py` | 55 | 0 |
| 77 | A | `pqreadiness/verify.py` | 88 | 0 |
| 78 | M | `pqreadiness/vex.py` | 267 | 21 |
| 79 | M | `pqreadiness/waivers.py` | 10 | 0 |
| 80 | A | `pqreadiness/xmodule/__init__.py` | 17 | 0 |
| 81 | A | `pqreadiness/xmodule/attack_paths.py` | 539 | 0 |
| 82 | A | `pqreadiness/xmodule/flow.py` | 428 | 0 |
| 83 | A | `pqreadiness/xmodule/fuzzing.py` | 319 | 0 |
| 84 | A | `pqreadiness/xmodule/graph.py` | 636 | 0 |
| 85 | A | `pqreadiness/xmodule/integration.py` | 550 | 0 |
| 86 | A | `pqreadiness/xmodule/languages.py` | 2563 | 0 |
| 87 | A | `pqreadiness/xmodule/modes.py` | 83 | 0 |
| 88 | A | `pqreadiness/xmodule/properties.py` | 583 | 0 |
| 89 | A | `pqreadiness/xmodule/runners.py` | 73 | 0 |
| 90 | A | `pqreadiness/xmodule/sequence.py` | 352 | 0 |
| 91 | A | `scripts/ast_frontends.py` | 37 | 0 |
| 92 | M | `scripts/check_reports.py` | 229 | 9 |
| 93 | A | `scripts/language_coverage.py` | 169 | 0 |
| 94 | A | `scripts/run_benchmark.py` | 221 | 0 |
| 95 | A | `tests/corpus/benchmark-expected.json` | 125 | 0 |
| 96 | A | `tests/corpus/benchmark/c/OpenSslSafe.c` | 5 | 0 |
| 97 | A | `tests/corpus/benchmark/c/OpenSslWeak.c` | 10 | 0 |
| 98 | A | `tests/corpus/benchmark/cpp/MbedtlsSafe.cpp` | 6 | 0 |
| 99 | A | `tests/corpus/benchmark/cpp/MbedtlsWeak.cpp` | 5 | 0 |
| 100 | A | `tests/corpus/benchmark/cpp/OpenSslSafe.cpp` | 10 | 0 |
| 101 | A | `tests/corpus/benchmark/cpp/OpenSslWeak.cpp` | 6 | 0 |
| 102 | A | `tests/corpus/benchmark/go/crypto_safe.go` | 25 | 0 |
| 103 | A | `tests/corpus/benchmark/go/crypto_weak.go` | 11 | 0 |
| 104 | A | `tests/corpus/benchmark/java/JcaSafe.java` | 9 | 0 |
| 105 | A | `tests/corpus/benchmark/java/JcaWeak.java` | 7 | 0 |
| 106 | A | `tests/corpus/benchmark/javascript/node_safe.js` | 11 | 0 |
| 107 | A | `tests/corpus/benchmark/javascript/node_weak.js` | 7 | 0 |
| 108 | A | `tests/corpus/benchmark/python/cryptography_safe.py` | 8 | 0 |
| 109 | A | `tests/corpus/benchmark/python/cryptography_weak.py` | 5 | 0 |
| 110 | A | `tests/corpus/benchmark/python/hashlib_safe.py` | 15 | 0 |
| 111 | A | `tests/corpus/benchmark/python/hashlib_weak.py` | 5 | 0 |
| 112 | A | `tests/corpus/benchmark/python/pycryptodome_safe.py` | 5 | 0 |
| 113 | A | `tests/corpus/benchmark/python/pycryptodome_weak.py` | 5 | 0 |
| 114 | A | `tests/corpus/benchmark/rust/crypto_safe.rs` | 9 | 0 |
| 115 | A | `tests/corpus/benchmark/rust/crypto_weak.rs` | 10 | 0 |
| 116 | A | `tests/corpus/benchmark/typescript/node_safe.ts` | 9 | 0 |
| 117 | A | `tests/corpus/benchmark/typescript/node_weak.ts` | 5 | 0 |
| 118 | A | `tests/fixtures/benchmark_configs/cometbft.yaml` | 10 | 0 |
| 119 | A | `tests/fixtures/benchmark_configs/cosmos-sdk.yaml` | 8 | 0 |
| 120 | A | `tests/fixtures/benchmark_configs/hermes.yaml` | 8 | 0 |
| 121 | A | `tests/fixtures/benchmark_configs/sp1.yaml` | 8 | 0 |
| 122 | A | `tests/fixtures/integration_smoke/app.py` | 31 | 0 |
| 123 | A | `tests/fixtures/integration_smoke/legacy/legacy.go` | 19 | 0 |
| 124 | A | `tests/fixtures/integration_smoke/pkg/__init__.py` | 0 | 0 |
| 125 | A | `tests/fixtures/integration_smoke/pkg/keys.py` | 9 | 0 |
| 126 | A | `tests/fixtures/integration_smoke/requirements.txt` | 1 | 0 |
| 127 | A | `tests/fixtures/llm_eval/cases.json` | 125 | 0 |
| 128 | A | `tests/fixtures/llm_eval/project/crypto.py` | 16 | 0 |
| 129 | A | `tests/fixtures/llm_eval/project/safe.py` | 22 | 0 |
| 130 | A | `tests/test_ast_frontends.py` | 63 | 0 |
| 131 | A | `tests/test_benchmark_dataset.py` | 326 | 0 |
| 132 | M | `tests/test_check_reports.py` | 271 | 5 |
| 133 | A | `tests/test_detector_backlog.py` | 371 | 0 |
| 134 | M | `tests/test_ecosystems.py` | 41 | 0 |
| 135 | A | `tests/test_finding_model.py` | 539 | 0 |
| 136 | M | `tests/test_git.py` | 20 | 0 |
| 137 | M | `tests/test_identity.py` | 91 | 0 |
| 138 | A | `tests/test_integration_smoke.py` | 391 | 0 |
| 139 | A | `tests/test_language_tiers.py` | 52 | 0 |
| 140 | A | `tests/test_languages.py` | 1406 | 0 |
| 141 | A | `tests/test_library_models.py` | 20 | 0 |
| 142 | A | `tests/test_llm_discovery.py` | 316 | 0 |
| 143 | M | `tests/test_misuse.py` | 595 | 0 |
| 144 | M | `tests/test_pdf.py` | 23 | 0 |
| 145 | A | `tests/test_phase10_reporting.py` | 443 | 0 |
| 146 | A | `tests/test_phase11_final_integration.py` | 279 | 0 |
| 147 | A | `tests/test_phase2_reliability.py` | 329 | 0 |
| 148 | A | `tests/test_phase4_review.py` | 597 | 0 |
| 149 | A | `tests/test_phase4_xmodule.py` | 177 | 0 |
| 150 | A | `tests/test_phase6_llm.py` | 663 | 0 |
| 151 | A | `tests/test_phase7_verification.py` | 1316 | 0 |
| 152 | A | `tests/test_phase8_research.py` | 332 | 0 |
| 153 | A | `tests/test_phase9_correlation_risk.py` | 453 | 0 |
| 154 | A | `tests/test_pinning_transport.py` | 317 | 0 |
| 155 | A | `tests/test_py_callgraph.py` | 204 | 0 |
| 156 | A | `tests/test_py_state.py` | 212 | 0 |
| 157 | A | `tests/test_py_taint.py` | 277 | 0 |
| 158 | A | `tests/test_python_supervisor.py` | 766 | 0 |
| 159 | M | `tests/test_reach_lite.py` | 32 | 0 |
| 160 | A | `tests/test_remediation_phase7_8.py` | 683 | 0 |
| 161 | M | `tests/test_report_details.py` | 91 | 1 |
| 162 | M | `tests/test_rulepack.py` | 1 | 1 |
| 163 | M | `tests/test_snapshot.py` | 29 | 0 |
| 164 | A | `tests/test_stage2_semantic.py` | 258 | 0 |
| 165 | A | `tests/test_stage3_llm.py` | 244 | 0 |
| 166 | A | `tests/test_stage4_verification.py` | 256 | 0 |
| 167 | A | `tests/test_stage5_xmodule.py` | 362 | 0 |
| 168 | A | `tests/test_stage6_reporting.py` | 247 | 0 |
| 169 | A | `tests/test_stage6_research.py` | 181 | 0 |
| 170 | A | `tests/test_xmodule_flow.py` | 155 | 0 |
| 171 | A | `tests/test_xmodule_graph.py` | 409 | 0 |
| 172 | A | `tests/test_xmodule_integration.py` | 725 | 0 |

## Appendix A — all 253 commits of `origin/main..2e39ffd` with files (oldest first)

<details>
<summary>253 commits (click to expand) — `git log --reverse --format=... --name-status --no-renames origin/main..2e39ffd`</summary>

```text
b32f40c9d15c8c2e66d76c76a12c72b891b5d586 2026-12-15 §2.2: единая модель находки в scan.json
    M:pqreadiness/canonical.py, A:pqreadiness/finding.py, A:tests/test_finding_model.py
0b554d2d2d363dc8e716be43e839c7352742ddff 2026-12-15 §7.2: граф зависимостей, вызовов и взаимодействия
    M:pqreadiness/cli.py, A:pqreadiness/xmodule/__init__.py, A:pqreadiness/xmodule/graph.py, A:tests/test_xmodule_graph.py
588f919d73489795b3cd025f693d32d938e385a8 2026-12-15 Merge branch 'feat/unified-finding-model' into feat/cross-module-graph
    A:.pqreadiness.yaml, M:oss-reports/zk/risc0/bounty/cbom.json, M:oss-reports/zk/risc0/bounty/report.html, M:oss-reports/zk/risc0/bounty/report.md, M:oss-reports/zk/risc0/bounty/report.pdf, M:oss-reports/zk/risc0/bounty/snapshot.json, M:oss-reports/zk/risc0/bounty/vex.json, M:oss-reports/zk/risc0/enterprise-pqc/cbom.json, M:oss-reports/zk/risc0/enterprise-pqc/report.html, M:oss-reports/zk/risc0/enterprise-pqc/report.md, M:oss-reports/zk/risc0/enterprise-pqc/report.pdf, M:oss-reports/zk/risc0/enterprise-pqc/snapshot.json, M:oss-reports/zk/risc0/enterprise-pqc/vex.json, M:oss-reports/zk/risc0/web3/cbom.json, M:oss-reports/zk/risc0/web3/report.html, M:oss-reports/zk/risc0/web3/report.md, M:oss-reports/zk/risc0/web3/report.pdf, M:oss-reports/zk/risc0/web3/snapshot.json, M:oss-reports/zk/risc0/web3/vex.json, M:oss-reports/zk/sp1/bounty/cbom.json, M:oss-reports/zk/sp1/bounty/report.html, M:oss-reports/zk/sp1/bounty/report.md, M:oss-reports/zk/sp1/bounty/report.pdf, M:oss-reports/zk/sp1/bounty/snapshot.json, M:oss-reports/zk/sp1/bounty/vex.json, M:oss-reports/zk/sp1/enterprise-pqc/cbom.json, M:oss-reports/zk/sp1/enterprise-pqc/report.html, M:oss-reports/zk/sp1/enterprise-pqc/report.md, M:oss-reports/zk/sp1/enterprise-pqc/report.pdf, M:oss-reports/zk/sp1/enterprise-pqc/snapshot.json, M:oss-reports/zk/sp1/enterprise-pqc/vex.json, M:oss-reports/zk/sp1/web3/cbom.json, M:oss-reports/zk/sp1/web3/report.html, M:oss-reports/zk/sp1/web3/report.md, M:oss-reports/zk/sp1/web3/report.pdf, M:oss-reports/zk/sp1/web3/snapshot.json, M:oss-reports/zk/sp1/web3/vex.json, M:oss-reports/zk/zkevm-circuits/bounty/cbom.json, M:oss-reports/zk/zkevm-circuits/bounty/report.html, M:oss-reports/zk/zkevm-circuits/bounty/report.md, M:oss-reports/zk/zkevm-circuits/bounty/report.pdf, M:oss-reports/zk/zkevm-circuits/bounty/snapshot.json, M:oss-reports/zk/zkevm-circuits/bounty/vex.json, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/cbom.json, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/report.html, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/report.md, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/report.pdf, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/snapshot.json, M:oss-reports/zk/zkevm-circuits/enterprise-pqc/vex.json, M:oss-reports/zk/zkevm-circuits/web3/cbom.json, M:oss-reports/zk/zkevm-circuits/web3/report.html, M:oss-reports/zk/zkevm-circuits/web3/report.md, M:oss-reports/zk/zkevm-circuits/web3/report.pdf, M:oss-reports/zk/zkevm-circuits/web3/snapshot.json, M:oss-reports/zk/zkevm-circuits/web3/vex.json, M:oss-reports/zk/zksync-era/bounty/cbom.json, M:oss-reports/zk/zksync-era/bounty/report.html, M:oss-reports/zk/zksync-era/bounty/report.md, M:oss-reports/zk/zksync-era/bounty/report.pdf, M:oss-reports/zk/zksync-era/bounty/snapshot.json, M:oss-reports/zk/zksync-era/bounty/vex.json, M:oss-reports/zk/zksync-era/enterprise-pqc/cbom.json, M:oss-reports/zk/zksync-era/enterprise-pqc/report.html, M:oss-reports/zk/zksync-era/enterprise-pqc/report.md, M:oss-reports/zk/zksync-era/enterprise-pqc/report.pdf, M:oss-reports/zk/zksync-era/enterprise-pqc/snapshot.json, M:oss-reports/zk/zksync-era/enterprise-pqc/vex.json, M:oss-reports/zk/zksync-era/web3/cbom.json, M:oss-reports/zk/zksync-era/web3/report.html, M:oss-reports/zk/zksync-era/web3/report.md, M:oss-reports/zk/zksync-era/web3/report.pdf, M:oss-reports/zk/zksync-era/web3/snapshot.json, M:oss-reports/zk/zksync-era/web3/vex.json, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/detect/source.py, A:pqreadiness/finding.py, M:pqreadiness/pdf/document.py, M:pqreadiness/report.py, M:scripts/check_reports.py, A:tests/test_finding_model.py, M:tests/test_misuse.py, M:tests/test_pdf.py, M:tests/test_report_details.py   [merge: net diff vs first parent]
abf7980d59d29a2276c1a310cf255bea31e4b3ea 2026-12-15 §7.3: межмодульный поток данных от источника до стока
    M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, M:pqreadiness/finding.py, M:pqreadiness/models.py, A:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/graph.py, M:tests/test_reach_lite.py, M:tests/test_xmodule_graph.py
c6fb033f8a1980a9ce8269d335a89bddbce9a7a3 2026-12-15 Пересборка pqreadiness-out под текущий сканер (§2.2+§7.2+§7.3)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/xmodule/graph.py
e65fec6c100b9d9ca4c64ca5eca76b75ba1fed8b 2026-12-15 §7.4: порядок операций, разделяемое состояние и обработка ошибок
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/flow.py, A:pqreadiness/xmodule/sequence.py, M:tests/test_xmodule_graph.py
f68b3f3d069d57f8113d8b84c5aba074a10bdebc 2026-12-15 Длинный хеш в паспорте прогона не переносился на 390px
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/report.py
93e2b71e28777f02ea7b3ea2d8fddc5f183b39d4 2026-12-15 §7.5: проверяющие тесты из путей §7.3 и их изоляция
    M:README.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/finding.py, A:pqreadiness/harness.py, M:pqreadiness/models.py, M:pqreadiness/pdf/document.py, M:pqreadiness/report.py, A:pqreadiness/verify.py, A:pqreadiness/xmodule/integration.py, M:tests/test_finding_model.py, M:tests/test_pdf.py, A:tests/test_xmodule_integration.py
70bc39e7b3f49ca96b7ddb347c054ca63854def0 2026-12-15 §7.2–7.5: граф, межмодульный поток данных, последовательности и integration-тесты
    M:README.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, M:pqreadiness/finding.py, A:pqreadiness/harness.py, M:pqreadiness/models.py, M:pqreadiness/pdf/document.py, M:pqreadiness/registry.py, M:pqreadiness/report.py, A:pqreadiness/verify.py, A:pqreadiness/xmodule/__init__.py, A:pqreadiness/xmodule/flow.py, A:pqreadiness/xmodule/graph.py, A:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/sequence.py, M:tests/test_finding_model.py, M:tests/test_pdf.py, M:tests/test_reach_lite.py, A:tests/test_xmodule_graph.py, A:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
365581a7d32882df64a486de5827025f116ac0d3 2026-12-15 §3.2-A: правило aead-nonce-reuse (P0) — константный и предсказуемый nonce в AEAD
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
402a7b61862810c65711ff904604f1c02003682b 2026-12-15 §3.2-B: правила ecdsa-nonce-reuse и ecdsa-nonce-weak (P0) — константный и предсказуемый nonce в ECDSA
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
584c34a004b267ee13f1107cab23d1197283f451 2026-12-15 §3.2-C: правила sigverify-result-ignored и sigverify-fail-open (P0) — обход проверки подписи
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
afa724c1c0de8291425335612b57aab7de0fcf1e 2026-12-15 §3.2-D: правила bls-infinity-point и bls-empty-aggregate (P0) — валидация BLS
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
8cd7d25b7a2294680286bb33bff5a92e40df3631 2026-12-15 §3.2-E: правила hash-domain-separation и fiat-shamir-transcript-tag (P1) — разделение доменов
    M:.pqreadiness.yaml, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
c1c87bdae714e28388872d07971cbee68103bf6d 2026-12-15 §3.2-F: правило fs-challenge-missing-statement (P1) — Fiat–Shamir без statement
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
7523fd9108f33bd33c750390d8ce860bf4673dfb 2026-12-15 §3.2-G: правило hkdf-missing-info (P1) — HKDF без info при разделении ключей
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
edf3e4410287012bf79ffe9d6af25e90bd0527d8 2026-12-15 §3.2-H: правила JWT-путаницы (P1) — непроверенная подпись, alg из заголовка, kid в пути
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
0c8fc292e48a88ca4d5fbcd2891d492fa8367146 2026-12-15 §3.2-I: правило mac-verify-key-mismatch (P1) — MAC проверяется чужим ключом
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
69232c710b7878652686964a4425a0ebbd97d7fb 2026-12-15 §3.2-J: правило secret-logged (P2) — секрет или приватный ключ в логах
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
bad064dd88989c751bee390c60a75e239f0563ac 2026-12-15 §3.2-J: правило secret-in-exception (P2) — секрет в тексте исключения
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_misuse.py
8bd6415e69ccb53eaf7b5e5eb3241519cf295526 2026-12-15 §3.3: backlog классов детекторов — обоснование, сигналы и план тестов
    M:README.md, A:docs/detector-backlog.md
493a8a156462bc158ef4d2e77bb64fef334dd2e5 2026-12-15 §4.6: языковые уровни поддержки — документ из кода, тест соответствия
    M:README.md, M:docs/detector-backlog.md, A:docs/language-tiers.md, A:scripts/language_coverage.py, A:tests/test_language_tiers.py
81db7385256fdb22b58f6aac0e42d92f1d46bf8a 2026-12-15 §4.6: пересборка отчётов на коммите с новыми файлами
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a909ff1a53208738694034a5736f66ac4f87b023 2026-12-15 §4.2: модель AST-фронтендов и ограничений; алиасы и затенение в Python-фронтенде
    M:README.md, A:docs/ast-frontends.md, A:pqreadiness/detect/ast_frontends.py, M:pqreadiness/detect/python_ast.py, A:scripts/ast_frontends.py, A:tests/test_ast_frontends.py
c86ab9908cf1f4471aa1e273bd9ee64cf026a7c1 2026-12-15 §4.2: пересборка отчётов на коммите с новыми файлами
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
2a458c515893d4ef6bf41eb56846bfd10e9d6065 2026-12-15 §4.3: граф вызовов Python — межмодульные вызовы, методы, callbacks, unresolved
    M:README.md, M:docs/ast-frontends.md, M:pqreadiness/detect/ast_frontends.py, A:pqreadiness/detect/py_callgraph.py, A:tests/test_py_callgraph.py
077a7e6c0ce076ebdf1b17dcabdad4fd4aaa7b2c 2026-12-15 §4.3: пересборка отчётов на коммите с новыми файлами
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
62845fdf4f0b58e76c120a2f78883842474bd7d9 2026-12-15 §4.4: taint-анализ Python — sources, sinks, sanitizers, validators поверх графа вызовов
    M:README.md, A:pqreadiness/detect/py_taint.py, A:tests/test_py_taint.py
2c06f80286e3f38dc43b50084095c75c8af231d5 2026-12-15 §4.4: пересборка отчётов на коммите с новыми файлами
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
5b53568c899fbe334e11da0726689d82723f1cbc 2026-12-15 §4.5: анализ состояний Python — nonce-счётчик, RNG, контекст шифра, состояние проверки
    M:README.md, A:pqreadiness/detect/py_state.py, A:tests/test_py_state.py
9f131df9bb4acc305008335d305f6db90e8f5007 2026-12-15 §4.5: пересборка отчётов на коммите с новыми файлами
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
34225a7e14bea4f1270e45d98c5d666aaf717cf4 2026-12-15 §5: LLM Discovery Engine — контекст, схема гипотезы, агент, безопасность
    M:README.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/llm/__init__.py, A:pqreadiness/llm/context.py, A:pqreadiness/llm/discovery.py, A:pqreadiness/llm/hypothesis.py, A:tests/test_llm_discovery.py
e603148efd3abbc62cc58dc2c0cd75928cf81dd0 2026-12-15 Merge branch 'feat/unified-finding-model' into integration/proof-merge-v4
    M:README.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, A:pqreadiness/finding.py, A:pqreadiness/harness.py, M:pqreadiness/models.py, M:pqreadiness/pdf/document.py, M:pqreadiness/registry.py, M:pqreadiness/report.py, A:pqreadiness/verify.py, A:pqreadiness/xmodule/__init__.py, A:pqreadiness/xmodule/flow.py, A:pqreadiness/xmodule/graph.py, A:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/sequence.py, A:tests/test_finding_model.py, M:tests/test_pdf.py, M:tests/test_reach_lite.py, A:tests/test_xmodule_graph.py, A:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
91b332350a8234e567abebaea6f173347c701b0c 2026-12-15 integration: regenerate language tiers after proof-merge
    M:docs/language-tiers.md
49b72f4c70c59487410f36871e0d813df668fdc7 2026-12-15 §2.2: unified Finding contract with analyzer adapters and separated statuses
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/finding.py, M:pqreadiness/models.py, M:tests/test_finding_model.py
fc2fd2b61aa6f45575ddb2894b482946aeb00c70 2026-12-16 §2.2: findings are the single source of truth, assets a derived legacy view
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/models.py, M:tests/test_finding_model.py
29dc177e9ca79ff091b2bd430a637721f8137d93 2026-12-16 Merge PR #36: §2.2 unified Finding contract (Stage 1)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/finding.py, M:pqreadiness/models.py, M:tests/test_finding_model.py   [merge: net diff vs first parent]
a67f504f637820968aac7a378c60097143d273da 2026-12-16 Stage 2: connect semantic analyzers to run_scan via Finding
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/cli.py, A:pqreadiness/detect/semantic.py, M:pqreadiness/finding.py, M:pqreadiness/models.py, A:tests/test_stage2_semantic.py
a7aa866b0aaf8d33f1f5c28eeae32b6a24d1ba74 2026-12-16 Stage 2: precise crypto-sink classification and path-sensitive validators
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/py_callgraph.py, M:pqreadiness/detect/py_taint.py, M:pqreadiness/detect/semantic.py, M:tests/test_py_taint.py, M:tests/test_stage2_semantic.py
729cfad95a36c27a249ce29379f9975e2c8ec307 2026-12-16 Stage 2: pin internal error as error and missing backend as unavailable
    M:tests/test_stage2_semantic.py
0d973ae7c73a6b6b0dce3da42343a9e93ebb589b 2026-12-16 Rebuild reports on commit a7aa866
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c60c36b98b2c3b4c9572d175bce179736d8f7243 2026-12-16 Merge PR #37: Stage 2 semantic analysis into integration/proof-merge-v4
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/cli.py, M:pqreadiness/detect/py_callgraph.py, M:pqreadiness/detect/py_taint.py, A:pqreadiness/detect/semantic.py, M:pqreadiness/finding.py, M:pqreadiness/models.py, M:tests/test_py_taint.py, A:tests/test_stage2_semantic.py   [merge: net diff vs first parent]
ccbf4ac4600df3d0017910f4834f8d780f1fb3f8 2026-12-16 Stage 3: LLM discovery behind --llm with explicit schema validation modes
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/llm/__init__.py, M:pqreadiness/llm/hypothesis.py, A:pqreadiness/llm/pipeline.py, A:tests/test_stage3_llm.py
54595c73656ecf06312ab6c503477c772ca0289d 2026-12-16 CI: optional Stage 3 LLM discovery job input and hypotheses artifact
    M:.github/workflows/crypto-readiness.yml
e032efbffe5eefaef42f3b79580dfe029c2f2204 2026-12-16 Fix secret-in-exception false positive on token counters and budgets
    M:pqreadiness/detect/misuse.py, M:tests/test_misuse.py
13809ee9bc293a0a06ed7cd6f47edf834c744af8 2026-12-16 Rebuild reports for secret-in-exception fix
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
44ae257c947f6f881209e87e06d9e8005c5f1733 2026-12-16 Merge PR #38: Stage 3 LLM Discovery
    M:.github/workflows/crypto-readiness.yml, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/detect/misuse.py, M:pqreadiness/llm/__init__.py, M:pqreadiness/llm/hypothesis.py, A:pqreadiness/llm/pipeline.py, M:tests/test_misuse.py, A:tests/test_stage3_llm.py   [merge: net diff vs first parent]
c79d9220ffa90c9100a6a7eac8036b28ea0dd609 2026-12-16 Stage 4: vulnerability verification engine with evidence dossiers
    M:pqreadiness/cli.py, A:pqreadiness/verification/__init__.py, A:pqreadiness/verification/dossier.py, A:pqreadiness/verification/engine.py, A:pqreadiness/verification/methods.py, A:tests/test_stage4_verification.py
8c07df67db383f5877033290e5dd13528486cab7 2026-12-16 Rebuild reports for Stage 4 verification engine
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
ad7f57b16ea08fa6fc2c93feedb2f1b49c844f4f 2026-12-16 Merge PR #39: Stage 4 Verification Engine
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, A:pqreadiness/verification/__init__.py, A:pqreadiness/verification/dossier.py, A:pqreadiness/verification/engine.py, A:pqreadiness/verification/methods.py, A:tests/test_stage4_verification.py   [merge: net diff vs first parent]
5f5fdee0e3976b7b36c7a63df9a43aa5109e720f 2026-12-16 Stage 5: cross-module fuzzing, property tests, attack paths and testing modes
    M:pqreadiness/cli.py, M:pqreadiness/verification/engine.py, A:pqreadiness/xmodule/attack_paths.py, A:pqreadiness/xmodule/fuzzing.py, A:pqreadiness/xmodule/modes.py, A:pqreadiness/xmodule/properties.py, A:tests/test_stage5_xmodule.py
972c0885bfe02423539fe87ec8f187a59810113e 2026-12-16 Rebuild reports for Stage 5 xmodule analysis
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c70691ef32fd659f882fa650e62a63533bb01b23 2026-12-16 Avoid decrypt-before-verify false positive in property invariant text
    M:pqreadiness/xmodule/properties.py
6a181971b669bcd0a4401538f1e6073fa86f3e51 2026-12-16 Rebuild reports after property text fix
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
1ae8b6ae13aea5a3dd07a2bd0bfb73c348e20ded 2026-12-16 Merge PR #40: Stage 5 Cross-Module Fuzzing, Properties and Attack Paths
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/verification/engine.py, A:pqreadiness/xmodule/attack_paths.py, A:pqreadiness/xmodule/fuzzing.py, A:pqreadiness/xmodule/modes.py, A:pqreadiness/xmodule/properties.py, A:tests/test_stage5_xmodule.py   [merge: net diff vs first parent]
de4de61bc51ce7d0f6fcd34a0ac4e194ad6f75f6 2026-12-16 Stage 6: crypto research intelligence with source grounding and review gate
    M:pqreadiness/cli.py, A:pqreadiness/research/__init__.py, A:pqreadiness/research/candidates.py, A:pqreadiness/research/extract.py, A:pqreadiness/research/gate.py, A:pqreadiness/research/sources.py, A:tests/test_stage6_research.py
0e339c1bccf5e74a4c1fe69313620834795a39a6 2026-12-16 Rebuild reports for Stage 6 research module
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
85007f1df6cb038a5654d976a34bd0f3331c3dd6 2026-12-16 Merge pull request #41 from vladimirkiyan1256-design/feat/stage6-research
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, A:pqreadiness/research/__init__.py, A:pqreadiness/research/candidates.py, A:pqreadiness/research/extract.py, A:pqreadiness/research/gate.py, A:pqreadiness/research/sources.py, A:tests/test_stage6_research.py   [merge: net diff vs first parent]
a05e5ccfcbc6b979640f66a2af19a3588d52b31b 2026-12-16 Integration Plan v4 gaps: return-value propagation, path-sensitive flow, runner registry, n_tokens fix, unsupported status
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/finding.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/runners.py, M:tests/test_misuse.py, M:tests/test_xmodule_integration.py
1d9b1d1a5dbf4e3c9aecf37c44dc52403e93309b 2026-12-16 Add tests/test_xmodule_flow.py for data-flow channels, return values and path sensitivity
    A:tests/test_xmodule_flow.py
be7c084ebe7288167027b89e01151656db8f36ec 2026-12-16 §7.3: attribute access does not pass the tracked object itself
    M:pqreadiness/xmodule/flow.py, M:tests/test_xmodule_flow.py
6dc0fcc23e30c60c2bcf80cf67853b1ecbd88990 2026-12-16 Rebuild committed reports on be7c084
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
1410eb24638e2424c739949a6e9f248655a165ed 2026-12-16 §7.3: keep dotted attribute targets so field assignment stays a field path
    M:pqreadiness/xmodule/graph.py, M:tests/test_xmodule_flow.py
0df3d84132bcbafcc883e19db054238ebdf6f23f 2026-12-16 Rebuild committed reports on 1410eb2
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
826043c734942750e7e913bc378d81a3e9decef9 2026-12-16 Phase 0: master completion audit (PRs, modules, defects, plan)
    A:docs/MASTER_COMPLETION_AUDIT.md
45459215a08438380ffdebb6ae12640e24530e96 2026-12-16 Merge pull request #42 from vladimirkiyan1256-design/feat/plan-v4-gaps
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/finding.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/runners.py, M:tests/test_misuse.py, A:tests/test_xmodule_flow.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
2ab31c463b5ff1edbbab2197672771b5c1d8d0a9 2026-12-16 Phase 1: baseline after PR #42 and migrate docs/tests from #15-#17
    M:docs/MASTER_COMPLETION_AUDIT.md, A:docs/architecture-contract.md, A:docs/component-inventory.md, A:docs/detector-coverage.md, M:tests/test_misuse.py
3eb14f7bc8031628c79992a68dd775c651f340ad 2026-12-16 Clarify test counts in detector coverage
    M:docs/detector-coverage.md
9bea6481191ba2d164c894e2b9e95d05d29d2480 2026-12-16 Merge branch 'integration/proof-merge-v4' into docs/master-completion-audit
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/misuse.py, M:pqreadiness/finding.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/runners.py, M:tests/test_misuse.py, A:tests/test_xmodule_flow.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
d76609842d9a7f7268c3b006aba4a1d4a902e52e 2026-12-16 Merge pull request #43 from vladimirkiyan1256-design/docs/master-completion-audit
    A:docs/MASTER_COMPLETION_AUDIT.md, A:docs/architecture-contract.md, A:docs/component-inventory.md, A:docs/detector-coverage.md, M:tests/test_misuse.py   [merge: net diff vs first parent]
02f18c3056be339875c4b7fbfe09895920415120 2026-12-16 Add end-to-end integration smoke test and rebuild reports
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:tests/fixtures/integration_smoke/app.py, A:tests/fixtures/integration_smoke/legacy/legacy.go, A:tests/fixtures/integration_smoke/pkg/__init__.py, A:tests/fixtures/integration_smoke/pkg/keys.py, A:tests/fixtures/integration_smoke/requirements.txt, A:tests/test_integration_smoke.py
1fd67e6b10b69d1bb040a4091c722529d10e6457 2026-12-16 Bind smoke-test hypotheses to real source lines and run H-1 probe against fixture
    M:tests/test_integration_smoke.py
8bbc5261f7fade627d434a5c55f39c53a754303e 2026-12-16 Use real AES-GCM nonce reuse in smoke fixture and verify it with probe
    M:tests/fixtures/integration_smoke/app.py, M:tests/fixtures/integration_smoke/pkg/keys.py, M:tests/test_integration_smoke.py
b406ed3e5a6234f14d879bb7d253fca07c2bf287 2026-12-16 Keep weak-primitive hypothesis under manual review and add refuted probe
    M:tests/test_integration_smoke.py
7d740da6284aa2813019180135bef679e046bad9 2026-12-16 Use real NIST and RFC sources in smoke-test hypotheses
    M:tests/test_integration_smoke.py
00ca7c8e050c2cbc892afdb9e9e35a429b635cc1 2026-12-16 Make H-2 a neutral hypothesis about a constant in MD5 input
    M:tests/test_integration_smoke.py
21cc39237a05e27f428f8c08f4d979c5871472f5 2026-12-16 Merge pull request #44 from vladimirkiyan1256-design/test/integration-smoke
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:tests/fixtures/integration_smoke/app.py, A:tests/fixtures/integration_smoke/legacy/legacy.go, A:tests/fixtures/integration_smoke/pkg/__init__.py, A:tests/fixtures/integration_smoke/pkg/keys.py, A:tests/fixtures/integration_smoke/requirements.txt, A:tests/test_integration_smoke.py   [merge: net diff vs first parent]
1ed8e7b5aed6bc0e595ad629f87f697a34305fab 2026-12-16 Phase 2: deterministic reports, honest VEX waivers, BLS/BN254 and dataset tests
    M:docs/detector-backlog.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cbom.py, M:pqreadiness/cli.py, M:pqreadiness/detect/patterns.py, M:pqreadiness/detect/python_ast.py, M:pqreadiness/models.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/policy.py, M:pqreadiness/report.py, A:pqreadiness/timestamps.py, M:pqreadiness/vex.py, M:pqreadiness/waivers.py, A:tests/test_phase2_reliability.py
65623fbce551b976c1f3c7de633aa93732ee57f2 2026-12-16 Fix VEX status without justification and keep timestamp in PDF fallback
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/vex.py, M:scripts/check_reports.py, M:tests/test_phase2_reliability.py
afeff2e9918e2f89b8d9e1ca4135a844062bebf2 2026-12-16 Tighten VEX justification matching and cover snapshot timestamp in fallback test
    M:pqreadiness/vex.py, M:tests/test_phase2_reliability.py
2ad3ccbb0e4888e35f1c11556f4cc771bb9dbdd7 2026-12-16 Rebuild reports at afeff2e9918e
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
ab07fbacf6a0b60b8b4797d5d05ff115ab489ded 2026-12-17 Reject negated and contradictory VEX justification claims
    M:pqreadiness/vex.py, M:tests/test_phase2_reliability.py
93c00972f1b9ca99ee17f0fe435f413e6a498037 2026-12-17 Rebuild reports at ab07fbacf6a0
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
8fb5328c3df286a56df4acb3e23236fe8a988ac0 2026-12-17 Update CodeQL upload-sarif action to v4
    M:.github/workflows/crypto-readiness.yml
f73ef27eb2eb041963b3920e6f4cdc6d964a996b 2026-12-17 Merge pull request #45 from vladimirkiyan1256-design/feat/phase2-fix-reliability
    M:.github/workflows/crypto-readiness.yml, M:docs/detector-backlog.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cbom.py, M:pqreadiness/cli.py, M:pqreadiness/detect/patterns.py, M:pqreadiness/detect/python_ast.py, M:pqreadiness/models.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/policy.py, M:pqreadiness/report.py, A:pqreadiness/timestamps.py, M:pqreadiness/vex.py, M:pqreadiness/waivers.py, M:scripts/check_reports.py, A:tests/test_phase2_reliability.py   [merge: net diff vs first parent]
1985b6589f78b709be00420b20bbb95562c45b05 2026-12-17 Phase 3: semantic analysis gaps (library models, field-sensitive taint, returns, call graph, state)
    M:docs/ast-frontends.md, M:docs/language-tiers.md, M:pqreadiness/detect/ast_frontends.py, A:pqreadiness/detect/library_models.py, M:pqreadiness/detect/py_callgraph.py, M:pqreadiness/detect/py_state.py, M:pqreadiness/detect/py_taint.py, M:pqreadiness/finding.py, M:scripts/language_coverage.py, A:tests/test_library_models.py, M:tests/test_py_callgraph.py, M:tests/test_py_state.py, M:tests/test_py_taint.py
242ddf5e54819e2aaee49cf9d630160ea20f6f9f 2026-12-17 Rebuild reports at 1985b6589f78
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
9c659cc70f45fcd1f952abb262191cc8d6c9363b 2026-12-17 Sort migration step labels for a deterministic report
    M:pqreadiness/planning.py
88ad19620af4f080a82636bb015cb62c928ddc9d 2026-12-17 Rebuild reports at 9c659cc70f45
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a855bd70e09d7d615da91179374c05ca61aaa439 2026-12-17 Rephrase self-scan trigger strings; rebuild reports
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/library_models.py, M:pqreadiness/detect/py_state.py
e5a682704fc6f050fee43684aff6bc22e1ace8e7 2026-12-17 Remove self-scan trigger strings from detection messages
    M:pqreadiness/detect/library_models.py, M:pqreadiness/detect/py_state.py
6b53d1d4c73a4066690e4a38aacfa59a8a76f45e 2026-12-17 Rebuild reports at e5a682704fc6
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
95f36e9eb9668c768aa99283d47d3bd5504dac61 2026-12-17 Apply scan scope to semantic analyzers and classify TLS state findings as configuration risk
    M:pqreadiness/cli.py, M:pqreadiness/context.py, M:pqreadiness/detect/py_callgraph.py, M:pqreadiness/detect/py_state.py, M:pqreadiness/detect/py_taint.py, M:pqreadiness/detect/semantic.py, M:pqreadiness/finding.py, M:tests/test_py_state.py, M:tests/test_stage2_semantic.py
24144c468815f5bc1240c2190248ab916e84496a 2026-12-17 Rebuild reports at 95f36e9eb966
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
3aa7914e9de89dce0780a1f9dcf0dece793d93a8 2026-12-17 Merge pull request #46 from vladimirkiyan1256-design/feat/phase3-semantic-analysis
    M:docs/ast-frontends.md, M:docs/language-tiers.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/context.py, M:pqreadiness/detect/ast_frontends.py, A:pqreadiness/detect/library_models.py, M:pqreadiness/detect/py_callgraph.py, M:pqreadiness/detect/py_state.py, M:pqreadiness/detect/py_taint.py, M:pqreadiness/detect/semantic.py, M:pqreadiness/finding.py, M:pqreadiness/planning.py, M:scripts/language_coverage.py, A:tests/test_library_models.py, M:tests/test_py_callgraph.py, M:tests/test_py_state.py, M:tests/test_py_taint.py, M:tests/test_stage2_semantic.py   [merge: net diff vs first parent]
59df34ef07e65a0c01913ccee3fc87425a2b3757 2026-12-17 Phase 4: extend cross-module discovery for §8 gaps
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/language-tiers.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/registry.py, M:pqreadiness/xmodule/attack_paths.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/modes.py, M:pqreadiness/xmodule/sequence.py, A:tests/test_phase4_xmodule.py
2ee7a3fe9493818e0bec90618c97ed9d955981af 2026-12-17 Address PR #47 review: prove attack-path links, separate materials and nonce states, add property/invariant checks
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/language-tiers.md, M:pqreadiness/harness.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/attack_paths.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/modes.py, M:pqreadiness/xmodule/properties.py, M:pqreadiness/xmodule/sequence.py, A:tests/test_phase4_review.py, M:tests/test_phase4_xmodule.py, M:tests/test_stage5_xmodule.py
bac877b9aa3e090638b7d64bf76ca774add823e8 2026-12-17 Rebuild pqreadiness reports at 2ee7a3f
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
5d3a76dc95ff699e5d3f0189fb6336d044c9d5fa 2026-12-17 Attack paths: drop shared-source link, rename confidence to heuristic evidence_strength; nonce reuse requires unchanged key
    M:pqreadiness/xmodule/attack_paths.py, M:pqreadiness/xmodule/sequence.py, M:tests/test_phase4_review.py, M:tests/test_phase4_xmodule.py
5867c400db4f86d19f5af8509b124b90a7d60c7e 2026-12-17 Rebuild pqreadiness reports at 5d3a76d
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
f35482d327d0bb9981dd78f847bd5b7230e4697c 2026-12-17 Attack paths: derive data-flow link direction from source/sink/step order; add forward and reverse tests
    M:pqreadiness/xmodule/attack_paths.py, M:tests/test_phase4_review.py
f1c21c4606ad5fff56a782223df7b5c6622634e5 2026-12-17 Rebuild pqreadiness reports at f35482d
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d95debf56cd3192c2d1dc4d36485f2e8f33111e5 2026-12-17 Attack paths: require both findings bound to the same data-flow path
    M:pqreadiness/xmodule/attack_paths.py, M:tests/test_phase4_review.py
e4a0020bb6101e1c8434e21fb7e13b79e2cb65a3 2026-12-17 Rebuild pqreadiness reports at d95debf
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
97ad806c9c7db7c93b82881b62fda0fc5f14d01c 2026-12-17 Attack paths: mark cyclic groups and omit linear finding_sequence
    M:pqreadiness/xmodule/attack_paths.py, M:tests/test_phase4_review.py
379b48ccb2985acba063355557c0d1c369350b79 2026-12-17 Rebuild pqreadiness reports at 97ad806
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
73ab0d688040c06111ebb57cf2eb00e56be8c98a 2026-12-17 Merge pull request #47 from vladimirkiyan1256-design/feat/phase4-cross-module
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/language-tiers.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/harness.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/attack_paths.py, M:pqreadiness/xmodule/flow.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/graph.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/modes.py, M:pqreadiness/xmodule/properties.py, M:pqreadiness/xmodule/sequence.py, A:tests/test_phase4_review.py, A:tests/test_phase4_xmodule.py, M:tests/test_stage5_xmodule.py   [merge: net diff vs first parent]
8aeabef8410f31faef0f32a0db925408585949f2 2026-12-17 Phase 6: LLM discovery prompt versions, structured output, budgets, retries, eval set
    M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, A:docs/llm-discovery.md, M:pqreadiness/cli.py, M:pqreadiness/llm/__init__.py, M:pqreadiness/llm/client.py, M:pqreadiness/llm/discovery.py, A:pqreadiness/llm/evals.py, M:pqreadiness/llm/pipeline.py, A:tests/fixtures/llm_eval/cases.json, A:tests/fixtures/llm_eval/project/crypto.py, A:tests/fixtures/llm_eval/project/safe.py, A:tests/test_phase6_llm.py
902090c4129d0829d6565cedbfe5cebf7f28c354 2026-12-17 Phase 6 review fixes: eval error status, replay queue, attempt budget, split and per-model pricing
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/llm-discovery.md, M:pqreadiness/cli.py, M:pqreadiness/llm/discovery.py, M:pqreadiness/llm/evals.py, M:tests/test_phase6_llm.py
78bd7c8e4a14a9105ddd64807c4a518a722ceeed 2026-12-17 Rebuild pqreadiness reports at 902090c
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
6998317e4c4d4b9b14fb566bddd16502ce01ef9e 2026-12-17 Phase 7: verification provenance and refusing execution without isolation
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/cli.py, M:pqreadiness/harness.py, M:pqreadiness/verification/engine.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/properties.py, A:tests/test_phase7_verification.py
517522d02551e127be35456f2b60fb6a1f25016f 2026-12-17 Rebuild pqreadiness reports at 6998317
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c3f96bddad1dc9851bd25b1f771f1b2cd9f6c59e 2026-12-17 Merge branch 'feat/phase6-llm-discovery' into feat/phase7-verification
    M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, A:docs/llm-discovery.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/llm/__init__.py, M:pqreadiness/llm/client.py, M:pqreadiness/llm/discovery.py, A:pqreadiness/llm/evals.py, M:pqreadiness/llm/pipeline.py, M:pqreadiness/verification/engine.py, A:tests/fixtures/llm_eval/cases.json, A:tests/fixtures/llm_eval/project/crypto.py, A:tests/fixtures/llm_eval/project/safe.py, A:tests/test_phase6_llm.py   [merge: net diff vs first parent]
f398e5e05bbe03a5b0441971557d11fec6a42b07 2026-12-17 Rebuild pqreadiness reports at c3f96bd
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
ce078d8fef09574b76594540563ed1cbd0ffc2b8 2026-12-17 Phase 8: research connectors, deduplication and conflict analysis
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/cli.py, A:pqreadiness/research/conflicts.py, A:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, A:tests/test_phase8_research.py
a8947b3a6a93430d47e058f40c3b84f46469d529 2026-12-17 Rebuild pqreadiness reports at ce078d8
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a21dd510d6e8b75dcd553ebb73cce497a777ba5b 2026-12-17 Phase 8 fixes: unique path-based source ids, source dates apart from file mtime, provenance-preserving dedup, strict gate evidence
    M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:tests/test_phase8_research.py
73361f1f9cc2c1d1c4952e5376c3a1bc5854fe6f 2026-12-17 Rebuild pqreadiness reports at a21dd51
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
fbe6a865d8bbcb74645b4571dc687df7ec1ef9f2 2026-12-17 Fix Phase 6-7 review findings: budget, eval repeats, provenance, status
    M:pqreadiness/harness.py, M:pqreadiness/llm/client.py, M:pqreadiness/llm/discovery.py, M:pqreadiness/llm/evals.py, M:pqreadiness/verification/engine.py, M:pqreadiness/verify.py, M:tests/test_integration_smoke.py, M:tests/test_phase4_review.py, M:tests/test_phase6_llm.py, M:tests/test_phase7_verification.py, M:tests/test_stage4_verification.py, M:tests/test_stage5_xmodule.py
7f357359d8424043a45495e80b7b1b03b2e8b20c 2026-12-17 Rebuild pqreadiness reports at fbe6a86
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
0da1d774d5109c191bddf9896e182abbf0145677 2026-12-17 Fix research independence accounting; per-process provenance key; sandbox fallback
    M:pqreadiness/harness.py, M:pqreadiness/research/sources.py, M:tests/test_phase8_research.py
34622c668aaf61eb5bb9cd848984875d6dcfb2a5 2026-12-17 Rebuild pqreadiness reports at 0da1d774d5109c191bddf9896e182abbf0145677
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a7b59dcc99ffd38c52a12fdb2b4f0ce9c4ae567d 2026-12-17 Require bubblewrap OS sandbox for dynamic probes; refuse as unsupported without it
    M:.github/workflows/crypto-readiness.yml, M:pqreadiness/cli.py, M:pqreadiness/harness.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/properties.py, M:pqreadiness/xmodule/runners.py, M:tests/test_integration_smoke.py, M:tests/test_phase4_review.py, M:tests/test_phase7_verification.py, M:tests/test_stage4_verification.py, M:tests/test_stage5_xmodule.py, M:tests/test_xmodule_integration.py
f9ac4d30e620d33c914443dcf127267b8a75992f 2026-12-17 Rebuild pqreadiness reports at a7b59dcc99ffd38c52a12fdb2b4f0ce9c4ae567d
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
3595c7ca65d8e58b69d03bd9b63099bce50d8b1c 2026-12-17 Bind probe root read-only in bwrap sandbox after /tmp tmpfs
    M:pqreadiness/harness.py, M:tests/test_phase7_verification.py
5c72943c26c90837bdf2d14789b93d568c3051dc 2026-12-18 Rebuild pqreadiness reports at 3595c7ca65d8e58b69d03bd9b63099bce50d8b1c
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
ca36ef48ccb3a16e72968e7cc1846d531da16c7e 2026-12-18 Harden verification sandbox filesystem visibility and require bwrap in CI
    M:.github/workflows/crypto-readiness.yml, M:pqreadiness/harness.py, M:tests/test_phase7_verification.py
bf13cd222d0c98bef7e6e8b38abde2be1ba75c32 2026-12-18 Rebuild committed reports
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
8b498552cf9b8e3b21570bbed3272b694d22c75b 2026-12-18 Fix probe syntax in sandbox forbidden-path regression test
    M:tests/test_phase7_verification.py
f4cc89819aca4ca7143aa2d3b65ddeed2393243d 2026-12-18 Merge pull request #50 from vladimirkiyan1256-design/feat/phase8-research
    M:.github/workflows/crypto-readiness.yml, M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, A:docs/llm-discovery.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/harness.py, M:pqreadiness/llm/__init__.py, M:pqreadiness/llm/client.py, M:pqreadiness/llm/discovery.py, A:pqreadiness/llm/evals.py, M:pqreadiness/llm/pipeline.py, A:pqreadiness/research/conflicts.py, A:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:pqreadiness/verification/engine.py, M:pqreadiness/verify.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/properties.py, M:pqreadiness/xmodule/runners.py, A:tests/fixtures/llm_eval/cases.json, A:tests/fixtures/llm_eval/project/crypto.py, A:tests/fixtures/llm_eval/project/safe.py, M:tests/test_integration_smoke.py, M:tests/test_phase4_review.py, A:tests/test_phase6_llm.py, A:tests/test_phase7_verification.py, A:tests/test_phase8_research.py, M:tests/test_stage4_verification.py, M:tests/test_stage5_xmodule.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
9c1a0b431f00c7b0e64cfb7ee38ddfe3bba9fd07 2026-12-18 Remediation Phase 7-8: harden provenance, research trust and gate
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/harness.py, M:pqreadiness/research/conflicts.py, M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:pqreadiness/verification/engine.py, M:tests/test_phase7_verification.py, M:tests/test_phase8_research.py, A:tests/test_remediation_phase7_8.py, M:tests/test_stage6_research.py
cddd8cfdf78c5eda89f0e443cb991255ad23ef61 2026-12-18 Rebuild committed reports
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
7e94b2a5599f31187731b365b7d511a6ba2483db 2026-12-18 Address review: closed attestation authority, strict publisher identity, pinned DNS transport, audit hash chain
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/harness.py, M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:tests/test_integration_smoke.py, M:tests/test_phase7_verification.py, M:tests/test_phase8_research.py, M:tests/test_remediation_phase7_8.py
4704ff2190f877d406ef71dfa882c3cc34871b90 2026-12-18 research: require pinned fetchers at the API level; tamper-evident audit wording with external anchor
    M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:tests/test_phase8_research.py, M:tests/test_remediation_phase7_8.py
92951903c3789f61e3e7baf0105a5c44da1064e9 2026-12-18 reports: rebuild after research connectors/gate changes
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
040f4230585c68f02fec96a9499587484f6e5e15 2026-12-18 reports: rebuild from committed tree (without local untracked files)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
37af306dcdce0c516fbc38a61d6e678608f1dd7f 2026-12-18 reports: rebuild with repo URL as scan root
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
81c8b26047048efd04d8ffc9bb46bb848d70e037 2026-12-18 research: transport boundary for DNS pinning (NetworkTransport, test-only MockTransport)
    M:pqreadiness/research/connectors.py, M:tests/test_phase8_research.py, A:tests/test_pinning_transport.py, M:tests/test_remediation_phase7_8.py
eef920909e7ca3ecabfbecc8a8a8db4613822a5c 2026-12-18 reports: rebuild after transport rework
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
434faf5506b71b263cad4328fdb6da4492df105b 2026-12-18 research: refuse MockTransport unless allow_test_transport is explicit
    M:pqreadiness/research/connectors.py, M:tests/test_phase8_research.py, M:tests/test_pinning_transport.py, M:tests/test_remediation_phase7_8.py
3746a7ead762fdfbd64ba311d45a412527dedd17 2026-12-18 reports: rebuild after transport permission check
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d43b1efd5cb2ac96f071880a6269e8bf426e95ba 2026-12-18 Merge pull request #51
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/harness.py, M:pqreadiness/research/conflicts.py, M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:pqreadiness/verification/engine.py, M:tests/test_integration_smoke.py, M:tests/test_phase7_verification.py, M:tests/test_phase8_research.py, A:tests/test_pinning_transport.py, A:tests/test_remediation_phase7_8.py, M:tests/test_stage6_research.py   [merge: net diff vs first parent]
1fbe75559e572c393ab40ed1d743711c3d1a6262 2026-12-18 Phase 9: correlation engine over proven links, risk model wiring (sections 9-10)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, A:pqreadiness/correlation.py, A:pqreadiness/risk.py, A:tests/test_phase9_correlation_risk.py
59798b96ddf661209820243c8b12c288bc4e8eaf 2026-12-18 Merge remote-tracking branch 'origin/integration/proof-merge-v4' into feat/phase9-correlation-risk
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/harness.py, M:pqreadiness/research/conflicts.py, M:pqreadiness/research/connectors.py, M:pqreadiness/research/gate.py, M:pqreadiness/research/sources.py, M:pqreadiness/verification/engine.py, M:tests/test_integration_smoke.py, M:tests/test_phase7_verification.py, M:tests/test_phase8_research.py, A:tests/test_pinning_transport.py, A:tests/test_remediation_phase7_8.py, M:tests/test_stage6_research.py   [merge: net diff vs first parent]
4ce01f199d1b126feda2c5a84fcc5e4c79ac3864 2026-12-18 reports: rebuild after merging integration (PR 51)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c35ed632b4d55e1a83354dcbd37f66e74599f69b 2026-12-18 pdf: keep closing disclaimer on the last content page, no orphan page
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/pdf/document.py
5960cfaaf78cba29aed7b96ff637d05cbb19dede 2026-12-18 phase9: verify risk status provenance, tighten weak KDF rules, preserve cycle and link semantics
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/correlation.py, M:pqreadiness/risk.py, M:tests/test_phase9_correlation_risk.py
f7bcbd10d06890bf19048599298ef182b1c7a23b 2026-12-18 phase9: root cause only from proven sequence; keep original findings in correlation payload
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/correlation.py, M:tests/test_phase9_correlation_risk.py
892c42fed204dc55c0e81e888e47c494983f3b99 2026-12-18 phase9: replace skipped harness test with unconditional attestation test
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:tests/test_phase9_correlation_risk.py
34ec2727d802b8c12addd495c98b264c3098855c 2026-12-18 phase9: require linear complete sequence for root cause; exercise real sandbox attestation when available
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/correlation.py, M:tests/test_phase9_correlation_risk.py
17b1b110ab60166e719905504e0a4a058c627a82 2026-12-18 reports: rebuild artifacts on code revision 34ec272
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
22b714feceba51290c361cb1d2f413e8d3ba3bb6 2026-12-18 Merge pull request #52: Phase 9 correlation and risk
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, A:pqreadiness/correlation.py, M:pqreadiness/pdf/document.py, A:pqreadiness/risk.py, A:tests/test_phase9_correlation_risk.py   [merge: net diff vs first parent]
0e8760cf13d85db9810c53e3e032be8c75e47388 2026-12-18 Phase 10: Reporting V2, deep/verify/research CLI, config and benchmark
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:pqreadiness/benchmark.py, M:pqreadiness/canonical.py, M:pqreadiness/cli.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/policy.py, M:pqreadiness/report.py, A:pqreadiness/reporting.py, A:tests/test_phase10_reporting.py
a391dcf89043e515971d0f548b6f9dc1fa90e93b 2026-12-18 phase10: prevent card overflow in HTML report; cover caller-claimed hypothesis status; require font in PDF test
    M:pqreadiness-out/report.html, M:pqreadiness/report.py, M:tests/test_phase10_reporting.py
e7788b820233ebb4d388459ae71aee02d0171437 2026-12-18 phase10: deterministic card order in report sections (aligns scan.json across environments)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/reporting.py
daefdd6a71a8c888179a627503aa08891eba0ee0 2026-12-18 phase10: rebuild reports on e7788b8 so the passport names the code revision
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
b34dd751847b14dbcb2ee4f6992bd0ebe0f368c1 2026-12-18 Merge pull request #53 from vladimirkiyan1256-design/feat/phase10-reporting-v2
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:pqreadiness/benchmark.py, M:pqreadiness/canonical.py, M:pqreadiness/cli.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/policy.py, M:pqreadiness/report.py, A:pqreadiness/reporting.py, A:tests/test_phase10_reporting.py   [merge: net diff vs first parent]
e69de23cf12a5a5384bbea68a039f15818fd50e0 2026-12-18 phase11: run correlation/risk after verification and add final integration test
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/cli.py, A:tests/test_phase11_final_integration.py
da1dd5ddb97d8a9c803c803fa49f9a1de02058e4 2026-12-18 phase11: rebuild reports on e69de23
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
437cf9a02faa3e5e8f526af1b1376ce3ae4ce5a8 2026-12-18 phase11: render all 14 report sections in MD/HTML/PDF; test real verifier confirmation
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/report.py, M:pqreadiness/reporting.py, M:tests/test_phase11_final_integration.py
6b50ed159f0def8b992b50c20bd236e5fcd74600 2026-12-18 phase11: rebuild reports on 437cf9a
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
86982525a4049fa7ae02e9f6d053912463d4bc41 2026-12-19 Merge pull request #54 from vladimirkiyan1256-design/feat/phase11-final-integration
    M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/pdf/__init__.py, M:pqreadiness/pdf/document.py, M:pqreadiness/report.py, M:pqreadiness/reporting.py, A:tests/test_phase11_final_integration.py   [merge: net diff vs first parent]
df215bcb6e9388e4d2b09856e397331fd60c34a3 2026-12-18 docs: actualize master completion audit after phase 11
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/detector-backlog.md
d74030068b7f822a8f0cddb48bc56f99eaae6ea1 2026-12-19 Merge pull request #55: docs: актуализация MASTER_COMPLETION_AUDIT после Phase 11
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/detector-backlog.md   [merge: net diff vs first parent]
37e35c300f32ddec851facf82f0f2d291f550c83 2026-12-19 feat: detector backlog rules and explicit hypothesis routing
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/detector-backlog.md, M:docs/language-tiers.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:pqreadiness/detect/backlog.py, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/integration.py, A:tests/test_detector_backlog.py, M:tests/test_xmodule_integration.py
27ca98204e78a4fa722eb183f4716ff6fcf4bfda 2026-12-19 fix: tighten backlog detector rules and add negative tests
    M:pqreadiness/detect/backlog.py, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:tests/test_detector_backlog.py
a7a7ab0d58df3eac188d13df947da8f0331b9276 2026-12-19 chore: rebuild reports on detector rule fixes and update backlog docs
    M:docs/detector-backlog.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
3300404cacae776d93567be87eba3370da0a3baf 2026-12-19 fix: clarify detector heuristics and verification outcomes
    M:docs/detector-backlog.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/detect/backlog.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/integration.py, M:tests/test_detector_backlog.py
981feaab81d4e980c3dd92ad3643dfb83e98deb3 2026-12-19 test: cover key-reuse note in SARIF and PDF reports
    M:tests/test_detector_backlog.py
023e288de790ff89a662d4994c586c485dcfd71a 2026-12-19 fix: keep unique xmodule data-flow paths across routing
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/xmodule/integration.py, M:tests/test_xmodule_integration.py
d4d24e36845fb1e0d3e8dd475b199b46d15ee77c 2026-12-19 chore: resync report artifacts with 023e288
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
5f7197c6c61e80a969c6971bbd3d242e873a2735 2026-12-19 Merge pull request #56 from vladimirkiyan1256-design/feat/detector-backlog
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/detector-backlog.md, M:docs/language-tiers.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, A:pqreadiness/detect/backlog.py, M:pqreadiness/detect/misuse.py, M:pqreadiness/registry.py, M:pqreadiness/xmodule/integration.py, A:tests/test_detector_backlog.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
9b8f6a6adb000b66f1e6140fca7a73c53007d427 2026-12-19 Finding IDs: one numbering for scan.json, nested Finding and SARIF
    M:pqreadiness/canonical.py, M:pqreadiness/identity.py, M:pqreadiness/sarif.py, M:scripts/check_reports.py, M:tests/test_check_reports.py, M:tests/test_identity.py
aa931457b2915d030524e0592ecbfbc3d30cd423 2026-12-19 Rebuild reports at 9b8f6a6adb00
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
97e663ef9837787b623ac98b25d01d0460fda6d2 2026-12-19 feat: add multi-language dynamic verification probes
    M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness/harness.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/runners.py, A:tests/test_languages.py, M:tests/test_phase9_correlation_risk.py, M:tests/test_xmodule_integration.py
20bd883817696562c4ba016689b854601b68a9d5 2026-12-19 chore: resync report artifacts with 97e663e
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
1ee762c49f6d2843fdb4438135a7e3c951fdd08e 2026-12-19 fix: resolve program commands via PATH in sandbox launcher
    M:pqreadiness/harness.py, M:tests/test_languages.py
2d9d004c66d2941bae0a81276f660c2e1b2377c0 2026-12-19 chore: resync report artifacts with 1ee762c
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
80001889a256b0e427fecf76e8a67776c184858e 2026-12-19 test: use host toolchain environment in language tests
    M:tests/test_integration_smoke.py, M:tests/test_languages.py
b0e12fd5e95a5e74eef1afc25bf42e975c153b71 2026-12-19 chore: resync report artifacts with 8000188
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c870ae3bf0dd655845ef3e489dffd42c7e8a14a9 2026-12-19 fix: treat unusable rustc shim as missing toolchain
    M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py, M:tests/test_xmodule_integration.py
e29139a4f8905199bb7ed78a297d0bd4b9d46586 2026-12-19 chore: resync report artifacts with c870ae3
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
f44b6e328999644f85db2159c526fee6a45402d5 2026-12-19 test: keep host HOME for rustup in language probes
    M:tests/test_languages.py
09de69fdd58f5c6fef430e2ffdb015ccc1f2e8c4 2026-12-19 perf: linearize line lookups in reach_lite and cache parsed snapshot
    M:pqreadiness/detect/reach_lite.py, M:pqreadiness/snapshot.py
4f7e5df9ba16c355c1cb4102b3434bf3805dd442 2026-12-19 chore: resync report artifacts with 09de69f
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
0992cd8cecae14632938cbee90fe0a4eb26fff48 2026-12-19 fix(xmodule): harden dynamic probes, toolchains and C# targets
    M:.github/workflows/crypto-readiness.yml, M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, M:pqreadiness/report.py, M:pqreadiness/snapshot.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py, M:tests/test_reach_lite.py, M:tests/test_snapshot.py
e4a72938287b6eccfe6b13cce02467355b5a7651 2026-12-19 chore: resync report artifacts with 0992cd8
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
98f6fd515fc8f3966b9991ccbfdd6fa367f937c5 2026-12-19 test: require toolchains only in GitHub Actions CI
    M:tests/test_languages.py
60f8fb7b09986860c27ef57f2b9982a1923ef24b 2026-12-19 fix(xmodule): accept mcs and mono-csc as C# compiler
    M:pqreadiness/harness.py, M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
84892d39deab8b2425e129ac0daf06a12dd10d37 2026-12-19 chore: resync report artifacts with 60f8fb7
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d79736f65bc34181eddeed0ef8912c93c9046898 2026-12-19 ci: surface pytest failures in check annotations
    M:.github/workflows/crypto-readiness.yml
60417a463a301e5317e44b529ac2173e12f08d83 2026-12-19 fix(harness): derive sandbox toolchain paths and raise Node memory budget
    M:pqreadiness/harness.py, M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
d0b2325ba5bfdcda6041fc656060a048dc6b87bf 2026-12-19 chore: resync report artifacts with 60417a4
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
c0806d04c3145971115a8cf1f5cf40d3a5554c1e 2026-12-19 fix(harness): bind /usr/share and JDK config for sandboxed toolchains
    M:.github/workflows/crypto-readiness.yml, M:pqreadiness/harness.py, M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
b67ec36095bb2a2e9a6c01d39d3699171215a40a 2026-12-19 chore: resync report artifacts with c0806d0
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d956cec1b55cc84dbc133df304b70b3fdc5edcac 2026-12-19 fix(xmodule): raise Go sandbox memory and bound JVM address space
    M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
8407aa6a3cd7bf0f4ebd8916dea82b1dbff066b6 2026-12-19 chore: resync report artifacts with latest fix
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
1e1ee52a3ca31b5496bbdade619d44052b31333c 2026-12-19 fix(xmodule): reject C/C++ pointer arithmetic and size C++ new[] by element type
    M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
439873db3ab012e2fc2e04d0901558419317553a 2026-12-19 chore: resync report artifacts with pointer length fix
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
3fca6f972d0ca30ef95040321dd563a49be203cc 2026-12-19 fix(xmodule): analyse C/C++ pointer tokens across lines and size new[] via sizeof
    M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py
a78606f818ff96b3ed0e73c3cf16fc9c7120e78e 2026-12-19 chore: resync report artifacts with pointer analysis fix
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d55fd639f437834aec43f8c81f2c878eb1c7aa12 2026-12-19 docs: describe sizeof sizing and CI toolchain checks accurately
    M:.github/workflows/crypto-readiness.yml, M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md
9039c6faa5bb754e8e7bef0df97b65b4cb32dff9 2026-12-19 Merge pull request #59 from vladimirkiyan1256-design/feat/detector-backlog
    M:.github/workflows/crypto-readiness.yml, M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, M:pqreadiness/harness.py, M:pqreadiness/report.py, M:pqreadiness/snapshot.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/runners.py, M:tests/test_integration_smoke.py, A:tests/test_languages.py, M:tests/test_phase9_correlation_risk.py, M:tests/test_reach_lite.py, M:tests/test_snapshot.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
3dd5f76f559809dd83f1216d9c697a8d367e3e34 2026-12-19 feat: close audit leftovers for property assessment and permanent benchmark
    A:benchmarks/dataset.json, A:benchmarks/report.json, A:benchmarks/report.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:pqreadiness/benchmark.py, M:pqreadiness/xmodule/properties.py, M:scripts/check_reports.py, A:scripts/run_benchmark.py, A:tests/test_benchmark_dataset.py, M:tests/test_check_reports.py, M:tests/test_stage5_xmodule.py
2ea5d83edd6db47d0efad4441c8e30c494ee6d3a 2026-12-19 fix: attribute report manifests to the source revision, not report-only commits
    M:pqreadiness/cli.py, M:pqreadiness/git.py, M:pqreadiness/report.py, M:tests/test_git.py, M:tests/test_rulepack.py
e820edf1427a30041d76bc5d4d458632b79f8927 2026-12-19 chore: resync report artifacts with audit leftovers
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
0b217a190b4c3815f9b9d2ce7277c4862d607cb3 2026-12-19 fix: report LLM benchmark tokens and cost per case
    M:benchmarks/report.json, M:benchmarks/report.md, M:pqreadiness/benchmark.py, M:tests/test_benchmark_dataset.py, M:tests/test_phase10_reporting.py
2d236ef793d5e9f34251276a28deb95b7699c224 2026-12-19 fix: publish static detector and LLM benchmark metrics separately
    M:benchmarks/report.json, M:benchmarks/report.md, M:pqreadiness/benchmark.py, M:scripts/run_benchmark.py, M:tests/test_benchmark_dataset.py
a46204e40ccd2f6c599aed506709e0dc5ce54302 2026-12-19 fix: exclude benchmark report commits from source_commit
    M:pqreadiness/git.py, M:tests/test_git.py
66423bbac1d79e0897fc33a077bab944430073de 2026-12-19 chore: resync report artifacts with benchmark metric fixes
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
819777b0d35a89981b366f9a3c498084e579cf51 2026-12-19 fix: map verification statuses in XModule property assessment
    M:pqreadiness/xmodule/properties.py, M:tests/test_stage5_xmodule.py
5f99d8feabbe56450d5a4222db6ca66a7f6b34b0 2026-12-20 chore: resync report artifacts with 819777b
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a2c7dfe3ebd701f1207470959178ad122eee11ac 2026-12-20 docs: actualize architecture contract and completion audit
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md
aefdc169f5b7a4dfe439a2cb4ed5506d12dfc209 2026-12-20 test: cover benchmark CLI and source_commit manifest
    M:tests/test_benchmark_dataset.py, M:tests/test_phase10_reporting.py
a2ca4e5910a9dabbe16e95502980a3a95cc9705e 2026-12-20 fix: resolve benchmark dataset path and sync test counts
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:scripts/run_benchmark.py, M:tests/test_benchmark_dataset.py
297f897ca84606347f98d42507a5fea93f06b771 2026-12-20 chore: resync report artifacts with a2ca4e5
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
4575461371d8a3bb2aaed84306a97c50244f556a 2026-12-20 Merge integration/proof-merge-v4 into feat/detector-backlog
    (no file changes)   [merge: net diff vs first parent]
cc998b29c546e785ec98d9c49feaad54d982e500 2026-12-20 Merge integration/proof-merge-v4 into fix/finding-id-consistency
    M:.github/workflows/crypto-readiness.yml, M:README.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/cli.py, M:pqreadiness/detect/reach_lite.py, M:pqreadiness/harness.py, M:pqreadiness/report.py, M:pqreadiness/snapshot.py, M:pqreadiness/xmodule/integration.py, A:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/runners.py, M:tests/test_integration_smoke.py, A:tests/test_languages.py, M:tests/test_phase9_correlation_risk.py, M:tests/test_reach_lite.py, M:tests/test_snapshot.py, M:tests/test_xmodule_integration.py   [merge: net diff vs first parent]
ef41b461df7a1629dfbd83d524d12a56f3cf8754 2026-12-20 fix: cover detached findings in SARIF and VEX/SARIF identity checks
    M:pqreadiness/sarif.py, M:scripts/check_reports.py, M:tests/test_check_reports.py, M:tests/test_identity.py
cae1b651665e9afd14e91bcef591c04981eb424a 2026-12-20 chore: resync report artifacts with ef41b46
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
6043ac22ddaf2dc3feac2db03c47dc10f459fb16 2026-12-20 Merge pull request #58 from vladimirkiyan1256-design/fix/finding-id-consistency
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/identity.py, M:pqreadiness/sarif.py, M:scripts/check_reports.py, M:tests/test_check_reports.py, M:tests/test_identity.py   [merge: net diff vs first parent]
ac17d3a14c8c3ba2671d7b4f7bb3963a28aec3d6 2026-12-20 Merge remote-tracking branch 'origin/integration/proof-merge-v4' into feat/detector-backlog
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/canonical.py, M:pqreadiness/identity.py, M:pqreadiness/sarif.py, M:scripts/check_reports.py, M:tests/test_check_reports.py, M:tests/test_identity.py   [merge: net diff vs first parent]
269983b36c180b09e06613fe9de7e3f50f899d3c 2026-12-20 chore: resync report artifacts with ac17d3a
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
af64152cf7e5f388e14686ba03031daaf6c912e1 2026-12-20 docs: update test counts after PR #58 merge
    M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md
b661203b2e8757fad6a0f077d0cc2443eb9b5c27 2026-12-20 chore: resync report artifacts with af64152
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
749fd184ae31c1621b980da87adbc2147f7b62c4 2026-12-20 fix: separate benchmark rule pack provenance from dataset version
    M:benchmarks/dataset.json, M:benchmarks/report.json, M:benchmarks/report.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness/benchmark.py, M:scripts/run_benchmark.py, M:tests/test_benchmark_dataset.py
d055b0af563986aba8ab859a9bf9e3666e0163e6 2026-12-20 chore: resync report artifacts with 749fd18
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
02816a4c07c55c57bbba69b3ef2723260da2bf43 2026-12-20 Merge pull request #60 from vladimirkiyan1256-design/feat/detector-backlog
    A:benchmarks/dataset.json, A:benchmarks/report.json, A:benchmarks/report.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/benchmark.py, M:pqreadiness/cli.py, M:pqreadiness/git.py, M:pqreadiness/report.py, M:pqreadiness/xmodule/properties.py, M:scripts/check_reports.py, A:scripts/run_benchmark.py, A:tests/test_benchmark_dataset.py, M:tests/test_check_reports.py, M:tests/test_git.py, M:tests/test_phase10_reporting.py, M:tests/test_rulepack.py, M:tests/test_stage5_xmodule.py   [merge: net diff vs first parent]
4b7eac0a554484fa689c9a307c774af93e38275d 2026-12-20 test: make phase9 unsandboxed harness refusal deterministic
    M:tests/test_phase9_correlation_risk.py
27261e21d1a771bdf3657596bd19ea4d392aba5f 2026-12-20 chore: resync report artifacts with 4b7eac0
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
2fbd5f77ad9bf2bef40122ffadd9f8ac85a71a02 2026-12-20 Merge pull request #61: test: make Phase 9 unsandboxed harness refusal deterministic
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:tests/test_phase9_correlation_risk.py   [merge: net diff vs first parent]
458aa78e1fe8f3732d551438aba386527ea7a772 2026-12-20 fix: correct cryptographic property probe false positives and document LLM discovery CI steps
    M:docs/llm-discovery.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/xmodule/properties.py, M:tests/test_stage5_xmodule.py
a838459fe0f0c521e058a63b7198c46a8d53d295 2026-12-20 chore: resync report artifacts with 458aa78
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
b806b8a115712ca8b39da1cd79bc9c8a16f3581d 2026-12-20 fix: treat suffixed iv and salt params as caller-supplied nonces
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/xmodule/properties.py, M:tests/test_stage5_xmodule.py
a25f30fa418a1b086f1682ba3cbc09d17cf7fa17 2026-12-20 chore: resync report artifacts with b806b8a
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
b857e465f319e30deb88fb395f9502ee65e098ed 2026-12-20 Merge pull request #62 from vladimirkiyan1256-design/feat/detector-backlog
    M:docs/llm-discovery.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/xmodule/properties.py, M:tests/test_stage5_xmodule.py   [merge: net diff vs first parent]
ff2547d68e4d73a7742ed5e127e41db9634c933e 2026-12-20 feat: language program probes, TypeScript/Kotlin runners and TP/FP benchmark matrix
    M:.github/workflows/crypto-readiness.yml, M:README.md, M:benchmarks/dataset.json, M:benchmarks/report.json, M:benchmarks/report.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/benchmark.py, M:pqreadiness/cli.py, M:pqreadiness/verification/engine.py, M:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/runners.py, M:scripts/run_benchmark.py, M:tests/test_benchmark_dataset.py, M:tests/test_languages.py, M:tests/test_phase7_verification.py, M:tests/test_xmodule_integration.py
d0683505e31e7e0e9c05f5744b736d005221c81b 2026-12-20 chore: resync report artifacts with ff2547d
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
00c2403e2888a7950e8dd2e84a6754811785c920 2026-12-21 feat: cross-ecosystem benchmark matrix, language probe tests and runner hardening
    M:benchmarks/dataset.json, M:benchmarks/report.json, M:benchmarks/report.md, M:docs/MASTER_COMPLETION_AUDIT.md, M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/benchmark.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/languages.py, M:scripts/run_benchmark.py, A:tests/corpus/benchmark-expected.json, A:tests/corpus/benchmark/c/OpenSslSafe.c, A:tests/corpus/benchmark/c/OpenSslWeak.c, A:tests/corpus/benchmark/cpp/MbedtlsSafe.cpp, A:tests/corpus/benchmark/cpp/MbedtlsWeak.cpp, A:tests/corpus/benchmark/cpp/OpenSslSafe.cpp, A:tests/corpus/benchmark/cpp/OpenSslWeak.cpp, A:tests/corpus/benchmark/go/crypto_safe.go, A:tests/corpus/benchmark/go/crypto_weak.go, A:tests/corpus/benchmark/java/JcaSafe.java, A:tests/corpus/benchmark/java/JcaWeak.java, A:tests/corpus/benchmark/javascript/node_safe.js, A:tests/corpus/benchmark/javascript/node_weak.js, A:tests/corpus/benchmark/python/cryptography_safe.py, A:tests/corpus/benchmark/python/cryptography_weak.py, A:tests/corpus/benchmark/python/hashlib_safe.py, A:tests/corpus/benchmark/python/hashlib_weak.py, A:tests/corpus/benchmark/python/pycryptodome_safe.py, A:tests/corpus/benchmark/python/pycryptodome_weak.py, A:tests/corpus/benchmark/rust/crypto_safe.rs, A:tests/corpus/benchmark/rust/crypto_weak.rs, A:tests/corpus/benchmark/typescript/node_safe.ts, A:tests/corpus/benchmark/typescript/node_weak.ts, M:tests/test_benchmark_dataset.py, M:tests/test_languages.py, M:tests/test_phase7_verification.py
cfc86199265220e563a1eeeebd9bb8616a059bb0 2026-12-21 test: fail missing language probe toolchain instead of skipping
    M:tests/test_phase7_verification.py
e16eb253910fb491659bef2143872bf240ee4b20 2026-12-21 fix: unwrap Kotlin reflection errors and repair probe test fixtures
    M:pqreadiness/xmodule/languages.py, M:tests/test_languages.py, M:tests/test_phase7_verification.py
dcb119b7c4d2f59288a70f8efbf07bb9b631c116 2026-12-21 chore: resync report artifacts with e16eb25
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
a78d777823587fd9b52eb54f66006870b25048fb 2026-12-21 fix: correct Java probe fixture string literal
    M:tests/test_phase7_verification.py
1102d96a1b32297361e4d56f10ee48e93b3e5c62 2026-12-21 chore: resync report artifacts with a78d777
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
d9670991103c491f4e1fb8e6093ac02981fe25ed 2026-12-21 feat: structured probe evidence v2 with engine-side property verdicts
    M:docs/architecture-contract.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/harness.py, M:pqreadiness/verification/engine.py, A:pqreadiness/verification/evidence.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/properties.py, M:tests/test_languages.py, M:tests/test_phase7_verification.py, M:tests/test_phase9_correlation_risk.py, M:tests/test_stage5_xmodule.py
daf474573b3bd68db27f7f2e3015b845153a8542 2026-12-21 chore: resync report artifacts with d967099
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
6fdb5fe7d8e5388422850bd2ca19aea70f3896f6 2026-12-21 fix: complete probe evidence v2 migration in sandbox paths and tests
    M:pqreadiness/harness.py, M:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/properties.py, M:tests/test_integration_smoke.py, M:tests/test_phase11_final_integration.py, M:tests/test_phase7_verification.py
060f6a051ca7aa4bddd357ad5c8b82edbea302e9 2026-12-21 chore: resync report artifacts with 6fdb5fe
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
836e17e2b07f39367b8616e86c4b4afe8a3b9021 2026-12-21 fix: bind trusted probe generators at decoration and require signed engine provenance
    A:docs/audit-uncommitted-2026-12-21.md, M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/harness.py, M:pqreadiness/verification/engine.py, M:pqreadiness/verification/evidence.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/integration.py, M:pqreadiness/xmodule/languages.py, M:pqreadiness/xmodule/properties.py, M:scripts/run_benchmark.py, M:tests/test_integration_smoke.py, M:tests/test_phase11_final_integration.py, M:tests/test_phase7_verification.py, M:tests/test_phase9_correlation_risk.py, M:tests/test_stage4_verification.py
50e51d4e302eea9862795e739daddda5fdff03a0 2026-12-21 fix: repair CI verification failures (probe provenance, fuzzing records, language probe fixtures)
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json, M:pqreadiness/verification/__init__.py, M:pqreadiness/verification/engine.py, M:pqreadiness/xmodule/fuzzing.py, M:pqreadiness/xmodule/properties.py, M:tests/test_phase7_verification.py, M:tests/test_stage4_verification.py
86abe5ec2f83ccd9045ec90ce05e9e7beaa7c377 2026-12-21 chore: resync report artifacts with 50e51d4
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
136f9f34fc4ead96002e41cfdd707176da16b573 2026-12-21 fix: read test-assisted records from hypotheses in CLI verify test
    M:tests/test_stage4_verification.py
2e39ffd6e1f9bb9707970fa5b926f77a0712d0ca 2026-12-21 chore: resync report artifacts with 136f9f3
    M:pqreadiness-out/cbom.json, M:pqreadiness-out/report.html, M:pqreadiness-out/report.md, M:pqreadiness-out/report.pdf, M:pqreadiness-out/sarif.json, M:pqreadiness-out/scan.json, M:pqreadiness-out/snapshot.json, M:pqreadiness-out/vex.json
```

</details>

