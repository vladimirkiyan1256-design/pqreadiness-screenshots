# Read-only verification package (2026-12-27 UTC)

Scope: PQReadiness repository, `HEAD = 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`, working tree as-is.
No repository file, test, report or Git ref was changed; `--write` and `--migrate` were not run.

## Package contents

- `FOUR_FILES_DIFF_HEAD.diff` — full `git diff HEAD` for the four requested files (3016 lines, 128094 bytes, sha256 `c0eb03a7...`):
  `pqreadiness/harness.py`, `pqreadiness/xmodule/languages.py`, `tests/test_languages.py`, `tests/test_xmodule_integration.py`.
- `TESTS_FULL_DIFF_HEAD.diff` — full `git diff HEAD` (not stats) for every modified test file (1118 lines, 47474 bytes, sha256 `325c0ae8...`):
  `tests/conftest.py`, `tests/test_languages.py`, `tests/test_python_supervisor.py`, `tests/test_xmodule_graph.py`, `tests/test_xmodule_integration.py`.
  New untracked test files have no diff; their hashes are in `SHA256SUMS.txt`.
- `GIT_STATUS_SHORT.txt` — raw `git status --short` (37 entries).
- `GIT_STATUS_SHORT_ANNOTATED.txt` — the same 37 entries with one-line explanations.
- `CHECK_REPORTS_CLI.txt` — real output of `python scripts/check_reports.py` (exit 1).
- `REGISTRY_AND_MIGRATION_CHECKS.txt` — registry completeness and S2->R2 migration state.
- `P1C_EVIDENCE.txt` — proof that the P1-C suite ran real bwrap/USER_NOTIF paths, not stubs.
- `LOCAL_TESTS.txt` — local pytest runs, real output and exit codes.
- `SHA256SUMS.txt` — sha256 of source files and package files.

## 1. Four-file diff vs HEAD

| File | + / - | Current lines | sha256 (prefix) |
|---|---|---|---|
| `pqreadiness/harness.py` | +1304 / -118 | 2682 | `382586aa785b1fe8` |
| `pqreadiness/xmodule/languages.py` | +204 / -36 | 2731 | `408e1bb573be0dc4` |
| `tests/test_languages.py` | +682 / -1 | 2087 | `f2339b6d408705b9` |
| `tests/test_xmodule_integration.py` | +24 / -7 | 742 | `168bceff7ffea3ad` |

Full diff: `FOUR_FILES_DIFF_HEAD.diff` (sha256 `c0eb03a769550a88...`).

## 2. Test diffs (full, not stats)

Full: `TESTS_FULL_DIFF_HEAD.diff` (sha256 `325c0ae8d2aa2f7e...`).

- `tests/test_languages.py`: exactly one removed line in the whole diff —
  `assert program["commands"][0]["memory_mb"] == 1024` -> `... == 2048`; new assertion
  `assert js_run == [2048]` added. Constant `_NODE_RUN_MEMORY_MB = 2048` in
  `pqreadiness/xmodule/languages.py:1027`. No other condition or limit was removed.
- `tests/test_xmodule_integration.py`: no assertion was removed or relaxed. Changes are
  renames plus added assertions:
  `record["observations_trusted"] is False`,
  `record["observations_integrity"] == "untrusted-worker"`,
  `finding(asset)["verification_status"] == verify.MANUAL`,
  `finding(asset)["verification_status"] != verify.CONFIRMED`.
  The boundary between failed execution and untrusted observations is strengthened, not weakened
  (producer fields: `pqreadiness/xmodule/integration.py:442-443`).
  Renamed: `test_a_static_iv_is_reproduced_by_running_the_function` ->
  `test_a_static_iv_produces_an_advisory_reproduced_observation`;
  `test_a_fresh_iv_is_not_reproduced_and_...` -> `test_a_fresh_iv_is_advisory_not_reproduced_and_never_leaks_into_the_record`.
  These tests are `requires_sandbox` (skipped on this host, which has no bwrap). On Instabox with
  real bwrap and current hashes: `69 passed in 13.28s`, exit 0 (`tests/test_xmodule_integration.py tests/test_xmodule_graph.py`).
- `tests/test_python_supervisor.py`, `tests/conftest.py`, `tests/test_xmodule_graph.py`: P1-C supervisor/relay tests,
  `require_bwrap` fixture with `PQR_REQUIRE_BWRAP=1` fail-not-skip, single-file-root test.

## 3. Docstring accuracy in `pqreadiness/xmodule/languages.py`

Confirmed accurate for the JVM fatal-error path:
- Java/Kotlin `observe()` catches only `Exception`; `VirtualMachineError`, `ThreadDeath`, `LinkageError`
  propagate out of `observe()` (`languages.py:700`, `1148-1150`).
- `rethrowFatal()` rethrows exactly those three families (`languages.py:797-801`, `1261-1267`);
  the drivers rethrow them from `catch (Throwable)` / `catch (exc: Throwable)`, so `write()` is never
  reached, no payload frame is produced, the process exits non-zero, and the supervisor records
  `untrusted child exited with code N` (`harness.py:1530-1532`), giving `Run.outcome == "error"`
  (`harness.py:831-832`). Tests assert no `PAYLOAD_PREFIX` in stdout and the error class in stderr.
- Duplicate-name claims match the code: `seenNames.add(name)` happens before render/hash in both
  Java (`languages.py:693`) and Kotlin (`1144`), `reset()` clears `seenNames` (`661`, `713`), and a
  repeated name is excluded from `observations` and recorded as `duplicate-observation`
  (`languages.py:766`, `1216`). `evidence.assess` rejects a missing protocol (`evidence.py:314`).

