# Patch plan P1-C — kernel-level process-creation block and mandatory fail-closed without bwrap

Status: revised plan (review resolutions of 2026-12-25 and follow-up review clarifications of 2026-12-25 applied). Not implemented; no source, test or artifact changed. Base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

## 1. Goal

1. A probe (and a confined program) cannot create processes or threads except threads: `fork`, `vfork`, process-creating `clone`, `clone3` (answered `ENOSYS` so runtimes fall back to `clone`) and `execveat` are refused by a kernel seccomp-BPF filter; `execve` is refused in probes; only `CLONE_THREAD` clones are allowed and still bounded by `RLIMIT_NPROC`.
2. The in-process filter is installed in `PREAMBLE` before any user script code, with the **single-threaded-install guarantee enforced by TSYNC**, and is fail-closed.
3. The `run_program` run phase is included (layer `--pqr-confine`).
4. The absence of bwrap fails closed and is pinned with tests.

## 2. What exists today (read from source at `4e6d37f`)

- `_execute_probe` (`pqreadiness/harness.py:661-770`) checks `shutil.which(SANDBOX)` / `available()` (`:672-673`); missing bwrap returns `Run(isolated=False, unsupported=_UNAVAILABLE)` without writing or running the probe (`:674-678`). `PREAMBLE + "\n" + script` is written at `:683`; bwrap gets `--unshare-net --unshare-pid --unshare-ipc --unshare-uts` (`:712-716`); the chain is `_pqr_launch.py --pqr-relay _pqr_supervisor.py probe.py` (`:719-724`).
- Launcher `_LAUNCHER` (`:1005-1169`): `--pqr-relay` runs `_relay` (`:1103`) → `_exec_worker` (`:1081-1101`) with `os.execvp` (`:1099`); direct mode `_apply_limits(); os.execvp(...)` (`:1166-1168`). No seccomp filter on either path.
- Supervisor `_SUPERVISOR` (`:778-1169`): `preexec_fn=_install_child_filter` (`:963-967`); `_install_child_filter` (`:805-855`) allows everything by default (`:785`), denies a list of syscalls (`:786-789`), gates the architecture (`:791`, fail-closed), and uses `prctl(PR_SET_SECCOMP, ...)` — per-thread only, no `TSYNC`. It denies no process-creation syscall, and `execve` cannot be denied there because the worker still has to exec.
- `PREAMBLE` (`:86-141`): Python-level blocks only (socket, subprocess, os.fork, exec/spawn) bypassable via `ctypes` (`libc.fork`, raw `syscall(57)`, `execve`).
- `_execute_program` (`:1227-...`): same fail-closed check (`:1254-1261`); build phases run `_pqr_launch.py <argv>`, run phases `_pqr_launch.py --pqr-relay <argv>` (`:1336-1340`), no filter at all.
- Refusals: `verification/engine.py:472`, `cli.py:890`; `harness.run` / `run_program` (`:1460`, `:1477`) seal provenance only when `isolated` is true.
- CI: `.github/workflows/crypto-readiness.yml:60` installs bwrap and toolchains; `:82` asserts `harness.available()`.
- Reproduced gap: direct supervisor run (`tests/test_python_supervisor.py::_run_supervised`, `:22-38`) with a `ctypes` probe: `fork`/`clone`/`execve` succeed; only bwrap namespaces confine them.

## 3. Review resolutions (changed decisions)

