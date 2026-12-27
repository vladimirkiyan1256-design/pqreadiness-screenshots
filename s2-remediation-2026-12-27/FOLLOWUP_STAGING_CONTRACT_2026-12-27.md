# S2 remediation — follow-up after audit commit 5189b2c (2026-12-27 UTC)

HEAD in `pqreadiness`: `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (unchanged; working tree only).
No commit, push, ref change, S2 commit, R2 generation or `--write`; `pqreadiness-out/*` untouched.
Baseline audit package: `5189b2c69ee0b1544e67180860a076a19806cb3e` in `vladimirkiyan1256-design/pqreadiness-screenshots`.

## 1. Staging contract (review ask 1)

Problem in the audited snapshot: `publish_reports()` kept `staging_dir` in place when the second
`os.replace` raised, but `_stage_and_publish()` called `publish_reports()` inside a `finally` that
removed its `STAGE_PREFIX` holder — so staging was gone by the time the wrapper's caller saw the
exception. Chosen option: (a) make the guarantee hold through the wrapper and test it through
`_stage_and_publish()`.

Changes in `scripts/check_reports.py`:
- `leftover_publication_problems(root, *, ignore=())` (`:1257`) — new `ignore` tuple of paths.
- `publish_reports(..., *, holder=None)` (`:1372`) — `holder` is the active holder created by
  `_stage_and_publish()` for this call; only it is exempt from the leftover scan (`:1390-1391`).
  Docstring now states the wrapper-level guarantee.
- `_stage_and_publish()` (`:1417`) — holder `tempfile.mkdtemp(prefix=STAGE_PREFIX, dir=root)`
  is removed when generation or staging validation raises (`:1444-1447`); it is **kept** when
  `publish_reports()` raises while staging still exists (`:1448-1453`); removed after success
  (`:1454-1455`). If publication succeeded but the backup `shutil.rmtree(backup)` failed,
  `staging` no longer exists and the holder is removed too.
- Call sites unchanged in contract: `migrate_reports()` and the CLI `--write` both go through
  `_stage_and_publish()`.

Root-cause bug found while adding tests: the holder was created under `root` with `STAGE_PREFIX`,
and `publish_reports()`'s leftover scan reported that very holder, so every wrapper publication
raised `CheckError` ("обнаружено незавершённое состояние публикации") before the first rename.
The new success-path test exposed it; `holder` + `ignore` fixes it without weakening the scan:
any other `STAGE_PREFIX`/`BACKUP_PREFIX` directory still fails closed.
(`test_publish_reports_ignores_only_the_active_holder` locks that in.)

New tests in `tests/test_report_history_registry.py` (existing tests not modified):
- `test_stage_and_publish_keeps_temporary_staging_after_publication_error` (`:386`) — second
  rename fails: old report restored, backup gone, one `STAGE_PREFIX` holder left containing
  `report/scan.json`, `leftover_publication_problems()` length 1, next `_stage_and_publish()`
  raises `CheckError` before the generator runs.
- `test_stage_and_publish_keeps_backup_and_staging_when_rollback_fails` (`:428`) — rollback
  rename also fails: `CheckError` names the kept backup and "не удалён", old report stays in
  backup, report dir absent, holder with staging kept, 2 leftover problems, next call blocked.
- `test_stage_and_publish_publishes_and_removes_temporary_holder` (`:470`) — wrapper success
  path: `scan.json` published, old report gone, no `STAGE_PREFIX`/`BACKUP_PREFIX` dirs.
- `test_publish_reports_ignores_only_the_active_holder` (`:488`) — an unrelated `STAGE_PREFIX`
  dir still fails; message names only the unrelated one, never the active holder.

## 2. Tests and checks (all on the final files)

Local cloud workspace (`/vercel/sandbox/repo`, `Linux 4.19.0-gvisor`, no bwrap/kotlinc/tsc):
- `tests/test_report_history_registry.py`: `28 passed in 18.67s`, exit 0.
- Affected 9 suites: `444 passed, 86 skipped in 102.14s`, exit 0 — `LOCAL_AFFECTED_SUITES_STAGING.log`.
- Full suite `-q -rsf --tb=short -p no:cacheprovider`: `1911 passed, 106 skipped in 215.57s`, exit 0 —
  `LOCAL_FULL_PYTEST_RSF.log`.
- `compileall -q pqreadiness tests scripts`: `COMPILEALL_OK`; `git diff --check HEAD`: clean.
- Clean detached worktree of HEAD (`CLEAN_DETACHED_WORKTREE_CHECK.txt`): `registry_problems: []`,
  `check_clean_head: findings=0`, `migration_state: ('NO_S2', None, None)`.
- `scripts/check_reports.py` on the live tree: exit 1, expected — HEAD `4e6d37f` has no
  `pqreadiness/data/report_history_registry.json` until S2 is committed
  (`CHECK_REPORTS_CLI.stdout.txt`, `.stderr.txt`, `.exit_code.txt`).

Instabox `traffic-sim-3` (`/tmp/pqr-s2-check-20261227-d`, HEAD `4e6d37fa22eb…`, synced files
sha256-verified equal to local; bwrap 0.12.0, kernel 6.18.60-instabox, x86_64):
- Targeted rerun `tests/test_check_reports.py tests/test_report_history_registry.py tests/test_p1c_real_bwrap.py`
  with `PQR_REQUIRE_BWRAP=1`: exit 0, `112 passed in 28.28s` — `INSTABOX_TARGETED_RERUN_STAGING.log`.
- Full suite with `PQR_REQUIRE_BWRAP=1`: exit 0, `1990 passed, 27 skipped in 388.62s` —
  `INSTABOX_FULL_PYTEST_STAGING.log`. All 27 skips were one line:
  `SKIPPED [27] tests/test_languages.py:122: toolchain for kotlin is unavailable (compiler/runtime missing or smoke test failed)`.
  kotlinc 2.5.0 is installed; a fresh `_run_smoke("kotlinc")` probe returned True in 4.1s, so this
  was a transient smoke failure during the run, not a missing toolchain.
- Rerun `tests/test_languages.py` on the same files: exit 0, `258 passed in 206.74s`, 0 skipped
  (the 27 kotlin cases and 21 bwrap cases all ran) — `INSTABOX_LANGUAGES_RERUN_STAGING.log`.
- Machine suspended after the run (state `suspended`).

## 3. Local skips (review ask 4)

`LOCAL_SKIPPED_TESTS.txt` lists all 58 `SKIPPED` lines (= 106 test instances) from
`LOCAL_FULL_PYTEST_RSF.log`, grouped by reason and by file:
- 77 instances (3 messages): bubblewrap unavailable — 54 + 22 + 1;
- 29 instances (3 lines): toolchain missing — kotlin 23, csharp 3, typescript 3 (`tests/test_languages.py:122`).
By file: `test_languages.py` 51, `test_p1c_real_bwrap.py` 21, `test_xmodule_integration.py` 14,
`test_phase7_verification.py` 8, `test_phase4_review.py` 4, `test_stage4_verification.py` 3,
`test_stage5_xmodule.py` 2, and 1 each in `test_integration_smoke.py`,
`test_phase11_final_integration.py`, `test_remediation_phase7_8.py`.
Collected total is 2017 both locally (1911 + 106) and on Instabox (1990 + 27; 2017 with the rerun).

## 4. Regenerated diff

- `S2_SOURCE_ONLY_DIFF_4e6d37f.diff` — 17 source/test files vs `4e6d37f`, 0 `pqreadiness-out/` paths,
  0 deletions; `S2_SOURCE_ONLY_NAME_STATUS.txt`, `S2_SOURCE_ONLY_STAT.txt`, `SOURCE_ONLY_PATH_CHECK.txt`.
- `S2_TESTS_ONLY_DIFF_4e6d37f.diff` — 9 test files, includes the 4 new wrapper tests.

## 5. Open / not run

- `scripts/check_reports.py` exits 1 on the live tree because the registry is uncommitted (needs S2
  commit to pass); unit-level registry checks pass in a clean detached worktree.
- Hosted GitHub Actions CI: NOT RUN — push/commit is forbidden by the review.
- aarch64 USER_NOTIF: NOT PROVEN — runtime evidence is x86_64 only.