Two statements in the new docstring are broader than the code (lines 27-31):
1. "Any probe error recorded after an observation makes the outcome `error` and withdraws the whole probe
   (its previous observations are untrusted)." This holds only for Java and Kotlin
   (`languages.py:736`, `1189`). Go (`578`), JS (`970`), Rust (`1547`), C (`1827`) and C# (`2474`)
   keep `outcome = "ok"`/evidence when the target was reached and a later call threw; those probes
   fail assessment later for the missing mandatory observation, not by turning the outcome to `error`.
   Suggested wording: "In Java and Kotlin, any probe error recorded after an observation ...".
2. "JVM `Error`s (`VirtualMachineError`, `ThreadDeath`, `LinkageError` and other failures outside `Exception`) ..."
   — only those three families are rethrown (`languages.py:797-801`, `1261-1267`). Other `Error`s outside
   `Exception` (for example `AssertionError`) are caught by the driver's `catch (Throwable)` and become
   a normal probe error payload (outcome `error`), not a non-zero exit with no payload. Drop
   "and other failures outside `Exception`" or add a catch-all `Error` branch.

## 4. Comment in `pqreadiness/harness.py` (lines 80-96) vs three paths

Verified accurate:
- Probe path: `_execute_probe` runs supervisor `--pqr-confined-relay`, which runs
  `TRUSTED_LAUNCHER --pqr-relay --pqr-confine python probe.py` (`harness.py:1329-1330`), reads the
  relay's frame from its stdout and re-emits it on the supervisor's stdout (`harness.py:1495-1538`).
  The probe receives fd 3 via `dup2(0, 3)` in `_exec_worker_notif` (`harness.py:1703`).
- Run path: `_execute_program` adds `RELAY_FLAG, CONFINE_FLAG` only for `phase != "build"`
  (`harness.py:2514-2522`); same confirmed single-CONTINUE then deny-all logic
  (`_handle_notification`, `harness.py:507-549`, state `DENY_ALL` sends `-EPERM`).
- Build path: the same read-only trusted mount is bound, launcher runs without relay/seccomp flags
  (compiler may fork/exec build tools).
- `supervisor` field is popped from child payloads before re-envelope (`harness.py:1537`, `1598`);
  the untrusted child does not receive the supervisor's protocol descriptor (Popen `close_fds=True`,
  no `pass_fds` in `_main_confined_relay`). Trusted files live in a separate temp dir ro-bound at
  `TRUSTED_MOUNT`; workdir holds only probe/generated files.
No discrepancy found in this comment.

## 5. Git status

Raw list: `GIT_STATUS_SHORT.txt` (37 entries: 21 modified, 16 untracked).
Annotated: `GIT_STATUS_SHORT_ANNOTATED.txt`.

## 6. Registry completeness and S2 -> R2 state (read-only)

- `scripts/check_reports.py` (default mode, exit 1): the clean-HEAD check fails with one discrepancy —
  `pqreadiness/data/report_history_registry.json` exists on disk but is not in HEAD `4e6d37f`.
- Registry working-tree file: schema 1, tip `4e6d37f`, 63 records (35 MIXED, 27 MERGE_MIXED,
  1 REPORT_ONLY_INCOMPLETE; 3 active), `registry_problems(..., expected_tip=T) == []`.
- Active chain: 3 active violations — `4e6d37f...` (MIXED), `4c1a9bc50cae...` (MIXED),
  `564d41af133d...` (MIXED); migration window parent `7159caf3be497365efe31ad2d9406fc38ad55dc9`.
- Dirty source: 4 files; dirty reports: 8 files; origin problems: none; publication leftovers: none.
- `migration_state(root, APPROVED_TIP)` -> `('NO_S2', None, None)`; `migration_commits(...)` -> `[]`.
  S2 does not exist, so S2 -> R2 conditions are not yet satisfiable; `--migrate` refuses, `--write`
  is blocked by the active chain and dirty state.
Details and output: `REGISTRY_AND_MIGRATION_CHECKS.txt`.
Tests: `tests/test_report_history_registry.py tests/test_check_reports.py` -> 75 passed in 12.08s (rerun 13.62s), exit 0.

## 7. P1-C real bwrap / USER_NOTIF confirmation

See `P1C_EVIDENCE.txt`. Summary: local host has no bwrap (local P1-C 3-file suite: 88 passed).
Instabox run (previous turn, same file hashes as now, `PQR_REQUIRE_BWRAP=1`):
`106 passed in 22.30s` exit 0 = 88 local + 18 real-bwrap tests, 0 skipped. The 18 tests in
`tests/test_p1c_real_bwrap.py` have no mocks/stubs/skips and assert real kernel behaviour
(second exec EPERM, pthread exec denied, seccomp status 2, mount immutability, relay death ENOSYS).
Instabox this turn on current hashes: `69 passed in 13.28s` for xmodule integration/graph.

## Local checks run this turn

- `pytest -q tests/test_report_history_registry.py tests/test_check_reports.py` -> 75 passed (exit 0)
- `pytest -q tests/test_xmodule_integration.py tests/test_xmodule_graph.py` -> 55 passed, 14 skipped (no bwrap locally) (exit 0)
- `pytest -q tests/test_languages.py -k 'jvm_error or render_exception or registered_before_render or duplicate'` -> 22 passed, 19 skipped, 213 deselected (exit 0)
- `pytest -q tests/test_p1c_process_isolation.py tests/test_p1c_notif.py tests/test_python_supervisor.py` -> 88 passed (exit 0)
- `python scripts/check_reports.py` -> exit 1 (registry missing in HEAD)
- Instabox `tests/test_xmodule_integration.py tests/test_xmodule_graph.py` with real bwrap -> 69 passed (exit 0)