- **R1 — TSYNC or a proven single-threaded install; no per-thread-only install.** The filter is installed with the `seccomp(2)` syscall: `syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC, &prog)` after `prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)`. `SECCOMP_FILTER_FLAG_TSYNC = 1` makes the kernel apply the filter to every thread of the process atomically or to none (failure `ESRCH`). `prctl(PR_SET_SECCOMP, ...)` is no longer the install primitive. TSYNC is used in all three layers (supervisor `preexec_fn`, launcher `--pqr-confine`, preamble); a return value other than 0 aborts before any user code runs.
- **R2 — fail closed on any filter-installation error.** `PR_SET_NO_NEW_PRIVS` or `seccomp()` returning nonzero (any errno: `EPERM`, `EINVAL`, `ENOSYS`, `ESRCH`, …), an unsupported `uname` machine, a BPF-build error, or an unknown arch constant → the helper prints one line to stderr and exits non-zero **without executing user code**; no `try/except: pass`, no fallback to the unfiltered path, no fallback to per-thread `prctl`. In the supervisor this means the probe is never started; in preamble the script never starts.
- **R3 — syscall numbers and arch fields verified and pinned.** `AUDIT_ARCH_X86_64 = 0xC000003E`, `AUDIT_ARCH_AARCH64 = 0xC00000B7`. `seccomp(2)` number: x86_64 `317`, aarch64 `277`. Blocked: x86_64 `fork=57`, `vfork=58`, `clone=56`, `clone3=435`, `execveat=322`; aarch64 has no `fork`/`vfork` syscalls, blocked `clone=220`, `clone3=435`, `execveat=281`. `execve` (`59` / `221`) is allowed only when `deny_exec=False`, denied in preamble. `CLONE_THREAD = 0x00010000`; `clone` argument `args[0]` (low 32 bits at BPF offset 16) with `CLONE_THREAD` set → allow; without it → `EPERM`. `__X32_SYSCALL_BIT` (0x40000000) and any `nr` with it set → `EPERM`. Wrong arch (`seccomp_data.arch != expected`) → `EPERM` (fail closed). Unknown/other uname machine at install time → install refuses (R2). Constants are pinned in unit tests against these literal values and, when the kernel headers exist on the build host, cross-checked by parsing `asm/unistd_64.h` on x86_64.
- **R4 — `run_program` is in scope** (previous O3 accepted): run phase uses `_pqr_launch.py --pqr-confine --pqr-relay <argv>`; build phases stay unfiltered for compilers (documented residual).
- **R5 — real adversarial proof runs in CI, not just locally.** Real-bwrap tests take a `require_bwrap` fixture: `pytest.skip` only when `harness.available()` is false **and** env `PQR_REQUIRE_BWRAP` is unset; when `PQR_REQUIRE_BWRAP=1` they `pytest.fail`. CI sets `PQR_REQUIRE_BWRAP=1` for the test step, so a missing/failing bwrap or `cc` turns the job red instead of skipping. The evidence is collected on the real bwrap runner in CI and on instabox.sh; a local machine without bwrap does not count.
- **R6 — `deny_exec=False` allows `execve` without limiting how many times it is called.** The filter denies process creation (`fork`/`vfork`/non-`CLONE_THREAD` `clone`/`clone3`/`execveat`) and allows `execve`; it does not count replacements. Every `execve` keeps the seccomp filter (`no_new_privs` and the filter survive `execve`), the same bwrap namespaces and resource limits, and the denial of process creation. Documented as such; tests do not claim a single-execve bound.
- **R7 — RLIMIT_NPROC behaviour keeps its own test under the new seccomp model.** Denial of `fork` does not replace testing the resource limit. A dedicated test runs a confined probe (preamble filter active, `CLONE_THREAD` allowed), lowers `RLIMIT_NPROC` to `(1, 1)`, attempts a `threading.Thread(...).start()`, and asserts the kernel refuses it with `EAGAIN` (surfaced as `RuntimeError`/`BlockingIOError`) while `resource.getrlimit(RLIMIT_NPROC) == (1, 1)`; a false `fork` expectation is not accepted as the RLIMIT_NPROC test.

## 4. Decisions

- **D1 Two filter layers, one BPF builder.** Module-level `_SECCOMP_SOURCE` interpolated into `_SUPERVISOR`, `_LAUNCHER` and `PREAMBLE`. `install_process_filter(deny_exec: bool)` does `PR_SET_NO_NEW_PRIVS` + `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC, &prog)` and raises/aborts on any nonzero result.
  - Supervisor child filter (`deny_exec=False`): allows `execve` with no limit on how many times it is called (the worker exec and any later self-replacement, R6); blocks fork/vfork/process-clone/execveat after it.
  - Launcher `_exec_worker` filter (`--pqr-confine`, `deny_exec=False`) installed before `os.execvp` (`:1099`); also allows repeated `execve` (R6).
  - Preamble filter (`deny_exec=True`) installed immediately after the fd bootstrap, before any user script code (`:141` boundary); the user script can never observe an unfiltered state.
