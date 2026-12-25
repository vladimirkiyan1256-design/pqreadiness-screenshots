# EXCEPTIONS_AUDIT — documentation exceptions, PR #57 §0a re-check and readiness map for `main`

Date: 2026-12-24. Target: `HEAD` = `origin/feat/stage6-dependency-reporting` = `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (PR #65),
`origin/main` = `49633f8a879384337abcc40682b173998ece16b1`.
Status: read-only analysis. No tracked file was changed, nothing was pushed or merged; this report is a new untracked file.
Probe scripts ran from `/tmp` (not committed).

## 0. Verdict

| Area | Result |
|---|---|
| Docs exceptions (PR #15–17) | No master-spec requirement was lost. `architecture-contract.md` is preserved and expanded; `component-inventory.md` lost its 11-section detail and standalone gap table (gap status either closed or moved); `detector-coverage.md` changed structure and dropped two evidence columns; the one added test was replaced by an equivalent check. |
| PR #57 §0a (8 remarks) | Fixed: #1, #6, #7; #4 fixed for normal findings (residual N1 for duplicate sites). Remains: #2 (finding order), #3 (PDF font not pinned), #5 (`exposure` field). #8 is a process warning that still holds. |
| New residual found here | N1: identical call sites (`<id>-2`) exist in `scan.json`, `sarif.json`, `vex.json` but have no cards in `report.md` / `report.html` / `report.pdf` (41 findings vs 39 cards in the committed `pqreadiness-out/`). |
| Readiness of `main` | PR #65 is conflict-free, CI-green on `4e6d37f` and has no branch-audit blocker; however 3 P1 + 3 P2 open security findings from `SECURITY_AUDIT.md` live in files new to the branch. Merge is a product decision on those P1s, not a technical blocker. |

## 1. Documentation exceptions (branches `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`)

The three heads are not ancestors of `4e6d37f` (content superseded by `2ab31c4`, see `BRANCH_COVERAGE.md`).
Compared the branch versions of the three documents with the versions at `4e6d37f`:

| Document | Old (branch head) | Current at `4e6d37f` | Classification |
|---|---|---|---|
| `docs/component-inventory.md` | `565f54c`, 124 lines: `## Метод проверки`, 11 numbered sections `## 1.` … `## 11.` (per-component code, tests, numbers), `## Пробелы относительно мастер-ТЗ` (6 rows), `## Правило сопровождения` | 57 lines: `## Компоненты и модули` (13 module bullet groups), `## Наблюдения` | Structure condensed; detail per component and the standalone gap table are gone |
| `docs/architecture-contract.md` | `49633f8`-based, 76 lines: `## 2.1. Компоненты → код` (16 rows), `## 2.2. Единая модель находки`, `## 2.3. Разделение оценок` | `## 2.1` (same 16 rows), `## 2.2`, `## 2.3` at lines 10/31/47, plus new `## 2.4. Паспорт ревизии и source_commit()` (72), `## 2.5. Benchmark и семантика coverage` (99), `## 2.6. Достоверность property-проверок` (157) | Preserved and expanded; no loss |
| `docs/detector-coverage.md` | `e16aae2`, 70 lines, baseline `49633f8`: table `Детекторы (реализация в pqreadiness/detect/misuse.py)` with 15 rules and columns `Правило / Дефект / Языки / Основание детекции / Тест`; `## Соответствие новым классам §3.2`; `## Известные ограничения` | 91 lines, baseline `4545921`: `## Правила BUG_KEYS (36)` with columns `Правило / Что находит / Класс §3.2 / §3.3`; `## Соответствие классам §3.2`; `## Известные ограничения` | Rewritten; all 15 old rules are present; `Языки` and `Основание детекции` columns dropped from the doc (still in code/tests) |

Details:

- **component-inventory.** All 6 rows of the old gap table are closed in current code except one: `attack_preconditions` / `references` / `validation` are now in `pqreadiness/finding.py` `FIELDS` (lines 38–60); LLM, research, semantic and risk modules exist; the open item "отдельная модель подтверждённых дефектов / Exposure" survives only as the §2.3 note in `docs/architecture-contract.md:61-62` ("отдельное понятие пока не введено"). The maintenance rule is not completely gone: it survives as one sentence in the intro (update numbers with the scanner code); the explicit section is gone. The numbers are a baseline snapshot (`4545921`: 76 test files, 1209 tests) and are stale against `4e6d37f` (94 `tests/test_*.py`, CI run 51624819215 reports `1820 passed`, 41 findings).
- **detector-coverage and its test.** Branch `docs/section3-detector-coverage` (`e16aae2`) added one test, `test_go_aggregate_verify_asks_for_a_transcript_review` in `tests/test_misuse.py` (5 inserted lines), asserting `"batch-verification" in keys("AggregateVerify(sig, msgs, pks)\n", "go")`. The test name no longer exists; current `tests/test_misuse.py:1286-1287` has `test_go_aggregate_verify_is_flagged_as_batch_verification` with the same input and the same assertion. Equivalent check: yes.

