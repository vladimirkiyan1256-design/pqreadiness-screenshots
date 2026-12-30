# Full diff vs `4e6d37f` and tests diff — addendum (2026-12-27)

Base: `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (HEAD, unchanged; no commit, no push, no Git refs changed).

## Files to review

| File | Files in diff | Size | sha256 |
|---|---|---|---|
| `S2_FULL_DIFF_4e6d37f_WITH_NEW_FILES.diff` | 23: 21 tracked modified + 2 new untracked (`pqreadiness/data/report_history_registry.json`, `tests/test_report_history_registry.py`) | 577077 | `4ac6daf200d19572057cb75079775b38915a1d10e9ece567b703200d2947bc28` |
| `S2_TESTS_DIFF_4e6d37f.diff` | 6 under `tests/`: `conftest.py`, `test_languages.py`, `test_python_supervisor.py`, `test_xmodule_graph.py`, `test_xmodule_integration.py`, `test_report_history_registry.py` | 67354 | `e0b906f486c8f5e1c5cfbd24811eaa7e2db4685984e8bd6748fc0fcb96e5ae70` |
| `S2_FULL_DIFF_HEAD.diff` | earlier tracked-only diff, 21 files — **omits** the untracked registry and `tests/test_report_history_registry.py` | 393416 | `b96571b7b7f05852963ef8da315a8c79cffeb40dc7d945936be717c22ea06e02` |

Both new diffs are `git diff --binary 4e6d37f` (with an intent-to-add temporary index for the two new files) and were verified by applying to a clean `git archive 4e6d37f` tree: `git apply --binary` succeeds and all 23 resulting files match the working tree byte-for-byte (`local==apply` = yes for every file; `FILE_HASHES_2026-12-27.txt`).

## What was actually tested (which bytes)

Instabox clone `<tmp>/pqr-s2-check-20261227-d` = HEAD `4e6d37f` + 12 uploaded files. Their sha256 on the clone now equals the current working tree, including `tests/test_languages.py` `67b445d55de99979ac0536e228704923ac336a1f34a72236c12a5263b726fe61` (the file edited at 16:01, before the clone upload). So the earlier `258 passed` and `20 passed, 238 deselected` runs were on the same code/test/data bytes as the current tree:

- `pqreadiness/harness.py`
- `pqreadiness/verification/evidence.py`
- `pqreadiness/xmodule/graph.py`
- `pqreadiness/xmodule/languages.py`
- `scripts/check_reports.py`
- `tests/conftest.py`
- `tests/test_languages.py`
- `tests/test_python_supervisor.py`
- `tests/test_xmodule_graph.py`
- `tests/test_xmodule_integration.py`
- `tests/test_report_history_registry.py`
- `pqreadiness/data/report_history_registry.json`

The other 11 files of the full diff were at **HEAD** content in the clone (not uploaded): `docs/architecture-contract.md`, `.github/workflows/crypto-readiness.yml`, `.mlai/CONVENTIONS.md`, and the 8 `pqreadiness-out/*` files. Tests do not read them; the clone therefore did not test the local edits to those files.

## Test results rerun on the current working tree (this turn)

- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_languages.py --tb=short` → `207 passed, 51 skipped in 65.87s` (exit 0; bwrap/kotlinc not installed locally, skips are sandbox/kotlin).
- `... tests/test_languages.py -k critical_jvm_error -v` → `9 passed, 11 skipped, 238 deselected in 12.51s` (locally only; the 11 skipped need bwrap/kotlinc).
- `... tests/test_report_history_registry.py tests/test_python_supervisor.py tests/test_xmodule_graph.py tests/test_xmodule_integration.py --tb=short` → `98 passed, 14 skipped in 31.91s` (exit 0).

Instabox (from `TEST_RESULTS.txt`, clone file hashes re-verified this turn):

- `PQR_REQUIRE_BWRAP=1 ... tests/test_languages.py --tb=short` → `258 passed in 189.55s`.
- 4 related suites → `112 passed in 21.69s`.
- `tests/test_languages.py -k critical_jvm_error -v` → `20 passed, 238 deselected in 57.25s`.

## Still open

`check_reports.py` acceptance is unchanged: the registry file exists only untracked, so in a detached worktree of HEAD it is absent (`load_registry_from_rev(root, "HEAD")` raises `CheckError`), and `check_reports.py` exits 1 for that reason only; `registry_problems` returns `[]` (63 records: MIXED 35, MERGE_MIXED 27, REPORT_ONLY_INCOMPLETE 1; active 0, grandfathered 63).