- **D2 Threads allowed via `CLONE_THREAD`**; process-creating clone denied; `clone3` → `ENOSYS` (glibc fallback to `clone`; previous O1 accepted).
- **D3 Residuals, stated explicitly**: (a) the run-phase binary may call `execve` to replace itself, any number of times — the filter does not bound the count (R6): creating a new process is forbidden, each replacement keeps the filter, `no_new_privs`, the bwrap namespaces and the resource limits; (b) `_run_supervised(..., preamble=False)` is test-only for the pre-preamble supervisor layer; production probes always include `PREAMBLE` (`:683`); (c) build phases are unfiltered by design (compilers need fork/exec) and stay under bwrap + `nproc=128`.
- **D4 Fail-closed at the production boundary gets regression tests**: no probe/program is written or run when bwrap is missing or `available()` is false; no fallback executes without bwrap; `run_program` identical.
- **D5 One BPF source.** Extracting the filter out of `_SUPERVISOR` changes `PREAMBLE` and therefore `probe_sha256` (`:670`); no committed report embeds probe hashes (confirm with `check_reports.py`), so artifacts are unaffected unless regeneration says otherwise.

## 5. Files and functions

| File | Change |
|---|---|
| `pqreadiness/harness.py` | `_SECCOMP_SOURCE`: tables + BPF builder + `install_process_filter(deny_exec)` with TSYNC (R1–R3); interpolate into `_SUPERVISOR` (`_install_child_filter`), `_LAUNCHER` (`_exec_worker` with `--pqr-confine`), `PREAMBLE` (first executable step after fd setup). Parse `--pqr-confine` in `_LAUNCHER` dispatch (`:1160-1168`), pass it in `_execute_program` run phase (`:1337-1338`). Fail-closed branches themselves unchanged (`:558-560`, `:672-678`, `:1254-1261`). Update module docstring and `ProcessBlocked` contract text (`:115-122`). |
| `tests/test_python_supervisor.py` | Filter-table unit tests (R3), adversarial `ctypes` tests against direct supervisor and preamble, real-bwrap tests via `require_bwrap`. The existing tests that rely on `os.fork()` succeeding inside the probe are adapted only for the fork they need (e.g. a child created before the filter or a thread-based check); expecting `EPERM` from fork is not accepted as the `RLIMIT_NPROC` test — a dedicated thread-based test (R7) keeps checking the resource limit itself, and a separate test asserts fork is `EPERM`. No security assertion is removed or loosened. |
| `tests/test_phase7_verification.py` | Fail-closed regression tests for `run`, `run_program`, `available()`, engine `unsupported`, CLI `verify --test-assisted` (extend assertions around `:329`, `:404`). |
| `tests/conftest.py` | `require_bwrap` fixture honouring `PQR_REQUIRE_BWRAP`. |
| `.github/workflows/crypto-readiness.yml` | Set `PQR_REQUIRE_BWRAP: "1"` on the "Run the test suite" step (after `:60`/`:82` already required bwrap); no new step needed. Validate YAML locally. |
| `docs/architecture-contract.md` (security/harness section) | Kernel-level block, two filter layers, TSYNC install, fail-closed rules, residuals. |

## 6. Install routine (shared source)

```
PR_SET_NO_NEW_PRIVS = 38
SECCOMP_SET_MODE_FILTER = 1
SECCOMP_FILTER_FLAG_TSYNC = 1
SYS_seccomp = {"x86_64": 317, "aarch64": 277}[machine]     # else: raise (R2)

def install_process_filter(deny_exec):
    if libc.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise InstallError("PR_SET_NO_NEW_PRIVS failed")
    prog = build_program(arch, deny_exec)                  # BPF; wrong arch / x32 -> EPERM
    rc = libc.syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC, byref(prog))
    if rc != 0:
        raise InstallError(f"seccomp(TSYNC) failed: errno {ctypes.get_errno()}")
```
On `InstallError` the calling helper exits non-zero before running anything else; no user code runs.

## 7. Production-bwrap proof (review correction)