## 2. PR #57 §0a — re-check of the 8 remarks

PR #57 (head `dd799772cd8f828e81c14e497e5a509b686bf650`, branch `docs/master-audit-refresh`, closed unmerged on 2026-12-19) carried `docs/MASTER_COMPLETION_AUDIT.md` §0a with 8 remarks. Status at `4e6d37f`:

| # | Remark (0a) | Status | Evidence at `4e6d37f` |
|---|---|---|---|
| 1 | Duplicate finding ID in SARIF and in the nested §2.2 record | **Fixed** | `pqreadiness/canonical.py:141` `_unique` renumbers `id` and nested `finding.id`; `pqreadiness/sarif.py:24-25` numbers `result.findings` through `unique_ids` with the same order; `scripts/check_reports.py:719` `identity_differences` rejects duplicates and id mismatch; tests `tests/test_identity.py:82,159`, `tests/test_check_reports.py:843` |
| 2 | Order of findings depends on the environment; byte reproducibility (§15.4) not guaranteed | **Remains (partial mitigation)** | `pqreadiness/canonical.py:230` keeps `result.findings` order; `ScanResult.findings` is the stored scan order (`pqreadiness/models.py:245-248`); `_iter_files` walks with unsorted `os.walk` (`pqreadiness/detect/source.py:64-70`). Cards are sorted by severity/id (`pqreadiness/reporting.py:389`, commit `e7788b8`), and `check_reports` compares findings order-insensitively (`tests/test_check_reports.py:603`). So `scan.json`/`sarif.json` finding order still follows filesystem walk order |
| 3 | PDF depends on system font (`Liberation Sans 1.07.4` vs `DejaVu Sans`) | **Remains** | `pqreadiness/pdf/fonts.py:371-376` still probes `FONT_CANDIDATES` (Liberation first, then DejaVu); no `.ttf`/`.otf` is tracked in the repository; `.github/workflows/crypto-readiness.yml` pins no font. `--pdf-font` exists (`README.md:37`). Confirmed earlier on instabox: without Liberation the regenerated PDF words differ from the committed report |
| 4 | No finding IDs in `report.md` / `report.html` / `report.pdf` | **Fixed for normal findings; residual N1 for duplicate sites** | `report.md:176` `### PQ-… — …` (rendered at `pqreadiness/reporting.py:482`); committed artifacts at `4e6d37f`: 41 findings in `scan.json`, 39 unique `PQ-` ids in `report.md`, `report.html` and `report.pdf` text layer. Missing are the two `-2` duplicates (see N1) |
| 5 | No `exposure` field in `Finding`; §3.1 requires a separate score | **Remains (documented gap)** | `pqreadiness/finding.py:38-60` `FIELDS` has no `exposure`; `docs/architecture-contract.md:27,61-62` states a separate exposure metric is not introduced (`risk.py` has only the `remote_exposure` precondition factor) |
| 6 | SARIF built from `result.assets`; records without `legacy_asset` (semantic/xmodule/llm) appear in `scan.json` but not SARIF | **Fixed** | `pqreadiness/sarif.py:24-25` now iterates `result.findings`; `sarif.json` has 41 results = 41 `scan.json` findings; covered by `tests/test_identity.py` (`test_sarif_carries_findings_without_a_legacy_asset`) and `check_reports.identity_differences` |
| 7 | Passport shows SHA before the commit that adds the reports | **Fixed** | `pqreadiness/git.py:72` `source_commit()` (last commit changing anything except the report directory); used in `pqreadiness/cli.py:137-142`; `scripts/check_reports.py:668` `expected_source_commit` checked at `:866`/`:965`; documented in `docs/architecture-contract.md:72-94`; tests `tests/test_phase10_reporting.py:426,437` |
| 8 | GitHub API fills `merge_commit_sha` for unmerged PRs — check `merged` and `merged_at` | **Warning still valid (process)** | PR #57 itself: `/pulls/57` returns `merged: false`, `merged_at: null`, `merge_commit_sha: 7ab97373e458a9c5e94337417ac7fa861693f61f`. Current `docs/MASTER_COMPLETION_AUDIT.md:96-105` is stale (says 43 PRs and `#14` merged in `main`; GitHub now reports 65 PRs and `#14` was merged into the feature branch, see `BLOCKERS.md`) |

## 3. Residual and new findings

