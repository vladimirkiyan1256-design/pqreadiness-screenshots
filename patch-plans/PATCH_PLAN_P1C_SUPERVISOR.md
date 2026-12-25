# Patch plan P1-C — kernel-level process-creation block and mandatory fail-closed without bwrap

Status: proposal only. Baseline `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (`feat/stage6-dependency-reporting`, PR #65). No code, test or artifact was changed for this plan.

Review corrections this plan answers:
- prove the **production bwrap configuration** and the **real bwrap runner**, not only a local filter unit test;
- make the **absence of bwrap fail closed** and prove it with tests;
- block **process creation** at the kernel level inside the probe, not only via Python monkeypatches.

## 1. What exists today (read from source at `4e6d37f`)

**Production execution chain** (`pqreadiness/harness.py`):
1. `_execute_probe` (`:661-770`): resolves `shutil.which(SANDBOX)` (`:672`, `SANDBOX = "bwrap"`) and checks `available()` (`:673`). If missing, returns `Run(isolated=False, sandbox="", unsupported=_UNAVAILABLE, ...)` (`:674-678`, `_UNAVAILABLE` `:563-564`) and **never writes or runs the probe**. Otherwise writes `probe.py = PREAMBLE + "\n" + script` (`:683`), `_pqr_supervisor.py` (`:684`), `_pqr_launch.py` (`:685`), builds bwrap with `--die-with-parent --new-session --clearenv --dev /dev --proc /proc --tmpfs /tmp` (`:702-706`), ro-binds runtime and root (`:707-711`), `--bind workdir --chdir workdir --unshare-net --unshare-pid --unshare-ipc --unshare-uts` (`:712-716`), env (`:717-718`), then:
   `bwrap -- python -s -B _pqr_launch.py --pqr-relay python -s -B _pqr_supervisor.py python -s -B probe.py` (`:719-724`).
   Success sets `isolated=True, sandbox=bwrap` (`:736-737`).
2. Launcher (`_LAUNCHER`, `:1005-1169`): `--pqr-relay` runs `_relay` (`:1103`): `_harden()` sets `PR_SET_DUMPABLE=0` (`:1073-1079`), creates pipe, `Popen([sys.executable, "-s", "-B", helper, "--pqr-exec", *argv], pass_fds=(write_fd,))` (`:1108-1111`). The `--pqr-exec` child runs `_exec_worker` (`:1081-1101`): `_apply_limits()`, dup fds, `os.closerange(4, 65536)`, `os.execvp(argv[1], argv[1:])` (`:1099`). Direct mode (no flag, used by build phases) is `_apply_limits(); os.execvp(argv[1], argv[1:])` (`:1166-1168`).
3. Supervisor (`_SUPERVISOR`, `:778-1169`): makes itself non-dumpable, then `subprocess.Popen([argv[1]] + argv[2:], ..., preexec_fn=_install_child_filter)` (`:963-967`) starts `python -s -B probe.py`. `_install_child_filter` (`:805-855`) installs a seccomp-BPF filter in the child before that exec: default `ALLOW` (`:785`), `DENY = EPERM` (`:784`), deny-list `BLOCKED` (`:786-789`: x86_64 `62,101,129,200,234,297,310,311,424`; aarch64 similar), `PRLIMIT64` argument filter (`:790`) so the child can only lower its own CPU limit, architecture gate `ARCH` (`:791`) that fails closed on unknown arch (`:811`). Because it runs in `preexec_fn` before the worker `execve`, **execve cannot be denied there** — the worker's own exec must pass.
4. `PREAMBLE` (`:86-...`): plain-Python blocks only — replaces `socket.*` with `_blocked` (`:124-133`), `subprocess.Popen`, `os.system`, `os.popen` (`:134-136`) and `os.fork`, `forkpty`, `posix_spawn*`, `execv*`, `spawnv*` (`:137-140`) with `_process_blocked` (`:121-122`). Bypassable with `ctypes` (`libc.fork`, raw `syscall(57)`, `os.posix_spawn` through `ctypes`, `execve` via `ctypes`).
5. `_execute_program` (`:1227-...`): same bwrap fail-closed check at `:1254-1261`; build phases run `_pqr_launch.py <argv>` (no relay flag, needs fork/exec for compilers) and run phases run `_pqr_launch.py --pqr-relay <argv>` (`:1336-1340`), with `nproc = 128` for run phase (`:1306`) and otherwise launcher limits. No seccomp filter exists on this path at all.
6. Refusals above the harness: `verification/engine.py:472` (`if not harness.available()` -> unsupported), `pqreadiness/cli.py:890` (verify refuses `--test-assisted` when unavailable), and the public `harness.run` / `harness.run_program` (`:1460`, `:1477`) seal provenance only when `isolated` is true.
7. CI already enforces the sandbox: `.github/workflows/crypto-readiness.yml:60` "Install bubblewrap sandbox and language toolchains" and `:82` `assert harness.available(), "bubblewrap sandbox unavailable in CI"`.

**The gap reproduced at `4e6d37f`:** running the supervisor directly (`tests/test_python_supervisor.py::_run_supervised`, `:22-38`, no bwrap) with a probe using `ctypes` shows `fork`/`clone` and `execve` succeed under the current filter — the signal/ptrace deny-list does not block process creation, and `PREAMBLE` is Python-only. Inside production bwrap the new process is still confined by the namespaces, but the probe can spawn processes at will up to `RLIMIT_NPROC=64` and exec arbitrary binaries visible in the bwrap root binds, which the harness contract ("probes cannot spawn helpers", `:115-122`) says it must not.

## 2. Decisions

- **D1 Two filter layers, one BPF builder.**
  - *Supervisor preexec filter* (existing `_install_child_filter`): add process creation to the deny list: on x86_64 deny `fork` (57), `vfork` (58), `clone` (56) unless `flags & CLONE_THREAD (0x10000)`, `clone3` (435) with `SECCOMP_RET_ERRNO | ENOSYS (38)` so glibc falls back to `clone`; on aarch64 deny `clone` (220) unless `flags & CLONE_THREAD`, `clone3` (435) with ENOSYS (no `fork`/`vfork` syscalls exist there). Keep existing `BLOCKED`, `PRLIMIT64`, `ARCH` checks. `execve` stays allowed here (needed for the worker exec).
  - *In-process filter installed by trusted `PREAMBLE`*: placed immediately after the fd bootstrap and before any user script code (`:141` boundary), using `prctl(PR_SET_NO_NEW_PRIVS, 1)` (already inherited, idempotent) and `seccomp(SECCOMP_SET_MODE_FILTER)` via `ctypes`. Denies the same process-creation set **plus** `execve` (59 x86_64 / 221 aarch64) and `execveat` (322 x86_64 / 281 aarch64). Filters stack; this is the layer that stops `execve` because the preexec filter could not. Fail-closed: unknown architecture or any failure raises from `PREAMBLE` before the probe body runs, so the run ends as an error envelope, never `confirmed`.
  - *Launcher filter for `_execute_program` run phase*: `_exec_worker` installs the process-creation filter (allow `CLONE_THREAD`, `clone3` ENOSYS, deny `fork`/`vfork`/process `clone`, deny `execveat`, **allow** `execve` for the target's own initial exec) only when an explicit new launcher flag (`--pqr-confine`) is present. `_execute_program` adds it for `phase != "build"` only (`:1337-1338`). It must not be unconditional: in probe mode `_exec_worker` also starts the supervisor, which needs `fork`/`exec`.
- **D2 Threads stay allowed** via `CLONE_THREAD` because runtimes (Go, JVM, Python `threading`) create threads with it; threads are counted against `RLIMIT_NPROC` on Linux, so the existing `RLIMIT_NPROC` bound still applies. Process-creating clone (no `CLONE_THREAD`) is denied.
- **D3 Residuals, stated explicitly**: (a) `_execute_program` run-phase binary may call `execve` to replace itself (one process, same sandbox) because its initial exec shares the syscall — it cannot fork, so it cannot grow the process tree; (b) `tests/test_python_supervisor.py::_run_supervised(..., preamble=False)` is a test-only mode without the in-process filter; production probes always include `PREAMBLE` (`harness.py:683`); (c) build phases are intentionally unfiltered (compilers need fork/exec) and stay under bwrap + `nproc=128`.
- **D4 Fail-closed stays at the production boundary and gets regression tests**: no probe is written or run when `shutil.which("bwrap")` is missing or `available()` is false; no fallback path executes without bwrap; `run_program` behaves the same.
- **D5 One BPF source.** The current filter lives inside the `_SUPERVISOR` script string (`:786-855`). Extract the builder into a module-level source string (for example `_SECCOMP_SOURCE`) and interpolate it into `_SUPERVISOR`, `_LAUNCHER` and `PREAMBLE`, so syscall tables and arch gates cannot diverge. Changing `PREAMBLE` changes `probe_sha256` (computed at `:670`); no committed report embeds probe hashes (confirm with `check_reports.py`), so artifacts are unaffected unless regeneration says otherwise.

## 3. Files and functions

| File | Change |
|---|---|
| `pqreadiness/harness.py` | Module-level `_SECCOMP_SOURCE`: tables for x86_64/aarch64 (`fork/vfork/clone/clone3/execve/execveat` numbers, `CLONE_THREAD` mask, `ENOSYS`), BPF program builder with argument filter for `clone` flags (`args[0]` low word at offset 16), arch gate (reject x32 and unknown arch), installers `install_process_filter(deny_exec: bool)`; interpolate into `_SUPERVISOR` (existing `_install_child_filter` calls it with `deny_exec=False`), into `_LAUNCHER` (`_exec_worker` with `--pqr-confine`, `deny_exec=False`, before `os.execvp` `:1099`), and into `PREAMBLE` (first executable statement after the fd setup, `deny_exec=True`). Add flag parsing for `--pqr-confine` in `_LAUNCHER` dispatch (`:1160-1168`) and pass it from `_execute_program` run phase (`:1337-1338`). No change to the fail-closed branches themselves (`_execute_probe` `:672-678`, `_execute_program` `:1254-1261`, `available()` `:558-560`, `_probe_sandbox` `:524-556`); they are the anchors pinned with tests. Update module docstring (`:1-85`) and the `ProcessBlocked` contract text (`:115-122`). |
| `tests/test_python_supervisor.py` | New filter/adversarial tests; update the two fork-dependent tests (section 6). |
| `tests/test_phase7_verification.py` | Add fail-closed regression tests for `run`, `run_program`, `available()`, engine `unsupported` (extend around existing `unsupported` assertions at `:329` and `:404`). |
| `docs/architecture-contract.md` (security/harness section, if it describes the supervisor) | State the kernel-level process block, the two filter layers and the D3 residuals. |
| `.github/workflows/crypto-readiness.yml` | No new step: `:60` / `:82` already require bwrap in CI. Verify the integration test runs (not skipped) there; optionally run `pytest -q tests/test_python_supervisor.py tests/test_phase7_verification.py` right after the sandbox step. |

## 4. Algorithm — BPF details (so the implementation is not guesswork)

- `seccomp_data` layout: `nr` offset 0, `arch` offset 4, `instruction_pointer` 8, `args[0]` low word offset 16 (little-endian on both target arches).
- Program per syscall number:
  - arch check first (`arch == ARCH[machine]`, else `DENY`), `PR_SET_NO_NEW_PRIVS` before `seccomp()`.
  - deny-list numbers -> `RET_ERRNO(EPERM)`.
  - `clone` -> load `args[0]` low 32 bits, `AND 0x00010000`, `JEQ 0 -> RET_ERRNO(EPERM)`, else fall through to `ALLOW` (this is the same argument-filter style already used for `prlimit64` at `:823-851`).
  - `clone3` -> `RET_ERRNO(ENOSYS)` (38), never EPERM, so glibc/musl thread creation falls back to `clone` and hits the `CLONE_THREAD` allowance.
  - `execve`/`execveat` included only when `deny_exec=True`.
- Architectural fail-closed: `machine` not in tables -> raise `OSError("unsupported architecture for ... filter")`; the supervisor already treats a preexec failure as a launch failure and never starts the worker (existing test `tests/test_python_supervisor.py:134`). The `PREAMBLE` installer raises before the probe body, producing an error outcome.
- A process that already has a seccomp filter and `NO_NEW_PRIVS` may stack another filter (allowed since Linux 4.14 and earlier for filters without `SECCOMP_FILTER_FLAG_TSYNC`); the effective policy is the most restrictive of all stacked filters. Test this directly on the CI kernels.

## 5. Production-bwrap proof (review correction)

A unit test of the BPF table is not enough; the plan delivers three levels of evidence:

1. **Filter unit tests** (no bwrap): inspect the generated BPF instructions for x86_64 and aarch64 with a fake platform, clone flags allowed/denied, clone3 -> ENOSYS, execve present only when `deny_exec`, unsupported arch raises.
2. **Direct supervisor adversarial tests** via `_run_supervised(..., preamble=True)`: probes that use `ctypes.CDLL(None).fork()`, `ctypes` raw `syscall(57)`, `ctypes` `execve("/bin/true", ...)`, `os.posix_spawn` imported through `ctypes`, and `socket` to detect anything — each must fail with `OSError` errno `EPERM` (or ENOSYS for clone3 fallback) and must not create a marker file (`tmp_path / "marker"` absent). Also `threading.Thread(...).start()` must still succeed (CLONE_THREAD allowed) so the allowance is proven, not assumed.
3. **Real bwrap runner tests** (skipped only when `harness.available()` is false; **CI runs them because `crypto-readiness.yml:82` asserts `harness.available()`**):
   - `test_real_bwrap_probe_blocks_process_creation_and_exec`: `harness.run` (or `_execute_probe` directly) with a minimal probe script containing `ctypes` fork/exec attempts and a `threading` smoke check; assert `run.isolated is True`, `run.sandbox == "bwrap"`, `run.unsupported == ""`, the error/`EPERM` observed in probe output, marker absent, and a thread started successfully.
   - `test_real_bwrap_probe_blocks_ctypes_exec_without_fork`: `ctypes` `execve` on the already-running worker directly -> `EPERM` (proves the `PREAMBLE` filter, not just the preexec filter).
   - `test_real_bwrap_run_program_blocks_fork_but_allows_threads`: `harness.run_program` with a tiny C program that tries `fork()` (must fail `EPERM`) and `pthread_create` or a Go binary is too heavy for tests; use a C program compiled in the test only if `cc` exists, otherwise a prebuilt fixture is not needed: a Python-source program is not `run_program`'s target — decide during implementation to use a small C file compiled by the existing toolchain step; assert fork fails and thread creation succeeds. If `cc` is unavailable, mark this single test `skipif(not shutil.which("cc"))` and note it; CI installs toolchains and runs it.
   - The bwrap command itself is asserted in an existing/new test (bwrap flags `--unshare-net --unshare-pid --unshare-ipc --unshare-uts --die-with-parent` present, probe path is a file in masked tmpdir, env has `PQR_TEST_LIMITS`), so "production bwrap config" is pinned by assertion, not only by reading code.

## 6. Fail-closed tests and test updates

New in `tests/test_phase7_verification.py`:
- `test_probe_refused_when_bwrap_binary_missing`: monkeypatch `shutil.which` to return `None`; call `execute_probe` with a script that writes `tmp_path/marker`; assert returned `Run.isolated is False`, `unsupported` contains "bwrap" ("изолированный harness недоступен"), `probe_sha256` still set, `tmp_path/marker` absent, and no `bwrap`/`python` subprocess was started (monkeypatch `harness._collect_process` to raise if called).
- `test_probe_refused_when_sandbox_probe_fails`: bwrap present (`which` returns path) but `_probe_sandbox` false (monkeypatch `harness._probe_sandbox` / reset `_SANDBOX_AVAILABLE`); same assertions.
- `test_program_refused_without_bwrap`: same for `execute_program` / `harness.run_program`; build/run commands not started, marker absent.
- `test_engine_outcome_unsupported_without_bwrap`: verification engine returns `outcome == "unsupported"` and never calls the harness run (existing `:329`, `:404` extended).
- `test_cli_verify_refuses_test_assisted_without_bwrap`: `cli.py:890` path exits non-zero with the refusal message and runs nothing.
- `test_no_unisolated_execution_path`: assert `harness.run`/`run_program` wrappers (`:1460`, `:1477`) return `isolated=False` results for missing bwrap and that provenance verification rejects a `Run` with `isolated=False` as confirmed (existing provenance tests cover the verifier side; add if absent).

Updates to existing tests that currently rely on fork succeeding:
- `tests/test_python_supervisor.py::test_child_forked_grandchild_also_gets_no_fd3` (`:643-661`): with the process filter, `os.fork()` in the worker fails `EPERM`; the grandchild can no longer exist. Rewrite to assert the fork itself fails with `EPERM` (and keep the fd-3 non-inheritance property tested where a process is legitimately started by the supervisor, i.e. worker never sees fd 3 — existing tests at `:48-133` cover that). Explain in the test docstring that the grandchild path is now impossible by construction.
- `tests/test_python_supervisor.py::test_child_cannot_signal_kill_or_stop_supervisor` (`:721-748`): today it prints `fork SIGNAL_ERR 1` from the forked grandchild whose `os.kill` is denied; after the fix the `ctypes` fork fails first. Change the expectation to the fork's `EPERM`/errno 1 and keep the supervisor-kill assertion via the worker's direct `os.kill(parent)` (already covered by the existing assertion path).
- Any other test using `os.fork`/`ctypes fork` — grep `tests/` for `fork(` before editing, and do not weaken signal/ptrace/fd assertions.

## 7. Side effects and compatibility

- Probes that legitimately used `threading` continue to work (CLONE_THREAD allowed); probes that spawned processes were already documented as forbidden by `PREAMBLE`; now the kernel enforces it.
- `probe_sha256` changes for every probe because `PREAMBLE` changes; if any fixture pins a probe hash, update it. `Run` dataclass and the output schema do not change.
- Slightly larger probe startup (one extra `seccomp` syscall); no measurable timing impact expected; `test_python_supervisor.py` timing tests (if any) should be re-run.
- `_execute_program` gains a new internal launcher flag `--pqr-confine`; no CLI change, no new public function.
- Since `pqreadiness/harness.py` is scanner code, CONVENTIONS require `python scripts/check_reports.py --write` followed by `python scripts/check_reports.py` after the change; if the eight artifacts change, commit them together; if unchanged, note it.
- No effect on the report card numbering (N1 is a separate plan).

## 8. CI and acceptance criteria

For the implementation commit (after approval to commit/push):

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_python_supervisor.py tests/test_phase7_verification.py` — all pass; on a machine without bwrap the bwrap integration tests skip locally, and the direct-supervisor and fail-closed tests must still pass.
2. Production proof on a bwrap-enabled machine (instabox.sh or CI): `.venv/bin/python -c "from pqreadiness import harness; assert harness.available(); print('bwrap OK')"` then run the same pytest command and confirm **0 skips** for the bwrap-marked tests (`-rs` output lists no `bwrap`/`cc` skips).
3. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
4. Reports: `.venv/bin/python scripts/check_reports.py` exits 0 (after `--write` if required).
5. GitHub Actions `Crypto readiness` on the pushed SHA: steps 5 "Install bubblewrap sandbox and language toolchains" (now faster than the 63-minute run 51624819215 observed on `4e6d37f`), "Require a working bubblewrap sandbox and all toolchains" (`crypto-readiness.yml:82`), "Run the test suite" (no skipped bwrap tests), "Committed reports match the scanner" — all green.
6. Acceptance evidence for P1-C: (a) filter unit tests; (b) direct `_run_supervised(preamble=True)` adversarial tests showing `EPERM`/`ENOSYS` and no marker; (c) real bwrap probe and `run_program` tests showing `isolated=True`, `sandbox=bwrap`, fork blocked, thread allowed; (d) fail-closed tests for missing bwrap and failing sandbox probe covering probe, program, engine and CLI; (e) D3 residuals documented.

## 9. Open choices for you

- O1: `clone3` returns `ENOSYS` (glibc fallback, recommended) rather than `EPERM`.
- O2: Allow `CLONE_THREAD` inside probes (recommended; needed for runtimes) vs deny all clone (breaks threading).
- O3: Whether the `run_program` `--pqr-confine` layer is part of P1-C now (recommended, included above) or only the probe supervisor with `run_program` left as documented bwrap-only containment.