Three levels of evidence:
1. **BPF table unit tests** for x86_64 and aarch64 with a fake arch: literal syscall numbers, clone flags allowed/denied (low 32-bit word, high word ignored), `clone3` → `ENOSYS`, `execve` present only when `deny_exec=False`, `execveat` always `EPERM`, x32 bit denied, wrong arch denied, unknown arch raises before install, installer failure paths (`PR_SET_NO_NEW_PRIVS` returns -1; `seccomp` returns -1 with `EINVAL`, `ENOSYS`, `ESRCH`) abort.
2. **Direct supervisor adversarial tests** via `_run_supervised(..., preamble=True)` and `preamble=False`: probes using `ctypes.CDLL(None).fork()`, raw `syscall(57)`/`syscall(56)` without `CLONE_THREAD`, `syscall(435)` (`clone3`), `libc.execve`, `syscall(322)` (`execveat`), a `threading.Thread` start (must succeed), and a fork in a non-main thread (must fail); each assert the expected `errno` (`EPERM`/`ENOSYS`), that a marker file is not created, and that a deliberate install failure never runs the script body (marker absent, exit code non-zero). Also: repeated self-`execve` (e.g. three consecutive replacements in the run phase under `--pqr-confine` and under the supervisor child filter) succeeds, the filter and sandbox still apply after the last replacement (fork is `EPERM`), and the filter does not assert any bound on the number of replacements (R6); and a dedicated RLIMIT_NPROC test (R7) runs with the preamble filter active, lowers `RLIMIT_NPROC` to `(1, 1)` and asserts `threading.Thread(...).start()` fails with `EAGAIN` while `resource.getrlimit(RLIMIT_NPROC)` stays `(1, 1)`.
3. **Real bwrap runner tests** (`require_bwrap`; CI runs them with `PQR_REQUIRE_BWRAP=1` because `crypto-readiness.yml:82` requires bwrap): probe through real bwrap → `isolated=True`, `sandbox="bwrap"`, fork blocked, thread allowed; `run_program` run phase through real bwrap with `--pqr-confine` → `isolated=True`, process creation blocked, self-`execve` works, `execveat` blocked.
4. **Fail-closed tests** (`tests/test_phase7_verification.py`): bwrap missing (`which` → None): `run`, `run_program`, `verification` engine and CLI refuse, probe file not created, marker not created, `isolated=False`, `unsupported` names bwrap, `probe_sha256` still set; bwrap present but `_probe_sandbox` false or `available()` false (monkeypatched) → same refusals; a source-scan test that no code path calls `_run_supervised`/bwrap-less execution in production (`harness.run`/`run_program` `:1460`, `:1477` always return `isolated=False` without bwrap).

## 8. Side effects and compatibility

- `PREAMBLE` changes → `probe_sha256` changes; regenerate artifacts only if `check_reports.py` reports it (not expected: no probe hash in `pqreadiness-out/`).
- Probes that legitimately forked or spawned helpers are now refused; runtimes that only create threads keep working.
- Local machines without bwrap skip real-bwrap tests (CI and instabox.sh do not).

## 9. CI and acceptance criteria

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_python_supervisor.py tests/test_phase7_verification.py`.
2. Production proof on a bwrap-enabled machine (CI and instabox.sh):
   `PQR_REQUIRE_BWRAP=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_python_supervisor.py tests/test_phase7_verification.py -k "real_bwrap or seccomp or bwrap"` — 0 skipped.
3. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
4. Reports: `.venv/bin/python scripts/check_reports.py` exits 0 (after `--write` if required).
5. GitHub Actions `Crypto readiness` on the pushed SHA: steps 5 "Install bubblewrap sandbox and language toolchains", "Require a working bubblewrap sandbox and all toolchains" (`crypto-readiness.yml:82`), "Run the test suite" with `PQR_REQUIRE_BWRAP=1` (no skipped real-bwrap tests), "Committed reports match the scanner" — all green.
6. Acceptance evidence for P1-C: (a) filter unit tests incl. literal numbers and install-failure aborts; (b) direct adversarial tests showing `EPERM`/`ENOSYS` and no marker; (c) real bwrap probe and `run_program` tests showing `isolated=True`, `sandbox=bwrap`, fork blocked, thread allowed, execveat blocked; (d) fail-closed tests for missing bwrap and failing sandbox probe covering probe, program, engine and CLI; (e) D3 residuals documented, including repeated `execve` allowed with no count bound (R6) and the dedicated thread-based RLIMIT_NPROC `EAGAIN` test (R7); (f) no test claims a single-`execve` bound and no fork-`EPERM` assertion is used as the RLIMIT_NPROC check.

## 10. Resolved choices

- O1: `clone3` → `ENOSYS`.
- O2: `CLONE_THREAD` allowed, process-creating clone denied.
- O3: `run_program` `--pqr-confine` included in P1-C.

No open choices remain for this plan.