- **N1 — duplicate call sites are absent from human-readable reports.** `pqreadiness/reporting.py:254-268` (`_asset_records`) deduplicates by `Finding.id`, which is the shared base fingerprint before `canonical._unique` adds `-2`; card rendering then writes only the first site. Current committed output: `PQ-27703c1ff1cb1e3c-2` (`pqreadiness/verification/evidence.py`) and `PQ-5e75a29d90f62c36-2` (`pqreadiness/xmodule/properties.py`) are in `scan.json`, `sarif.json`, `vex.json`, but `report.md` has 39 cards vs 41 findings and lists only `…:361` of the two `evidence.py` sites. `check_reports.identity_differences` covers only `scan/sarif/vex`, so this passes silently. Severity: low–medium (a real defect location is omitted from the client report). Fix direction: number duplicate cards the same way as `canonical.scan` or render duplicates under their base card.
- **N2 — finding order (from #2).** Non-blocking for the report check; sort findings by `id` in `canonical.scan` before rendering if §15.4 byte equality is to hold.
- **N3 — PDF font (from #3).** Non-blocking while CI uses a runner with Liberation Sans; fragile across machines. Pin a font or add a check to CI.
- **N4 — `exposure` (from #5).** Product gap against §3.1, explicitly documented in the architecture contract.
- **N5 — stale docs.** `docs/MASTER_COMPLETION_AUDIT.md` §3 (43 PRs, `#14` in `main`) and the baseline numbers in `docs/component-inventory.md` / `docs/detector-coverage.md` (`4545921` / `49633f8`) are not at `4e6d37f`.

## 4. Readiness map for `main`

Combines this audit with `BRANCH_AUDIT.md`, `BRANCH_INVENTORY.md`, `BRANCH_COVERAGE.md`, `INTEGRATION_PLAN.md`, `BLOCKERS.md`, `HIDDEN_CHECK_AUDIT.md`, `SECURITY_AUDIT.md` (all in this directory).

| Check | State | Source |
|---|---|---|
| `origin/main` | `49633f8a879384337abcc40682b173998ece16b1` | git |
| PR #65 head | `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`; `open`, `mergeable_state: clean`, 0 merge-tree conflicts, fast-forward of PR #65 only | GitHub API, `INTEGRATION_PLAN.md` |
| CI on `4e6d37f` | Run 51624819215 `completed / success`; step 7 `1820 passed`; step 10 committed reports match the scanner | GitHub Actions |
| Branch coverage | 55 remote heads: 7 in `main`, 43 in PR #65 head, 3 superseded docs branches (this file §1), 1 tree-equal (`integration/proof-merge-v4`); PR #64 close as superseded | `BRANCH_COVERAGE.md`, `INTEGRATION_PLAN.md` |
| Branch audit blockers | B1/B2/B6 fixed; no code blocker | `BLOCKERS.md` |
| Hidden-check audit | 4 changed docstring/test hunks reviewed; no behaviour weakening found | `HIDDEN_CHECK_AUDIT.md` |
| Security (open, files new in branch) | 3 × P1: LLM consent bypass via URL userinfo (`discovery.py`), approved-candidate body modifiable with unchanged hash (`research/gate.py`), sandbox blocks only Python-level process creation (`harness.py`). 3 × P2: untrusted path in LLM prompt, FP/FN constraints in research gate, free-text reviewer identity | `SECURITY_AUDIT.md` |
| Docs exceptions | No lost requirement; structure condensed (see §1) | this file |
| PR #57 §0a | #1/#6/#7 fixed; #4 fixed except N1; #2/#3/#5 remain | this file §2 |

**Recommendation.** PR #65 is technically ready to fast-forward `main`: content review, CI, reports, branch coverage and docs exceptions are all clean. The only decision left is the three P1 security findings: either fix them on the branch before merging, or merge and record them as tracked follow-ups (they are in files that do not exist on `main` today, so merging would put them on `main`). Everything else (N1–N5) is non-blocking. PR #64 should be closed as superseded; deleting the dead branches is optional and destructive.

## 5. Checks run in this task

| Check | Result |
|---|---|
| `tests/test_identity.py` + `tests/test_check_reports.py -k 'identity or finding_order or pdf_word or sarif or identical or walk_order or line_is_added or kept_apart'` | 26 passed, 45 deselected |
| `tests/test_phase10_reporting.py` + `tests/test_report_consistency.py` | 29 passed |
| Committed artifacts at `4e6d37f`: `scan.json` findings / unique ids | 41 / 41 |
| `report.md`, `report.html`, `report.pdf` text layer: unique `PQ-` ids | 39 / 39 / 39 |
| Walk-order probe (`scan_path` + `canonical_scan` on two `/tmp` dirs with different `ls -U` order) | findings emitted in walk order (first file of `ls -U` first) |
| GitHub API `/pulls/57` | `merged: false`, `merged_at: null`, `merge_commit_sha` non-null |
| Git state | `HEAD` `4e6d37f`; only pre-existing modified/untracked files plus this report |
