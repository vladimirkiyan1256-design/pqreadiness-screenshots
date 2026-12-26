# Final verification follow-up — 2026-12-26

This document is a separate follow-up to `FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.md` / `.json`
(published at commit `766a4bc05106114611abaac023fc44ff78f082e3` in
`vladimirkiyan1256-design/pqreadiness-screenshots`). It does not rewrite that historical report.
No source code, tests, PR or Git refs of PQReadiness were changed.

## 1. PQReadiness Git state at capture

- `HEAD`: `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`
- Branch: `feat/stage6-dependency-reporting`
- `git status --short`: see `followup-2026-12-26/git_state.txt` (19 modified tracked files,
  including the regenerated `pqreadiness-out/*` reports; untracked audit/SP1/benchmark paths).

## 2. Current `pqreadiness-out/` artifacts

SHA256 and sizes captured at this state (also in `followup-2026-12-26/pqreadiness_out_sha256.txt`
and `followup-2026-12-26/pqreadiness_out_sizes.txt`):

| File | Bytes | SHA256 |
|---|---:|---|
| `cbom.json` | 30087 | `03bc3c713b60758feabbfe2189c8ca4391a6f7f1d1f4ebf912be73b1add87964` |
| `report.html` | 112120 | `0218fd9587d3ad3bc0da54d39bbcc4c91eb91a7b1d141425a8a1a8166b8a8ba9` |
| `report.md` | 77168 | `4862993aaa4363e2fc86257a6773292abba55704e5502a0c1cbfe0475edd9a2f` |
| `report.pdf` | 115595 | `962763a71f6ab4067859c0a7d9b0e4b90443048307452dab44e7dc3d4ba0e610` |
| `sarif.json` | 46568 | `c9af94f6443b73bacc73658bddb9e355f16f55cf29da21e81f31a364a321fa74` |
| `scan.json` | 163691 | `81e29126034616156544c5aafa3dd780b4018df0aab01b87804773cf94830b79` |
| `snapshot.json` | 8680 | `93e8d42992af2180358108cc7f1118f37c17dea74e7ec1590fe3fa09b02c7866` |
| `vex.json` | 17482 | `d85a47b9cb8bf534d93f235c56580dbf6a1cc89d4089b99034bb055883d972c5` |

## 3. Report checks

- `scripts/check_reports.py --write` was executed earlier in this task and reported
  `отчёты пересобраны: pqreadiness-out`; it regenerated the eight files above.
- An earlier `scripts/check_reports.py` run exited `1` with `6 расхождений` (down from `94`
  before regeneration), all provenance-related (`project_commit` vs expected source revision).
- Fresh `scripts/check_reports.py` capture at 20:03 UTC: exit `1`, `18 расхождений`
  (stdout in `followup-2026-12-26/check_reports.stdout.txt`, stderr empty in
  `check_reports.stderr.txt`, exit code in `check_reports.exit_code.txt`):
  - 6 provenance mismatches: `project_commit` is `4e6d37fa22eb…` (local `HEAD` at regeneration)
    while `expected_source_commit()` resolves `4c1a9bc50cae` for the reports commit `4e6d37f`;
  - 12 content mismatches from the follow-up artifacts added under `examples/`: excluded files
    changed `84 → 90` in `scan.json`, `report.md`, `report.html` and `report.pdf`.
  - The reports gate cannot go green locally without committing regenerated reports; no commit
    was made.

## 4. Tests and visual checks

- Report tests rerun on 2026-12-26 after the report regeneration:
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider
  tests/test_check_reports.py tests/test_report_consistency.py tests/test_report_details.py
  tests/test_phase10_reporting.py` -> `136 passed in 8.21s`, exit `0` (log in
  `followup-2026-12-26/report_tests.log`).
- `pqreadiness-out/report.html` rendered in the browser tool at 390x844 and 1280x900: success,
  no page/console errors. (The managed preview serves `examples/`, whose older copy is not the
  root report file.)
- `pqreadiness-out/report.pdf` (12 pages) rendered to PNG with PyMuPDF at 80 dpi; pages 1-2 were
  visually checked with no clipped text or overlap.

## 5. Cleanup state

- `examples/branch-audit-2026-12-26-placeholder.txt`: absent (not found on disk).
- Port 4173 temporary HTTP server: stopped. `kill 16684` was sent; pid 16684 is now a defunct
  zombie and `ss -ltn` shows nothing listening on `127.0.0.1:4173`.
