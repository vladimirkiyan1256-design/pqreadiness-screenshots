# P1-C second-execve security analysis — updated 2026-12-26 (revision 10)

Status: **P1-C PARTIALLY VERIFIED — design revision 10 (design text unchanged since revision 9), not implemented; audit baseline
HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`**. Do not merge B1–B6
to `main`; P1A and P1B remain separate open security gates. Option 1 (seccomp `USER_NOTIF`)
is approved as the architectural direction only; production implementation is **not**
approved until an independent review accepts the actual implementation diff, before commit
or merge (§Revision 10). Revisions 8, 9 and 10 changed only audit documents: no production
code, tests, assertions, skips/xfails, workflow, reports, artifacts, commits or Git state.
Every code snippet below is design text marked NOT APPLIED.
Hidden-check changes are analysed in `P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md`
(table in §G); revision 8 added the exact `pqreadiness/xmodule/languages.py` diff in
§Revision 8; revision 9 corrected the `prlimit64` design listing, item 12 test wording and
the hidden-check sync (§Revision 9); revision 10 records the independent review result,
makes the document paths explicit and states the implementation-PR plan (§Revision 10).

**Where the audit documents live.** Both audit files are published at the root of the
separate audit repository `vladimirkiyan1256-design/pqreadiness-screenshots` (branch `main`):
`P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md` and `P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md`.
In the `pqreadiness` working tree the same files are under
`examples/branch-audit-2026-12-24/`. References to
`examples/branch-audit-2026-12-24/...` in this document name the working-tree copy; the
published copy has no directory prefix. Commit `66055f7` (2026-12-26 07:18:50 UTC) in
`pqreadiness-screenshots` `main` published revision 9 of this file and the synchronized
hidden-check document.

**Audit baseline.** Every statement about existing code in this document is about HEAD
`4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` of `pqreadiness`. The unstaged working tree is not
part of the baseline; where it differs, it is named explicitly as "unstaged working tree".
Revision 6 had mixed the two: it cited `SeccompInstallError` at `harness.py:110`,
`install_process_filter` at `harness.py:192-231` and `_build_process_filter` as if they existed
at HEAD. None of them exists in `git show HEAD:pqreadiness/harness.py`; they exist only in the
unstaged working tree (`git diff pqreadiness/harness.py`: 197 insertions, 72 deletions on
2026-12-25). Revision 7 corrects §A, §B.1, §B.2, §B.3, §B.4, §B.6 and §G accordingly.

### Revision 7 changes (compared with revision 6)

- **HEAD-only architecture facts (§A, §B.6.0).** At HEAD `harness.py` has no module-level
  seccomp-notif helpers: `_SUPERVISOR` (`harness.py:778-1002`) and `_LAUNCHER`
  (`harness.py:1005-1168`) are source strings written into the bwrap workdir, and
  `_install_child_filter()` is nested inside `_SUPERVISOR` (`harness.py:805-855`). `_apply_limits`
  (`harness.py:1020`), `_fail` (`harness.py:1066`), `_harden` (`harness.py:1073`) and
  `_exec_worker` (`harness.py:1081`) are inside the `_LAUNCHER` source string, not host
  module functions. §B.6.0 now names the exact placement of every new name: a new module-level
  source string `_SECCOMP_SOURCE` in `harness.py` (proposed, absent at HEAD), composed into
  the generated `workdir/_pqr_launch.py` so the relay and the worker (both processes of that
  one generated file) see the same code; `SeccompInstallError` is defined in that string, not
  at `harness.py:110`. §B.6.0 also compares the proposed `_build_process_filter` rule by rule
  with HEAD's real `_install_child_filter` (including that HEAD does not deny `execve`,
  `execveat`, `clone` or `fork`).
- **Relay loop ordering and success condition (§B.6.4).** The loop now evaluates state before
  EOF: any worker exit before a successful `CONTINUE` is `ABORTED`, even if the payload pipe
  is already at EOF and the payload is empty or complete. Normal exit is possible only from
  `STATE_DENY` after `SEND CONTINUE` returned `ok`; a payload by itself never proves the
  initial exec. Added mandatory tests for EOF before the first notification and EOF before a
  successful `CONTINUE` (§F.1, §F.2).
- **Unified cleanup contour (§B.6.4).** Every owned resource (`parent_end`, `worker_end`,
  `read_fd`, `write_fd`, `listener_fd`, `process`, `selector`) is created inside one
  `try ... finally`; `_fail` is never called inside it. Errors from `socketpair`,
  `setsockopt`, `os.pipe`, `Popen`, handshake, selector creation/registration or `READY` all
  reach the same `finally`, which closes every fd, closes the listener, kills and reaps the
  child. `READY` is sent only after the selector has been created and both fds registered.
  Any error after `READY` kills the worker, closes the listener (pending notifications get
  `ENOSYS`) and reaps it; no target is left blocked on a notification without a relay.
- **AArch64 policy made explicit (§B.1, §B.3, §B.6.0, §B.6.1, §E, §F, §G).** The first
  implementation supports `x86_64` only (`NOTIF_MACHINES = ("x86_64",)`). `aarch64` is
  explicitly unsupported and fails closed at filter install
  (`seccomp-user-notif-unsupported: machine aarch64 not enabled`) until a separate real
  aarch64 acceptance run passes; it is not an implicit "or feature gate" policy.
- **`req.flags == 0` (§B.6.3).** `_parse_notif` rejects any nonzero `flags` before a state
  change; the relay aborts fail closed.
- **State mutation order (§B.6.3).** `_handle_notification` sets `STATE_ABORTED` before its
  best-effort `SEND -EPERM`; it no longer kills the child itself. Killing, listener close and
  reaping happen only in `_relay_notif`'s single cleanup contour.
- **Closing tables (§G).** Blocker → solution → line → test table; self-review of every
  function and variable against HEAD `4e6d37f`; separate error-path/fd-cleanup check; explicit
  list of remaining unverified kernel/bwrap assumptions.

### Revision 6 changes (compared with revision 5)

Only this untracked report was edited; no code, tests, workflow, `pqreadiness-out` artifacts
or Git state were changed. All five blockers from the independent review of revision 5 are
fixed in the design text, each with acceptance criteria (§G) and tests (§F):

- **Blocker 1 — SCM_RIGHTS cleanup order.** `_recv_listener_fd()` now collects every fd from
  all `SCM_RIGHTS` records first (including malformed/partial records), then checks
  `MSG_CTRUNC`, flags, EOF and credentials inside `try ... finally`, which closes every
  collected fd on every raise path (§B.6.2). This covers the measured `data == b""` +
  `SCM_RIGHTS` case and the measured `MSG_CTRUNC` + already-installed-fd case (§B.4).
- **Blocker 2 — complete low-level ABI.** New §B.6.0 defines the exact ctypes structures,
  `_IOC` encodings, `EXECVE_SYSCALL`, `AUDIT_ARCH`, syscall/BPF/return constants, runtime
  size/offset assertions and a kernel ABI check through `seccomp(SECCOMP_GET_NOTIF_SIZES, 0,
  &sizes)`; §B.6.1 gives the full `install_process_filter_notif()` listing and §B.6.3 defines
  `_parse_notif()`. Additional ABI corrections beyond the five blockers:
  `SECCOMP_IOCTL_NOTIF_ID_VALID` is `SECCOMP_IOW(2, __u64)` = `_IOC_WRITE` (`0x40082102`),
  not write+read; `EPERM`/`ENOENT`/`EINPROGRESS`/`EINVAL`/`ENOSYS`/`EINTR`/`EBUSY` are the
  positive `errno` constants, so `_notif_send(error=-EPERM)` packs `-1` in
  `seccomp_notif_resp.error`; all ioctl values are computed from the verified struct sizes.
- **Blocker 3 — BLOCKED list and non-relaxation.** §B.4 states what HEAD `4e6d37f` `BLOCKED`
  actually contains (HEAD `pqreadiness/harness.py:786-789`, inside `_SUPERVISOR`; the line
  numbers in this revision-5 bullet came from the unstaged working tree): `seccomp` (317/277)
  and `pidfd_getfd` (438) are **not** blocked. It explains why stacking another seccomp filter cannot relax
  ours (lowest action wins; `USER_NOTIF` `0x7fc00000` < `ALLOW` `0x7fff0000`; installed filters
  cannot be removed; a second `NEW_LISTENER` filter fails `EBUSY`; a listener-less
  `USER_NOTIF` returns `ENOSYS`), and why `/proc/<relay>/fd` and `pidfd_getfd` still fail
  (`PR_SET_DUMPABLE=0`, no `CAP_SYS_PTRACE`).
- **Blocker 4 — real-bwrap fd-access tests.** §F.2 adds
  `test_real_bwrap_target_cannot_open_relay_proc_fds` and
  `test_real_bwrap_target_pidfd_getfd_denied` (the mandatory set grows from 13 to 15 names
  in both §E lists), with `CAP_SYS_PTRACE`/dumpability assertions and §F.1/§F.3 unit/static
  checks.
- **Blocker 5 — worker revalidation alignment.** §B.6.1 now performs `os.stat`
  (regular file), `os.access(X_OK)` and `os.path.realpath` after `READY` and immediately
  before `os.execv`, matching the §B.8 worker re-validation contract.

Revision 5 changes, compared with revision 4 (kept below for history; only the report was
edited in that revision; no code, tests, `pqreadiness-out` artifacts or Git state were
changed):

- **Blocker 1 — handshake `dup2(hs, 4)` when `hs == 4`.** Revision 4 called
  `os.dup2(hs, 4, inheritable=False)` unconditionally (`§B.6` in revision 4). On Python 3.11.2
  a fresh `socketpair()` gets parent fds 3 and 4 and `os.pipe()` then gets 5 and 6, so the
  worker end is normally fd 4; Python's `dup2(4, 4, inheritable=False)` uses `dup3(2)`, which
  returns `EINVAL` for equal old and new fd. Revision 5 specifies: if `hs == 4` call
  `os.set_inheritable(4, False)` (or `fcntl(F_SETFD, FD_CLOEXEC)`), verify `FD_CLOEXEC` with
  `F_GETFD`, and do not close fd 4; otherwise `os.dup2(hs, 4, inheritable=False)` then
  `os.close(hs)`. Pinned by a unit test and a real-bwrap handshake test (§B.2, §B.6, §F).
- **Blocker 2 — `os.gettid()` is absent in Python 3.11.2.** `hasattr(os, "gettid")` is
  `False` on this interpreter. Revision 5 uses `threading.get_native_id()` everywhere in the
  worker (payload `tid`, single-thread proofs before filter install, before listener transfer
  and immediately before `execv`) and requires it to equal `os.getpid()` plus
  `/proc/self/status` `Threads: 1`. `os.gettid` must not appear in the confined path.
  Acceptance covers x86_64 and aarch64 (or an explicit platform feature gate) (§B.1, §B.6,
  §B.7, §D, §F). [Superseded by revision 7: the first implementation is x86_64-only;
  `aarch64` is explicitly unsupported and fails closed until a separate aarch64 real-bwrap
  acceptance run passes — §B.6.0, §E, §G.]
- **Blocker 3 — absolute-path rejection breaks current generated run commands.** Revision 4
  rejected every relative or bare `argv[0]` (`confined exec requires an absolute executable
  path`). The current run phase executes `./probe`, `node probe.js`, `node out/probe.js`,
  `java -Xmx256m ...`, `mono probe.exe` and other commands from `pqreadiness/xmodule/
  languages.py`; the bare names `java`, `node`, `mono` cannot be replaced by fixed absolute
  paths because toolchains live on a trusted manifest PATH. Revision 5 replaces the rule with
  a **trusted relay resolution policy** (§B.2 step 6, §B.8): the relay, inside bwrap and
  before any filter/listener/worker start, resolves `argv[0]` once against a parent-built
  read-only manifest (`PQR_CONFINED_RESOLVE`), validates absolute, relative and bare names
  under explicit root rules, preserves the original `argv[0]`, hands the validated absolute
  path to the worker, and the worker executes it with a single `os.execv` (no PATH search).
  `/usr/bin/env` shebangs and shell wrappers (`sh -c`, `env`, …) are explicitly rejected in
  confined run mode. Compatibility with existing generated commands is listed and tested
  (§B.8, §F).
- **Blocker 4 — incomplete relay state machine and pseudocode.** Revision 5 defines every
  variable, helper, state, transition, cleanup, error outcome and error mapping; removes
  undefined names (`selector`, `remaining`, `machine`, `pending_notifications`,
  `last_error`, `_kill_child()` without `process`) and adds the missing worker `/dev/null`
  stdin redirect. It defines four states (`INITIAL_EXEC_PENDING`, `CONTINUE_IN_FLIGHT`,
  `DENY_ALL`, `ABORTED`), sets `CONTINUE_IN_FLIGHT` before the single `CONTINUE` send, and
  gives exact outcomes for `0`, `ENOENT`, `EINPROGRESS`, `EINVAL`, `ENOSYS` and `EINTR` for
  every `RECV`, `ID_VALID`, `SEND CONTINUE` and `SEND DENY` call, plus a complete
  worker/relay pseudocode listing (§B.3, §B.4, §B.6).
- **Blocker 5 — real-bwrap CI preflight.** Revision 5 adds a separate mandatory
  `real-bwrap-isolation` job that explicitly preflights unprivileged user namespaces
  (`unshare -Ur true`), bwrap with a PID namespace, `harness.available()`, and a real
  `NEW_LISTENER` + `CONTINUE` feature probe. Unavailability fails the job; there is no skip
  or `continue-on-error`. A JUnit verifier rejects parse errors, zero tests, missing mandatory
  test names, any skip/xfail and any failure/error (§E).
- §F now separates **unit/adversarial**, **real-bwrap**, and **static** mandatory tests;
  §G adds per-blocker acceptance criteria, platform coverage, open questions and risks.

Revision 4 changes, retained for traceability, compared with revision 3 (only this report
was edited): three-state machine `INITIAL_EXEC_PENDING` → `DENY_ALL`, `ABORTED`; proof that
only the first notification from the expected worker can receive `CONTINUE`; TID
(`seccomp_notif.pid`) vs TGID (`SCM_CREDENTIALS.pid`) distinction; pthread/PID-namespace
identity gate; absolute-path `execv` requirement (superseded in revision 5 by §B.8 resolution);
§H incident record.

Revision 3 changes, compared with revision 2 (only that report was edited):

- §B.2 handshake sender authentication is corrected: `SO_PEERCRED` on a pre-`Popen` socketpair
  reports the socketpair creator (the relay), not the worker, so it cannot authenticate the
  handshake message. The design now uses `SO_PASSCRED` on the relay end plus the
  kernel-filled `SCM_CREDENTIALS` record that `recvmsg` returns; `SO_PEERCRED` is kept only as
  a worker-side check that the inherited socket was created by its parent.
- §B.2 adds a throwaway Linux reproduction (run outside the repository, in `/tmp`, not
  committed) comparing `SO_PEERCRED` with `SCM_CREDENTIALS` on a socketpair created before
  `fork`; its source and real output are pasted there. It was run on this container's kernel
  `4.19.0-gvisor` as uid 1000 with `CapEff: 0`.
- §B.3, §B.4, §B.6 and §F.6 are aligned with that handshake (expected TID comes from the
  validated `SCM_CREDENTIALS` pid; new edge cases: missing/placeholder credentials, truncated
  ancillary data, 0/2 fds, merged `SCM_RIGHTS` records, extra cmsg types).
- §G now separates hidden-check conclusions verified on committed HEAD from those verified only
  in the local (unstaged) diff, and lists what was not verified in this revision.

## A. What happens now on a second `execve`

Repository `pqreadiness`, HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (audit baseline).
This section is re-derived from `git show HEAD:pqreadiness/harness.py`; the unstaged working
tree is not the baseline (its differences are listed in the note at the end of this section).

At HEAD, `pqreadiness/harness.py` is mostly three Python source strings written into the
bwrap workdir and executed there. It has **no** module-level `install_process_filter`,
`_build_process_filter`, `SeccompInstallError`, `SECCOMP_SYSCALL`, `EXECVE_SYSCALL`,
`CONFINE_FLAG` or `--pqr-confine` branch:

- `PREAMBLE` (`harness.py:86-194`) is prepended to `probe.py` at `harness.py:683` and runs in
  the supervisor's untrusted child. At HEAD it only replaces Python-level process functions
  with `_blocked`/`_process_blocked` (`harness.py:118-148`); it installs no seccomp filter.
- `_SUPERVISOR` (`harness.py:778-1002`, written as `workdir/_pqr_supervisor.py` at
  `harness.py:684`) contains `BLOCKED` (`harness.py:786-789`), `ARCH` (`harness.py:791`) and
  the nested `_install_child_filter()` (`harness.py:805-855`), passed as `preexec_fn` when the
  supervisor forks the probe child (`harness.py:967`). `_install_child_filter()` validates the
  audit arch, rejects x32/high syscall numbers, restricts `prlimit64`, denies the `BLOCKED`
  list (signal syscalls, `ptrace`, `process_vm_readv`/`writev`, `pidfd_send_signal`) and
  returns `SECCOMP_RET_ALLOW` for everything else, including `execve`, `execveat`, `clone`,
  `fork`, `vfork`, `seccomp` and `pidfd_getfd`.
- `_LAUNCHER` (`harness.py:1005-1168`, written as `workdir/_pqr_launch.py` at
  `harness.py:685` for probes and `harness.py:1284` for programs) contains `_limits`
  (`harness.py:1011`), `_apply_limits` (`harness.py:1020`), `_parse` (`harness.py:1036`),
  `_write_all` (`harness.py:1057`), `_fail` (`harness.py:1066`), `_harden`
  (`harness.py:1073`), `_exec_worker` (`harness.py:1081`), `_relay` (`harness.py:1103`) and
  `main` (`harness.py:1155`). At HEAD `_relay` calls `_harden()` (`harness.py:1104`),
  `_exec_worker` calls `_apply_limits()` and then `os.execvp(command[0], command)`
  (`harness.py:1097-1101`); there is no `--pqr-confine`, `--pqr-resolved` or seccomp install
  in the launcher.
- `_execute_probe` launches `python -s -B _pqr_launch.py --pqr-relay python -s -B
  _pqr_supervisor.py python -s -B probe.py` (`harness.py:719-724`). `_execute_program` runs
  the same launcher with `RELAY_FLAG` for non-build phases (`harness.py:1335-1340`).

Consequence at HEAD: on the `_execute_program` run path the target starts from `_relay` and
`_exec_worker` without any kernel filter; if the target calls `execve` again (or `execv`,
`execvp`, a loader/wrapper that `exec`s), the second exec runs. In a temporary reproduction of
the run-program path the probe observed `{'outcome': 'reproduced', 'detail':
'second-execve-allowed'}`; the temporary scenario test was removed and is not part of the
suite. The existing `tests/test_p1c_process_isolation.py` has 25 collected tests and passes
here via the stub-bwrap fallback (`25 passed`), because real bwrap is unavailable in this
container.

Note on the unstaged working tree (NOT HEAD `4e6d37f`): the uncommitted local diff adds a
module-level `_SECCOMP_SOURCE` string at `harness.py:87-232`, redefining `BLOCKED`/`ARCH` and
adding `SeccompInstallError` (`harness.py:110`), `_build_process_filter` (`harness.py:113`)
and `install_process_filter` (`harness.py:192`), plus `CONFINE_FLAG` and a `--pqr-confine`
branch in `_LAUNCHER`. Revision 6 cited those working-tree line numbers (`harness.py:161-163`,
`harness.py:192-231`, `harness.py:1203-1211`, `harness.py:1459-1464`) as HEAD. They are not
committed and are not part of this audit baseline; revision 7 treats every one of those names
as a proposed addition whose placement is defined in §B.6.0.

## B. Option 1 — seccomp `USER_NOTIF` controlled by the trusted relay (design, not implemented)

The direction is approved, with the corrections below. No code was changed.

### B.1 Capability facts and installation without `TSYNC`

Linux facts used by this design (verified against seccomp(2), seccomp_unotify(2), and the
projects' own issues):

- `SECCOMP_FILTER_FLAG_NEW_LISTENER` is available since Linux 5.0
  (https://man7.org/linux/man-pages/man2/seccomp.2.html). It makes
  `SECCOMP_SET_MODE_FILTER` return a listener file descriptor. The filter must be installed
  with `no_new_privs` set. At HEAD the only kernel filter installer is the nested
  `_install_child_filter()` inside `_SUPERVISOR` (`harness.py:805-855`), which calls
  `prctl(PR_SET_NO_NEW_PRIVS, 1)` (`harness.py:851`) and
  `prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &program)` (`harness.py:853`) with no flags.
  The proposed `install_process_filter_notif()` (§B.6.1) sets `no_new_privs` itself and uses
  `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &program)`.
- `SECCOMP_USER_NOTIF_FLAG_CONTINUE` was added in Linux 5.5
  (https://man7.org/linux/man-pages/man2/seccomp_unotify.2.html,
  https://github.com/nestybox/sysbox/issues/174).
- `SECCOMP_FILTER_FLAG_NEW_LISTENER` together with `SECCOMP_FILTER_FLAG_TSYNC` is rejected with
  `EINVAL` unless `SECCOMP_FILTER_FLAG_TSYNC_ESRCH` is also set; seccomp(2) says: "If this flag
  is not set, using SECCOMP_FILTER_FLAG_NEW_LISTENER and SECCOMP_FILTER_FLAG_TSYNC together
  results in EINVAL" (https://man7.org/linux/man-pages/man2/seccomp.2.html). Therefore the
  proposed `install_process_filter_notif()` (§B.6.1) never passes `TSYNC`. (HEAD's only
  installer, `_install_child_filter()`, uses `prctl(PR_SET_SECCOMP, …)` at `harness.py:853`
  and is not reused for the listener.) If a future call requested `TSYNC`, it would also need
  `TSYNC|TSYNC_ESRCH` (Linux 5.7+).
- The listener returned by `NEW_LISTENER` is created with close-on-exec set; it can be polled
  (`poll`/`select`/`epoll`), and `SECCOMP_IOCTL_NOTIF_RECV` / `SEND` / `ID_VALID` semantics are
  documented in seccomp_unotify(2).

**Decision: install the worker's filter with `SECCOMP_FILTER_FLAG_NEW_LISTENER` only, without
`TSYNC`**, and prove the worker is single-threaded at install time. The proof consists of code
inspection plus a runtime fail-closed check:

1. The worker is a fresh interpreter started by the trusted relay from the same generated
   launcher file (§B.6.0): `python -s -B workdir/_pqr_launch.py --pqr-exec --pqr-confine
   --pqr-resolved <abs> <argv>`. It runs the proposed `_exec_worker_notif` (§B.6.1):
   `_apply_limits()`, fd redirection (`dup2`), handshake fd setup, `closerange`, `_harden()`,
   single-thread check, filter install, listener transfer/`READY`, single-thread re-check,
   then `os.execv(resolved, argv)`. At HEAD there is no confine branch: `_exec_worker`
   (`harness.py:1081-1101`) runs `_apply_limits()` and `os.execvp` (`harness.py:1097-1101`);
   `_apply_limits`, `_harden` and `_fail` exist only inside the `_LAUNCHER` source string
   (`harness.py:1020`, `1073`, `1066`), not as host module functions. `_exec_worker_notif` and
   everything it calls beyond HEAD's `_apply_limits`/`_harden`/`_fail` are proposed additions
   (§B.6.0).
   No user/target code runs before the filter install, the Python startup does not spawn
   threads, and `_apply_limits`/`dup2`/`closerange`/ctypes do not create threads.
2. Immediately before `seccomp(…)`, the worker reads `/proc/self/status` (`Threads: 1`) and
   requires exactly one thread, and calls `threading.get_native_id()` requiring it to equal
   `os.getpid()`. `os.gettid()` does not exist on the pinned interpreter Python 3.11.2
   (`hasattr(os, "gettid") == False`), so the design does not reference it. If the count is
   not 1, `get_native_id() != getpid()`, or `/proc` is unreadable, fail closed (exit, do not
   exec). The same check runs again after filter install before sending the listener and
   again after `READY` before `os.execv` (§B.6).
3. Call `PR_SET_DUMPABLE=0` in the worker before install as well (today `_harden()` is only
   called in `_relay`, `harness.py:1104`, inside the `_LAUNCHER` source string), so another
   same-UID process cannot ptrace it and
   rewrite syscall arguments while it is blocked. Other host processes with the same UID are
   outside the probe threat model; inside the probe/sandbox only the trusted relay and worker
   run before the target exec.
4. Once installed, all threads created later inherit the filter; no thread can exist before the
   filter because only trusted startup code runs. Thus `TSYNC` adds no guarantee here and is
   omitted. If a future change starts any thread (or invokes target/plugin code) before install,
   this assumption fails and the architecture must be reconsidered; the runtime `Threads: 1`
   check is the guard.

On kernels without `NEW_LISTENER` (`seccomp` returns `EINVAL`/`ENOSYS`/`EPERM`) or without
`CONTINUE` (Linux 5.0–5.4), the worker fails closed with an explicit
`seccomp-user-notif-unsupported` reason and never falls back to `execve` allowed, to `TSYNC`,
or to ptrace (see B.7).

### B.2 Handshake worker ↔ relay

The worker must not exec until the relay holds a validated listener and has acknowledged it;
otherwise an initial exec could run with no supervisor of the notification. The relay must also
know that the listener fd came from the worker process it spawned: the sender is authenticated
by the kernel-filled `SCM_CREDENTIALS` record (`SO_PASSCRED`), never by `SO_PEERCRED` (see
"Why not `SO_PEERCRED`" below).

Revision 3 replaces the revision-2 `SO_PEERCRED` check. `SO_PEERCRED` on a socketpair created
by the relay before `Popen` reports the credentials in effect when the socketpair was made —
the relay's own pid, not the worker's. Measured (repro below): relay pid 11915, worker pid
11916, `SO_PEERCRED` = `(11915, 1000, 1000)` on **both** ends before and after the worker's
`sendmsg`. So `SO_PEERCRED.pid == process.pid` could never pass (a live worker would be killed
and the design would never run), and comparing it with the relay's pid would validate nothing
about who sent the message.

1. `_relay` creates an `AF_UNIX` `SOCK_SEQPACKET | SOCK_CLOEXEC` socketpair **first** (before
   the payload pipe) and `Popen`, and immediately sets `SO_PASSCRED = 1` on its own end
   (`setsockopt`), before any child exists.
   It passes the worker end in `pass_fds` and its fd number in `PQR_HANDSHAKE_FD`, then closes
   its copy of the worker end right after `Popen`. The flag must be set before `Popen` (here:
   before any message can be sent): a plain message sent before the receiver has `SO_PASSCRED`
   is still delivered after the flag is set, with a placeholder `SCM_CREDENTIALS`
   `(0, overflowuid, overflowgid)` — measured `(0, 65534, 65534)` on Linux 4.19 — never a
   valid credential.
2. `_exec_worker` keeps only fds 0, 1, 2, 3 (existing payload channel) and the handshake
   socket. The relay creates the socketpair **first** so the inherited worker end is normally
   fd 4, then creates the payload pipe (fds 5 and 6) and starts the worker with
   `stdin=write_fd` and `pass_fds=(write_fd, worker_end)`. With no other relay fds open, the
   socketpair is 3 (relay end) and 4 (worker end), the pipe is 5 (read) and 6 (write), and
   after `Popen` the worker has: 0 = write end duped by `Popen`, 1/2 = stdout/stderr from
   relay, 4 = handshake socket, 6 = inherited `write_fd` copy (any fd `>= 5` is closed below).
   The worker:
   - parses `PQR_HANDSHAKE_FD` and rejects `hs < 0`, `hs in {0,1,2,3}` and
     `hs >= 65536`; it does not assume `hs == 4`;
   - `os.dup2(0, 3)` (payload payload write end preserved on fd 3);
   - if `hs == 4`: `os.set_inheritable(4, False)` (do **not** call
     `os.dup2(4, 4, inheritable=False)`; CPython 3.11 uses `dup3(2)`, which returns `EINVAL`
     for equal old/new fds); if `hs != 4`: `os.dup2(hs, 4, inheritable=False)` then
     `os.close(hs)`; verify `fcntl(fd=4, F_GETFD) & FD_CLOEXEC`;
   - opens `/dev/null` `O_RDONLY` and `os.dup2(null, 0)` (closing `null` if `!= 0`); an open
     or dup failure fails closed (the HEAD `except OSError: pass` at `harness.py:1087-1090`,
     inside the `_LAUNCHER` string, is not carried into the confined path); `os.dup2(2, 1)`;
   - closes every fd `>= 5` with `os.closerange(5, 65536)` (fd 4 stays open for the
     handshake) and ignores unrelated errors only after the fixed fds are verified.
   It validates fd 4 before installing the filter — `fstat` says socket, `SO_TYPE ==
   SOCK_SEQPACKET`, and `SO_PEERCRED.pid == os.getppid()` (the socketpair creator is the
   relay, which is the worker's parent; this checks the inherited socket, not any message,
   and is not the sender identity). It applies limits, calls `_harden()` (B.1 step 3),
   performs the single-thread checks of B.1 using `threading.get_native_id()` and
   `/proc/self/status`, builds the filter with `execve → SECCOMP_RET_USER_NOTIF`, keeps
   `execveat → EPERM`, keeps fork/vfork/non-thread `clone` denied and `clone3 → ENOSYS`,
   and calls `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &program)`.
   The listener fd is expected to be `>= 5` and `FD_CLOEXEC`; no fallback install runs.
3. The call must return a non-negative listener fd. The worker verifies `FD_CLOEXEC` is set
   on it, then sends it to the relay with `sendmsg`/`SCM_RIGHTS` over the handshake socket
   together with a short payload `{v: 1, pid: os.getpid(), tid: threading.get_native_id()}`.
   The worker does **not** attach `SCM_CREDENTIALS`: with `SO_PASSCRED` set on the relay end,
   the kernel attaches the sender's credentials itself — sender's PID (thread-group id), real
   user ID, real group ID (unix(7)). If `sendmsg` fails or does not send the full payload,
   the worker closes the fds and fails closed without exec. `threading.get_native_id()` is
   Python 3.8+ on Linux and returns the kernel TID; `os.gettid()` is absent on Python 3.11.2
   and is never used.
4. The worker closes **its copy** of the listener fd, then waits for the relay's `b"READY"`
   acknowledgement on the handshake socket, with a bounded timeout (e.g. 5 s;
   `select`/`poll` + `recvmsg(16, 0)`). It requires `msg_flags == 0` (no `MSG_TRUNC`/
   `MSG_CTRUNC`), no ancillary data, and exactly `b"READY"`. On timeout, EOF, short read,
   extra bytes, ancillary data or wrong bytes, the worker fails closed without exec (closes
   fds, exits non-zero). The worker never calls `os.execv` before `READY`.
5. The relay waits for the handshake socket with a bounded deadline (`select`/`poll`) and reads
   exactly one message with `recvmsg(256, CMSG_SPACE(4) + CMSG_SPACE(12), MSG_CMSG_CLOEXEC)`:
   one fd slot plus 12 bytes for `struct ucred`. **Validation order (revision 6, mandatory):**
   immediately after `recvmsg` returns, parse every ancillary record and put every fd found in
   **any** `SCM_RIGHTS` record into the `fds` list — including a record with a trailing partial
   int and records delivered together with `MSG_CTRUNC`. Only after that collection do any
   checks run (`MSG_CTRUNC`/`MSG_TRUNC`, any other nonzero `msg_flags`, `data == b""`,
   credentials, record types/lengths, fd count, payload, `FD_CLOEXEC`). All checks are inside
   `try ... finally`, which closes every fd in `fds`; the single listener fd is popped from
   `fds` only after every check passes (§B.6.2). Checking `data`/`flags` before collection
   leaks delivered fds on measured paths: `data == b""` with one `SCM_RIGHTS` fd (zero-length
   payload on `SOCK_SEQPACKET`, `flags == 0`), and `MSG_CTRUNC` with one already-installed fd
   (20-byte control buffer carrying 2 fds; a 16-byte buffer sets `MSG_CTRUNC` with 0 fds).
   Fds that did not fit are discarded by the kernel; the subset that fit is delivered and must
   be closed. A `SCM_RIGHTS` cdata length that is not a multiple of 4 still yields
   `len(cdata) // 4` fds, which are collected, closed and rejected.
   - `MSG_CTRUNC` or `MSG_TRUNC` set: reject **after** collection. With a too-small control
     buffer the kernel can install a subset of fds and truncate the credential record
     (previously measured: 3 fds with room for credentials + 1 fd gives `MSG_CTRUNC` and 1
     installed fd; an even smaller buffer leaves an 8-byte `SCM_CREDENTIALS` record). Close
     every fd found in any `SCM_RIGHTS` record.
   - Ancillary records: only `(SOL_SOCKET, SCM_RIGHTS)` and exactly one
     `(SOL_SOCKET, SCM_CREDENTIALS)` of 12 bytes are accepted. Any other level/type, a second
     credentials record, or a wrong length: reject.
   - Credentials: `struct ucred` is `(pid, uid, gid)`. Require `pid > 0`,
     `pid == process.pid` (the kernel-filled TGID of the sender), `uid == os.getuid()`,
     `gid == os.getgid()`. The relay and the worker share the bwrap PID namespace
     (`--unshare-pid`, HEAD `harness.py:715` / `1332`; bwrap puts the relay under its PID-1 monitor), and the
     kernel stores the sender's TGID with `pid_vnr` at send time (net/core/scm.c), so the value
     equals `Popen.pid` (derived from kernel source and the bwrap layout; not live-tested here
     because this container has no PID namespaces, §G). The payload's `pid` is only
     cross-checked against this value.
   - File descriptors: the total number of fds across **all** `SCM_RIGHTS` records must be
     exactly 1. The kernel merges several `SCM_RIGHTS` records from one `sendmsg` into one
     record (measured: two cmsgs of 1 fd → one record with 2 fds), so "one cmsg" is not enough;
     an empty `SCM_RIGHTS` record delivers no cmsg at all (measured: `sendmsg` succeeds, 0 fds).
     On any rejection close all received fds.
   - Payload: exact data length, ASCII JSON object without duplicate keys, exactly the keys
     `v`, `pid`, `tid`; `v == 1`; `pid == tid == cred.pid == process.pid` (integers, not bools).
   - The fd has `FD_CLOEXEC` set (via `MSG_CMSG_CLOEXEC`), and optionally `readlink
     /proc/self/fd/N` is `anon_inode:[seccomp notify]` (mainline kernels create the listener
     with `anon_inode_getfile("seccomp notify", …)` and `O_CLOEXEC`; not runtime-verified here
     because `NEW_LISTENER` is unavailable on this kernel).
   The relay reads exactly one message and never skips one to wait for a later message. On any
   mismatch: kill the child, close received fds and the handshake socket, and fail the probe
   (`cannot establish seccomp listener`). On success it sets `expected_tid = cred.pid`, retains
   the listener fd, sends `b"READY"` (checking the send length), closes the handshake socket,
   and enters the notification loop.
6. **Executable path resolution (revised in revision 5; full policy in §B.8).** Resolution
   is performed by the trusted relay **inside bwrap**, cwd = `workdir`, **before** any worker,
   filter, listener or handshake exists. The parent `_execute_program` builds a trusted
   manifest (`PQR_CONFINED_RESOLVE`, JSON `{v, workdir, path, ro_roots}`) after merging base
   env, declared env and command env, so a generated `command["env"]`/`PATH` cannot override
   it. The relay validates the manifest, resolves `argv[0]` once to `resolved_exec` (absolute
   realpath, regular, executable, within an allowed root, never `/tmp`/`/proc` outside
   workdir), rejects shell/wrapper executables and `/usr/bin/env`/shell shebangs in confined
   mode, removes `PQR_CONFINED_RESOLVE` from the environment, and passes `resolved_exec` plus
   the **original** `argv` to the worker. The worker does not resolve PATH; it validates that
   `resolved_exec` is an absolute, non-NUL, regular executable path and calls
   `os.execv(resolved_exec, original_argv)` exactly once. `os.execvp`/`os.execvpe`/
   `shutil.which` and shell calls are forbidden on the confined path because multiple
   `execve` calls would consume the one-shot `CONTINUE` allowance. Absolute, relative (`./probe`)
   and bare (`java`, `node`, `mono`) names are all supported under the policy and root rules;
   any resolution failure happens before a worker is spawned, so no `execve` or notification
   occurs. The HEAD `os.execvp` at `harness.py:1097-1101` (inside the `_LAUNCHER` string) must be
   replaced when implemented; this report does not change it.
   - The environment passed to `os.execv` is the worker's current `os.environ` with
     `PQR_HANDSHAKE_FD` and `PQR_CONFINED_RESOLVE` removed; nothing in the design depends on
     `PATH` after resolution. A script whose direct interpreter is loaded by the kernel is
     still one `execve`; an `env`/shell wrapper would be a second `execve` and is rejected
     before spawning (§B.8).
   - Immediately before `os.execv`, the worker re-checks the single-thread invariant
     (`threading.get_native_id() == os.getpid()` and `/proc/self/status` `Threads: 1`) and
     that `resolved_exec` is absolute with no NUL; it exits without exec if either changed
     after `READY` (defence in depth; no target code has run yet, so it should never change).

#### Why not `SO_PEERCRED`; kernel checks and measured behaviour

- `SO_PEERCRED` returns the credentials that were in effect at the call to `connect(2)` or
  `socketpair(2)` (unix(7)). On a socketpair created by the relay before `Popen`, that is the
  relay itself. The relay's end and the worker's end both report the relay's pid; the value
  never changes when the worker sends (measured below).
- `SO_PASSCRED` + `SCM_CREDENTIALS`: with the option set on the receiving socket, the kernel
  attaches the sending process's `{pid, uid, gid}` to each message received (unix(7): "sender's
  PID, real user ID, and real group ID"). A sender that supplies `SCM_CREDENTIALS` itself is
  checked by the kernel: uid/gid must be its real, effective or saved ids, and pid its own
  TGID, unless it has `CAP_SYS_ADMIN` in the user namespace of the PID namespace
  (`scm_check_creds`, mainline net/core/scm.c:49-59; unix(7)). Measured as uid 1000 with `CapEff: 0`:
  explicit `pid = ppid` → `EPERM`, explicit `uid = 0` → `EPERM`. The worker has no capabilities
  (bwrap here does not unshare the user namespace; `NoNewPrivs: 1`), and it does not send
  `SCM_CREDENTIALS` at all.
- Worker-side `SO_PEERCRED.pid == os.getppid()` is a valid sanity check on the inherited socket
  (creator = parent relay), and nothing more. It does not authenticate any message.
- Rejected alternative: an abstract-namespace listening socket plus worker `connect()` would
  make `SO_PEERCRED` identify the connecting peer, but it needs a socket name, an `accept()`
  and a connect order before the filter is installed, with no benefit over `SO_PASSCRED`.

| Probe (repro below) | Observed | Consequence for the design |
|---|---|---|
| `socketpair` before fork; `SO_PASSCRED` on the relay end; worker later sends | relay pid 11915, worker pid 11916; `SO_PEERCRED` = `(11915, 1000, 1000)` on the relay end and on the worker end, before and after the worker's `sendmsg` | `SO_PEERCRED` is the creator's (relay's) identity; it cannot authenticate the sender |
| worker sends `b"plain"` + 1 fd without `SCM_CREDENTIALS` | `('CREDENTIALS', (11916, 1000, 1000)), ('RIGHTS', 1)` | kernel fills sender TGID/real uid/gid; equals `process.pid` |
| explicit `SCM_CREDENTIALS` from worker: own pid, ppid, uid 0 | own pid accepted (`(11916, 1000, 1000)`); ppid and uid 0 → `[Errno 1] Operation not permitted` | kernel validates sender-supplied credentials; the worker need not supply them |
| worker exits; relay reads | `b''`, flags `0x0`, `('CREDENTIALS', (0, 65534, 65534))` | EOF with `SO_PASSCRED` carries placeholder credentials; reject `pid <= 0` and empty data |
| `b"early"` sent before receiver sets `SO_PASSCRED`, read after | delivered, `('CREDENTIALS', (0, 65534, 65534))` | never rely on a late `setsockopt`; set it right after `socketpair()`, before `Popen` |
| two `SCM_RIGHTS` cmsgs (1 fd + 1 fd) in one `sendmsg` | one `('RIGHTS', 2)` record | check the total fd count == 1, not the cmsg count |
| `SCM_RIGHTS` with 0 fd bytes | `sendmsg` succeeds; receiver sees no `RIGHTS` record | a zero-fd message is possible (total fd count 0) → reject |
| unknown cmsg `(SOL_SOCKET, 0x7fff)` | `[Errno 22] Invalid argument` at `sendmsg` | kernel rejects unknown cmsg types at send; the receiver still rejects them |
| 3 fds, control buffer sized for credentials + 1 fd | flags `0x8` (`MSG_CTRUNC`), `('RIGHTS', 1)` installed | on `MSG_CTRUNC` an fd may already be installed → close all received fds and reject |
| 2 fds, control buffer sized for credentials + 2 fds | flags `0x0`, `('RIGHTS', 2)` | fd-count check rejects 2 fds |
| credentials present, control buffer 0 | flags `0x8` (`MSG_CTRUNC`), no ancdata | reject on `MSG_CTRUNC` |

The overflow ids `65534` are this host's `overflowuid`/`overflowgid`; the check must not depend
on those numbers: require `pid > 0`, `pid == process.pid`, `uid == os.getuid()`, and
`gid == os.getgid()`, so placeholder credentials fail on any host.

#### Reproduction (throwaway; run outside the repository, not committed)

Run in `<tmp>/p1c-cred-repro/repro.py` with `python3 -u repro.py` on this container:
`Linux 4.19.0-gvisor x86_64`, uid 1000, `CapEff: 0`, `NoNewPrivs: 1`, `Seccomp: 2`, `gcc`
present. `unshare --pid --fork` and `unshare --user --map-root-user` both return `Operation not
permitted`; `bwrap` is not installed. The PID values in the output are from that run.

```python
import array, os, socket, struct
U = struct.Struct("iII")  # struct ucred: pid_t, uid_t, gid_t
def pc(s): return U.unpack(s.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, U.size))
def show(tag, anc):
    out = []
    for lvl, typ, data in anc:
        if typ == socket.SCM_RIGHTS: out.append(("RIGHTS", len(data) // 4))
        elif typ == socket.SCM_CREDENTIALS:
            out.append(("CREDENTIALS", U.unpack(data) if len(data) == 12 else ("short", len(data))))
        else: out.append(("other", lvl, typ))
    print("  ", tag, out, flush=True)
def recv(s, ctl, tag):
    data, anc, flags, _ = s.recvmsg(64, ctl, socket.MSG_CMSG_CLOEXEC)
    print(tag, "data=%r flags=0x%x" % (data, flags), flush=True); show("anc", anc)
    for l, t, d in anc:
        if t == socket.SCM_RIGHTS:
            for fd in array.array("i", d): os.close(fd)
BIG = socket.CMSG_SPACE(4 * 8) + socket.CMSG_SPACE(12) + 64

# 1. socketpair created by relay before fork; SO_PASSCRED set before fork/Popen
relay, worker = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET | socket.SOCK_CLOEXEC)
relay.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
print("relay pid %d  SO_PEERCRED(relay end) before fork = %s" % (os.getpid(), pc(relay)), flush=True)
pid = os.fork()
if pid == 0:
    relay.close()
    print("worker pid %d ppid %d  SO_PEERCRED(worker end) = %s" % (os.getpid(), os.getppid(), pc(worker)), flush=True)
    worker.sendmsg([b"plain"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [worker.fileno()]))])
    for tag, cred in [("own", (os.getpid(), os.getuid(), os.getgid())),
                      ("ppid", (os.getppid(), os.getuid(), os.getgid())),
                      ("uid0", (os.getpid(), 0, os.getgid()))]:
        try:
            worker.sendmsg([b"explicit-" + tag.encode()], [(socket.SOL_SOCKET, socket.SCM_CREDENTIALS, U.pack(*cred))])
            print("worker send explicit SCM_CREDENTIALS %-4s -> ok" % tag, flush=True)
        except OSError as e:
            print("worker send explicit SCM_CREDENTIALS %-4s -> %s" % (tag, e), flush=True)
    os._exit(0)
worker.close()
recv(relay, BIG, "relay recv plain+1fd")
recv(relay, BIG, "relay recv explicit-own")
recv(relay, BIG, "relay recv after worker exit (EOF)")
print("relay pid %d  SO_PEERCRED(relay end) after worker sendmsg = %s" % (os.getpid(), pc(relay)), flush=True)
os.waitpid(pid, 0)

# 2. plain message sent before receiver sets SO_PASSCRED, read after
a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET | socket.SOCK_CLOEXEC)
b.send(b"early"); a.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
recv(a, socket.CMSG_SPACE(12), "late SO_PASSCRED (sent before flag):")

# 3. ancillary-data edge cases (same process; identity is not the point here)
a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET | socket.SOCK_CLOEXEC)
a.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
b.sendmsg([b"two"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [b.fileno()])),
                     (socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [b.fileno()]))])
recv(a, BIG, "two SCM_RIGHTS cmsgs (1 fd + 1 fd):")
try: print("0-fd SCM_RIGHTS sendmsg ->", b.sendmsg([b"zero"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, b"")]), flush=True)
except OSError as e: print("0-fd SCM_RIGHTS sendmsg ->", e, flush=True)
recv(a, BIG, "recv of 0-fd SCM_RIGHTS message:")
try: print("unknown cmsg (SOL_SOCKET, 0x7fff) sendmsg ->", b.sendmsg([b"u"], [(socket.SOL_SOCKET, 0x7fff, b"\0\0\0\0")]), flush=True)
except OSError as e: print("unknown cmsg (SOL_SOCKET, 0x7fff) sendmsg ->", e, flush=True)
b.sendmsg([b"3fd"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [b.fileno()] * 3))])
recv(a, 52, "3 fds, control buffer sized for cred + exactly 1 fd:")
b.sendmsg([b"2fd"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [b.fileno()] * 2))])
recv(a, 56, "2 fds, control buffer sized for cred + exactly 2 fds:")
b.send(b"creds-only"); recv(a, 0, "message with creds, control buffer = 0:")
```

Real output (exit status 0):

```text
relay pid 11915  SO_PEERCRED(relay end) before fork = (11915, 1000, 1000)
worker pid 11916 ppid 11915  SO_PEERCRED(worker end) = (11915, 1000, 1000)
relay recv plain+1fd data=b'plain' flags=0x0
worker send explicit SCM_CREDENTIALS own  -> ok
   anc [('CREDENTIALS', (11916, 1000, 1000)), ('RIGHTS', 1)]
relay recv explicit-own data=b'explicit-own' flags=0x0
   anc [('CREDENTIALS', (11916, 1000, 1000))]
worker send explicit SCM_CREDENTIALS ppid -> [Errno 1] Operation not permitted
worker send explicit SCM_CREDENTIALS uid0 -> [Errno 1] Operation not permitted
relay recv after worker exit (EOF) data=b'' flags=0x0
   anc [('CREDENTIALS', (0, 65534, 65534))]
relay pid 11915  SO_PEERCRED(relay end) after worker sendmsg = (11915, 1000, 1000)
late SO_PASSCRED (sent before flag): data=b'early' flags=0x0
   anc [('CREDENTIALS', (0, 65534, 65534))]
two SCM_RIGHTS cmsgs (1 fd + 1 fd): data=b'two' flags=0x0
   anc [('CREDENTIALS', (11915, 1000, 1000)), ('RIGHTS', 2)]
0-fd SCM_RIGHTS sendmsg -> 4
recv of 0-fd SCM_RIGHTS message: data=b'zero' flags=0x0
   anc [('CREDENTIALS', (11915, 1000, 1000))]
unknown cmsg (SOL_SOCKET, 0x7fff) sendmsg -> [Errno 22] Invalid argument
3 fds, control buffer sized for cred + exactly 1 fd: data=b'3fd' flags=0x8
   anc [('CREDENTIALS', (11915, 1000, 1000)), ('RIGHTS', 1)]
2 fds, control buffer sized for cred + exactly 2 fds: data=b'2fd' flags=0x0
   anc [('CREDENTIALS', (11915, 1000, 1000)), ('RIGHTS', 2)]
message with creds, control buffer = 0: data=b'creds-only' flags=0x8
   anc []
```

### B.3 State machine, PID/TID invariant and proof

#### Kernel identifiers used by the state machine

- `seccomp_notif.pid` is a **TID** (thread id): `unotif.pid = task_pid_vnr(knotif->task)` in
  `seccomp_notify_recv` (`kernel/seccomp.c`; `seccomp_unotify(2)` describes it as the thread ID
  of the target thread that triggered the notification). `pid_vnr` is relative to the task's
  active PID namespace.
- `SCM_CREDENTIALS.pid` is a **TGID** (thread-group id, what `getpid()` returns): the kernel
  fills it with `task_tgid_vnr(current)` when the worker calls `sendmsg` (`net/core/scm.c`;
  unix(7): "PID of the sending process"). The measured handshake in §B.2 shows this value.
- Both `pid_vnr` values are relative to the sender's active PID namespace. In this layout the
  relay, the worker and every thread the worker later creates share the bwrap
  `--unshare-pid` namespace (HEAD `harness.py:715` for probes, `harness.py:1332` for
  programs; the relay itself is started inside that bwrap at `harness.py:719-724` and
  `harness.py:1335-1340`), so
  `process.pid` (relay's `Popen` handle), `SCM_CREDENTIALS.pid`, `seccomp_notif.pid` and
  `/proc/<pid>` are in one PID namespace and numerically comparable. This is a **mandatory
  real-bwrap CI gate** (§B.4, §E, §F, §G): if the two sides were ever in different PID
  namespaces the values would not be comparable and the design must be re-derived, never
  relaxed. It cannot be executed in this container (no real `bwrap`, no user namespaces) and
  is marked **Not verified** here.
- Single-thread invariant: the worker is single-threaded at filter install and until the
  initial exec (`Threads: 1`, payload `pid == tid == cred.pid == process.pid`, §B.1/B.2).
  For the only thread, `TID == TGID == os.getpid() == Popen.pid == validated cred.pid`.
  `expected_tid` (the name kept from revision 3) is set to the validated
  `SCM_CREDENTIALS.pid`, i.e. the worker's **TGID**, which equals its main-thread TID only
  because of this invariant. The relay, the payload and the real-bwrap test must assert the
  invariant explicitly (`threading.get_native_id() == os.getpid()` in the worker at install,
  before listener transfer and before `execv`; `Threads: 1` in `/proc/self/status`), not
  assume it silently. `os.gettid()` is absent on Python 3.11.2 and is not used; the
  real-bwrap CI runs on x86_64 only in the first implementation to prove
  `threading.get_native_id()` maps to the kernel TID. `aarch64` is explicitly unsupported and
  fails closed at filter install (`NOTIF_MACHINES = ("x86_64",)`, revision 7) until a separate
  real aarch64 acceptance run passes (§B.6.0, §E, §G).
- The payload's `pid`/`tid` fields are only cross-checked against the kernel-filled value and
  never trusted on their own.

#### States

State is a relay-local variable, initialized only after the handshake validates (§B.2). The
target cannot read or write it (separate address space, non-dumpable relay, blocked
`ptrace`/`process_vm_*` syscalls, §B.4). `seccomp` itself is allowed (as at HEAD
`harness.py:786-789`); a target-installed filter cannot remove or supersede the filter that
notifies the relay — stacked filters are all evaluated and the relay's `USER_NOTIF` action
still fires for `execve` (a target filter can only add restrictions or self-DoS, §B.4).

| State | Meaning | Terminal? |
|---|---|---|
| `INITIAL_EXEC_PENDING` | Initial state after a validated handshake. The single `CONTINUE` allowance is unspent; no `CONTINUE` send has started. | no |
| `CONTINUE_IN_FLIGHT` | The one valid initial notification was selected and the relay is inside the `SEND CONTINUE` call (state is set **before** the call). No second `CONTINUE` may ever be issued; if a notification arrives while in this state, abort. | no (only `DENY_ALL`/`ABORTED` follow) |
| `DENY_ALL` | `SEND CONTINUE` returned `0`; the allowance is consumed. Every notification from any TID is answered `-EPERM` or dropped if stale; no path back to `CONTINUE`. | yes (allow-wise) |
| `ABORTED` | Protocol violation, unsupported kernel or setup failure: no `CONTINUE` may ever be sent, the child is killed, the listener closed, and the probe fails. | yes |

Relay-local variables (all initialized in `_relay_notif` in §B.6): `listener_fd` (validated
listener), `expected_tid` (`== cred.pid == process.pid`), `state` (one of the four states),
`machine` (`platform.machine()`, checked against `NOTIF_MACHINES = ("x86_64",)`; any other
value aborts before `READY`), `native_arch` (`AUDIT_ARCH["x86_64"] = AUDIT_ARCH_X86_64`;
the `aarch64` table entry exists only for builder unit tests), `read_fd` (payload pipe), `process` (the `Popen`
handle), `payload` (bounded `bytearray`), `oversized` (bool), `last_error` (string used only
in the failure message), `selector` (created and closed inside `_relay_notif`),
`deadline` (handshake only; no independent exec deadline inside the relay — the outer launcher
timeout kills the bwrap process group). `pending_notifications` is not a variable: the kernel
keeps unreceived notifications on the listener and the loop never exits while `process` is
alive, so there is no local queue to drain.

#### Exact transitions (one `RECV` at a time)

`ID_VALID` means `SECCOMP_IOCTL_NOTIF_ID_VALID(req.id)` returns `0`; it is called immediately
before every `SEND`. `EINTR` retries `RECV`/`SEND`/`ID_VALID` in bounded loops (max 8
attempts) and is never treated as success. Outcome names are defined in §B.6:
`ok`, `enoent`, `einprogress`, `unsupported`, `einval`, `enosys`, `eintr_exhausted`, `error`.

| Current state | Condition on the received notification | Action (in this order) | Next state |
|---|---|---|---|
| `INITIAL_EXEC_PENDING` | `req.data.nr == execve`, `req.data.arch == native_arch`, `req.pid == expected_tid`, `req.flags == 0`, `ID_VALID` returns `True` | 1. set `state = CONTINUE_IN_FLIGHT`; 2. `SEND {id, val: 0, error: 0, flags: CONTINUE}` (EINTR retried, same id, bounded). If outcome is exactly `ok`: set `state = DENY_ALL`. Any other outcome: `state = ABORTED`, set `last_error`; the `_relay_notif` cleanup (§B.6.4) kills/reaps the child, closes the listener and fds, then fails; never retry `CONTINUE` after `ENOENT`/`EINPROGRESS`/`UNSUPPORTED`/other, and never resend after EINTR exhaustion. | `DENY_ALL` only on `ok`; otherwise `ABORTED` |
| `INITIAL_EXEC_PENDING` | Any other notification: `req.pid != expected_tid`, wrong `nr`, wrong `arch`, `req.flags != 0`, or `ID_VALID` returns `False` (`ENOENT`) | Set `state = ABORTED` **before any reply**; if `ID_VALID` still returns `True`, best-effort `SEND {id, val: 0, error: -EPERM, flags: 0}` (EINTR retried; ignore `ENOENT`/`EINPROGRESS`); record `unexpected-notification`; return `ABORTED`, after which the `_relay_notif` cleanup kills/reaps and fails the probe. No `CONTINUE`. | `ABORTED` |
| `CONTINUE_IN_FLIGHT` | A notification is received while the single `CONTINUE` call is in flight (possible only if single-thread was violated) | Never send another `CONTINUE`; set `state = ABORTED` **before any reply**; best-effort `-EPERM` if the new id is valid; return `ABORTED`; the `_relay_notif` cleanup kills/reaps and fails. | `ABORTED` |
| `DENY_ALL` | Any notification, any `req.pid` (leader or any thread TID), any `nr`/`arch` | Never `CONTINUE`. Call `ID_VALID`; if `False`/`ENOENT`: drop, no response. If `True`: `SEND {id, val: 0, error: -EPERM, flags: 0}`. Outcomes `ok` or `enoent`: continue. `einprogress`, `unsupported`, `einval`, `enosys`, `eintr_exhausted`, other `error`: return `ABORTED` (cleanup kills/reaps), fail (fail closed; cannot trust reply ownership). Remain in `DENY_ALL` only after `ok`/`enoent`. | `DENY_ALL` or `ABORTED` |
| `ABORTED` | anything (loop is not re-entered; `finally` runs) | No `SEND` with `CONTINUE`; listener closed, child killed/reaped, payload fds closed; exit loop with failure. | `ABORTED` |

`RECV` outcomes while alive: a valid notification is processed per the table; `EINTR` is
retried up to 8 times, then aborts (`_NotifAbort`); `ENOENT` means the notification vanished:
in `INITIAL_EXEC_PENDING` it is a lost initial exec → `ABORTED` (`lost initial exec
notification`), and in `DENY_ALL` it is a transient stale id → continue; `EINVAL`, `EAGAIN`
and any other errno → `ABORTED`. In every abort case the `_relay_notif` cleanup (§B.6.4)
closes the listener, kills/reaps the child and fails the probe. A notification with
`req.flags != 0` is rejected by `_parse_notif` (`_NotifAbort`) before any state change and
aborts the same way. `RECV` is only called when `select` reports the listener readable; a
zeroed `seccomp_notif` buffer is passed every time. `execveat` is denied in the proposed
`_build_process_filter` (`SECCOMP_RET_ERRNO(EPERM)`, §B.6.0) and never produces a
notification, so it cannot consume or bypass the allowance; HEAD's `_install_child_filter`
(`harness.py:805-855`) allows `execveat` and is not the filter on this path.

**Loop exit invariant (revision 7).** The `select` loop leaves normally only in `DENY_ALL`
(after `SEND CONTINUE` returned `ok`) and only when the worker has exited and the payload pipe
is at EOF. Any worker exit before a successful `CONTINUE` is `ABORTED`, even if the payload
pipe is already at EOF and the payload is empty or complete: the state is checked before
`eof`/`break` in `_relay_notif` (§B.6.4). A payload alone is never evidence that the initial
exec happened. `ABORTED` is sticky; the loop exits with failure and runs the unified cleanup
of §B.6.4.

Invariant: **only the first notification from the expected worker, in state
`INITIAL_EXEC_PENDING`, for the expected `execve` syscall and native architecture, with a valid
notification id, may receive `SECCOMP_USER_NOTIF_FLAG_CONTINUE`. Every later notification for
any syscall or any TID, including after the initial exec, receives `-EPERM` and never
`CONTINUE`.** The relay never bases a decision on target-controlled pointers: no path, argv,
envp, instruction pointer or `/proc/<pid>/mem` reads. Only kernel-filled notification metadata
(`nr`, `arch`, `pid`, `id`) is checked.

#### Proof: only the first notification from the expected worker can get `CONTINUE`

1. **Single site.** `CONTINUE` is sent in exactly one row of the table: the transition
   `INITIAL_EXEC_PENDING → CONTINUE_IN_FLIGHT → DENY_ALL`, and only after all five guards hold
   (`nr`, `arch`, `req.pid == expected_tid`, `req.flags == 0`, `ID_VALID`). The state becomes
   `CONTINUE_IN_FLIGHT` **before** the `SEND`, and `DENY_ALL` only if that `SEND` returns `ok`;
   any other outcome aborts and never retries. There is no other `SEND` with `flags` containing
   `SECCOMP_USER_NOTIF_FLAG_CONTINUE`; every other response is `-EPERM` or an error response
   with `flags: 0`.
2. **The worker identity is kernel-established.** The handshake (§B.2) is read from a socket
   with `SO_PASSCRED` set before `Popen`; exactly one record must arrive, with kernel-filled
   `cred.pid == process.pid` (the `Popen` child pid, i.e. its TGID in the shared PID namespace),
   `cred.uid == os.getuid()`, `cred.gid == os.getgid()`. `expected_tid` is that value. Another
   task cannot equal it while the worker lives (live TIDs/TGIDs are unique in the PID
   namespace). If the worker dies before the first notification, the probe fails; no other
   process inherits its listener fd (close-on-exec, closed before exec, relay non-dumpable).
3. **Why the check cannot be only `req.pid`.** `req.pid` is a TID while `cred.pid` is a TGID;
   they coincide only because the worker is single-threaded and the sender is the thread-group
   leader (`TID == TGID == process.pid`). After the initial `execve` the new program runs in
   the **same thread with the same TID**: a second `execve` from the main thread again has
   `req.pid == expected_tid`. The design denies it only because the state was set to
   `DENY_ALL` before the first `CONTINUE` was sent. Do not relax the state check to a PID
   check.
4. **First-only and no rollback.** The matching transition sets `state = CONTINUE_IN_FLIGHT`
   *before* the single `SEND`; the allowance cannot be re-armed. If `SEND` returns `ok` the
   state becomes `DENY_ALL`; on `ENOENT`, `EINPROGRESS`, `EINVAL`, `ENOSYS`, exhausted `EINTR`
   or any other error the state becomes `ABORTED`, the child is killed and the probe fails —
   `CONTINUE` is never retried. Thus at most one `CONTINUE` is sent for the lifetime of the
   listener.
5. **Any non-matching notification while pending aborts.** A wrong TID, wrong syscall/arch,
   nonzero `flags` or stale ID in `INITIAL_EXEC_PENDING` sets `ABORTED` before replying; the
   `_relay_notif` cleanup then kills/reaps the child and fails the probe. The relay never
   "waits for the next notification" after a violation, so there is
   no window in which a later notification could still match an open allowance.
6. **Target cannot alter the decision.** The state is in the relay's address space; the target
   cannot ptrace/read/write the relay (non-dumpable, `ptrace`/cross-memory syscalls blocked),
   cannot open the relay's listener fd (close-on-exec, non-dumpable relay, fd not in target),
   and cannot forge notification metadata (kernel fills `pid` from the task). `clone` without
   `CLONE_THREAD` is denied by the filter and `clone3` returns `ENOSYS`, so no forked child can
   race the single allowed call.

#### After the initial exec: any TID, including pthreads, is always refused

- There are no threads at filter install (`Threads: 1` checked before `NEW_LISTENER`; the
  worker runs no target code before exec), so no pre-existing thread shares the filter.
- The target may create threads after exec (the proposed `_build_process_filter` allows
  `clone` only with `CLONE_THREAD`; `fork`, `vfork` and other `clone` flags get `EPERM`,
  `clone3` gets `ENOSYS`). `seccomp(2)`: filters are inherited by threads created with
  `clone(2)`,
  and a filter installed with `NEW_LISTENER` has one shared listener for the filter; a
  `clone(CLONE_THREAD)` task shares the same filter and therefore the same listener fd.
- By the time target code runs, the relay has already set `state = DENY_ALL` (step 4 above).
  For every thread — leader or pthread — the relay follows the `DENY_ALL` row: `-EPERM`, never
  `CONTINUE`. A non-leader thread has `req.pid == its TID != TGID == expected_tid`, so it
  would also fail the PID guard; the leader's second `execve` keeps `req.pid == expected_tid`
  and is denied by the state. Both guards fail closed independently.
- The main thread's TID survives `execve`, so a repeated `execve`/`fexecve`/wrapper `exec` in
  the new image is a second notification with the same `req.pid`; it is denied by `DENY_ALL`.
- If an unexpected-TID notification were ever observed while still `INITIAL_EXEC_PENDING`
  (only possible if the single-thread invariant were broken), it moves the relay to `ABORTED`
  and fails the probe; it never receives `CONTINUE` and never leaves the allowance pending.

### B.4 Races, failures and edge cases

| Case | Behaviour / proof |
|---|---|
| Unexpected PID/TID while `INITIAL_EXEC_PENDING` | Only possible if the single-thread invariant or handshake identity were broken. The relay sets `ABORTED` before replying, sends `-EPERM` if the id is valid, kills the child and fails the probe (§B.3). It never waits for a later notification with the allowance still pending. |
| Second `execve` from the same main-thread TID after initial exec | After `execve` the main thread keeps its TID, so `req.pid == expected_tid` again. Denied only because `state` was set to `CONTINUE_IN_FLIGHT` before the single `CONTINUE` and `DENY_ALL` after `ok`; the state check must never be reduced to a PID check. |
| pthread / `clone(CLONE_THREAD)` `execve` | Allowed to create the thread; threads inherit the filter and share its listener. `req.pid` is the new thread's TID (`task_pid_vnr`), which differs from the leader's TGID (`expected_tid`), and the state is already `DENY_ALL`. Always `-EPERM`; never `CONTINUE`. |
| Duplicate notification or repeated ID | In `DENY_ALL`, a stale id gets no response; a fresh notification gets `-EPERM`. `SEND` returning `ENOENT` is dropped; `SEND` returning `EINPROGRESS` in `DENY_ALL` is a fatal `ABORTED` (it means another replier touched the notification, which the single-replier design never does); it never turns into `CONTINUE`. In `CONTINUE_IN_FLIGHT` any received notification aborts. |
| Handshake fd layout (`hs == 4`) | Measured on Python 3.11.2: `socketpair()` first gets fds 3 and 4, then `os.pipe()` gets 5 and 6, so the worker's socket is 4. `os.dup2(4, 4, inheritable=False)` calls `dup3(2)` and returns `EINVAL`; the worker must use `os.set_inheritable(4, False)` when `hs == 4`, verify `FD_CLOEXEC`, and leave fd 4 open. For `hs != 4`, `os.dup2(hs, 4, inheritable=False)` then `os.close(hs)`. Bad or out-of-range `PQR_HANDSHAKE_FD` fails closed before filter install. |
| Confined path resolution | Performed only by the trusted relay before worker/filter/handshake (§B.8); manifest is built by the parent after env merging and removed before worker spawn. Absolute `argv[0]` must realpath under workdir or a read-only bind root; relative names must realpath inside workdir; bare names resolve only on the manifest's trusted `path` (never user/command `PATH`, never workdir/tmp). Symlink escapes, non-regular files, non-executables, `/usr/bin/env` and shell/wrapper shebangs fail before any worker exists. Original `argv[0]` is preserved. |
| Listener-fd transfer failure | Worker sees `sendmsg` error/partial send and exits without exec; relay gets no valid fd, kills child, reports failure. No target runs. |
| Acknowledgement lost / timeout | Worker waits for `READY` (`recvmsg`, no flags, no ancdata, exact bytes) with a bounded deadline; absent/wrong ack means no exec, worker exits. Relay kills child on handshake failure. |
| Sender identity (`SO_PEERCRED`) | Never used to authenticate a message. On a pre-`Popen` socketpair `SO_PEERCRED` is the creator's (relay's) pid on both ends (measured); `SO_PEERCRED.pid == process.pid` never holds. The worker checks `SO_PEERCRED.pid == os.getppid()` once on its inherited socket (creator = parent relay), nothing more. |
| Missing / placeholder `SCM_CREDENTIALS` | A message sent before `SO_PASSCRED` was set, or read at EOF, arrives with `(0, overflowuid, overflowgid)` (measured `(0, 65534, 65534)`). The relay requires one 12-byte record with `pid == process.pid > 0`, `uid == os.getuid()`, `gid == os.getgid()`; otherwise kill child and fail closed. `SO_PASSCRED` is set right after `socketpair()`, before `Popen`, so no worker message can precede it. |
| Sender-supplied (forged) `SCM_CREDENTIALS` | Kernel `scm_check_creds` (net/core/scm.c:49-59; unix(7)): uid/gid must be the sender's real/effective/saved ids and pid its own TGID unless it holds `CAP_SYS_ADMIN` in the PID namespace's user namespace. Measured as uid 1000, `CapEff: 0`: explicit `pid = ppid` and explicit `uid = 0` → `EPERM`. The worker has no capabilities (bwrap here does not unshare the user namespace; `NoNewPrivs: 1`) and does not send `SCM_CREDENTIALS` at all. |
| Truncated ancillary data (`MSG_CTRUNC`) | Control buffer smaller than the ancillaries sent: the kernel sets `MSG_CTRUNC` and may install a subset of fds (revision-5 measurement: 3 fds with room for credentials + 1 fd → `MSG_CTRUNC`, 1 fd installed; buffer for credentials only → `MSG_CTRUNC`, credentials cut to 8 bytes. Revision-6 measurement on the same container: `recvmsg(64, 20)` for 2 fds → `flags=0x8`, anc contains one fd; `recvmsg(64, 16)` → `flags=0x8`, anc empty). **Revision 6 fix:** every fd in every `SCM_RIGHTS` record is collected before `MSG_CTRUNC`/flags/EOF are examined; the relay then rejects any `MSG_CTRUNC`/`MSG_TRUNC`, and `finally` closes every collected fd. The previous ordering (flags check before the anc loop) leaked the fd on the 20-byte-buffer path. |
| Zero-length payload with `SCM_RIGHTS` in the handshake | Measured on Python 3.11.2 / Linux 4.19.0-gvisor: `sendmsg([b""], SCM_RIGHTS[1 fd])` on `SOCK_SEQPACKET` arrives as `data == b""`, `flags == 0`, one `SCM_RIGHTS` record with 1 fd. Collection runs before the `data == b""` EOF check, so the fd is collected, `finally` closes it, and the relay fails with `handshake EOF` without leaking an fd. This was the second leak path in the revision-5 ordering. |
| Unexpected `msg_flags` (other than `MSG_CTRUNC`/`MSG_TRUNC`), malformed `SCM_RIGHTS` trailing bytes, or unknown ancillary types | Same rule: collect every fd first, then raise; `finally` closes the collected fds. `SCM_RIGHTS` cdata is parsed as `len(cdata) // 4` native ints even when `len(cdata) % 4 != 0`, so a good fd in a malformed record is never orphaned. |
| Multiple, zero or extra fds | Two `SCM_RIGHTS` cmsgs in one `sendmsg` are merged into one record with 2 fds (measured); an empty `SCM_RIGHTS` cmsg sends no record (measured). The relay requires total fd count == 1 and rejects any other cmsg level/type (unknown types are `EINVAL` at send, measured). |
| Invalid or repeated handshake message | The relay reads exactly one message and never skips one. Wrong pid (`SCM_CREDENTIALS.pid != process.pid`), wrong/duplicate-key payload, wrong length, or unexpected cmsg: kill child and fail (`cannot establish seccomp listener`); no `READY` is sent, so the worker never execs. |
| Worker in a different PID namespace (**mandatory real-bwrap CI gate**) | Not the current layout: the relay and the worker share the bwrap PID namespace (`--unshare-pid`, HEAD `harness.py:715` and `1332`; relay launched at `harness.py:719-724` and `1335-1340`). `SCM_CREDENTIALS.pid`, `seccomp_notif.pid` and `Popen.pid` are all `pid_vnr` values in that one namespace; if bwrap flags ever changed so they differed, the equality would fail closed and the check must be re-derived — never relaxed. The real-bwrap CI job must assert that relay and worker have the same `/proc/<pid>/ns/pid` inode and fail (not skip) if `bwrap`/PID namespaces are unavailable (`PQR_REQUIRE_BWRAP=1`, §E). Not verified in this container. |
| Relative or bare executable | Never resolved by the worker: the relay resolves `argv[0]` once (§B.8) to an absolute realpath before any filter/listener/worker, passes `resolved_exec` plus the original `argv`, and the worker calls `os.execv(resolved_exec, original_argv)` exactly once. `os.execvp`/`execvpe`/`shutil.which` and shell wrappers are forbidden on the confined path because a PATH search can issue multiple `execve` calls and consume the one-shot allowance. Current HEAD uses `os.execvp` (`harness.py:1097-1101`) and must be replaced when implemented. |
| Relay death | The kernel closes the relay's listener; a blocked or later `SECCOMP_RET_USER_NOTIF` syscall returns `ENOSYS` (documented seccomp(2) behaviour), so `execve` cannot run. The runner's existing timeout/process-group kill cleans up; fail closed, never allow. |
| Listener close | Only the relay holds the listener after the handshake; closing it has the same `ENOSYS` effect. Target cannot close the relay's fd. |
| Listener fd unreachable by target | Kernel sets close-on-exec; worker closes its copy before exec; handshake fd is closed before exec; `execv` targets a fresh image. The relay is non-dumpable (`_harden`, HEAD `harness.py:1073-1079`, called at `harness.py:1104`, inside the `_LAUNCHER` string), so `/proc/<relay>/fd/N`, `pidfd_getfd` and ptrace access checks fail. Even if the target kills the relay, the listener closes and `execve` gets `ENOSYS` (fail closed). |
| `EINTR` | Retry `RECV`/`SEND`/`ID_VALID` on `EINTR` in bounded loops (max 8). `RECV` returning `ENOENT` (or `None` after retries) while `INITIAL_EXEC_PENDING` means the initial call is lost/interrupted: set `ABORTED`, kill the child, fail; never `CONTINUE`. `SEND CONTINUE` retries the same id on `EINTR`, but exhausted retries (`eintr_exhausted`) set `ABORTED` and never resend. In `DENY_ALL`, `RECV`/`SEND` `ENOENT` and `SEND EINTR`-retried requests are not an allow and are dropped/retried per the §B.6.3 matrix; `SEND EINPROGRESS` aborts. Never treat an interrupted initial notification as `CONTINUE`. |
| Stale notification (`ID_VALID` → `ENOENT`) | PID/TID reuse cannot redirect the response: the kernel matches the notification cookie (`id`), and the relay checks `ID_VALID` immediately before `SEND`. In `DENY_ALL` an invalid ID is dropped (old target dead; no new target process inside the sandbox). In `INITIAL_EXEC_PENDING` an invalid ID is a protocol failure: set `ABORTED`, kill the child, fail; no `CONTINUE`. |
| Timeout | The relay services notifications while the launcher enforces the run timeout; a target blocked in `execve` is killed with the process group on timeout. A timed-out initial exec is a failed run, not a reproduced finding. |
| No listener fd / old kernel | `seccomp(NEW_LISTENER)` returning `EINVAL`, `ENOSYS`, `EPERM` or another `OSError`, or `NOTIF_SEND` rejecting `CONTINUE` (`EINVAL`, kernel 5.0–5.4; `ENOSYS` if the feature is unavailable), is `seccomp-user-notif-unsupported`: fail closed with that explicit reason before any target runs; no allow fallback, no plain-filter fallback and no ptrace fallback. A missing/unsupported architecture (`platform.machine()` not in `NOTIF_MACHINES = ("x86_64",)`, so `aarch64` too) fails closed before install (`seccomp-user-notif-unsupported: machine aarch64 not enabled`). |
| Target threads / state changes | Target can create threads (`clone` is allowed only with `CLONE_THREAD` by the proposed `_build_process_filter`) only after the initial exec, when state is `DENY_ALL`; threads inherit the filter and share its listener, `req.pid` is the calling thread's TID (`task_pid_vnr`) and differs from the leader's TGID, and every thread's `execve` hits the same listener and is denied with `-EPERM`. `ptrace`, `process_vm_readv/writev` and `pidfd_send_signal` are in `BLOCKED` (HEAD `harness.py:786-789`, inside `_SUPERVISOR`; the proposed builder keeps the same tables); **`seccomp` (317/277) and `pidfd_getfd` (438) are not** (revision-6 correction; §B.4.1). Stacking another seccomp filter cannot relax the inherited `USER_NOTIF` filter, and `/proc/<relay>/fd` plus `pidfd_getfd` fail because the relay is non-dumpable and the target has no `CAP_SYS_PTRACE`. There is no shared memory between target and relay state. |
| Target privileged actions | No `CONTINUE` is ever issued for a later syscall; `execveat` stays `-EPERM`; `fexecve`/`memfd_create` helpers either hit blocked syscalls or `execveat`/second `execve` and fail. |
| Target path/argv injection | Relay never reads target memory or arguments for a decision; the only allowed call is the pinned worker's first `execve`. `seccomp_unotify(2)` warns `CONTINUE` is race-prone for policy; here the worker is single-threaded and blocked before executing any instruction, is non-dumpable, and lives in a PID namespace with only the trusted relay/worker. |

Known limitation to keep explicit: `CONTINUE` still executes the blocked syscall after the
response, and the kernel does not re-check the arguments. This design makes that acceptable
only for the one pinned initial exec under the single-thread/non-dumpable assumptions above; it
must not expand to inspecting or allowing later target `execve` calls by path/argv.

#### B.4.1 Target cannot relax `USER_NOTIF` or reach the relay's listener (revision 6)

**Fact check against HEAD `4e6d37f`.** `BLOCKED` (HEAD `pqreadiness/harness.py:786-789`,
inside the `_SUPERVISOR` source string; the working-tree `harness.py:95-98` has the same
values at module level) is:

| arch | blocked syscalls (numbers) |
|---|---|
| x86_64 | 62 `kill`, 101 `ptrace`, 129 `rt_sigqueueinfo`, 200 `tkill`, 234 `tgkill`, 297 `rt_tgsigqueueinfo`, 310 `process_vm_readv`, 311 `process_vm_writev`, 424 `pidfd_send_signal` |
| aarch64 | 117 `ptrace`, 129 `kill`, 130 `tkill`, 131 `tgkill`, 138 `rt_sigqueueinfo`, 240 `rt_tgsigqueueinfo`, 270 `process_vm_readv`, 271 `process_vm_writev`, 424 `pidfd_send_signal` |

`seccomp` (317 on x86_64, 277 on aarch64), `pidfd_open` (434) and `pidfd_getfd` (438) are
absent from both rows (verified in `/usr/include/x86_64-linux-gnu/asm/unistd_64.h` and
`/usr/include/asm-generic/unistd.h`; same numbers on both architectures). The revision-5
sentence claiming `seccomp` was blocked was wrong.

**Why an added seccomp filter cannot allow a syscall.** A target can call
`seccomp(SECCOMP_SET_MODE_FILTER, ...)` (no privilege is needed once `no_new_privs` is set;
in the proposed confined path `install_process_filter_notif()` sets it before installing the
listener filter, while HEAD's `_install_child_filter()` sets it only in the supervisor's
probe child at `harness.py:851`), but seccomp only ever adds filters:

1. Every filter in the thread's tree is evaluated (newest first) and the kernel uses the
   **lowest action value**, i.e. the most restrictive action, regardless of installation order
   (`seccomp_run_filters`). `SECCOMP_RET_USER_NOTIF` is `0x7fc00000`; `SECCOMP_RET_ALLOW` is
   `0x7fff0000`. A new filter returning `ALLOW` for `execve` therefore loses to the inherited
   `USER_NOTIF` filter: `execve` still notifies the relay. A new filter returning `ERRNO`
   (`0x00050000`) or `KILL*` only denies the target's own syscall (fail-closed).
2. Filters cannot be removed or replaced: there is no uninstall operation, and
   `PR_SET_NO_NEW_PRIVS` cannot be cleared once set.
3. A new filter returning `USER_NOTIF` **without** `SECCOMP_FILTER_FLAG_NEW_LISTENER` has no
   listener; the kernel resolves it as `ENOSYS` for the target's syscall, which denies a
   second `execve` (fail-closed) and never executes it.
4. A new filter returning `USER_NOTIF` **with** `NEW_LISTENER` is refused with `EBUSY` while
   the thread's filter tree already contains a listener filter (man seccomp(2): at most one
   listener filter per thread/tree). This matters because for equal `USER_NOTIF` actions the
   kernel keeps the newest matching filter (`linux/seccomp.h`: "For SECCOMP_RET_USER_NOTIF
   filters acting on the same syscall, the most recently added filter takes precedence"),
   which would let a target-side listener answer its own `execve` if a future kernel allowed
   two listeners. The real-bwrap test `test_real_bwrap_self_seccomp_cannot_relax_notification`
   (§F.2 item 8, case (d)) asserts `EBUSY`; if it ever fails, this design must be re-reviewed
   before confinement is enabled on that kernel.

**Why `/proc/<relay>/fd/<n>` and `pidfd_getfd` still fail.** The relay calls
`prctl(PR_SET_DUMPABLE, 0)` in `_harden()` (HEAD `harness.py:1073-1079`, called at
`harness.py:1104`, inside `_LAUNCHER`) before it starts the worker. The bwrap invocation (HEAD
`harness.py:700-724` for probes and `harness.py:1322-1340` for programs) uses `--unshare-net
--unshare-pid --unshare-ipc --unshare-uts`, with no `--unshare-user` and no capability flags. The expected
target state is the same uid with `CapEff = 0` (bwrap drops capabilities; no `CAP_SYS_PTRACE`,
bit 19). A non-dumpable task is accessible only with `CAP_SYS_PTRACE` in the target's user
namespace: `open`/`readlink` on `/proc/<relay>/fd/<n>` and `/proc/<relay>/mem` fail `EACCES`
(`PTRACE_MODE_READ_FSCREDS`), and `pidfd_getfd(pidfd, fd, 0)` fails `EPERM`
(`ptrace_may_access(..., PTRACE_MODE_ATTACH_REALCREDS)`). `pidfd_open` (434) is not blocked
and may succeed; it only opens a pid handle. Revision 6 does **not** add any syscall to
`BLOCKED`: the denial rests on "same uid, non-dumpable, no `CAP_SYS_PTRACE`", not on blocking
`pidfd_open`/`pidfd_getfd`. Adding 434 or 438 to `BLOCKED` would be a separate change with
its own justification (the tests above must fail without it) and compatibility check (some
probe runtimes, for example Go's `os/exec` on Linux 5.5+ or systemd, use `pidfd_open`), plus
report regeneration; revision 5's bwrap config remains unchanged. A bwrap change that adds
`--unshare-user`/`--cap-add` would break the "same uid, `CapEff = 0`" premise and would
require `BLOCKED` or a different containment first. The real-bwrap tests
`test_real_bwrap_target_cannot_open_relay_proc_fds` and
`test_real_bwrap_target_pidfd_getfd_denied` (§F.2 items 14-15) assert same uid, `CapEff` has
no `CAP_SYS_PTRACE`, and both denials; they fail closed if any condition is not met. This
condition has not been run here: this computer has no bubblewrap (`unshare -Ur` is denied by
its seccomp filter).

### B.5 Why not `TSYNC` with `NEW_LISTENER`

`TSYNC` would require `TSYNC_ESRCH` (Linux 5.7+) when combined with `NEW_LISTENER`; without it
the call returns `EINVAL`. On a guaranteed single-threaded worker `TSYNC` provides no additional
protection, and adding `TSYNC_ESRCH` would raise the minimum kernel further and introduce an
`ESRCH` path to test. The single-thread runtime check plus `NEW_LISTENER` alone is simpler and
fail-closed. The existing non-listener filter installs (preamble, supervisor child) keep their
current `TSYNC` path; only the worker's listener filter uses the new helper.

### B.6 Proposed pseudocode (not applied) — complete revision 7 listing

Baseline: HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`. All snippets are design text,
**NOT APPLIED**. Every name used below is defined in this section, or is an existing member
of the `_LAUNCHER`/`_SUPERVISOR` source strings at HEAD. Nothing below is a host module
attribute at HEAD.

Where each name lives:

- **Existing at HEAD, inside source strings (not importable from the host module):**
  `_LAUNCHER` (`harness.py:1005-1168`) defines `_limits`, `_apply_limits`, `_parse`,
  `_write_all`, `_fail`, `_harden`, `_exec_worker`, `_relay`, `main`; `_SUPERVISOR`
  (`harness.py:778-1002`) defines `BLOCKED`, `ARCH`, `_install_child_filter`. The names
  `SeccompInstallError`, `_build_process_filter`, `install_process_filter`,
  `SECCOMP_SYSCALL` and `EXECVE_SYSCALL` do **not** exist at HEAD in any scope.
- **Proposed new module-level string in `pqreadiness/harness.py`:** `_SECCOMP_SOURCE`. It
  holds every seccomp-notif constant, ctypes struct, `SeccompInstallError`,
  `_build_process_filter`, `install_process_filter_notif` and the relay-side helpers. It is
  composed into the generated `workdir/_pqr_launch.py`, so the relay and the worker (two
  processes of that same file) execute the same definitions. It is never executed in the
  host harness process.
- **Proposed additions to the generated launcher:** `_relay_notif`, `_exec_worker_notif`,
  `_recv_listener_fd`, `_notif_recv`, `_notif_id_valid`, `_notif_send`,
  `_handle_notification`, `_kill_child`, `_parse_notif`, the `STATE_*` names and the
  `--pqr-confine` branch of `main`. `SeccompInstallError` is defined in `_SECCOMP_SOURCE`
  (inside the generated file), **not** at `harness.py:110`.

Proposed state names: `STATE_INITIAL = "INITIAL_EXEC_PENDING"`,
`STATE_IN_FLIGHT = "CONTINUE_IN_FLIGHT"`, `STATE_DENY = "DENY_ALL"`,
`STATE_ABORTED = "ABORTED"`, `MAX_PAYLOAD = existing payload limit` (`harness.py:1008`,
inside `_LAUNCHER`), `HANDSHAKE_TIMEOUT = 5.0`, `IOCTL_RETRY_LIMIT = 8`.

#### B.6.0 Placement against HEAD `4e6d37f`, low-level ABI, and comparison with `_install_child_filter`

Placement table (every entry is proposed unless marked "HEAD"):

| Component | At HEAD `4e6d37f` | Revision 7 proposed location | How it reaches relay/worker inside bwrap |
|---|---|---|---|
| `SeccompInstallError` | **absent** (the working tree has it at `harness.py:110`; that is not HEAD) | class inside module-level `_SECCOMP_SOURCE` | implicitly in the generated `_pqr_launch.py`; unit tests obtain it by `exec`ing `_SECCOMP_SOURCE` text in a fresh dict, not by `from harness import SeccompInstallError` |
| `_build_process_filter`, `install_process_filter_notif`, ABI structs/constants, `NOTIF_MACHINES` | **absent** (working tree `_build_process_filter` at `harness.py:113`, `install_process_filter` at `harness.py:192`; not HEAD) | inside `_SECCOMP_SOURCE` | same generated file, where a new `_launcher_source()` substitutes `_SECCOMP_SOURCE` for a placeholder at the top of `_LAUNCHER`; used by both write points (`harness.py:685`, `harness.py:1284`) |
| `_relay_notif`, `_exec_worker_notif`, `_recv_listener_fd`, `_notif_*`, `_handle_notification`, `_kill_child` | **absent**; HEAD `_relay` (`harness.py:1103-1153`) only copies stdout/stderr payload, `_exec_worker` (`harness.py:1081-1101`) only sets limits and calls `os.execvp` | inside `_LAUNCHER` (or `_SECCOMP_SOURCE`), called from `_relay`/`main` when `--pqr-confine` is passed | relay = `_pqr_launch.py --pqr-relay --pqr-confine` process; worker = child `python -s -B <same _pqr_launch.py> --pqr-exec --pqr-confine --pqr-resolved <abs> <argv>`; `__file__` is the workdir copy, readable inside bwrap |
| `_apply_limits`, `_harden`, `_fail`, `_parse`, `_write_all` | exist **inside** `_LAUNCHER` string (`harness.py:1020`, `1073`, `1066`, `1036`, `1057`), not module functions | unchanged; invoked from the proposed worker/relay code in the same file | `workdir/_pqr_launch.py` written at `harness.py:685` and `1284` |
| `_SUPERVISOR` (`BLOCKED`, `ARCH`, `_install_child_filter`) | exists inside `harness.py:778-1002`; `_install_child_filter` is a nested function used as `preexec_fn` at `harness.py:967` | unchanged; the probe path (`_execute_probe`) does not pass `--pqr-confine` in this revision | `workdir/_pqr_supervisor.py` written at `harness.py:684` |
| `main()` dispatch of `_LAUNCHER` | at HEAD has no `--pqr-confine`, no `--pqr-resolved` flags (checked: neither token occurs in HEAD `harness.py`) | add the branch in the generated file | same file |

This placement is the answer to "where does `SeccompInstallError` come from": it is a class in
the proposed `_SECCOMP_SOURCE` string, written into `workdir/_pqr_launch.py` at the two
existing write points and seen by both relay and worker because both processes start from that
generated file. It is not added to the host module's import surface and is not claimed to
exist at HEAD.

Comparison of the proposed filter builder with the **actual HEAD filter**:

| Rule | HEAD `_install_child_filter` (`harness.py:805-855`, inside `_SUPERVISOR`) | Proposed `_build_process_filter(machine, deny_exec=False, notif_exec=True)` |
|---|---|---|
| Definition site | nested inside `_SUPERVISOR` source string; only `_pqr_supervisor.py` has it | module-level text in `_SECCOMP_SOURCE`, composed into `_pqr_launch.py` |
| Install call | `prctl(PR_SET_NO_NEW_PRIVS, 1)` (`harness.py:851`) then `prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &program)` (`harness.py:853`), no flags, no listener fd | `prctl(PR_SET_NO_NEW_PRIVS, 1)` then `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &fprog)`; no TSYNC; returns listener fd (`fd >= 5`, else `SeccompInstallError`) |
| Architecture | `ARCH.get(machine)` accepts `x86_64` and `aarch64`; arch mismatch and x32/high nr denied | same arch/x32 checks, then explicit policy gate `NOTIF_MACHINES = ("x86_64",)`: `aarch64` raises `SeccompInstallError("seccomp-user-notif-unsupported: machine aarch64 not enabled (x86_64-only until the aarch64 acceptance run)")` inside `_build_process_filter(..., notif_exec=True)` and again before `_assert_notif_abi`/`NEW_LISTENER` in `install_process_filter_notif()` |
| `execve` | allowed (falls through to `ALLOW`) | `SECCOMP_RET_USER_NOTIF`; the one initial exec is continued by the relay, every later exec is denied (§B.3) |
| `execveat` | allowed at HEAD | `SECCOMP_RET_ERRNO(EPERM)` |
| `fork`, `vfork` | allowed at HEAD | `SECCOMP_RET_ERRNO(EPERM)` |
| `clone` | allowed at HEAD | allows only `CLONE_THREAD`, else `EPERM` |
| `clone3` | allowed at HEAD | `ENOSYS` (`SECCOMP_RET_ERRNO(ENOSYS)`) |
| `prlimit64` | pid 0 only (low word, `harness.py:833-834`); write (`new_limit != NULL`) allowed **only** for resource `RLIMIT_CPU` (`0`, `harness.py:835-836`); read-only query (`new_limit == NULL`, low and high words zero, `harness.py:837-840`) allowed for any resource; every other request denied. BPF checks the pointer only, never whether a value is lowered | identical rule: `PRLIMIT_WRITE_RESOURCES = (0,)`, query allowed for any resource, pid 0 only; no lowering check (see §B.6.0 rules and §Revision 8) |
| `BLOCKED` list | x86_64 `(62, 101, 129, 200, 234, 297, 310, 311, 424)`; aarch64 `(117, 129, 130, 131, 138, 240, 270, 271, 424)` (`harness.py:786-789`) | identical `BLOCKED` tables and deny rule (kept) |
| Default | `SECCOMP_RET_ALLOW` | `SECCOMP_RET_ALLOW` |

So the proposed builder is not HEAD's builder under another name: it adds `notif_exec`, the
`execveat`/`clone`/`clone3`/`fork`/`vfork` rules and the x86_64-only `NOTIF_MACHINES` gate,
and it is defined as design text in §B.6.0/§B.6.1 rather than reused from the working tree.
The one item revision 6 correctly reused from HEAD is the existing `BLOCKED` table; at HEAD it
lives in `_SUPERVISOR` (`harness.py:786-789`), not at module level `harness.py:95-98`.

Checked against `/usr/include/linux/seccomp.h`, `/usr/include/linux/audit.h`,
`/usr/include/linux/elf-em.h`, `/usr/include/asm-generic/unistd.h` and
`/usr/include/x86_64-linux-gnu/asm/unistd_64.h` in this container. The ABI constants below are
proposed definitions in `_SECCOMP_SOURCE`; they do not exist at HEAD. These struct sizes
and ioctl encodings are identical on x86_64 and aarch64; the first implementation enables
`x86_64` only and rejects `aarch64` fail closed until the acceptance run of §E/§G passes.

```python
# Proposed ABI definitions (inside _SECCOMP_SOURCE) — NOT APPLIED
import ctypes, errno, os, platform
class SeccompInstallError(Exception): pass    # fail-closed; worker calls _fail(str(exc)) before execv
NOTIF_MACHINES = ("x86_64",)                 # revision 7: aarch64 explicit fail-closed
DENY = 0x00050001
ENOSYS_RET = 0x00050026
ALLOW = 0x7FFF0000
AUDIT_ARCH = {"x86_64": 0xC000003E, "aarch64": 0xC00000B7}
# AUDIT_ARCH_X86_64 = EM_X86_64 (62) | 64BIT | LE; AUDIT_ARCH_AARCH64 = EM_AARCH64 (183) | 64BIT | LE.
BLOCKED = {                                   # same values as HEAD _SUPERVISOR harness.py:786-789
    "x86_64": (62, 101, 129, 200, 234, 297, 310, 311, 424),
    "aarch64": (117, 129, 130, 131, 138, 240, 270, 271, 424),
}
PRLIMIT64 = {"x86_64": 302, "aarch64": 261}
SECCOMP_SYSCALL = {"x86_64": 317, "aarch64": 277}
CLONE_SYSCALL = {"x86_64": 56, "aarch64": 220}
CLONE3_SYSCALL = {"x86_64": 435, "aarch64": 435}
EXECVE_SYSCALL = {"x86_64": 59, "aarch64": 221}
EXECVEAT_SYSCALL = {"x86_64": 322, "aarch64": 281}
FORK_SYSCALL = {"x86_64": 57, "aarch64": None}
VFORK_SYSCALL = {"x86_64": 58, "aarch64": None}
CLONE_THREAD = 0x00010000
PRLIMIT_WRITE_RESOURCES = (0,)    # RLIMIT_CPU only, exactly as HEAD harness.py:824,836; no lowering check

PR_SET_NO_NEW_PRIVS = 38
PR_GET_DUMPABLE = 3
PR_SET_DUMPABLE = 4
SECCOMP_SET_MODE_FILTER = 1
SECCOMP_GET_NOTIF_SIZES = 3                   # seccomp(GET_NOTIF_SIZES, 0, &sizes); Linux >= 5.0
SECCOMP_FILTER_FLAG_NEW_LISTENER = 1 << 3     # 8; TSYNC (1 << 0) is NOT used here
SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_ERRNO = 0x00050000
SECCOMP_RET_USER_NOTIF = 0x7FC00000
SECCOMP_USER_NOTIF_FLAG_CONTINUE = 1

BPF_LD_W_ABS = 0x20       # BPF_LD | BPF_W | BPF_ABS
BPF_JMP_JEQ_K = 0x15      # BPF_JMP | BPF_JEQ | BPF_K
BPF_JMP_JSET_K = 0x45     # BPF_JMP | BPF_JSET | BPF_K
BPF_RET_K = 0x06          # BPF_RET | BPF_K
BPF_MAXINSNS = 4096

EPERM = errno.EPERM       # positive errno constants, compared with exc.errno / errno
ENOENT = errno.ENOENT
EINPROGRESS = errno.EINPROGRESS
EINVAL = errno.EINVAL
ENOSYS = errno.ENOSYS
EINTR = errno.EINTR
EBUSY = errno.EBUSY       # second NEW_LISTENER filter in the same filter tree

class _SockFilter(ctypes.Structure):
    _fields_ = [("code", ctypes.c_uint16), ("jt", ctypes.c_uint8),
                ("jf", ctypes.c_uint8), ("k", ctypes.c_uint32)]

class _SockFprog(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.POINTER(_SockFilter))]

class _SeccompData(ctypes.Structure):
    _fields_ = [("nr", ctypes.c_int), ("arch", ctypes.c_uint32),
                ("instruction_pointer", ctypes.c_uint64),
                ("args", ctypes.c_uint64 * 6)]

class _SeccompNotif(ctypes.Structure):
    _fields_ = [("id", ctypes.c_uint64), ("pid", ctypes.c_uint32),
                ("flags", ctypes.c_uint32), ("data", _SeccompData)]

class _SeccompNotifResp(ctypes.Structure):
    _fields_ = [("id", ctypes.c_uint64), ("val", ctypes.c_int64),
                ("error", ctypes.c_int32), ("flags", ctypes.c_uint32)]

class _SeccompNotifSizes(ctypes.Structure):
    _fields_ = [("seccomp_notif", ctypes.c_uint16),
                ("seccomp_notif_resp", ctypes.c_uint16),
                ("seccomp_data", ctypes.c_uint16)]

_IOC_DIRSHIFT, _IOC_SIZESHIFT, _IOC_TYPESHIFT, _IOC_NRSHIFT = 30, 16, 8, 0
_IOC_WRITE, _IOC_READ = 1, 2

def _ioc(direction, ctype, nr, size):
    return ((direction << _IOC_DIRSHIFT) | (size << _IOC_SIZESHIFT)
            | (ord(ctype) << _IOC_TYPESHIFT) | (nr << _IOC_NRSHIFT))

SECCOMP_IOCTL_NOTIF_RECV = _ioc(_IOC_READ | _IOC_WRITE, "!", 0, ctypes.sizeof(_SeccompNotif))
SECCOMP_IOCTL_NOTIF_SEND = _ioc(_IOC_READ | _IOC_WRITE, "!", 1, ctypes.sizeof(_SeccompNotifResp))
SECCOMP_IOCTL_NOTIF_ID_VALID = _ioc(_IOC_WRITE, "!", 2, 8)  # SECCOMP_IOW(2, __u64)
_SECCOMP_NOTIF_SIZE = ctypes.sizeof(_SeccompNotif)          # 80
_SECCOMP_NOTIF_RESP_SIZE = ctypes.sizeof(_SeccompNotifResp) # 24
_SECCOMP_ID_VALID_SIZE = 8
_SECCOMP_DATA_SIZE = ctypes.sizeof(_SeccompData)            # 64

_LIBC = ctypes.CDLL(None, use_errno=True)
_LIBC.prctl.restype = ctypes.c_int
_LIBC.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong,
                        ctypes.c_ulong, ctypes.c_ulong]
_LIBC.syscall.restype = ctypes.c_long
_LIBC.syscall.argtypes = [ctypes.c_long, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p]

def _kernel_notif_sizes(machine):
    """Kernel-reported struct sizes: seccomp(SECCOMP_GET_NOTIF_SIZES, 0, &sizes)."""
    sizes = _SeccompNotifSizes()
    ctypes.set_errno(0)
    rc = _LIBC.syscall(SECCOMP_SYSCALL[machine], SECCOMP_GET_NOTIF_SIZES, 0,
                       ctypes.byref(sizes))
    if rc != 0:
        err = ctypes.get_errno()
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: SECCOMP_GET_NOTIF_SIZES failed: %s (errno %d)"
            % (os.strerror(err), err))
    return (sizes.seccomp_notif, sizes.seccomp_notif_resp, sizes.seccomp_data)

def _assert_notif_abi(machine):
    if (ctypes.sizeof(ctypes.c_void_p) != 8
            or ctypes.sizeof(_SockFilter) != 8 or ctypes.sizeof(_SockFprog) != 16
            or _SECCOMP_DATA_SIZE != 64 or _SECCOMP_NOTIF_SIZE != 80
            or _SECCOMP_NOTIF_RESP_SIZE != 24
            or ctypes.sizeof(_SeccompNotifSizes) != 6
            or _SeccompNotif.data.offset != 16
            or _SeccompData.instruction_pointer.offset != 8
            or _SeccompData.args.offset != 16
            or _SeccompNotifResp.val.offset != 8
            or _SeccompNotifResp.error.offset != 16
            or _SeccompNotifResp.flags.offset != 20
            or SECCOMP_IOCTL_NOTIF_RECV != 0xC0502100
            or SECCOMP_IOCTL_NOTIF_SEND != 0xC0182101
            or SECCOMP_IOCTL_NOTIF_ID_VALID != 0x40082102):
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: kernel/user ABI mismatch")
    kernel = _kernel_notif_sizes(machine)
    ours = (_SECCOMP_NOTIF_SIZE, _SECCOMP_NOTIF_RESP_SIZE, _SECCOMP_DATA_SIZE)
    if kernel != ours:
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: kernel notif sizes %d/%d/%d != ctypes %d/%d/%d"
            % (kernel + ours))
```

Derived values, computed from the structures above (same in every supported architecture):
`SECCOMP_IOCTL_NOTIF_RECV = 0xC0502100` (`_IOWR('!', 0, struct seccomp_notif)`),
`SECCOMP_IOCTL_NOTIF_SEND = 0xC0182101` (`_IOWR('!', 1, struct seccomp_notif_resp)`),
`SECCOMP_IOCTL_NOTIF_ID_VALID = 0x40082102` (`_IOW('!', 2, __u64)`; revision 5's implied
write+read value was wrong). `seccomp_notif_resp.error` is a **negative** error number
(seccomp_unotify(2): `error` is "0 (success) or negative error number"); the errno constants
above are positive, so callers pass `error=-EPERM`, not `error=EPERM` and not `error=-EPERM`
with a negative `EPERM` constant.

ABI sizes are checked two ways on every install, before `seccomp(NEW_LISTENER)`:
1. ctypes `sizeof`/`offsetof` assertions against the fixed kernel ABI (`_SeccompNotif` 80,
   `_SeccompNotifResp` 24, `_SeccompData` 64, `_SeccompNotifSizes` 6, `_SockFilter` 8,
   `_SockFprog` 16) and the ioctl constants derived from them.
2. The kernel's own report from `seccomp(SECCOMP_GET_NOTIF_SIZES, 0, &sizes)`:
   `SECCOMP_GET_NOTIF_SIZES = 3`, `flags` must be 0, no filter and no `PR_SET_NO_NEW_PRIVS`
   are required (`sys_seccomp` dispatches it before `do_seccomp`; Linux 5.0+). The three
   `__u16` fields (`seccomp_notif`, `seccomp_notif_resp`, `seccomp_data`) must equal the
   ctypes sizes. On `ENOSYS`, `EINVAL`, `EFAULT` or any mismatch `_assert_notif_abi(machine)`
   raises `SeccompInstallError` prefixed `seccomp-user-notif-unsupported:` and the install
   fails closed. The ioctl numbers are not queryable from the kernel; they are derived by
   `_ioc()` from the struct sizes and compared against the compile-time constants above, so a
   wrong struct size also fails the ioctl comparison.

#### B.6.1 Worker (fd layout, handshake, one `execv`)

```python
# Proposed worker path (_exec_worker_notif, new in generated _pqr_launch.py) — NOT APPLIED
# HEAD _exec_worker (harness.py:1081-1101) has no confine branch; _apply_limits/_harden/_fail
# below are existing _LAUNCHER string members (harness.py:1020/1073/1066), not host functions.
def _thread_count():
    try:
        with open("/proc/self/status", "r", encoding="ascii", errors="strict") as fh:
            for line in fh:
                if line.startswith("Threads:"):
                    return int(line.split(":", 1)[1].strip())
    except (OSError, ValueError):
        return None
    return None

def _check_single_thread(stage):
    # Python 3.11.2 has no os.gettid(); threading.get_native_id() returns the kernel TID.
    if _thread_count() != 1 or threading.get_native_id() != os.getpid():
        _fail("confined exec: worker is not single-threaded at %s" % stage)

def _exec_worker_notif(command, resolved_exec):
    raw = os.environ.pop("PQR_HANDSHAKE_FD", None)
    os.environ.pop("PQR_CONFINED_RESOLVE", None)
    if raw is None or not raw.isdigit():
        _fail("confined exec: invalid handshake fd")
    hs = int(raw)
    if hs in (0, 1, 2, 3) or hs >= 65536:
        _fail("confined exec: invalid handshake fd")
    _apply_limits()
    os.dup2(0, 3)                      # preserve payload write end on fd 3
    if hs == 4:
        # dup2(4, 4, inheritable=False) raises EINVAL (dup3 equal-fd); keep and
        # clear CLOEXEC instead. Measured: worker socketpair end is normally 4.
        os.set_inheritable(4, False)
    else:
        os.dup2(hs, 4, inheritable=False)
        os.close(hs)
    if not (fcntl.fcntl(4, fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
        _fail("confined exec: handshake fd lacks close-on-exec")
    null = os.open(os.devnull, os.O_RDONLY)      # fail closed, no `except: pass`
    if null != 0:
        os.dup2(null, 0)
        os.close(null)
    os.dup2(2, 1)
    os.closerange(5, 65536)            # hs >= 5 was already closed above
    hs_sock = socket.socket(fileno=4)
    st = os.fstat(4)
    peer_pid, _peer_uid, _peer_gid = struct.unpack(
        "iII", hs_sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    if (not stat.S_ISSOCK(st.st_mode)
            or hs_sock.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE) != socket.SOCK_SEQPACKET
            or peer_pid != os.getppid()):
        _fail("confined exec: invalid handshake socket")
    _harden()                          # PR_SET_DUMPABLE=0 in worker (new call)
    _check_single_thread("filter install")
    if (not isinstance(resolved_exec, str) or not resolved_exec
            or "\0" in resolved_exec or not resolved_exec.startswith("/")
            or not os.path.isabs(resolved_exec)):
        _fail("confined exec: invalid resolved executable")
    rst = os.stat(resolved_exec)
    if not stat.S_ISREG(rst.st_mode) or not os.access(resolved_exec, os.X_OK):
        _fail("confined exec: resolved executable is not executable")
    try:
        listener_fd = install_process_filter_notif()   # NEW_LISTENER only; no TSYNC
    except SeccompInstallError as exc:
        _fail(str(exc))            # already prefixed "seccomp-user-notif-unsupported: ..."
    if not (fcntl.fcntl(listener_fd, fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
        os.close(listener_fd)
        _fail("confined exec: listener fd lacks close-on-exec")
    if listener_fd < 5:
        os.close(listener_fd)
        _fail("confined exec: unexpected listener fd")
    _check_single_thread("before transfer")
    payload = json.dumps(
        {"v": 1, "pid": os.getpid(), "tid": threading.get_native_id()},
        separators=(",", ":"), sort_keys=True).encode("ascii")
    sent = hs_sock.sendmsg(
        [payload], [(socket.SOL_SOCKET, socket.SCM_RIGHTS,
                     array.array("i", [listener_fd]))])
    if sent != len(payload):
        os.close(listener_fd)
        _fail("cannot transfer seccomp listener to relay")
    os.close(listener_fd)              # relay now owns the only listener copy
    if not _recv_ready(hs_sock, HANDSHAKE_TIMEOUT):
        _fail("relay did not acknowledge seccomp listener")
    hs_sock.close()
    _check_single_thread("before exec")
    # Worker-side re-validation (§B.8), after READY and immediately before execv:
    if (not isinstance(resolved_exec, str) or not os.path.isabs(resolved_exec)
            or "\0" in resolved_exec or os.path.realpath(resolved_exec) != resolved_exec):
        _fail("confined exec: resolved executable changed")
    try:
        xst = os.stat(resolved_exec)
    except OSError as exc:
        _fail("confined exec: resolved executable changed: %s" % exc)
    if not stat.S_ISREG(xst.st_mode):
        _fail("confined exec: resolved executable changed: not a regular file")
    if not os.access(resolved_exec, os.X_OK):
        _fail("confined exec: resolved executable changed: not executable")
    argv0 = command[0]                 # original argv[0], preserved for the target
    argv = [argv0, *command[1:]]
    # Single execve with the validated absolute path; no PATH lookup, no shell, no fallback.
    os.execv(resolved_exec, argv)

def _recv_ready(sock, timeout):
    end = time.monotonic() + timeout
    while True:
        left = end - time.monotonic()
        if left <= 0 or not select.select([sock], [], [], left)[0]:
            return False
        try:
            data, anc, flags, _ = sock.recvmsg(16, 0)
        except InterruptedError:
            continue
        except OSError:
            return False
        return flags == 0 and not anc and data == b"READY"
```

**Self-contained builder.** Revision 6 referred to `_build_process_filter` and
`install_process_filter` as if they existed at `harness.py:113-190` / `harness.py:192-231`.
Neither exists at HEAD `4e6d37f`. Revision 7 therefore includes the full proposed
`_build_process_filter` listing below; it lives in `_SECCOMP_SOURCE` (§B.6.0) and is not the
HEAD `_install_child_filter` (differences are tabulated in §B.6.0).

```python
# Proposed builder (inside _SECCOMP_SOURCE) — NOT APPLIED; absent at HEAD
def _build_process_filter(machine, deny_exec=False, notif_exec=False):
    if deny_exec and notif_exec:
        raise SeccompInstallError("deny_exec and notif_exec are mutually exclusive")
    if notif_exec and machine not in NOTIF_MACHINES:
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: machine %s not enabled "
            "(x86_64-only until the aarch64 acceptance run)" % machine)
    native_arch = AUDIT_ARCH.get(machine)
    prlimit = PRLIMIT64.get(machine)
    clone = CLONE_SYSCALL.get(machine)
    if native_arch is None or prlimit is None or clone is None:
        raise SeccompInstallError(
            "unsupported architecture for process filter: %s" % machine)
    ops = []
    labels = {}

    def label(name):
        if name in labels:
            raise SeccompInstallError("duplicate filter label: %s" % name)
        labels[name] = len(ops)

    def emit(code, k=0, jt=0, jf=0):
        ops.append([code, k, jt, jf])

    def deny_syscall(number):
        emit(BPF_JMP_JEQ_K, number, jt=0, jf=1)
        emit(BPF_RET_K, DENY)

    # seccomp_data: nr at 0, arch at 4, args[i] u64 at 16 + 8*i.
    emit(BPF_LD_W_ABS, 4)                                    # load arch
    emit(BPF_JMP_JEQ_K, native_arch, jt="arch_ok", jf="deny")
    label("arch_ok")
    emit(BPF_LD_W_ABS, 0)                                    # load nr
    emit(0x35, 0x40000000, jt=0, jf=1)                       # x32/high nr -> DENY
    emit(BPF_RET_K, DENY)
    emit(BPF_JMP_JEQ_K, prlimit, jt="prlimit", jf="not_prlimit")
    label("prlimit")
    emit(BPF_LD_W_ABS, 16)                                   # args[0] low: pid
    emit(BPF_JMP_JEQ_K, 0, jt="pr_pid_ok", jf="deny")
    label("pr_pid_ok")
    emit(BPF_LD_W_ABS, 24)                                   # args[1] low: resource
    for resource in PRLIMIT_WRITE_RESOURCES:
        emit(BPF_JMP_JEQ_K, resource, jt="allow", jf=0)
    emit(BPF_LD_W_ABS, 32)                                   # args[2] low: new_limit
    emit(BPF_JMP_JEQ_K, 0, jt="pr_low_zero", jf="deny")
    label("pr_low_zero")
    emit(BPF_LD_W_ABS, 36)                                   # args[2] high: new_limit
    emit(BPF_JMP_JEQ_K, 0, jt="allow", jf="deny")
    label("not_prlimit")
    emit(BPF_JMP_JEQ_K, clone, jt="clone_check", jf="not_clone")
    label("clone_check")
    emit(BPF_LD_W_ABS, 16)                                   # clone flags low word
    emit(BPF_JMP_JSET_K, CLONE_THREAD, jt="allow", jf="deny")
    label("not_clone")
    emit(BPF_JMP_JEQ_K, CLONE3_SYSCALL[machine], jt="clone3", jf="not_clone3")
    label("clone3")
    emit(BPF_RET_K, ENOSYS_RET)
    label("not_clone3")
    deny_syscall(EXECVEAT_SYSCALL[machine])
    if deny_exec:
        deny_syscall(EXECVE_SYSCALL[machine])
    if notif_exec:
        emit(BPF_JMP_JEQ_K, EXECVE_SYSCALL[machine], jt=0, jf=1)
        emit(BPF_RET_K, SECCOMP_RET_USER_NOTIF)
    fork = FORK_SYSCALL.get(machine)
    vfork = VFORK_SYSCALL.get(machine)
    if fork is not None:
        deny_syscall(fork)
    if vfork is not None:
        deny_syscall(vfork)
    for number in BLOCKED[machine]:
        deny_syscall(number)
    label("allow")
    emit(BPF_RET_K, ALLOW)
    label("deny")
    emit(BPF_RET_K, DENY)
    resolved = []
    for index, (code, k, jt, jf) in enumerate(ops):
        values = []
        for jump in (jt, jf):
            if isinstance(jump, str):
                if jump not in labels:
                    raise SeccompInstallError("unknown filter label: %s" % jump)
                offset = labels[jump] - index - 1
            else:
                offset = jump
            if not 0 <= offset <= 255:
                raise SeccompInstallError("filter jump out of range")
            values.append(offset)
        resolved.append((code, values[0], values[1], k))
    return resolved
```

Rules of the listing: arch check with deny on mismatch, x32/high-number deny, `prlimit64`
same policy as HEAD `_install_child_filter()` (`harness.py:823-842`): pid low word 0 only;
a write (`new_limit != NULL`) is allowed only for resource 0 (`RLIMIT_CPU`); a read-only
query (`new_limit == NULL`, both pointer words zero) is allowed for any resource; every
other request (including `RLIMIT_NPROC` (6), `RLIMIT_AS` (9), `RLIMIT_NOFILE` (7),
`RLIMIT_FSIZE` (1), `RLIMIT_CORE` (4)) is `DENY` (`EPERM`). The BPF program reads only the
pointer word `args[2]`; it does **not** dereference `struct rlimit` and cannot check whether
the requested limit is a lowering. That check is unnecessary because the kernel enforces
the hard limit: `_apply_limits()` (`harness.py:1020-1034`, called by `_exec_worker` at
`harness.py:1082` before the supervisor starts, while the filter is installed on the probe
child later by `preexec_fn=_install_child_filter`, `harness.py:967`) sets soft == hard == value
(`harness.py:1026`) or refuses to start when the existing hard limit exceeds the configured
value (`harness.py:1027-1034`), with defaults from `_limits()` (`harness.py:1011-1018`,
`RLIMIT_CPU` default 5 s) and the supervisor/probe environment (`harness.py:145-147, 695-700`).
A target may lower `RLIMIT_CPU` (stricter, harmless) or set a value up to the inherited
hard limit; raising above the hard limit is refused by the kernel (`EPERM`). The same
HEAD comment states the intended policy (`harness.py:149-150`: "only allows RLIMIT_CPU").
`clone` allows only
`CLONE_THREAD` else `EPERM`, `clone3` → `ENOSYS`, `execveat` → `EPERM`, `fork`/`vfork` →
`EPERM`, the `BLOCKED` syscalls deny, and `execve` is `SECCOMP_RET_USER_NOTIF` when
`notif_exec=True` (or denied when `deny_exec=True`; the two flags are mutually exclusive).
All other syscalls reach `SECCOMP_RET_ALLOW`.

`install_process_filter_notif()` is a new helper also defined in `_SECCOMP_SOURCE`; it calls
`_build_process_filter(machine, deny_exec=False, notif_exec=True)`. It calls
`prctl(PR_SET_NO_NEW_PRIVS, 1)`, then
`seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &fprog)` with **no TSYNC
flag**, and returns the listener fd. The machine must be in `NOTIF_MACHINES = ("x86_64",)`;
`aarch64` raises `SeccompInstallError("seccomp-user-notif-unsupported: machine aarch64 not
enabled (x86_64-only until the aarch64 acceptance run)")` before any syscall (revision 7
policy, §E/§G). Unsupported architecture, ABI
mismatch, `ENOSYS`, `EINVAL`, `EPERM`, `EBUSY`, `EFAULT` or any other error raises
`SeccompInstallError(reason)`; there is no plain-filter or allow fallback, and no `-1`
sentinel. The worker calls `_fail(str(exc))` on `SeccompInstallError` before any `execve`.

```python
# Proposed listener install (inside _SECCOMP_SOURCE) — NOT APPLIED; absent at HEAD
def install_process_filter_notif():
    machine = platform.machine()
    if (machine not in SECCOMP_SYSCALL or machine not in EXECVE_SYSCALL
            or machine not in AUDIT_ARCH):
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: unsupported machine %r" % machine)
    if machine not in NOTIF_MACHINES:
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: machine %s not enabled "
            "(x86_64-only until the aarch64 acceptance run)" % machine)
    _assert_notif_abi(machine)
    code = _build_process_filter(machine, deny_exec=False, notif_exec=True)
    if len(code) > BPF_MAXINSNS:
        raise SeccompInstallError("seccomp-user-notif-unsupported: filter too large")
    filters = (_SockFilter * len(code))(*[
        _SockFilter(code=opcode, jt=jt, jf=jf, k=k)
        for opcode, jt, jf, k in code])
    fprog = _SockFprog(len(code), filters)
    ctypes.set_errno(0)
    if _LIBC.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        err = ctypes.get_errno()
        raise SeccompInstallError(
            "PR_SET_NO_NEW_PRIVS failed: %s" % os.strerror(err))
    ctypes.set_errno(0)
    fd = _LIBC.syscall(
        SECCOMP_SYSCALL[machine], SECCOMP_SET_MODE_FILTER,
        SECCOMP_FILTER_FLAG_NEW_LISTENER,
        ctypes.cast(ctypes.byref(fprog), ctypes.c_void_p))
    if fd < 0:
        err = ctypes.get_errno()
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: seccomp(NEW_LISTENER) failed: %s (errno %d)"
            % (os.strerror(err), err))
    if fd < 5:
        os.close(fd)
        raise SeccompInstallError(
            "seccomp-user-notif-unsupported: unexpected listener fd %d" % fd)
    return fd
```

Notes on the listing:
- `EBUSY` from `seccomp(NEW_LISTENER)` means the thread's filter tree already contains a
  listener filter (for example one inherited from the container runtime or an outer sandbox).
  It is reported as `seccomp-user-notif-unsupported: ... EBUSY`, not retried; the preflight
  (§E) fails closed on it.
- `filters` and `fprog` stay referenced until `syscall` returns; the kernel copies the BPF
  program during the call.
- `_build_process_filter` is the single source of the proposed rule set; HEAD's
  `_install_child_filter` (`harness.py:805-855`, inside `_SUPERVISOR`) is not reused and the
  differences are tabulated in §B.6.0.
- The `aarch64` tables in §B.6.0 are kept only for pure unit tests of the builder/constants
  and for the explicit rejection test (`platform.machine()` returning `aarch64` raises
  `SeccompInstallError` before `NEW_LISTENER`); real installs are x86_64-only until the
  acceptance run of §E/§G passes.

#### B.6.2 Relay handshake

```python
# Proposed relay handshake — NOT APPLIED
_UCRED = struct.Struct("iII")              # struct ucred: pid, uid, gid (12 bytes)
_HS_CTL = socket.CMSG_SPACE(4) + socket.CMSG_SPACE(_UCRED.size)  # 1 fd slot + creds

class _HandshakeError(Exception):
    pass

class _NotifAbort(Exception):
    pass

def _kill_child(process):
    """Best-effort stop and reap; safe for None, an exited child, or repeated calls."""
    if process is None:
        return
    if process.poll() is None:
        try:
            process.terminate()
        except OSError:
            pass
    try:
        process.wait(timeout=1.0)
    except subprocess.TimeoutExpired:
        try:
            process.kill()
        except OSError:
            pass
        try:
            process.wait(timeout=5.0)
        except (OSError, subprocess.TimeoutExpired):
            pass
    except OSError:
        pass

def _reject_duplicate_keys(pairs):
    if len(pairs) != len({k for k, _ in pairs}):
        raise _HandshakeError("duplicate key in handshake payload")
    return dict(pairs)

def _collect_handshake_anc(anc):
    """Extract every received fd and record defects without raising.

    Runs immediately after recvmsg and before any validation: a result with
    data == b"" (zero-length payload) or MSG_CTRUNC can still carry installed
    SCM_RIGHTS fds, and every one of them must reach the caller's `finally`.
    """
    fds = []
    rights_records = 0
    creds = None
    malformed_rights = False
    malformed_creds = False
    unexpected_anc = False
    for level, ctype, cdata in anc:
        if (level, ctype) == (socket.SOL_SOCKET, socket.SCM_RIGHTS):
            rights_records += 1
            full = len(cdata) - (len(cdata) % 4)
            if full != len(cdata):
                malformed_rights = True
            fds.extend(array.array("i", cdata[:full]))
        elif (level, ctype) == (socket.SOL_SOCKET, socket.SCM_CREDENTIALS):
            if creds is not None or len(cdata) != _UCRED.size:
                malformed_creds = True
            else:
                creds = _UCRED.unpack(cdata)
        else:
            unexpected_anc = True
    return fds, rights_records, creds, malformed_rights, malformed_creds, unexpected_anc

def _recv_listener_fd(sock, process, deadline):
    """One SOCK_SEQPACKET message, fully validated; closes every received fd on failure."""
    fds = []
    try:
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                raise _HandshakeError("handshake timeout")
            ready, _, _ = select.select([sock], [], [], left)
            if not ready:
                raise _HandshakeError("handshake timeout")
            try:
                data, anc, flags, _ = sock.recvmsg(
                    256, _HS_CTL, socket.MSG_CMSG_CLOEXEC)
                break
            except InterruptedError:
                continue
            except OSError as exc:
                raise _HandshakeError("handshake recv failed: %s" % exc)
        (new_fds, rights_records, creds, malformed_rights,
         malformed_creds, unexpected_anc) = _collect_handshake_anc(anc)
        fds.extend(new_fds)
        # Every fd delivered by recvmsg is in `fds` now; every reject below
        # runs inside `try` so `finally` closes all of them.
        if flags & (socket.MSG_CTRUNC | socket.MSG_TRUNC):
            raise _HandshakeError("handshake ancillary data truncated: %s" % flags)
        if flags != 0:
            raise _HandshakeError("unexpected handshake msg_flags: %s" % flags)
        if data == b"":
            raise _HandshakeError("handshake EOF")
        if unexpected_anc:
            raise _HandshakeError("unexpected ancillary data")
        if malformed_rights:
            raise _HandshakeError("malformed SCM_RIGHTS record")
        if malformed_creds:
            raise _HandshakeError("malformed SCM_CREDENTIALS record")
        if creds is None:
            raise _HandshakeError("missing SCM_CREDENTIALS")
        pid, uid, gid = creds
        if pid <= 0 or pid != process.pid:
            raise _HandshakeError("sender is not the spawned worker")
        if uid != os.getuid() or gid != os.getgid():
            raise _HandshakeError("sender uid/gid mismatch")
        if rights_records != 1 or len(fds) != 1:
            raise _HandshakeError("expected exactly one listener fd")
        if not (fcntl.fcntl(fds[0], fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
            raise _HandshakeError("listener fd lacks close-on-exec")
        try:
            payload = json.loads(
                data.decode("ascii"), object_pairs_hook=_reject_duplicate_keys)
        except (UnicodeDecodeError, ValueError) as exc:
            raise _HandshakeError("payload is not ASCII JSON: %s" % exc)
        if (not isinstance(payload, dict) or set(payload) != {"v", "pid", "tid"}
                or any(type(v) is not int for v in payload.values())
                or payload["v"] != 1 or payload["pid"] != pid or payload["tid"] != pid):
            raise _HandshakeError("payload does not match the authenticated worker")
        return fds.pop()
    finally:
        for fd in fds:
            try:
                os.close(fd)
            except OSError:
                pass
```

The relay creates the handshake socketpair **first** (`parent_end`, `worker_end`), sets
`SO_PASSCRED` on `parent_end` before `Popen`, then creates the payload pipe and starts the
worker with `pass_fds=(write_fd, worker_end.fileno())`, `stdin=write_fd`,
`PQR_HANDSHAKE_FD=str(worker_end.fileno())`. After `Popen`, the parent closes `write_fd` and
its copy of `worker_end`; all of these objects are created inside the single cleanup contour
of `_relay_notif` (§B.6.4), so an error in `socketpair`, `setsockopt`, `os.pipe` or `Popen`
still closes whatever was created and reaps any started child.

**Cleanup ordering (revision 7):** `_recv_listener_fd` calls `_collect_handshake_anc(anc)`
first, which cannot raise and returns every fd found in every `SCM_RIGHTS` record;
`fds.extend(new_fds)` happens before any check of `MSG_CTRUNC`/`flags`/`data`/credentials/
payload; every later `raise` runs inside `try`, so `finally` closes every collected fd.
`fds.pop()` removes the single listener fd only on the successful return path, so it is
closed exactly once on failure and owned by the caller on success. The same test set must
inject every ancillary-collection defect (non-multiple-of-4 `cdata`, two `SCM_RIGHTS` records,
truncated/`MSG_CTRUNC` ancillary data, zero-length `data` with an fd attached, malformed
`SCM_CREDENTIALS`, unknown cmsg type) and assert the number of open fds before and after is
equal; see §F.1. On any `_HandshakeError` the caller's unified `finally` kills and reaps the
child, closes `parent_end`, `read_fd` and `listener_fd` if assigned, and the function fails with
`cannot establish seccomp listener` after cleanup. The worker receives no `READY`, so it never
calls `execv`. The worker's `_recv_ready` uses `recvmsg(16, 0)` (zero-length control buffer):
the kernel discards any attached fds for lack of space and sets `MSG_CTRUNC`, which the worker
rejects; no fd can be installed in the worker by `READY`.

**READY ordering (revision 7):** after full validation the relay creates
`selectors.DefaultSelector()` and registers `listener_fd` and `read_fd` **before** sending
`READY`. Only when both registrations succeeded does it send exactly `b"READY"` (`send` must
return 4), close `parent_end`, set `expected_tid = process.pid` (validated equal to
`cred.pid == payload["pid"]`), and enter the state loop. If selector creation, either
`register()` call or the `READY` send fails, the unified `finally` kills and reaps the child,
closes `listener_fd` and every other fd, and `_fail`s; the worker never gets a complete
`READY`, so no target can exec. After `READY`, any abort closes the listener as part of the
same cleanup, so a pending notification resolves as `ENOSYS` instead of hanging.

#### B.6.3 Notification ioctl helpers and outcome mapping

```python
# Proposed notification helpers — NOT APPLIED
def _parse_notif(buf):
    if len(buf) != _SECCOMP_NOTIF_SIZE:
        raise _NotifAbort("RECV buffer size %d != %d" % (len(buf), _SECCOMP_NOTIF_SIZE))
    req = _SeccompNotif.from_buffer_copy(buf)   # id, pid, flags, data{nr,arch,ip,args[6]}
    if req.flags != 0:
        # Current ABI defines no notification flags. Unknown flags mean a different
        # kernel/ABI expectation: fail closed before any state change or reply.
        raise _NotifAbort("unexpected seccomp_notif.flags=%#x" % req.flags)
    return req

def _ioctl(fd, request, buf):
    # Returns 0 on success or -1 with errno preserved; EINTR is handled by callers.
    try:
        fcntl.ioctl(fd, request, buf, True)
        return 0, 0
    except OSError as exc:
        return -1, exc.errno

def _notif_recv(fd):
    """Returns a parsed seccomp_notif, None on ENOENT, or raises _NotifAbort."""
    for _ in range(IOCTL_RETRY_LIMIT):
        buf = bytearray(_SECCOMP_NOTIF_SIZE)         # zeroed every attempt
        rc, err = _ioctl(fd, SECCOMP_IOCTL_NOTIF_RECV, buf)
        if rc == 0:
            return _parse_notif(buf)
        if err == EINTR:
            continue
        if err == ENOENT:
            return None
        raise _NotifAbort("RECV errno=%s" % err)
    raise _NotifAbort("RECV EINTR limit")

def _notif_id_valid(fd, notif_id):
    """True on valid, False on ENOENT, raises _NotifAbort on other errors/EINTR limit."""
    buf = bytearray(_SECCOMP_ID_VALID_SIZE)
    struct.pack_into("Q", buf, 0, notif_id)
    for _ in range(IOCTL_RETRY_LIMIT):
        rc, err = _ioctl(fd, SECCOMP_IOCTL_NOTIF_ID_VALID, buf)
        if rc == 0:
            return True
        if err == EINTR:
            continue
        if err == ENOENT:
            return False
        raise _NotifAbort("ID_VALID errno=%s" % err)
    raise _NotifAbort("ID_VALID EINTR limit")

def _notif_send(fd, notif_id, val, error, flags):
    """Returns one outcome string; retries the same id on EINTR only (bounded)."""
    for _ in range(IOCTL_RETRY_LIMIT):
        buf = bytearray(_SECCOMP_NOTIF_RESP_SIZE)
        struct.pack_into("Qqii", buf, 0, notif_id, val, error, flags)
        rc, err = _ioctl(fd, SECCOMP_IOCTL_NOTIF_SEND, buf)
        if rc == 0:
            return "ok"
        if err == EINTR:
            continue                       # same id, same flags; kernel did not state-change
        if err == ENOENT:
            return "enoent"
        if err == EINPROGRESS:
            return "einprogress"
        if err == EINVAL:
            return "einval"
        if err == ENOSYS:
            return "enosys"
        return "error:%s" % err
    return "eintr_exhausted"
```

Outcome handling matrix (all paths exhaustive):

| Call | Outcome | `INITIAL_EXEC_PENDING` | `CONTINUE_IN_FLIGHT` | `DENY_ALL` |
|---|---|---|---|---|
| `_notif_recv` | notification | validate and act (below) | `ABORTED`, best-effort deny, kill, fail | handle per table |
| `_notif_recv` | `None` (`ENOENT`) | `ABORTED`, cleanup, fail (`lost initial exec notification`) | `ABORTED`, cleanup, fail | continue (stale) |
| `_notif_recv` | `_NotifAbort` (`EINTR` limit, `EINVAL`, `EAGAIN`, other) | `ABORTED`, cleanup, fail | `ABORTED`, cleanup, fail | `ABORTED`, cleanup, fail |
| `_notif_id_valid` | `True` | proceed to `SEND CONTINUE` | not reached | `SEND DENY` |
| `_notif_id_valid` | `False` (`ENOENT`) | `ABORTED`, cleanup, fail | `ABORTED`, cleanup, fail | drop, continue |
| `_notif_id_valid` | `_NotifAbort` | `ABORTED`, cleanup, fail | `ABORTED`, cleanup, fail | `ABORTED`, cleanup, fail |
| `_notif_send(CONTINUE)` | `ok` | state was set `CONTINUE_IN_FLIGHT` first; now `DENY_ALL` | n/a | never called |
| `_notif_send(CONTINUE)` | `enoent` | `ABORTED`, cleanup, fail (`initial exec notification vanished`) | n/a | never called |
| `_notif_send(CONTINUE)` | `einprogress` | `ABORTED`, cleanup, fail (another replier; never retry) | n/a | never called |
| `_notif_send(CONTINUE)` | `einval` | `ABORTED`, cleanup, fail (`seccomp-user-notif-unsupported: CONTINUE rejected`) | n/a | never called |
| `_notif_send(CONTINUE)` | `enosys` | `ABORTED`, cleanup, fail (`seccomp-user-notif-unsupported: ioctl unsupported`) | n/a | never called |
| `_notif_send(CONTINUE)` | `eintr_exhausted` | `ABORTED`, cleanup, fail; never resend | n/a | never called |
| `_notif_send(CONTINUE)` | `error:*` | `ABORTED`, cleanup, fail | n/a | never called |
| `_notif_send(DENY)` | `ok` | not sent (unexpected notification path uses best-effort) | best-effort | continue in `DENY_ALL` |
| `_notif_send(DENY)` | `enoent` | ignored during abort | ignored during abort | continue in `DENY_ALL` |
| `_notif_send(DENY)` | `einprogress` | ignored during abort | ignored during abort | `ABORTED`, cleanup, fail |
| `_notif_send(DENY)` | `einval`/`enosys`/`eintr_exhausted`/`error:*` | ignored during abort | ignored during abort | `ABORTED`, cleanup, fail |

In every row, "cleanup, fail" is the single cleanup contour of `_relay_notif` (§B.6.4):
selector closed, `listener_fd` closed (a pending notification resolves as `ENOSYS` and the
blocked syscall returns), child killed and reaped, all remaining fds closed, then `_fail`.
`_handle_notification` itself never kills or closes anything; every abort branch returns
`STATE_ABORTED`, and in every abort branch the state is set to `STATE_ABORTED` **before** the
best-effort `SEND -EPERM`. `_parse_notif` rejects `req.flags != 0` with `_NotifAbort` before
any state change or reply, so a notification with unknown flags can never receive `CONTINUE`.

#### B.6.4 Relay state loop and cleanup

```python
# Proposed relay side (_relay_notif, new in generated _pqr_launch.py) — NOT APPLIED
def _close_fd(fd):
    if fd is None:
        return
    try:
        os.close(fd)
    except OSError:
        pass

def _relay_notif(argv, resolved_exec, payload_limit):
    state = STATE_INITIAL
    last_error = ""
    payload = bytearray()
    oversized = False
    eof = False
    parent_end = worker_end = None
    read_fd = write_fd = None
    listener_fd = None
    process = None
    selector = None
    try:
        try:
            parent_end, worker_end = socket.socketpair(
                socket.AF_UNIX, socket.SOCK_SEQPACKET | socket.SOCK_CLOEXEC)
            parent_end.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)  # BEFORE Popen
            read_fd, write_fd = os.pipe()
            env = dict(os.environ)
            env.pop("PQR_CONFINED_RESOLVE", None)
            env["PQR_HANDSHAKE_FD"] = str(worker_end.fileno())
            worker_argv = [sys.executable, "-s", "-B", os.path.abspath(__file__),
                           "--pqr-exec", "--pqr-confine", "--pqr-resolved",
                           resolved_exec, *argv]
            process = subprocess.Popen(
                worker_argv, stdin=write_fd,
                pass_fds=(write_fd, worker_end.fileno()), env=env)
        except (OSError, ValueError, OverflowError) as exc:
            raise _NotifAbort("cannot start seccomp worker: %s" % exc)
        finally:
            if write_fd is not None:
                _close_fd(write_fd)
                write_fd = None
            if worker_end is not None:
                worker_end.close()
                worker_end = None
        try:
            listener_fd = _recv_listener_fd(
                parent_end, process, time.monotonic() + HANDSHAKE_TIMEOUT)
        except _HandshakeError as exc:
            raise _NotifAbort("cannot establish seccomp listener: %s" % exc)
        expected_tid = process.pid   # validated == cred.pid == payload pid == TGID
        machine = platform.machine()
        if machine not in NOTIF_MACHINES:
            raise _NotifAbort(
                "seccomp-user-notif-unsupported: machine %s not enabled "
                "(x86_64-only until the aarch64 acceptance run)" % machine)
        # READY is sent only after the relay can actually service the listener.
        selector = selectors.DefaultSelector()
        selector.register(listener_fd, selectors.EVENT_READ, "listener")
        selector.register(read_fd, selectors.EVENT_READ, "payload")
        if parent_end.send(b"READY") != len(b"READY"):
            raise _NotifAbort("cannot establish seccomp listener: short READY send")
        parent_end.close()
        parent_end = None
        while True:
            for key, _ in selector.select(timeout=0.2):
                if key.data == "listener":
                    state, last_error = _handle_notification(
                        listener_fd, state, expected_tid, machine)
                    if state == STATE_ABORTED:
                        raise _NotifAbort(last_error)
                else:
                    try:
                        chunk = os.read(read_fd, 65536)
                    except InterruptedError:
                        continue
                    except OSError as exc:
                        raise _NotifAbort("payload read failed: %s" % exc)
                    if chunk == b"":
                        eof = True
                        selector.unregister(read_fd)
                        _close_fd(read_fd)
                        read_fd = None
                    else:
                        payload.extend(chunk)
                        if len(payload) > payload_limit:
                            oversized = True
                            raise _NotifAbort("relay payload exceeded limit")
            if process.poll() is not None:
                if read_fd is not None:
                    while read_fd is not None:
                        try:
                            chunk = os.read(read_fd, 65536)
                        except InterruptedError:
                            continue
                        except OSError:
                            chunk = b""
                        if not chunk:
                            eof = True
                            selector.unregister(read_fd)
                            _close_fd(read_fd)
                            read_fd = None
                        else:
                            payload.extend(chunk)
                            if len(payload) > payload_limit:
                                oversized = True
                                raise _NotifAbort("relay payload exceeded limit")
                # Revision 7 ordering: state is checked BEFORE eof/break. A worker
                # exit before a successful CONTINUE is always ABORTED, even when the
                # payload is already at EOF and empty or complete. Break is reachable
                # only in STATE_DENY (CONTINUE answered ok) with EOF and a dead child.
                if state != STATE_DENY:
                    exited_state = state
                    state = STATE_ABORTED
                    last_error = (
                        "worker exited before successful CONTINUE (state=%s)"
                        % exited_state)
                    raise _NotifAbort(last_error)
                if eof:
                    break
    except _NotifAbort as exc:
        state = STATE_ABORTED
        last_error = str(exc)
    except OSError as exc:
        state = STATE_ABORTED
        last_error = "relay I/O failed: %s" % exc
    except BaseException as exc:
        state = STATE_ABORTED
        last_error = "unexpected relay error: %s" % exc
        raise
    finally:
        # Single cleanup contour for every resource created above. It runs for
        # handshake errors, READY failures, loop aborts, unexpected exceptions and
        # normal completion. _fail is never called inside it.
        if selector is not None:
            try:
                selector.close()
            except OSError:
                pass
        if listener_fd is not None:
            _close_fd(listener_fd)     # pending notification -> ENOSYS; target unblocks
            listener_fd = None
        _kill_child(process)           # terminate/kill if alive, always reap
        process = None
        if parent_end is not None:
            try:
                parent_end.close()
            except OSError:
                pass
            parent_end = None
        if worker_end is not None:
            try:
                worker_end.close()
            except OSError:
                pass
            worker_end = None
        _close_fd(write_fd)
        write_fd = None
        _close_fd(read_fd)
        read_fd = None
    if state != STATE_DENY:
        _fail("confined exec failed: %s" % (last_error or "relay aborted"))
    if oversized:
        _fail("confined exec failed: relay payload exceeded limit")
    # Existing payload validation continues here: _parse(bytes(payload)) and print to fd 1
    # exactly as the current non-confined _relay path does (HEAD _LAUNCHER, harness.py:1153).

def _handle_notification(listener_fd, state, expected_tid, machine):
    """Returns (new_state, error_message); may raise _NotifAbort (RECV/ID_VALID failure).

    Never kills, closes or otherwise mutates resources. The single cleanup contour in
    _relay_notif observes STATE_ABORTED, kills/reaps the child, closes the listener and
    fails. In every abort branch the returned state is STATE_ABORTED, set before any
    best-effort SEND.
    """
    if state == STATE_DENY:
        req = _notif_recv(listener_fd)
        if req is None:
            return state, ""
        if not _notif_id_valid(listener_fd, req.id):
            return state, ""
        outcome = _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
        if outcome in ("ok", "enoent"):
            return state, ""
        return STATE_ABORTED, "deny SEND outcome=%s" % outcome
    if state == STATE_ABORTED or state == STATE_IN_FLIGHT:
        state = STATE_ABORTED              # set BEFORE any best-effort SEND
        req = _notif_recv(listener_fd)
        if req is not None:
            try:
                if _notif_id_valid(listener_fd, req.id):
                    _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
            except _NotifAbort:
                pass
        return state, "unexpected notification in state %s" % state
    req = _notif_recv(listener_fd)       # STATE_INITIAL; _NotifAbort propagates
    if req is None:
        return STATE_ABORTED, "lost initial exec notification"
    valid = (req.pid == expected_tid
             and req.data.nr == EXECVE_SYSCALL[machine]
             and req.data.arch == AUDIT_ARCH[machine]
             and req.flags == 0
             and _notif_id_valid(listener_fd, req.id))
    if not valid:
        state = STATE_ABORTED              # set BEFORE the best-effort SEND
        try:
            if _notif_id_valid(listener_fd, req.id):
                _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
        except _NotifAbort:
            pass
        return state, "unexpected seccomp notification before initial exec"
    state = STATE_IN_FLIGHT                # set BEFORE the single CONTINUE send
    outcome = _notif_send(listener_fd, req.id, val=0, error=0,
                          flags=SECCOMP_USER_NOTIF_FLAG_CONTINUE)
    if outcome == "ok":
        return STATE_DENY, ""
    if outcome == "einval":
        return STATE_ABORTED, "seccomp-user-notif-unsupported: CONTINUE rejected (EINVAL)"
    if outcome == "enosys":
        return STATE_ABORTED, "seccomp-user-notif-unsupported: ioctl unsupported (ENOSYS)"
    return STATE_ABORTED, "initial CONTINUE failed: %s" % outcome
```

Notes on the listing: `_parse_notif` copies the RECV buffer into the §B.6.0 ctypes
`_SeccompNotif` (80 bytes: `id`, `pid`, `flags`, `data{nr, arch, instruction_pointer,
args[6]}`). `_SECCOMP_NOTIF_SIZE` (80), `_SECCOMP_ID_VALID_SIZE` (8) and
`_SECCOMP_NOTIF_RESP_SIZE` (24) come from `ctypes.sizeof` in §B.6.0 and are checked by
`_assert_notif_abi(machine)` (ctypes sizes plus `SECCOMP_GET_NOTIF_SIZES`). `SECCOMP_IOCTL_NOTIF_ID_VALID` is the `SECCOMP_IOW(2, __u64)`
encoding `0x40082102`. `_notif_send` packs `Qqii` (native, 24 bytes, offsets 0/8/16/20),
matching `_SeccompNotifResp`; `error` is a negative errno (`-EPERM`, where `EPERM` is the
positive `errno.EPERM` from §B.6.0).
`SECCOMP_IOCTL_NOTIF_RECV` requires a zeroed buffer (nonzero fields return `EINVAL` since
Linux 5.5); `ID_VALID` takes a pointer to the cookie; `SEND` returns `EINVAL` if `CONTINUE` is
combined with nonzero `error`/`val`. `SEND` `EINTR` retries the same id because the kernel
returns `EINTR` before a state change; no other errno is retried. The loop never exits while
`process` is alive except by failure; there is no local pending-notification queue because the
kernel keeps notifications on the listener until answered. The outer launcher timeout kills
the process group on timeout. No listener fd, `EINVAL`/`ENOSYS`/`EPERM` from
`NEW_LISTENER`, `CONTINUE` rejection, or an unsupported machine all fail closed with
`seccomp-user-notif-unsupported`; there is no allow fallback and no ptrace fallback.

`_parse_notif` requires `req.flags == 0`: the current `struct seccomp_notif` ABI defines no
flags bits, so any nonzero value is treated as an unknown ABI and aborts fail closed
(`_NotifAbort`), propagating to the unified cleanup. `_handle_notification` repeats the
`req.flags == 0` check in its `valid` predicate as defense in depth. All names in this
subsection (`_parse_notif`, `_notif_recv`, `_notif_id_valid`, `_notif_send`,
`_handle_notification`, `STATE_*`, `SECCOMP_USER_NOTIF_FLAG_CONTINUE`) are proposed members of
`_SECCOMP_SOURCE` (§B.6.0) and do not exist at HEAD.

`seccomp_notif.pid` is the triggering **TID** (`task_pid_vnr(knotif->task)`), while
`SCM_CREDENTIALS.pid` is the sender's **TGID** (`task_tgid_vnr(current)`). `expected_tid` is set
from the validated `SCM_CREDENTIALS.pid`; it equals the worker's main-thread TID only while the
worker is single-threaded (`TID == TGID`), which the worker checks with
`threading.get_native_id() == os.getpid()` and `Threads: 1` before installing the filter,
before listener transfer and before `execv`. After `execve` the main thread keeps that TID, so
the `state == STATE_DENY` check is the only thing denying a repeated exec from the same TID.
Every later thread (pthread) has a different TID and also hits `STATE_DENY`; both conditions
deny independently. The **mandatory real-bwrap CI gate** (§E, §F, §G) must assert on a real
bwrap host: relay and worker share the same `/proc/<pid>/ns/pid` inode, worker
`threading.get_native_id() == getpid()` at install, `SCM_CREDENTIALS.pid == Popen.pid`,
`req.pid == expected_tid` for the first exec, `Threads: 1` before exec, and `-EPERM` for a
second exec from the same TID and for a pthread's exec. Until that job is green, P1-C remains
unverified.

### B.7 Ptrace fallback — threat analysis (do NOT implement)

Ptrace is not approved and not implemented. The question is whether a `SECCOMP_RET_TRACE` +
tracer fallback could be proven fail-closed on `x86_64` and `aarch64` for kernels without
`USER_NOTIF` (Linux < 5.0, and < 5.5 for `CONTINUE`). It cannot be proven within this design:
the target population is precisely old kernels, where the known hazards are largest.

- **`SECCOMP_RET_TRACE` without a tracer**: if no tracer is attached to the calling thread,
  the syscall returns `ENOSYS` (fail closed for that call), but this is only the fallback for a
  missing tracer, not a proof that every `execve` is intercepted. If a tracer exists on one
  thread and not another, the untraced thread gets `ENOSYS` — safe only if no code path turns a
  trace event into an allow without the tracer's explicit decision.
- **Threads and `PTRACE_EVENT_SECCOMP`**: seccomp trace stops are per-thread. The tracer must
  attach every thread and handle `PTRACE_O_TRACECLONE` to follow newly created threads, including
  the window between `clone` returning in the parent and the tracer seeing the clone event. Any
  missed thread that receives `SECCOMP_RET_TRACE` with no tracer fails closed, but the
  allow-once state machine and the guarantee that the tracer is the only actor are much harder
  to keep race-free; `PTRACE_O_TRACECLONE` also requires handling `SIGSTOP`/group-stop
  interactions and `PTRACE_EVENT_FORK/VFORK/EXEC` states. A parent tracer that dies leaves
  tracees running; without `PTRACE_O_EXITKILL` (which only kills tracees on tracer exit) a
  tracee can continue until its next `SECCOMP_RET_TRACE`, where `ENOSYS` protects only that
  syscall.
- **Signals and stop ordering**: `PTRACE_EVENT_SECCOMP` is a ptrace stop that must be resumed
  with `PTRACE_CONT`/`PTRACE_SYSCALL`; signal-delivery stops can arrive between syscall entry
  and the seccomp event, and a signal handler can interrupt a blocked syscall. The tracer must
  distinguish syscall-entry/exit stops from seccomp stops, forward signals correctly, and avoid
  letting a target-delivered signal handler run a second `execve` before the first decision.
  Getting this wrong can turn an interrupted trace into either an allow or a hung target.
- **Syscall argument TOCTOU**: when a `PTRACE_EVENT_SECCOMP` stop is resumed, the tracer can
  change registers or allow the original syscall; another thread can rewrite shared memory
  arguments in between. This is the same `CONTINUE` class of race as user notification, but
  with register/memory mutation and signal stops added; a security policy based on inspected
  args is not sound.
- **Missing tracer / attach failures / Yama**: ptrace attachment is gated by Yama
  (`/proc/sys/kernel/yama/ptrace_scope`; scope 1 restricts attach to descendants, scope 2/3
  require `CAP_SYS_PTRACE`). The relay could be an ancestor of the worker, but `ptrace_scope`,
  container policies and dumpability can still deny `PTRACE_ATTACH`; there is no portable
  guarantee across CI/containers. A failure to attach must fail closed (no target start), which
  means old-kernel probes simply do not run rather than degrading to allowed exec. Dropping
  privileges/userns also affects `CAP_SYS_PTRACE` checks.
- **Ambient / inherited seccomp filters**: Docker, gVisor, systemd and other container runtimes
  may already install seccomp filters. Actions are ordered KILL > TRAP > ERRNO > USER_NOTIF >
  TRACE > LOG > ALLOW; an outer `ERRNO` on `execve` prevents the ptrace event (fail closed), but
  an outer `TRACE` on unrelated syscalls can generate events the tracer must filter, and an
  inherited `KILL` can kill the worker before the expected stop. A tracer cannot assume it owns
  the filter chain; `PTRACE_O_SUSPEND_SECCOMP` requires privileges and could itself suspend the
  protection if misused.
- **Old-kernel specifics**: seccomp(2) notes that before Linux 4.8 the seccomp check was not
  re-run after a tracer notification, and a tracer can change the syscall number to `-1` or to
  another syscall; older kernels are exactly the fallback target. On `x86_64`/`aarch64` register
  layouts and compat/x32/arm64 syscall-number variants add architecture-specific handling that
  would have to be pinned and tested per kernel, and nothing in CI here currently exercises a
  real ptrace tracer.

Conclusion: a ptrace fallback cannot be shown to guarantee "no second `execve` escapes" on
`x86_64`/`aarch64` across kernels, containers, Yama settings and threads. **Keep kernels
without `USER_NOTIF`/`CONTINUE` unsupported, fail closed with an explicit `unsupported` reason,
and do not add a ptrace fallback.**

### B.8 Confined executable path-resolution policy (new in revision 5)

Replaces the revision-4 rule "absolute path only" (`§B.2 step 6` in revision 4), which would
reject the generated run commands `./probe`, `node probe.js`, `node out/probe.js`,
`java -Xmx256m ...`, `mono probe.exe` and others (§B.8.5). The goal is unchanged: the worker's
single allowed `execve` must execute exactly the intended executable, never an arbitrary
program selected through user/command `PATH`, and resolution itself must issue no `execve`.

**Who resolves and when.** The trusted relay resolves `argv[0]` **once**, **inside bwrap**
(after the read-only binds, `--clearenv`, workdir bind and `--chdir workdir`), with cwd =
`workdir`, **before** `Popen` of the worker, before any filter, listener, fd handshake or
untrusted code. The worker never searches `PATH`; it receives `resolved_exec` and the original
`argv` and calls `os.execv(resolved_exec, original_argv)` once (§B.6.1). Resolution failure
happens in the relay before a worker exists, so no worker `execve`, notification or handshake
can occur.

**Where the resolution data comes from.** At HEAD, `_execute_program` starts at
`harness.py:1227` and builds `step_env` at `harness.py:1313-1320`. HEAD defines
`RELAY_FLAG = "--pqr-relay"` (`harness.py:74`) and appends it to the launcher for non-build
phases (`harness.py:1335-1340`); `CONFINE_FLAG`/`--pqr-confine` does not exist at HEAD. The
proposed change makes the parent build a JSON
manifest **after** merging base environment, declared environment and `command["env"]`, so
generated or user-supplied `PATH` cannot influence it, and put it in
`PQR_CONFINED_RESOLVE` (working-tree draft at `harness.py:1454-1456` is not this code; it is
the `--unshare-*` flags, so there is no HEAD line to cite for the manifest):

```json
{"v": 1,
 "workdir": "/abs/real/workdir",
 "path": ["/usr/local/bin", "/usr/bin", "/bin", "<trusted toolchain dirs>"],
 "ro_roots": ["/usr/bin", "/usr/bin", "/usr/lib", "/lib", "/usr/local", "/opt", "..."]}
```

- `workdir`: `os.path.realpath(workdir)` as the parent sees it (same string as the bwrap
  `--chdir`/rw bind target).
- `path`: trusted executable search directories derived from the existing harness
  `_program_path()` (`harness.py:_program_path`) plus `/usr/local/bin`, `/usr/bin`, `/bin`;
  deduplicated, absolute, no NUL, no empty entry, no `.`, no workdir and no `/tmp`, `/proc`,
  `/dev`. It is the only source for bare-name lookup.
- `ro_roots`: the **destination** paths of the `--ro-bind` arguments passed to bwrap (the paths
  as visible inside bwrap; for the current bind manifest source and destination are equal). It
  is the only source of allowed non-workdir absolute executables and allowed shebang
  interpreters. If a root ro-bind `/` exists, `/tmp`, `/proc`, `/dev` and `workdir` are still
  rejected by the explicit exclusions below.

The relay parses the manifest strictly (rejects missing/duplicate keys, wrong types, bools,
version != 1, non-absolute/NUL paths), verifies `os.path.realpath(os.getcwd()) ==
manifest["workdir"]`, verifies every `path` entry's realpath lies under some `ro_roots` entry
and is not workdir/`/tmp`/`/proc`/`/dev`, and verifies at least one `ro_roots` entry. It then
removes `PQR_CONFINED_RESOLVE` from the child environment before `Popen` (the worker also
pops it defensively, §B.6.1). Invalid manifest: relay fails with
`confined exec: invalid resolution manifest: <reason>`, no worker.

**Resolution algorithm** (`_resolve_exec`, NOT APPLIED):

```python
_UNSAFE_EXEC_BASENAMES = frozenset({
    "sh", "bash", "dash", "zsh", "ksh", "mksh", "ash", "busybox", "env"})
# Only shells and generic launchers are rejected as argv[0] or as a shebang interpreter.
# Direct interpreters named by the generated command (node, java, mono) stay allowed.

def _inside(path, root):
    return path == root or path.startswith(root.rstrip("/") + "/")

def _check_regular_executable(real_path, allowed_roots, workdir, allow_workdir):
    if "\0" in real_path or not os.path.isabs(real_path):
        fail("confined exec: path is not absolute")
    if real_path in ("/tmp", "/proc", "/dev") or any(
            _inside(real_path, x) for x in ("/tmp", "/proc", "/dev")):
        fail("confined exec: path is in a denied mount")
    if allow_workdir and _inside(real_path, workdir):
        pass
    elif any(_inside(real_path, root) for root in allowed_roots):
        pass
    else:
        fail("confined exec: path is outside allowed roots: %s" % real_path)
    st = os.stat(real_path)
    if not stat.S_ISREG(st.st_mode) or not os.access(real_path, os.X_OK):
        fail("confined exec: not a regular executable: %s" % real_path)
    return real_path

def _resolve_exec(manifest, argv):
    if not isinstance(argv, list) or not argv or not isinstance(argv[0], str):
        fail("confined exec: invalid argv")
    arg0 = argv[0]
    if not arg0 or "\0" in arg0:
        fail("confined exec: invalid executable name")
    workdir = manifest["workdir"]
    roots = manifest["ro_roots"]
    if os.path.isabs(arg0):
        real = os.path.realpath(arg0)
        return _check_regular_executable(real, roots, workdir, allow_workdir=True)
    if "/" in arg0:
        real = os.path.realpath(os.path.join(workdir, arg0))
        # relative/./ paths must stay inside workdir; symlinks may not escape
        if not _inside(real, workdir):
            fail("confined exec: relative path escapes workdir: %s" % arg0)
        return _check_regular_executable(real, roots, workdir, allow_workdir=True)
    # bare name: manifest path only; never command/user PATH, never workdir or cwd
    for directory in manifest["path"]:
        cand = os.path.join(directory, arg0)
        if not os.path.isfile(cand) or not os.access(cand, os.X_OK):
            continue
        real = os.path.realpath(cand)
        if not any(_inside(real, root) for root in roots):
            continue                      # symlink escaping a read-only root: skip
        return _check_regular_executable(real, roots, workdir, allow_workdir=False)
    fail("confined exec: executable not found on trusted path: %s" % arg0)
```

Immediately after `_resolve_exec` returns `resolved_exec` and **before** `Popen` of the
worker, the relay runs the wrapper/shebang check (§B.8 policy):

```python
def _check_wrapper_and_shebang(real, roots):
    if os.path.basename(real) in _UNSAFE_EXEC_BASENAMES:
        fail("confined exec: shell or wrapper executable is not allowed: %s" % real)
    with open(real, "rb") as fh:
        head = fh.read(256)
    if not head.startswith(b"#!"):
        return real
    line = head[2:].split(b"\n", 1)[0].decode("ascii", "replace").strip()
    if not line:
        fail("confined exec: empty shebang in %s" % real)
    interp = line.split()[0]
    if not os.path.isabs(interp):
        fail("confined exec: non-absolute shebang interpreter in %s" % real)
    interp_real = os.path.realpath(interp)
    if (not any(_inside(interp_real, root) for root in roots)
            or any(_inside(interp_real, x) for x in ("/tmp", "/proc", "/dev"))):
        fail("confined exec: shebang interpreter outside allowed roots: %s" % interp)
    if os.path.basename(interp_real) in _UNSAFE_EXEC_BASENAMES:
        fail("confined exec: unsafe shebang interpreter: %s" % interp)
    return real

# Relay order: resolved_exec = _resolve_exec(manifest, argv)
#              _check_wrapper_and_shebang(resolved_exec, manifest["ro_roots"])
#              then Popen worker with resolved_exec + original argv
```

- **Symlinks** are resolved with `os.path.realpath` before the root check; a symlink that
  points outside allowed roots, into workdir (for a bare name), or to a non-regular/
  non-executable target is rejected or skipped (bare-name search) and never becomes
  `resolved_exec`.
- **Directories, devices, non-executables, nonexistent paths and empty names** are rejected
  before worker spawn.
- **Original `argv[0]` is preserved**: `resolved_exec` is only the path passed to
  `execv`; the target sees `["java", ...]` for a bare `java`, `["./probe"]` for `./probe`, etc.
- **Worker-side re-validation**: the worker checks `resolved_exec` is absolute, has no NUL,
  has the same realpath, is a regular executable (`os.stat`, `os.access(X_OK)`) immediately
  before `os.execv`. It does not resolve or search anything.
- **Threat-model assumption**: no untrusted code runs between relay resolution and the
  worker's `execv`; relay and worker are trusted and the worker is single-threaded. Concurrent
  host-side mutation of a workdir file between resolution and exec is outside P1-C's threat
  model (the workdir is the probe's own sandbox).

**`/usr/bin/env` shebangs and shell/`sh -c` wrappers (explicit policy).** In confined run
mode the relay inspects the resolved executable before worker spawn:

1. If `os.path.basename(resolved_exec)` is in
   `{"sh", "bash", "dash", "zsh", "ksh", "mksh", "ash", "busybox", "env"}`, fail with
   `confined exec: shell or wrapper executable is not allowed: <name>`.
2. Read the first 256 bytes. If they start with `#!`, parse the interpreter as the first
   token after optional whitespace; require it to be absolute, resolve its realpath, require
   it under `ro_roots` and not workdir/`/tmp`/`/proc`/`/dev`, and reject it if its basename is
   in the shell/wrapper set above (so `#!/usr/bin/env python3`, `#!/bin/sh` and `#!/bin/bash`
   are rejected with `confined exec: unsafe shebang interpreter: <path>`).
3. A script with a direct allowed interpreter (for example `#!/usr/bin/python3`) is allowed;
   the kernel performs the interpreter load inside the single initial `execve`. If that
   interpreter later tries to `execve` another program, the filter is already installed and
   the relay is in `DENY_ALL`, so the attempt is denied with `-EPERM` (no second exec).
4. `sh -c`, `env ...`, `busybox ...` and any shell wrapper are therefore explicitly forbidden
   in confined run mode. They are not generated by the current probe commands.

**B.8.5 Compatibility list (must remain working and be tested, §F).** Current run-phase
commands in `pqreadiness/xmodule/languages.py`:

| Language | Run command (line) | Resolution class | Expected result |
|---|---|---|---|
| Go | `./probe` (`languages.py:626`) | relative, inside workdir | allowed; original `argv[0]` `./probe` |
| Java | `java -Xmx256m -XX:MaxMetaspaceSize=128m ...` (`languages.py:904-906`) | bare on trusted path | allowed |
| JavaScript | `node probe.js` (`languages.py:1018`) | bare `node`; script argument | allowed |
| TypeScript | `node out/probe.js` (`languages.py:1066`) | bare `node`; path argument | allowed |
| Kotlin | `java -Xmx256m -XX:MaxMetaspaceSize=128m ...` (`languages.py:1388-1390`) | bare on trusted path | allowed |
| Rust | `./probe` (`languages.py:1603`) | relative, inside workdir | allowed |
| C/C++ | `./probe` (`languages.py:2350`) | relative, inside workdir | allowed |
| C# | `mono probe.exe` (`languages.py:2686`) | bare `mono`; workdir argument | allowed |

Build-phase commands (`go build`, `javac`, `tsc`, `kotlinc`, `rustc`, `gcc`/`g++`,
`mono-csc`, lines 624, 901, 1062, 1384, 1602, 2349, 2684) are not confined by P1-C and keep
their existing launcher path. No active generated run command uses `sh -c`, `/usr/bin/env` or
a shell wrapper. `tests/test_languages.py:1511` (`sh -c`) is the sandbox-unavailable branch and
does not execute when bwrap is present; `tests/test_phase7_verification.py:238` only checks
evidence origin, not execution. Compatibility tests in §F invoke all eight run commands above
through the real confined path.

## C. `RLIMIT_NPROC` and bwrap user namespace — policy (no limit or flag changes now)

No limits were changed and no `--unshare-user` flag was added. Adding either requires separate
approval. This section records the facts and a safe classification policy.

Current code facts:

- Probe path: `PQR_LIMIT_NPROC=64` (`harness.py:700`; default `_limits()` at `harness.py:1011`,
  64 at `harness.py:1016`); `_exec_worker` applies limits (`harness.py:1081-1082`) before exec,
  so the supervisor runs with `NPROC=64` and then forks the probe child (`harness.py:963-967`).
- Program path: `nproc=1024` for build and `128` for run (`harness.py:1299`, `harness.py:1306`,
  passed as `PQR_LIMIT_NPROC` at `harness.py:1317`), applied in `_exec_worker` after the relay
  has forked.
- bwrap invocations include `--unshare-net --unshare-pid --unshare-ipc --unshare-uts`
  (`harness.py:715`, `harness.py:1332`) and no `--unshare-user` (the working tree's
  `harness.py:874`, `1455` are the same flags, not HEAD).
- Reproduced earlier: a UID with ~70 tasks hit `EAGAIN` in the supervisor's fork when
  `NPROC=64`; this is a host resource failure, not a seccomp denial and not an escape.

Counting and user-namespace facts:

- Before Linux 5.14, `RLIMIT_NPROC` is counted per real UID in the global `user_struct`, so a
  user namespace does not isolate the count. Linux 5.14 introduced per-user-namespace ucounts
  and counts `RLIMIT_NPROC` in the user namespace (`linux 21d1c5e386bc751f1953b371d72cd5b7d9c9e270`,
  https://upd.dev/torvalds/linux/commit/21d1c5e386bc751f1953b371d72cd5b7d9c9e270.diff);
  the parent namespace hierarchy still participates in the limit, so isolation is not a
  guarantee that the host count cannot affect the sandbox.
- Bubblewrap's user-namespace behaviour depends on version and privilege mode. Older
  bubblewrap did not create a default user namespace as the man page claimed (issue:
  https://github.com/containers/bubblewrap/issues/141, "no default user namespace"); current
  bwrap documents `--unshare-user` as "Create new user namespace (may be automatically implied
  if not root)" and errors with "Specifying --gid requires --unshare-user or --userns" when a
  mapping flag is used without it (bubblewrap source/manpage). `--unshare-user` creates a user
  namespace and maps UID/GID (default maps the caller's UID/GID to the same value inside); with
  setuid bwrap versus unprivileged user namespaces, availability and mapping differ. Therefore
  "userns exists" and "NPROC is isolated" must be probed on the actual runtime, not inferred
  from `--unshare-user` or `uname` alone.
- Kernel/user-namespace policy (AppArmor, container seccomp, `/proc/sys/kernel/unprivileged_userns_clone`)
  can block `CLONE_NEWUSER`; adding `--unshare-user` could make probes fail on hosts where they
  currently start. That is why it is not added without separate approval.

Safe policy for `EAGAIN` (proposed, not applied):

| Condition | Meaning | Result |
|---|---|---|
| `fork`/`clone`/worker start fails with `EAGAIN` (11) | host/shared-UID `RLIMIT_NPROC` exhausted, or `RLIMIT_NPROC` set too low for existing tasks | distinct environment error `process-limit` with the configured limit and hint; not `reproduced`, not `seccomp-blocked`, not `EPERM`; manual review/environment limitation |
| syscall returns `EPERM` (1) | seccomp `DENY` (`fork`, `vfork`, non-thread `clone`, `execveat`; or seccomp denial) | seccomp denial as today |
| `clone3` returns `ENOSYS` (38) | proposed `_build_process_filter` `clone3` rule (§B.6.0; working-tree `harness.py:157-159`, not HEAD — HEAD `_install_child_filter` does not list `clone3`, so it falls through to default `ALLOW`) | known seccomp rule; libc falls back or is blocked |
| `RLIMIT_AS`/`ENOMEM`, `no_new_privs` exec `EPERM` | memory limit or privilege rule | separate error, not NPROC and not a seccomp denial |

Policy rules:

1. Classify `errno.EAGAIN` at process creation as `process-limit` at the payload/run layer; do
   not let a generic `cannot start probe worker: [Errno 11] ...` be mistaken for a probe result.
2. Do not silently retry, widen, lower, or remove limits. Do not add `--unshare-user` now.
3. No automatic `--unshare-user` or limit relocation. After separate approval, the options in
   order of preference are: (a) probe NPROC isolation at runtime inside the sandbox and fail
   closed/`unsupported` (`process-limit-not-isolated`) when the kernel is < 5.14 or bwrap has no
   userns; (b) move only the untrusted child's NPROC limit into the supervisor's `preexec_fn`
   so the trusted supervisor's own fork is not constrained by 64 (this changes limit placement
   and also needs approval); (c) an explicitly approved `--unshare-user` with mapping/feature
   self-check. Never compensate by removing the seccomp boundary.
4. CI/test environments: do not rely on `_SUPERVISED_NPROC="512"` during a busy host; if EAGAIN
   occurs, it is reported as `process-limit` and is not a security finding. Changing test env
   limits is not part of this pass.

## D. Portability of tests — proposed diff (not applied)

Reviewed all 25 tests in `tests/test_p1c_process_isolation.py` (24 test functions; one
parametrized over `x86_64` and `aarch64` gives 25 collected). Findings:

- `test_syscall_numbers_match_kernel_headers` (`tests/test_p1c_process_isolation.py:246-264`)
  hardcodes `/usr/include/x86_64-linux-gnu/asm/unistd_64.h` and compares to
  `_SYSCALLS["x86_64"]`. It falsely fails on `aarch64` or when the x86 header is absent.
- Official architectures are `x86_64` and `aarch64` (`harness.py:791` `ARCH`; revision 7
  confines the USER_NOTIF route to `x86_64` only, §B.6.0/§E). For those,
  **missing required syscall headers is an environment error, not a skip**: the test must
  `pytest.fail(..., pytrace=False)` (or raise a dedicated environment error) naming `machine`
  and the paths tried. `pytest.skip` is allowed only for an officially unsupported architecture
  (`platform.machine()` outside `_SYSCALLS`/`ARCH`), where the suite cannot run; use a clear
  skip reason or keep the existing explicit unsupported-architecture failure.
- Header sources: x86_64 `asm/unistd_64.h` (paths
  `/usr/include/x86_64-linux-gnu/asm/unistd_64.h`, `/usr/include/asm/unistd_64.h`); aarch64
  `asm/unistd.h` or `asm-generic/unistd.h` (direct `#define __NR_* <number>`, as present in
  `/usr/include/asm-generic/unistd.h`: `clone` 220, `execve` 221, `prlimit64` 261, `seccomp`
  277, `execveat` 281, `clone3` 435). Resolve alias defines if a future header uses
  `__NR_foo __NR3264_foo`.
- `_numbers()` (`:36-40`) has both tables and returns `fork=None, vfork=None` for aarch64;
  scenario 02/03 skip only their unsupported-syscall branch (that is a syscall-availability
  branch, not a supported-arch environment skip). Other x86-only numbers: none found.
- `_SUPERVISED_NPROC = "512"` (`tests/test_p1c_process_isolation.py:17`) is a test env limit;
  this pass does not change it (see C.4). A future host-task-aware value is a separate approval.
- Real-bwrap tests currently use the `bwrap_sandbox` fixture with stub fallback unless
  `PQR_REQUIRE_BWRAP=1`; see E for the separate CI job that requires real bwrap with JUnit XML.
- **Revision 5 platform coverage**: the confined path uses `threading.get_native_id()` (Python
  3.8+, returns the kernel TID) because `os.gettid()` is absent on Python 3.11.2. The feature
  matrix is `x86_64` (primary) and `aarch64` (required by the real-bwrap CI when an aarch64
  runner is available; otherwise a documented platform feature gate must fail closed on an
  unsupported machine rather than skip silently). The worker checks
  `threading.get_native_id() == os.getpid()` plus `/proc/self/status` `Threads: 1` on every
  architecture; a machine outside `_SYSCALLS`/`ARCH` fails closed with
  `seccomp-user-notif-unsupported: machine <name>` before install. Static tests assert no
  `os.gettid` reference and presence of `threading.get_native_id` in the confined path (§F).

Proposed diff (not applied):

```diff
--- a/tests/test_p1c_process_isolation.py
+++ b/tests/test_p1c_process_isolation.py
@@
 import ctypes
 import json
 import os
 import platform
+import re
 import subprocess
 import sys
 from pathlib import Path
@@
-_SYSCALLS = {
+_SYSCALLS = {
@@
 }
+
+_HEADER_CANDIDATES = {
+    "x86_64": (
+        Path("/usr/include/x86_64-linux-gnu/asm/unistd_64.h"),
+        Path("/usr/include/asm/unistd_64.h"),
+    ),
+    "aarch64": (
+        Path("/usr/include/aarch64-linux-gnu/asm/unistd.h"),
+        Path("/usr/include/asm-generic/unistd.h"),
+    ),
+}
@@
-def test_syscall_numbers_match_kernel_headers():
-    header = Path("/usr/include/x86_64-linux-gnu/asm/unistd_64.h")
-    if not header.exists():
-        raise AssertionError("Linux x86_64 syscall header is not installed")
-    seen = {}
-    for line in header.read_text(encoding="utf-8").splitlines():
-        if line.startswith("#define __NR_"):
-            _, name, value = line.split()[:3]
-            if value.isdigit():
-                seen[name[len("__NR_"):]] = int(value)
-    expected = _SYSCALLS["x86_64"]
-    assert seen["fork"] == expected["fork"]
-    assert seen["vfork"] == expected["vfork"]
-    assert seen["clone"] == expected["clone"]
-    assert seen["clone3"] == expected["clone3"]
-    assert seen["execve"] == expected["execve"]
-    assert seen["execveat"] == expected["execveat"]
-    assert seen["seccomp"] == expected["seccomp"]
-    assert seen["prlimit64"] == expected["prlimit64"]
+def test_syscall_numbers_match_kernel_headers():
+    machine = platform.machine()
+    if machine not in _SYSCALLS:
+        pytest.skip(f"architecture {machine} is not officially supported "
+                    f"by pqreadiness (supported: {', '.join(sorted(_SYSCALLS))})")
+    candidates = _HEADER_CANDIDATES[machine]
+    existing = [path for path in candidates if path.exists()]
+    if not existing:
+        pytest.fail(
+            f"environment error: kernel syscall headers for supported architecture "
+            f"{machine} are not installed; tried: "
+            f"{', '.join(str(path) for path in candidates)}",
+            pytrace=False,
+        )
+    seen = {}
+    pattern = re.compile(r"#define\s+__NR_(\w+)\s+(\d+)\b")
+    for header in existing:
+        for line in header.read_text(encoding="utf-8").splitlines():
+            match = pattern.match(line.strip())
+            if match:
+                seen.setdefault(match.group(1), int(match.group(2)))
+    expected = _SYSCALLS[machine]
+    for name in ("fork", "vfork", "clone", "clone3", "execve", "execveat",
+                 "seccomp", "prlimit64"):
+        if expected[name] is not None:
+            assert seen.get(name) == expected[name], (
+                machine, name, seen.get(name), expected[name])
```

Notes: `pytest.fail(..., pytrace=False)` reports an environment failure (still a failed test,
not a silent skip) for supported architectures; skip is only for an officially unsupported
machine. No test file was modified in this pass.

## E. CI — separate mandatory `real-bwrap-isolation` job with preflight and JUnit XML (proposed, not applied)

Current workflow (`.github/workflows/crypto-readiness.yml:38-104`, job `scan`) installs
`bubblewrap` and toolchains, runs `harness.available()` and toolchain checks, and runs the whole
suite with `PQR_REQUIRE_BWRAP=1`. In this container `bwrap` is absent, user namespaces are
blocked (`unshare -Ur` returns `Operation not permitted`), and the kernel is
`4.19.0-gvisor`, so real bwrap isolation cannot be verified here. Stub fallback tests must
never count as real-bwrap coverage.

Revision 5 keeps the ordinary `scan` job unchanged (it still runs the full suite, unit tests
and existing real-sandbox tests) and adds a separate mandatory job. The earlier text check
`assert 'skipped' not in text` is unreliable (it matches arbitrary log text and cannot prove
which tests ran); remove it from `scan` in a future implementation. This design adds no
workflow file and no script file now; the JUnit verifier is an inline Python step so no new
`scripts/` file is required.

**Job `real-bwrap-isolation` (proposed, NOT APPLIED):**

- `runs-on: ubuntu-24.04` (pinned image; do not rely on the floating `ubuntu-latest`). The job
  must not assume unprivileged user namespaces or bwrap work on the image; it preflights them
  explicitly and **fails** if any prerequisite is missing. If the pinned runner cannot pass,
  maintainers must select a runner that does; the job never downgrades to a skip.
- `permissions: contents: read`, `timeout-minutes: 30`, and its own `concurrency` group so
  cancelling `scan` does not cancel `real-bwrap-isolation`.
- Steps 1–2: `actions/checkout@v4`, `actions/setup-python@v5` with Python `3.11`; install
  prerequisites and the same language toolchains as `scan`:
  `sudo apt-get update && sudo apt-get install -y bubblewrap util-linux build-essential
  pkg-config mono-devel rustc gcc g++ golang-go default-jdk-headless nodejs unzip`; `sudo npm
  install -g typescript`; Kotlin compiler `v2.5.0` unzipped to `/opt` and symlinked to
  `/usr/local/bin/kotlinc` (same commands as `.github/workflows/crypto-readiness.yml:70-79`);
  `pip install --quiet -e ".[dev]"`.
- Step 3 — **explicit preflight (all must pass; no `continue-on-error`, no `|| true` on
  required checks):**
  ```bash
  set -euo pipefail
  echo "kernel: $(uname -a)"
  test -r /proc/sys/kernel/unprivileged_userns_clone && cat /proc/sys/kernel/unprivileged_userns_clone || true
  command -v bwrap
  bwrap --version
  unshare -Ur true
  bwrap --die-with-parent --new-session --clearenv --dev /dev --proc /proc --tmpfs /tmp \
    --unshare-net --unshare-pid --ro-bind / / -- /bin/true
  PQR_REQUIRE_BWRAP=1 python - <<'PY'
  from pqreadiness import harness
  from pqreadiness.xmodule import languages
  assert harness.available(), "bubblewrap sandbox unavailable in real-bwrap job"
  for language in ("c", "c++", "go", "java", "javascript", "typescript",
                   "kotlin", "rust", "csharp"):
      assert languages.toolchain_available(language), (
          f"toolchain for {language} is unavailable in real-bwrap job")
  import ctypes, errno, os, platform
  assert hasattr(os, "pidfd_open"), "pidfd_open unavailable in Python"
  libc = ctypes.CDLL(None, use_errno=True)
  libc.syscall.restype = ctypes.c_long
  libc.syscall.argtypes = [ctypes.c_long, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
  rc = libc.syscall(438, -1, 0, 0)   # SYS_pidfd_getfd, 438 on x86_64 and aarch64
  assert rc == -1 and ctypes.get_errno() not in (errno.ENOSYS, errno.EINVAL), (
      "pidfd_getfd (438) not wired", rc, ctypes.get_errno())
  # HEAD harness.py has no module-level SECCOMP_SYSCALL (it is a proposed
  # _SECCOMP_SOURCE constant); the preflight carries its own table.
  sizes_syscall = {"x86_64": 317, "aarch64": 277}[platform.machine()]
  sizes = (ctypes.c_uint16 * 3)()
  rc = libc.syscall(sizes_syscall, 3, 0, ctypes.byref(sizes))
  assert rc == 0 and tuple(sizes) == (80, 24, 64), (
      "SECCOMP_GET_NOTIF_SIZES failed or sizes differ", rc, ctypes.get_errno(),
      tuple(sizes))
  assert platform.machine() == "x86_64", (
      "revision 7 real-bwrap job is x86_64-only; aarch64 is fail-closed until its own run")
  PY
  ```
  `unshare -Ur true` proves unprivileged user namespaces; the `bwrap` command proves
  bubblewrap can create user/mount/PID/network namespaces with `--proc /proc` and `--tmpfs
  /tmp`; `harness.available()` proves the project's own bwrap probe succeeds; the toolchain
  loop proves every compatibility command in §B.8.5 can run. The `|| true` above applies only
  to the optional diagnostic `cat`; every required command is under `set -e` and fails the job.
  Notes on the two syscall probes: syscall 438 with a bad pidfd answers `EBADF` on mainline
  Linux, `EPERM` if an outer seccomp filter refuses `pidfd_getfd`, and `EINVAL` on kernels
  without it; the preflight therefore only rejects `ENOSYS`/`EINVAL`, and the authoritative
  check is the in-sandbox positive control of §F.2 item 15 (own pidfd and own fd must return a
  valid fd, never `ENOSYS`/`EPERM`). `SECCOMP_GET_NOTIF_SIZES` (operation 3) is required to
  succeed and to report `(80, 24, 64)`; a kernel or outer gVisor-style runtime that answers
  `EINVAL` fails the preflight and the job (observed on this computer's `4.19.0-gvisor`:
  `seccomp(317, 3, 0, &sizes)` → `-1 EINVAL`, syscall 438 → `-1 EPERM`).
- Step 4 — **kernel feature probe (must fail, not skip):**
  ```bash
  PQR_REQUIRE_BWRAP=1 pytest -q -p no:cacheprovider --tb=short \
    tests/test_p1c_real_bwrap.py::test_real_bwrap_required_features_present
  ```
  This test installs `SECCOMP_FILTER_FLAG_NEW_LISTENER`, transfers the listener over
  `SOCK_SEQPACKET`, and sends `SECCOMP_USER_NOTIF_FLAG_CONTINUE` for a real `execve`. It fails
  (not `pytest.skip`) on a kernel without `NEW_LISTENER` + `CONTINUE` (Linux < 5.5 or a
  backport lacking the feature), on `EINVAL`/`ENOSYS`/`EPERM`, or on an unsupported
  architecture (`platform.machine()` not in `NOTIF_MACHINES`, i.e. anything other than
  `x86_64`; `aarch64` fails closed until its own acceptance run, see "Platform coverage"
  below). `PQR_REQUIRE_BWRAP=1` and the test body itself raise/fail when bwrap is unavailable
  (no `pytest.skip`).
- Step 5 — **mandatory real-bwrap tests with JUnit XML and inline verifier** (no new script
  file):
  ```bash
  set +e
  PQR_REQUIRE_BWRAP=1 PQR_REQUIRE_TOOLCHAINS=1 pytest -q -p no:cacheprovider \
    --tb=short --junitxml=real-bwrap-junit.xml tests/test_p1c_real_bwrap.py
  rc=$?
  set -e
  python - <<'PY'
  import sys, xml.etree.ElementTree as ET
  MANDATORY = {
      "test_real_bwrap_required_features_present",
      "test_real_bwrap_pid_namespace_identity_gate",
      "test_real_bwrap_worker_handshake_and_fd_layout",
      "test_real_bwrap_ready_required_before_initial_exec",
      "test_real_bwrap_initial_exec_succeeds_and_second_exec_denied",
      "test_real_bwrap_second_exec_methods_denied",
      "test_real_bwrap_second_exec_from_pthread_denied",
      "test_real_bwrap_self_seccomp_cannot_relax_notification",
      "test_real_bwrap_listener_fd_not_inherited_and_target_isolated",
      "test_real_bwrap_relay_death_yields_enosys",
      "test_real_bwrap_resolution_rejects_env_shebang_and_shell",
      "test_real_bwrap_existing_generated_run_commands",
      "test_real_bwrap_ready_notification_race_stress",
      "test_real_bwrap_target_cannot_open_relay_proc_fds",
      "test_real_bwrap_target_pidfd_getfd_denied",
  }
  path = "real-bwrap-junit.xml"
  try:
      root = ET.parse(path).getroot()
  except (OSError, ET.ParseError) as exc:
      print(f"cannot parse {path}: {exc}", file=sys.stderr); sys.exit(1)
  cases = list(root.iter("testcase"))
  if not cases:
      print("no testcases in JUnit XML", file=sys.stderr); sys.exit(1)
  present, skipped, bad = set(), [], []
  for case in cases:
      name = case.attrib.get("name", "")
      if not name:
          print("malformed testcase name: empty", file=sys.stderr); sys.exit(1)
      base = name.split("[", 1)[0]
      present.add(base)
      if case.find("skipped") is not None:
          skipped.append(name)
      if case.find("failure") is not None or case.find("error") is not None:
          bad.append(name)
  missing = sorted(MANDATORY - present)
  if missing or skipped or bad:
      for label, items in (("missing mandatory tests", missing),
                           ("skipped tests", skipped),
                           ("failed/errored tests", bad)):
          if items:
              print(f"{label}: {', '.join(items)}", file=sys.stderr)
      sys.exit(1)
  print(f"real-bwrap JUnit OK: {len(cases)} tests, 0 skipped")
  PY
  test "$rc" -eq 0
  ```
  The verifier rejects: an unparseable/missing XML, zero testcases, any missing mandatory
  base name, any `<skipped>` (including `xfail`), any `<failure>`/`<error>`, and an empty
  testcase name. Duplicate parametrized cases may appear, but every mandatory base name must be
  present; duplicates cannot hide a missing mandatory name. `test "$rc" -eq 0` preserves
  pytest's exit status; there is no `set -e` swallowing it and no `continue-on-error`.
- Step 6 — upload `real-bwrap-junit.xml` with `actions/upload-artifact@v4` and `if: always()`.

**Exact `MANDATORY` set (must match `tests/test_p1c_real_bwrap.py` names):**

```text
test_real_bwrap_required_features_present
test_real_bwrap_pid_namespace_identity_gate
test_real_bwrap_worker_handshake_and_fd_layout
test_real_bwrap_ready_required_before_initial_exec
test_real_bwrap_initial_exec_succeeds_and_second_exec_denied
test_real_bwrap_second_exec_methods_denied
test_real_bwrap_second_exec_from_pthread_denied
test_real_bwrap_self_seccomp_cannot_relax_notification
test_real_bwrap_listener_fd_not_inherited_and_target_isolated
test_real_bwrap_relay_death_yields_enosys
test_real_bwrap_resolution_rejects_env_shebang_and_shell
test_real_bwrap_existing_generated_run_commands
test_real_bwrap_ready_notification_race_stress
test_real_bwrap_target_cannot_open_relay_proc_fds
test_real_bwrap_target_pidfd_getfd_denied
```

The mandatory names are design targets; the job must be wired to the real test module so stub
tests cannot satisfy the list (the XML contains only tests collected from
`tests/test_p1c_real_bwrap.py`). The real-bwrap tests must assert actual isolation, not just
`returncode == 0` (§F.2). Current fake/skip markers: `bwrap_sandbox` in
`tests/test_p1c_process_isolation.py` uses stub fallback when bwrap is absent;
`PQR_REQUIRE_BWRAP=1` fails closed.

**Mandatory PID-namespace identity gate (`test_real_bwrap_pid_namespace_identity_gate`, in
`MANDATORY`, must fail — never skip — if real `bwrap` or PID namespaces are unavailable):**
in one real-bwrap run, assert that (a) relay and worker share the same PID namespace
(`os.stat('/proc/self/ns/pid').st_ino == os.stat('/proc/<worker>/ns/pid').st_ino`, or equal
`readlink` targets inside the sandbox); (b) in the worker at install,
`threading.get_native_id() == getpid()` and `/proc/self/status` `Threads: 1`; (c)
`SCM_CREDENTIALS.pid == Popen.pid`; (d) the first `INITIAL_EXEC_PENDING` notification has
`req.pid == expected_tid == process.pid` and its `CONTINUE` succeeds; (e) a second `execve`
from the same main-thread TID is `-EPERM` (same `req.pid`, denied only by `DENY_ALL`); (f) a
pthread's `execve` has `req.pid != expected_tid` and is `-EPERM`; (g) the worker execs the
relay-resolved absolute path via `os.execv`, preserves the original `argv[0]`, and the path
resolution rules of §B.8 hold. If relay and worker ever land in different PID namespaces, the
job must fail: `pid_vnr` values are not comparable across namespaces and the identity proof
in §B.3 would not hold. This job has not run in this container (no `bwrap`, no user/PID
namespaces); P1-C stays unverified until it passes.

**Platform coverage (revision 7 policy — x86_64 only, aarch64 explicitly unsupported).**
`NOTIF_MACHINES = ("x86_64",)`; the `real-bwrap-isolation` job runs on `x86_64` and its
preflight asserts `platform.machine() == "x86_64"`. `aarch64` is **not** a supported
architecture for the USER_NOTIF route in this design and must fail closed: the BPF builder
only produces rules for `x86_64`, and `install_process_filter_notif()` raises
`SeccompInstallError("seccomp-user-notif-unsupported: machine aarch64 not enabled (x86_64-only
until the aarch64 acceptance run)")` before `SECCOMP_GET_NOTIF_SIZES` or `NEW_LISTENER` is
called (§B.6.0). No aarch64 CI matrix entry exists in this design and no future aarch64 entry
is required to accept the x86_64 fix; an aarch64 runner is out of scope here. Enabling
`aarch64` later requires a separate acceptance run (a `real-bwrap-isolation-aarch64` job with
the same preflight, all 15 MANDATORY tests and an aarch64 gate test) whose results are
recorded before `"aarch64"` is added to `NOTIF_MACHINES`; until then any attempt to confine
on aarch64 is a hard failure, not a skip or fallback. This job has not run in this container
(no `bwrap`, no user/PID namespaces, `4.19.0-gvisor`); P1-C stays unverified until the
`x86_64` job passes.

## F. Mandatory tests — separated by execution class (proposed; not added or edited in this pass)

These are proposals for the implementation PR, not changes in this pass. They are split into
three mandatory classes: unit/adversarial tests (no real kernel notification transport),
real-bwrap tests (`tests/test_p1c_real_bwrap.py`, run only by the `real-bwrap-isolation` job,
all 15 names in the CI `MANDATORY` set), and static checks (source/AST inspection where kernel
execution is not needed). Every list item must have at least one test with the behavior
asserted; no test may use `pytest.skip`/`xfail` when `PQR_REQUIRE_BWRAP=1`.

### F.1 Unit / adversarial tests (no real listener required)

1. **Path resolution (§B.8)** — absolute path under workdir/`ro_roots` allowed; relative
   `./probe` inside workdir allowed; bare `java`/`node`/`mono` resolved from manifest `path`;
   original `argv[0]` preserved; user/command `PATH` ignored; bare name never found in workdir
   or `/tmp`; symlink escaping allowed roots rejected/skipped; directory, non-executable,
   nonexistent and empty/NUL names rejected; `sh -c`, `env`, `busybox` and shell wrappers
   rejected; `#!/usr/bin/env python3` and `#!/bin/sh` rejected; `#!/usr/bin/python3` accepted;
   invalid/missing manifest, duplicate keys, wrong version, relative/NUL `path` entry rejected;
   every resolution failure happens before a worker is spawned (assert no `Popen` call).
2. **Worker fd layout and handshake** — `PQR_HANDSHAKE_FD == 4` takes
   `os.set_inheritable(4, False)` and does **not** call `os.dup2(4, 4, ...)`; `hs != 4` does
   `os.dup2(hs, 4, inheritable=False)` + `os.close(hs)`; `FD_CLOEXEC` verified; bad, negative,
   `0..3` or `>= 65536` fd rejected; `/dev/null` open failure fails closed; fd layout after
   `_exec_worker_notif` has payload at 3, handshake at 4, stdin `/dev/null`, stdout = stderr,
   no fd `>= 5`; worker `SO_PEERCRED.pid == os.getppid()` check rejects wrong peer; worker
   never treats `SO_PEERCRED` as sender identity;
   `test_worker_revalidates_executable_after_ready_before_exec` — after `_recv_ready`
   succeeds and before `os.execv`, replacing `resolved_exec` with a symlink, a directory, a
   non-executable file or a missing path makes the worker fail closed with `resolved
   executable changed` and never call `os.execv`/`os.execvp`.
3. **Handshake message validation and SCM_RIGHTS cleanup (revision 6)** — exactly one
   listener fd accepted; missing `SCM_CREDENTIALS`; wrong uid/gid; `cred.pid != process.pid`;
   zero fds; two fds; two `SCM_RIGHTS` records; unknown cmsg level/type; truncated cdata;
   `MSG_CTRUNC`; nonzero msg flags; duplicate JSON keys; bool `pid`/`tid`; wrong version;
   payload pid/tid mismatch; listener fd lacking `FD_CLOEXEC`; all rejected with every
   received fd closed. The cleanup rule is pinned by name:
   `test_handshake_zero_length_data_with_rights_closes_fd` (real `sendmsg([b""],
   SCM_RIGHTS[1])` on `SOCK_SEQPACKET` → `_recv_listener_fd` raises `handshake EOF` and
   `/proc/self/fd` count is unchanged), `test_handshake_ctrunc_closes_delivered_fds` (2 fds,
   20-byte cmsg buffer → `MSG_CTRUNC` + 1 delivered fd; raises `handshake ancillary data
   truncated`, fd closed), `test_handshake_ctrunc_zero_fds_rejected` (16-byte buffer →
   `MSG_CTRUNC`, 0 fds), `test_handshake_unexpected_flags_close_fd` (fake `recvmsg` returning
   an fd with `MSG_TRUNC`/unknown flag), `test_handshake_malformed_rights_closes_all_fds`
   (fake `SCM_RIGHTS` record with trailing 3 bytes after one good fd; raises `malformed
   SCM_RIGHTS record`, good fd closed), and
   `test_handshake_every_raise_path_closes_collected_fds` (parametrized over missing creds,
   wrong pid/uid/gid, zero/two fds, two records, unknown cmsg, JSON errors; assert open-fd
   set before == after). A fake-socket unit test also asserts that `fds` collection happens
   before the `data == b""` / `flags` checks (the function calls `_collect_handshake_anc`
   before any validation branch).
4. **Worker `READY` and single-thread invariants** — worker never calls `os.execv` before
   receiving exact `b"READY"`; missing, truncated, extra, wrong-bytes, ancillary-data `READY`
   all fail closed; `threading.get_native_id()` used (no `os.gettid` reference);
   `get_native_id() != getpid()` and `/proc/self/status` `Threads != 1` fail at all three
   checkpoints (before install, before transfer, before exec); missing `/proc` fails closed;
   resolved path changed/relative/NUL re-checked before exec.
5. **Relay state machine (fake ioctl)** — exactly one `CONTINUE` in a complete run; wrong
   `pid`/`nr`/`arch` or `ID_VALID` false while `INITIAL_EXEC_PENDING` sets `STATE_ABORTED`
   before any best-effort `SEND`, never `CONTINUE`, and `_handle_notification` never kills or
   closes anything (cleanup and killing/reaping the child happen only in `_relay_notif`'s
   `finally`); notification received in `CONTINUE_IN_FLIGHT` aborts with no second `CONTINUE`;
   `RECV` `EINTR` retried up to the bound then abort; `RECV` `ENOENT` aborts in `INITIAL`
   and is ignored in `DENY_ALL`; `RECV` `EINVAL`/`EAGAIN`/other aborts; `SEND CONTINUE` `ok` →
   `DENY_ALL`; `SEND CONTINUE` `ENOENT`/`EINPROGRESS`/`EINVAL`/`ENOSYS`/`EINTR` exhausted/other
   all abort, never retry `CONTINUE`; `SEND DENY` `ok`/`ENOENT` continue,
   `EINPROGRESS`/`EINVAL`/`ENOSYS`/`EINTR` exhausted/other abort; `DENY_ALL` denies
   notifications from any TID; no `CONTINUE` branch in `DENY_ALL`; cleanup in the outer
   `finally` closes selector, listener, read fd and reaps/kills child; loop cannot exit while
   child alive with pending notifications; oversized payload aborts and cleans up. The
   state-before-EOF rule is pinned by exact names:
   `test_relay_aborts_on_payload_eof_before_first_notification` (worker exits with no
   notification and the payload pipe reaches EOF → `STATE_ABORTED`, `_NotifAbort`, no success);
   `test_relay_worker_exit_before_continue_is_aborted_despite_eof` (worker exits after the
   notification is received but before a successful `CONTINUE`, payload EOF present → aborts);
   `test_relay_empty_or_partial_payload_cannot_hide_missing_initial_exec` (empty payload, or
   a truncated valid prefix, with worker exit → aborts);
   `test_relay_normal_exit_requires_deny_all_after_continue` (a clean return from the loop is
   possible only from `STATE_DENY` entered by a successful `CONTINUE`; any other state at
   loop exit raises `_NotifAbort`).
6. **EAGAIN classification** (`process-limit` vs seccomp): simulate/observe `EAGAIN` on worker
   fork and assert the distinct environment error, never reported as `EPERM`/`seccomp-blocked`
   or a reproduced finding.
7. **Existing tests stay green** — `tests/test_p1c_process_isolation.py` (25 tests) with stub
   and with real bwrap; `tests/test_languages.py` (`real_sandbox` parameterizations) and
   `tests/test_xmodule_integration.py` (`@requires_sandbox`, 14 tests) must pass unchanged;
   the sandbox-unavailable branch `tests/test_languages.py:1511` (`sh -c`) and evidence-only
   `tests/test_phase7_verification.py:238` are not active run paths.

8. **Low-level ABI and notification response (§B.6.0, revision 6)** —
   `test_notif_abi_constants_and_struct_sizes`: `ctypes.sizeof` and field offsets equal
   `_SockFilter` 8, `_SockFprog` 16, `_SeccompData` 64 (`instruction_pointer` 8, `args` 16),
   `_SeccompNotif` 80 (`data` 16), `_SeccompNotifResp` 24 (`val` 8, `error` 16, `flags` 20),
   `_SeccompNotifSizes` 6 (three `uint16` fields);
   `SECCOMP_GET_NOTIF_SIZES == 3`, `SECCOMP_SET_MODE_FILTER == 1`,
   `SECCOMP_FILTER_FLAG_NEW_LISTENER == 8`,
   `SECCOMP_IOCTL_NOTIF_RECV == 0xC0502100`, `SEND == 0xC0182101`,
   `ID_VALID == 0x40082102` (write direction, 8-byte argument);
   `EXECVE_SYSCALL == {"x86_64": 59, "aarch64": 221}`,
   `AUDIT_ARCH == {"x86_64": 0xC000003E, "aarch64": 0xC00000B7}`,
   `SECCOMP_RET_USER_NOTIF == 0x7FC00000`,
   `SECCOMP_USER_NOTIF_FLAG_CONTINUE == 1`, BPF opcodes `0x20/0x15/0x45/0x06`.
   `test_notif_abi_mismatch_raises_unsupported`: monkeypatching one size/offset/ioctl value
   makes `_assert_notif_abi(machine)`/`install_process_filter_notif()` raise
   `SeccompInstallError` whose text starts with `seccomp-user-notif-unsupported`; the same
   holds when `_kernel_notif_sizes(machine)` is monkeypatched to return sizes different from
   `(80, 24, 64)` or to raise (`SECCOMP_GET_NOTIF_SIZES` failing `EINVAL`/`ENOSYS`), and
   `_assert_notif_abi(machine)` calls `SECCOMP_GET_NOTIF_SIZES` with `flags == 0` before any
   `NEW_LISTENER` install.
   `test_notif_send_error_is_negative_errno`: `_notif_send(..., error=-EPERM, flags=0)` packs
   `error == -1` at offset 16 (`EPERM == errno.EPERM == 1`); a positive `error` is rejected by
   the helper before the ioctl. `test_build_process_filter_notif_execve_returns_user_notif`:
   the builder with `notif_exec=True` pairs `BPF_JMP_JEQ_K` on `EXECVE_SYSCALL[machine]` with
   `BPF_RET_K`/`SECCOMP_RET_USER_NOTIF`; `execveat` stays `DENY`, `fork`/`vfork`/non-thread
   `clone` stay `DENY`, `clone3` `ENOSYS`, `BLOCKED` entries unchanged; `prlimit64` is
   pinned separately in item 12 (revision 8).
9. **Relay dumpability and worker revalidation order (§B.4.1, §B.6.1)** —
   `test_relay_harden_sets_pr_set_dumpable_zero`: `_harden()` calls
   `prctl(PR_SET_DUMPABLE, 0)` and fails closed when the call fails (monkeypatched libc);
   `test_relay_harden_precedes_worker_spawn`: with `Popen`/`_relay_notif` monkeypatched,
   `_harden()` is called before the worker is spawned. `test_worker_revalidates_executable_after_ready_before_exec`
   (item 2) asserts the stat/realpath/`X_OK` checks run after `_recv_ready` and before
   `os.execv`.
10. **Notification parsing, handler and platform gate (revision 7)** —
   `test_parse_notif_rejects_nonzero_flags_before_state_change`: with `req.flags = 1` (and
   with `req.seq`/`req.pid`/`req.nr` otherwise valid) `_parse_notif` raises `_NotifAbort`,
   the relay state stays `INITIAL_EXEC_PENDING` (or whatever it was before the call), and
   no `SEND` ioctl is called for that notification.
   `test_handle_notification_sets_aborted_before_best_effort_send_and_never_kills`: a wrong
   `pid`/`nr`/`arch`, `ID_VALID == 0`, or a notification in `CONTINUE_IN_FLIGHT` sets
   `STATE_ABORTED` before the best-effort `SEND` `-EPERM`, returns an abort outcome, and
   `_handle_notification` closes no fd and sends no signal (monkeypatch `os.kill`,
   `os.close`, `Popen.terminate`/`kill` to fail if called); the killing/reaping happens only
   in `_relay_notif`'s `finally`.
   `test_install_process_filter_notif_rejects_aarch64_before_new_listener`: monkeypatch
   `platform.machine` to `aarch64`; assert `SeccompInstallError` with message starting
   `seccomp-user-notif-unsupported: machine aarch64 not enabled (x86_64-only until the
   aarch64 acceptance run)`, and assert `SECCOMP_GET_NOTIF_SIZES` and
   `seccomp(SECCOMP_SET_MODE_FILTER, …)` are never called.
   `test_notif_machines_is_x86_64_only`: `NOTIF_MACHINES == ("x86_64",)`;
   `_build_process_filter("aarch64", deny_exec=True, notif_exec=True)` raises
   `SeccompInstallError` before producing any BPF instructions.
11. **Cleanup contour and ancillary-fd leaks (revision 7)** —
   `test_recv_listener_fd_ancillary_errors_leave_fd_count_unchanged` (parametrized): a
   handshake message with `cmsg_len` data not a multiple of 4, two `SCM_RIGHTS` records in
   one `recvmsg` result, `MSG_CTRUNC`, empty `data` with an `SCM_RIGHTS` fd attached, a
   malformed `SCM_CREDENTIALS` length, and an unknown cmsg level/type carrying an fd; each
   case either returns `_HandshakeError` or ignores the unknown cmsg, and
   `len(os.listdir("/proc/self/fd"))` before == after (no leaked fd in any branch).
   `test_relay_setup_error_closes_all_fds_and_reaps_worker` (parametrized over the setup
   point that raises): `socket.socketpair`, `setsockopt(SO_PASSCRED)`, `os.pipe`,
   `subprocess.Popen`, `_recv_listener_fd` (`_HandshakeError`), writing `READY`, creating
   the selector, `register(listener)`, `register(read_fd)`; assert the fd table equals the
   pre-call snapshot, a spawned worker is dead and reaped (`poll() is not None`), and `_fail`
   is called only after the `finally`.
   `test_relay_cleanup_runs_once_for_abort_oserror_and_baseexception`: `_NotifAbort`,
   `OSError` and `BaseException` (re-raised) from the loop reach the outer `finally` once,
   close selector/listener/read fd, and kill/reap the child.
   `test_exec_worker_notif_preserves_head_fd_commands`: under real bwrap, the notif worker
   still makes fd 3 the payload (`dup2(0, 3)` before stdin is redirected to `/dev/null`) and
   keeps HEAD's `_exec_worker` steps (`harness.py:1081-1101`) when not confined.
12. **prlimit64 policy matches HEAD (revision 8, mandatory)** — the builder and the
   installed filter must implement exactly HEAD `_install_child_filter()`
   (`harness.py:822-842`): pid 0 only; write allowed only for resource 0 (`RLIMIT_CPU`);
   read-only query allowed for any resource; every other request denied with `EPERM`.
   Unit/adversarial tests (no real listener required); every builder test loads
   `_SECCOMP_SOURCE` into a namespace first and calls `_build_process_filter(machine,
   deny_exec=False, notif_exec=False)` there (the builder uses `AUDIT_ARCH`, fixed in
   revision 9):
   - `test_build_process_filter_prlimit64_cpu_change_allowed`: `nr == PRLIMIT64[machine]`,
     `args[0] == 0`, `args[1] == 0`, `args[2]` non-zero (`new_limit` pointer) → `ALLOW`;
     also `args[2]` with only the high word non-zero → `ALLOW` (HEAD checks resource first).
   - `test_build_process_filter_prlimit64_nproc_change_denied`: resource 6
     (`RLIMIT_NPROC`), `args[0] == 0`, `args[2]` low non-zero → `DENY` (`EPERM`).
     Parametrized over every other write resource in `{1: RLIMIT_FSIZE, 2: RLIMIT_DATA,
     3: RLIMIT_STACK, 4: RLIMIT_CORE, 5: RLIMIT_RSS, 6: RLIMIT_NPROC, 7: RLIMIT_NOFILE,
     8: RLIMIT_MEMLOCK, 9: RLIMIT_AS, 10: RLIMIT_LOCKS, 11: RLIMIT_SIGPENDING,
     12: RLIMIT_MSGQUEUE, 13: RLIMIT_NICE, 14: RLIMIT_RTPRIO, 15: RLIMIT_RTTIME}` (a
     `new_limit` pointer with low != 0 is also `DENY` for each of them). This test asserts
     writes only; read-only queries are the next test (revision 9 split them).
   - `test_build_process_filter_prlimit64_query_allowed_for_any_resource`: a read-only query
     (`args[2]` low == 0 and high == 0) is `ALLOW` for every resource in `0..15` and for
     an out-of-range value (`16`, `0xffffffff`), with `args[0] == 0`; this is the
     `getrlimit`/`prlimit(0, resource, NULL, ptr)` path and does not change any limit.
   - `test_build_process_filter_prlimit64_denies_nonzero_pid_and_high_word`: low word of
     `args[0]` != 0 → `DENY`; for resource != 0, `args[2]` low == 0 but high != 0 → `DENY`
     (not a NULL pointer).
   - `test_build_process_filter_prlimit64_has_no_lowering_claim_or_check`: assert the
     builder denies resource 6 writes regardless of what a lower/higher value would be
     (the filter cannot inspect the `struct rlimit`), and that the only write resources
     constant is `(0,)` (found by reading the `PRLIMIT_WRITE_RESOURCES` assignment in
     `_SECCOMP_SOURCE`; it is not a module-level import). Positive control: every load in
     the resolved program is `BPF_LD_W_ABS` (`0x20`) at a `seccomp_data` offset in
     `{0, 4, 16, 24, 32, 36}` and there is no other load opcode; cBPF cannot dereference a
     user pointer, so no instruction can read `*new_limit` (there is no disassembler; this
     is an opcode check, revision 9 wording).
   - `test_prlimit64_policy_matches_head_install_child_filter`: pin the base commit
     `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (`git show
     4e6d37f:pqreadiness/harness.py`), not `HEAD`, because after P1-C lands `HEAD` holds
     the new code and the comparison would compare the filter with itself. At that commit
     `_install_child_filter()` is inside the `_SUPERVISOR` source string, so the extractor
     execs that string (or compares with a committed fixture copy of its prlimit64 rule)
     and asserts the same table: allowed write resource set `{0}`, query allowed for
     every resource, pid 0 only. Run it in the static checks (§F.3), not in the kernel job.
   - `test_installed_prlimit64_filter_enforces_head_policy` (adversarial, real kernel, no
     listener): in a forked child first set known limits (`RLIMIT_CPU` soft/hard
     `(100, 100)`; do not lower `RLIMIT_NPROC` below the UID's current task count — it is
     counted per UID for every process of that user and earlier P1-C runs hit `EAGAIN`
     when the UID had more tasks than the limit, so use a value above the current UID
     task count or skip setting `RLIMIT_NPROC`), then set `prctl(PR_SET_NO_NEW_PRIVS, 1)`
     and register the program directly with `prctl(PR_SET_SECCOMP,
     SECCOMP_MODE_FILTER=2, &fprog)` (`_SECCOMP_SOURCE` has only
     `install_process_filter_notif()`, which attaches a listener; revision 9 makes this
     install helper explicit in the test), then call `libc.syscall(302, ...)`
     (`prlimit64`) directly: lowering `RLIMIT_CPU` to `(50, 50)` succeeds; setting
     `RLIMIT_CPU` soft/hard above the hard limit (`(200, 200)`) fails with `EPERM`
     (kernel hard-limit check, not seccomp); changing `RLIMIT_NPROC` (resource 6),
     `RLIMIT_NOFILE` (7) and `RLIMIT_AS` (9) fails with `EPERM` and `getrlimit` shows the
     old values; read-only query (`new_limit == NULL`) for `RLIMIT_CPU`, `RLIMIT_NPROC`
     and `RLIMIT_AS` succeeds; non-zero pid fails with `EPERM` from the filter. The test
     fails, never skips, when seccomp filter installation is unavailable.

### F.2 Real-bwrap tests (`tests/test_p1c_real_bwrap.py`, mandatory, fail not skip)

Each name below is in the CI `MANDATORY` set (§E); each asserts real kernel behavior, not
just `returncode == 0`:

1. `test_real_bwrap_required_features_present` — real bwrap, `harness.available()` true,
   `unshare -Ur`/bwrap PID namespace works, `NEW_LISTENER` + `CONTINUE` succeed on a real
   `execve`; fails (not skips) on unsupported kernel/machine. Revision 7: the test begins
   with `assert platform.machine() in NOTIF_MACHINES` (`x86_64` only — on `aarch64` the
   expected result of this job is failure until the separate aarch64 acceptance run).
   Revision 6 also requires:
   `SECCOMP_GET_NOTIF_SIZES` (operation 3, flags 0) succeeds and reports `(80, 24, 64)`;
   `pidfd_open`/`pidfd_getfd` (434/438) exist (own-fd positive control, never `ENOSYS`); and
   the target process has `CapEff & (1 << 19) == 0` (`CAP_SYS_PTRACE` absent); otherwise the
   test fails, never skips.
2. `test_real_bwrap_pid_namespace_identity_gate` — relay/worker same PID namespace inode;
   `threading.get_native_id() == getpid()` and `Threads: 1` at install;
   `SCM_CREDENTIALS.pid == Popen.pid`; first notification `req.pid == expected_tid ==
   process.pid`; second exec same TID `-EPERM`; pthread `execve` `-EPERM`; relay-resolved
   absolute `execv` with original `argv[0]`; §B.8 rules.
3. `test_real_bwrap_worker_handshake_and_fd_layout` — worker fd 4 handshake succeeds with the
   `hs == 4` branch; no extra fds; stdin `/dev/null`; listener not visible in target
   `/proc/self/fd`.
4. `test_real_bwrap_ready_required_before_initial_exec` — no target process starts before
   `READY`; withholding `READY` leaves worker blocked and then fails closed.
5. `test_real_bwrap_initial_exec_succeeds_and_second_exec_denied` — target runs once, then
   second `execve` returns `EPERM`; payload detail `second-execve-blocked`; never allowed.
6. `test_real_bwrap_second_exec_methods_denied` — `execve`, `execveat`, `memfd_create` +
   `fexecve`, and PATH/`execvp` calls all denied after the initial exec.
7. `test_real_bwrap_second_exec_from_pthread_denied` — new thread (allowed by filter) calls
   `execve`; `req.pid` is new TID != `expected_tid`; relay in `DENY_ALL`; `EPERM`.
8. `test_real_bwrap_self_seccomp_cannot_relax_notification` — target installing its own
   seccomp filter cannot turn the listener notification into allow; second exec stays denied.
   Revision 6 adds the concrete attempts: (a) target filter returning `SECCOMP_RET_ALLOW`
   for `execve`, then `execve` still returns `EPERM` and the relay logs the notification
   (the lowest action, inherited `USER_NOTIF`, wins); (b) target filter returning
   `SECCOMP_RET_ERRNO|ENOSYS`, then `execve` returns `ENOSYS` (denied, never executed);
   (c) target filter returning `USER_NOTIF` without `NEW_LISTENER`, then `execve` returns
   `ENOSYS` (no listener, fail-closed); (d) target `seccomp(SET_MODE_FILTER,
   NEW_LISTENER, ...)` fails with `EBUSY` because a listener filter already exists in the
   tree, and no target-side listener can answer its own exec. Each attempt runs in its own
   confined target; the test asserts the target never executes a second program and that the
   relay's state stays `DENY_ALL` after the initial exec. If (d) ever stops returning `EBUSY`
   on a newer kernel, the test fails and the design is re-reviewed (§B.4.1).
9. `test_real_bwrap_listener_fd_not_inherited_and_target_isolated` — target has no listener
   fd, no `PQR_HANDSHAKE_FD`, no `PQR_CONFINED_RESOLVE`; `/proc/self/status` `Seccomp: 2`;
   `NSpid` has more than one field; `/proc/self/status` `Threads` sane; sandbox attested
   (`run.isolated is True`, `run.sandbox == "bwrap"`).
10. `test_real_bwrap_relay_death_yields_enosys` — kill the relay while the target blocks in
    an initial or later `execve` or close the listener; target gets `ENOSYS` (or is killed by
    timeout), never executes a second program; result failed/not-reproduced.
11. `test_real_bwrap_resolution_rejects_env_shebang_and_shell` — real run with `sh -c`,
    `env ...`, shell script, `#!/usr/bin/env python3` fails before worker spawn with the §B.8
    error; direct `#!/usr/bin/python3` script runs once and a second exec is denied.
12. `test_real_bwrap_existing_generated_run_commands` — all eight current run commands in
    §B.8.5 (`./probe`, `java -Xmx256m ...`, `node probe.js`, `node out/probe.js`, `java ...`,
    `./probe`, `./probe`, `mono probe.exe`) execute successfully through the confined path
    with original `argv[0]` preserved and only one `CONTINUE` each.
13. `test_real_bwrap_ready_notification_race_stress` — repeated runs (e.g. 50 iterations)
    with worker exit/relay death before/around `READY` and initial exec; no hang, no double
    `CONTINUE`, no target execution after abort, no leaked fds.
14. `test_real_bwrap_target_cannot_open_relay_proc_fds` (revision 6) — the target runs inside
    real bwrap as the exec'd worker; it reads its own `/proc/self/status` and asserts
    `NoNewPrivs: 1`, `Seccomp: 2`, uid == pytest process uid (same uid as the relay), and
    `CapEff & (1 << 19) == 0` (`CAP_SYS_PTRACE` absent; shown as `CapEff: 0000000000000000`).
    The test records the relay PID as `os.getppid()` and asserts it differs from the target's
    pid. The target must get `EACCES` for: `os.listdir("/proc/<relay>/fd")`,
    `os.readlink("/proc/<relay>/fd/<n>")` and `os.open("/proc/<relay>/fd/<n>", O_RDONLY)` for
    every `n` in `3..64`, plus `open("/proc/<relay>/mem", O_RDWR)` and
    `open("/proc/<relay>/environ", O_RDONLY)`. Positive control: `os.open("/proc/self/fd", ...)`/
    `os.listdir("/proc/self/fd")` works, and none of the target's own fds is the listener.
    Any opened relay fd, any other errno, or a present `CAP_SYS_PTRACE` fails the test (the
    test would no longer prove non-dumpable+no-cap isolation). Relay dumpability is set by
    `PR_SET_DUMPABLE=0` before worker spawn (F.1 item 9); the same-uid `EACCES` is its kernel
    observable.
15. `test_real_bwrap_target_pidfd_getfd_denied` (revision 6) — positive control first: target
    opens `own = os.pidfd_open(os.getpid(), 0)` and duplicates one of its own fds through
    `libc.syscall(438, own, own_fd, 0)`; the call must return a new fd `>= 0` (then closed),
    proving syscall 438 is available and correctly numbered (never accept `ENOSYS`; the job
    fails closed on a kernel without `pidfd_getfd`, Linux < 5.6). Then target opens
    `pidfd = os.pidfd_open(relay_pid, 0)` (must succeed; failure fails the test) and calls
    `syscall(438, pidfd, n, 0)` for every `n` in `3..64`: each call must return `-1` with
    `errno == EPERM` (no valid fd, no other errno). Also asserts the same uid and
    `CapEff & (1 << 19) == 0` as in item 14, and closes `pidfd`. The relay's listener fd is
    never obtained.

### F.3 Static checks (AST/source inspection; no kernel execution needed)

- Confined worker path contains no `os.gettid`; contains `threading.get_native_id` and the
  `/proc/self/status` `Threads:` check at all three checkpoints.
- No `os.execvp`, `os.execvpe`, `shutil.which`, `shell=True`, `os.system` or `os.popen` on
  the confined path; only one `os.execv` with `resolved_exec` and original `argv`.
- Listener install passes `SECCOMP_FILTER_FLAG_NEW_LISTENER` and no `TSYNC`; `execve` BPF rule
  is `SECCOMP_RET_USER_NOTIF`; `execveat` remains `EPERM`; `fork`/`vfork`/non-thread `clone`
  denied; `clone3` `ENOSYS`; `prlimit64` and `BLOCKED` rules preserved.
- No unconditional `os.dup2(hs, 4, inheritable=False)`; `hs == 4` branch uses
  `os.set_inheritable(4, False)`; `FD_CLOEXEC` verification present.
- No ptrace fallback and no fallback filter/allow install on `NEW_LISTENER`/`CONTINUE`
  failure; failure messages include `seccomp-user-notif-unsupported`.
- Worker closes its listener copy before waiting for `READY`; relay sends `READY` only after
  full handshake validation; state is set to `CONTINUE_IN_FLIGHT` before the `SEND CONTINUE`;
  no `CONTINUE` code path in `DENY_ALL`; every `SEND` outcome is handled; listener/read fds
  closed in `finally`.
- `PQR_CONFINED_RESOLVE` is built from `_program_path()` + `--ro-bind` destinations after env
  merge and popped before worker spawn; it is never read from command/user JSON.
- Workflow has a `real-bwrap-isolation` job with explicit `unshare -Ur true`, bwrap PID
  namespace probe, `harness.available()`, toolchain preflight, `PQR_REQUIRE_BWRAP=1`,
  `--junitxml`, inline verifier rejecting missing/skipped/zero/failed, no `continue-on-error`;
  its `MANDATORY` set equals the 15 names in §E.
- **SCM_RIGHTS order (revision 6):** `_recv_listener_fd` calls `_collect_handshake_anc(anc)`
  and does `fds.extend(...)` before the first check of `flags`, `data`, credentials or record
  types; `_collect_handshake_anc` contains no `raise`/`assert`; every check is inside the
  `try` whose `finally` closes every fd in `fds`; only a successful return does `fds.pop()`.
- **ABI constants (revision 6):** `SECCOMP_IOCTL_NOTIF_RECV == 0xC0502100`,
  `SECCOMP_IOCTL_NOTIF_SEND == 0xC0182101`, `SECCOMP_IOCTL_NOTIF_ID_VALID == 0x40082102`
  (write direction), struct sizes 80/24/64/6 (`_SeccompNotifSizes`) and offsets from §B.6.0;
  `SECCOMP_GET_NOTIF_SIZES == 3` (flags 0) before `NEW_LISTENER`; `SECCOMP_FILTER_FLAG_NEW_LISTENER == 8`; `EXECVE_SYSCALL` 59/221;
  `AUDIT_ARCH` 0xC000003E/0xC00000B7; `EPERM` is positive `errno.EPERM` and every
  `_notif_send` deny uses `error=-EPERM` (no positive `error`, no double negation);
  `install_process_filter_notif` never returns `-1`.
- **Revalidation order (revision 6):** after `_recv_ready`/`hs_sock.close()` and before
  `os.execv`, the worker calls `os.path.realpath`, `os.stat` + `stat.S_ISREG` and
  `os.access(resolved_exec, os.X_OK)`; failure exits before `os.execv`.
- **Relay dumpability (revision 6, re-anchored in revision 7):** `_relay` calls `_harden()`
  (`PR_SET_DUMPABLE=0`; body HEAD `harness.py:1073-1079`, call site HEAD `harness.py:1104`)
  before spawning the worker, and bwrap args contain no `--unshare-user` and no `--cap-add`
  (HEAD `harness.py:715-724` probe, `harness.py:1332-1340` program).
- **Platform gate (revision 7):** `NOTIF_MACHINES == ("x86_64",)`; aarch64 is rejected by
  `_build_process_filter` and by `install_process_filter_notif()` with
  `seccomp-user-notif-unsupported: machine aarch64 not enabled (x86_64-only until the
  aarch64 acceptance run)` before `SECCOMP_GET_NOTIF_SIZES` or `NEW_LISTENER`; no `aarch64`
  BPF rules are generated on the x86_64 build. `EXECVE_SYSCALL`/`AUDIT_ARCH` constants keep
  both architectures only as table data.
- **State and handler separation (revision 7):** `_parse_notif` rejects `req.flags != 0`
  with `_NotifAbort` before any state change; `_handle_notification` contains no `os.kill`,
  `Process.kill`/`terminate`/`wait`, `os.close` or fd cleanup — the only kill/close/reap
  sites are `_relay_notif`'s `finally` (`_kill_child`, `_close_fd`, selector close); the
  loop checks the worker-exit state before treating payload EOF as normal, and a clean loop
  return is reachable only from `STATE_DENY` after a successful `CONTINUE`.
- **Setup/cleanup contour (revision 7):** in `_relay_notif` every fd and the child `Popen`
  created before `READY` are inside one `try/finally`; `READY` is written only after the
  selector exists and both the listener and `read_fd` are registered; no `_fail` is called
  inside the `try`; there is no undefined `_launcher_path()` — the relay path is
  `os.path.abspath(__file__)`; no `except OSError: pass` on the relay path (the HEAD
  `except OSError: pass` at `harness.py:1087-1090` remains only in `_exec_worker`'s
  non-notif code).
- `tests/test_p1c_process_isolation.py` syscall constants cover `x86_64` and `aarch64`; missing
  required headers fail with a dedicated environment error (not a skip).
- **HEAD anchor check (revision 7):** no operative section claims that `SeccompInstallError`,
  `_build_process_filter`, `install_process_filter`, `install_process_filter_notif`,
  `SECCOMP_SYSCALL`, `EXECVE_SYSCALL`, `CONFINE_FLAG`, `--pqr-confine` or `--pqr-resolved`
  exist at HEAD `4e6d37f`; all of them are proposed additions inside the generated
  `workdir/_pqr_launch.py` text (`_SECCOMP_SOURCE`). Every unmarked `harness.py:<line>` in
  §A–§F points to a HEAD line.

## G. Hidden-check changes, risks and open items

The four changes made around hidden acceptance failures are analysed in a separate table in
`examples/branch-audit-2026-12-24/P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md`. Conclusions are
unchanged from revision 2: the existing assertions in `tests/test_xmodule_integration.py`
(commit `2c4fb51`) and `tests/test_languages.py` (commit `76cd44c`) encode the untrusted-worker
trust boundary (`outcome == "inconclusive"`, `status == "needs-manual-review"`,
`observations_integrity == "untrusted-worker"`, `observations_verdict` preserved, `advisory is
True`, `evidence.assess(...)["verdict"]` unchanged) and are not weakened; they are consistent
with `pqreadiness/verification/evidence.py` and `pqreadiness/xmodule/integration.py` and should
be kept, not restored. The docstring/comment changes in `pqreadiness/xmodule/languages.py` and
`pqreadiness/harness.py` match the code and the `seenNames`/`unhashable` and untrusted-worker
contracts; no restore is proposed. No hidden-check file was edited in revision 3, revision 4
or revision 5.

### Hidden-check: verified on committed HEAD vs local diff

Committed HEAD is `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`. `2c4fb51`, `76cd44c`, `e470f59`,
`8d5dd00` and `196109c` are ancestors of HEAD (`git merge-base --is-ancestor <commit> HEAD`).
"Local diff" means the unstaged working tree against HEAD (`git diff HEAD -- <path>`).

| Item | File | Verified on committed HEAD | Verified only in the local diff |
|---|---|---|---|
| 1 | `pqreadiness/xmodule/languages.py` | The catchable-failure wording from `e470f59`: HEAD says Java/Kotlin emit the literal `unhashable` when a catchable digest operation fails and C/C++ also when hashing or buffer allocation fails. | The added docstring paragraph on `seenNames`, `duplicate-observation`, "a render failure or changed value cannot hide the duplicate", and typed `unhashable` in `observation_errors` (144 insertions / 19 deletions vs HEAD; exact diff in §Revision 8). This text exists only in the working tree. |
| 2 | `tests/test_xmodule_integration.py` | Only change is `2c4fb51`; assertions at HEAD: `outcome == "inconclusive"`, `status == "needs-manual-review"`, `observations_verdict == "reproduced"` / `"not-reproduced"` preserved, `advisory is True`. | None: `git diff HEAD -- tests/test_xmodule_integration.py` is empty. |
| 3 | `pqreadiness/harness.py` | `OBSERVATIONS_INTEGRITY = "untrusted-worker"` (`harness.py:72`), and the `finish_evidence` / `_parse_payload` / `_execute_probe` "untrusted testimony/data" wording from `76cd44c` and `2c4fb51`; filter/limit comments from `8d5dd00` and `e470f59`. | Nothing from the hidden-check items. The local diff (195 insertions / 71 deletions) is the P1-C relay/`--pqr-confine`/process-filter work; `git diff HEAD -- pqreadiness/harness.py` changes no `untrusted-worker` docstring. The separate hidden-check table says "and working tree" for `harness.py`; that part is not supported by the diff — item 3 is HEAD-verified only. |
| 4 | `tests/test_languages.py` | Assertion changes from `76cd44c` plus the `advisory_outcome` helper from `196109c`. At HEAD: `test_generated_probe_runs_inside_real_sandbox` asserts `outcome == "inconclusive"`, `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `advisory is True`, protocol `pqreadiness-probe/2`, verdict `violation`; `test_changing_value_is_not_reproduced_inside_real_sandbox` asserts `outcome == "inconclusive"`, `status == "needs-manual-review"`, `advisory is True`, verdict `holds`. | 451 insertions, 0 deletions vs HEAD: new tests only (typed observation errors, `duplicate-observation`, `unhashable`); no existing assertion is removed or changed in the working tree. |

Not verified in revision 3:

- The hidden acceptance checker is not in the repository, so "the hidden check passes" cannot
  be confirmed here; the findings above are code/text consistency findings against HEAD and the
  local diff.
- No pytest run, no `scripts/check_reports.py` run and no report regeneration were done in
  revision 3 (this pass edits only this report). Counts quoted elsewhere (`tests/
  test_p1c_process_isolation.py` 25 passed via stub fallback; `PQR_REQUIRE_BWRAP=1` fails
  closed; 93 stale-report divergences) come from earlier audits and were not re-run. The local
  diff is reviewed, not test-run, in this revision.

Not verified in revision 4:

- No code, test, assertion or artifact was changed in revision 4, so no pytest, `compileall`
  or `scripts/check_reports.py` run was repeated for this report edit. The report's proposed
  pseudocode is design text, not executable code; only the report file was edited.
- The **mandatory real-bwrap PID-namespace identity gate** (§B.3, §B.4, §E, §F) could not run
  here: this container has no real `bwrap` and no PID/user namespaces (`unshare` returns
  `Operation not permitted`). `pid_vnr`/`task_pid_vnr`/`task_tgid_vnr` semantics are taken from
  the kernel sources cited below and the measured non-PID-namespace handshake in §B.2; the
  same-namespace equality of `Popen.pid`, `SCM_CREDENTIALS.pid` and `seccomp_notif.pid` inside
  bwrap `--unshare-pid` is derived, not observed. It is a gate, not a passed check; P1-C stays
  **PARTIALLY VERIFIED** until the real-bwrap CI job asserts it.
- `seccomp_notif.pid` (TID) was not observed on this kernel (`NEW_LISTENER` unavailable,
  `4.19.0-gvisor`); the TID/TGID distinction is from `kernel/seccomp.c` (`task_pid_vnr`) and
  `net/core/scm.c` (`task_tgid_vnr`), plus `seccomp_unotify(2)`. The pseudocode requires the
  `threading.get_native_id() == getpid()` / `Threads: 1` assertions so the design fails
  closed if that invariant is violated.

Risks and open limitations:

- This container is `4.19.0-gvisor`: `SECCOMP_FILTER_FLAG_NEW_LISTENER` is not available
  (old kernel / gVisor), so Option 1 and the `CONTINUE` behaviour cannot be exercised here.
  CI needs a kernel >= 5.5 or a verified backport; use a feature probe, not `uname` alone.
- `bwrap` is not installed and user namespaces are blocked here (`unshare -Ur` returns
  `Operation not permitted`, `Seccomp: 2`); only stub-bwrap paths run. Real-bwrap isolation
  claims remain unverified here; `PQR_REQUIRE_BWRAP=1` fails closed. A separate CI job (E) is
  required to verify actual isolation.
- New in revision 3: `SO_PASSCRED`/`SCM_CREDENTIALS` behaviour is measured on this container
  (`Linux 4.19.0-gvisor`, relay and worker in the same PID namespace). The bwrap PID-namespace
  layout (relay and worker both inside `--unshare-pid`, the relay running under bwrap's PID-1
  monitor) and the `pid_vnr` translation are derived from `pqreadiness/harness.py:874`,
  bubblewrap and kernel sources, not live-tested here: `unshare --pid --fork` and
  `unshare --user --map-root-user` both return `Operation not permitted`. The real-bwrap CI
  job must confirm `SCM_CREDENTIALS.pid == process.pid` inside the namespace.
- New in revision 4 (carried into revision 5, open, mandatory): the real-bwrap identity gate
  in §E must pass in CI before P1-C can move past PARTIALLY VERIFIED. It must fail, never
  skip, when real bwrap or PID namespaces are unavailable. The worker still calls `os.execvp`
  at HEAD (`pqreadiness/harness.py:1208-1211`); revision 5 replaces that with relay-side
  resolution (§B.8) plus one `os.execv(resolved_exec, original_argv)` (§B.6.1), no `PATH`
  search. This is a code change for the implementation pass, not applied here.
- New in revision 5 (measured, not yet implemented): on the pinned `.venv` Python 3.11.2,
  `hasattr(os, "gettid")` is `False`; `socketpair()` followed by `os.pipe()` yields parent fds
  3,4 and pipe fds 5,6, so the worker's socketpair end is normally fd 4 and
  `os.dup2(4, 4, inheritable=False)` raises `OSError(EINVAL)` (CPython uses `dup3`). The design
  uses `os.set_inheritable(4, False)` for `hs == 4` and `threading.get_native_id()` instead of
  `os.gettid()`. Both changes are design-only here; the unit and real-bwrap tests in §F must
  prove them after implementation.
- New in revision 5 (open): the `real-bwrap-isolation` job assumes a pinned `ubuntu-24.04`
  runner with working unprivileged user namespaces. This container cannot confirm that image
  allows `unshare -Ur` or bwrap `--unshare-pid`; the job fails if preflight fails, and
  maintainers must choose a runner/image that passes. `aarch64` coverage for
  `threading.get_native_id()` and the syscall table must come from an aarch64 runner or an
  explicit feature gate; it is not verified here.
- New in revision 5 (open): path resolution trusts the read-only bind manifest and the
  interval between relay resolution and worker `execv`. Concurrent host-side mutation of a
  workdir file is outside the threat model; if the workdir is ever writable by another
  untrusted process at the same time, the worker's realpath/stat re-check narrows but does
  not eliminate this race. The review should confirm this scope is acceptable.
- New in revision 5 (open): rejecting `/usr/bin/env` shebangs and shell wrappers is a behavior
  change for any future generated command that used one. The current eight run commands
  (§B.8.5) do not; a future language driver must emit a direct command or add an explicit
  allow decision. The policy intentionally has no `sh -c` escape hatch in confined run mode.

### Revision 5 acceptance criteria per blocker (all must pass; no skip/n-a escape)

| Blocker | Acceptance criteria |
|---|---|
| 1. `dup2(hs, 4)` with `hs == 4` | Unit test proves `hs == 4` uses `set_inheritable`/CLOEXEC and never calls `dup2(4,4)`; real-bwrap `test_real_bwrap_worker_handshake_and_fd_layout` passes with the measured fd layout; no `EINVAL` in worker; worker fails closed for bad `hs`. |
| 2. `os.gettid()` absent | Static check finds no `os.gettid` on confined path and requires `threading.get_native_id`; unit tests cover `get_native_id() == getpid()` and `/proc/self/status` `Threads: 1`; real-bwrap identity gate passes on x86_64 and aarch64 (or fails closed on an explicitly gated unsupported machine); main-thread native TID equals `os.getpid()` in CI on both architectures. |
| 3. Path resolution | Unit/adversarial tests cover absolute, relative (`./probe`) and bare (`java`, `node`, `mono`) names; original `argv[0]` preserved; user/command `PATH` ignored; workdir/tmp bare lookups rejected; symlink escapes and non-executables rejected; `/usr/bin/env` shebang and shell/`sh -c` wrappers rejected; resolution failure spawns no worker. Real-bwrap `test_real_bwrap_existing_generated_run_commands` runs all eight current commands successfully with normal exec not broken; resolution rejects wrappers/shebangs. Static check finds no `execvp`/`execvpe`/`which`/shell on the confined path. |
| 4. Relay state machine | Unit tests cover every row of the §B.6.3 outcome matrix and both transition tables; exactly one `CONTINUE` ever; `CONTINUE_IN_FLIGHT` set before send; second exec denied for main TID and all pthread TIDs (`EPERM`); handshake/READY guarantees hold (worker never execs before `READY`); listener is `FD_CLOEXEC`, closed in `finally`, and relay death yields `ENOSYS`/no second exec; unsupported kernels (`ENOSYS`/`EINVAL` on `NEW_LISTENER` or `CONTINUE`, missing arch) fail closed before target runs with `seccomp-user-notif-unsupported`. |
| 5. Real-bwrap CI | `real-bwrap-isolation` job exists as a separate job with explicit preflight (`unshare -Ur true`, bwrap PID namespace probe, `harness.available()`, toolchains, real `NEW_LISTENER`+`CONTINUE` feature test, `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)`, `pidfd_open`/`pidfd_getfd` 434/438 syscall probes); `PQR_REQUIRE_BWRAP=1`; unavailability fails the job (no skip/`continue-on-error`); JUnit verifier requires all 15 mandatory names, zero skip/xfail/failure/error, nonzero count; artifact uploaded. |

Acceptance is per blocker and cumulative: a green subset does not close P1-C. The
implementation PR must include the §F tests and a green `real-bwrap-isolation` run before
P1-C can move past PARTIALLY VERIFIED.
- `readlink /proc/self/fd/N == "anon_inode:[seccomp notify]"` is an optional relay check and
  could not be observed here because `NEW_LISTENER` is unavailable.
- The worker-side `SO_PEERCRED.pid == os.getppid()` check assumes the relay creates the
  socketpair and is the worker's parent. Any refactor that moves socketpair creation must drop
  or re-derive it; message authentication does not depend on it.
- Option 1 depends on the single-thread/non-dumpable assumptions at listener install (B.1) and
  on no target-controlled allow decisions (B.3/B.4). If a future change runs any user code or
  creates a thread before install, the architecture must be reconsidered; the runtime
  `Threads: 1` check is mandatory.
- `--unshare-user` and any `RLIMIT_NPROC` change are not applied and need separate approval;
  current probe `64`/program `1024`/`128` limits are unchanged and EAGAIN remains an
  environment failure with a generic message until classification is approved.
- Build phase intentionally has no seccomp process filter (`harness.py:1459-1463`); the
  second-execve boundary fix covers only the run phase. A separate audit should decide build
  phase containment; do not conflate it with this fix.
- No adversarial test, assertion, existing test or production file was changed in revision 3,
  revision 4 or revision 5; the working tree already carried the P1-C work listed in the
  local diff above, untouched by this pass. No commit, push, PR, merge, rebase or cherry-pick
  was made in this pass. Revision 5 edited only this report; §H is a read-only incident
  investigation and nothing was restored or deleted.

Not verified in revision 5:

- No production implementation, code, test, assertion, workflow or artifact was changed, so no
  pytest, `compileall`, `scripts/check_reports.py` or CI run was performed for this revision.
  The pseudocode in §B.6 and §B.8 is design text, not executable code; only this report file
  was edited.
- No real `bwrap`, unprivileged user namespace or `SECCOMP_FILTER_FLAG_NEW_LISTENER` exists on
  this computer (`4.19.0-gvisor`; `unshare -Ur` returns `Operation not permitted`), so the
  real-bwrap tests, the feature probe and the aarch64 coverage are design-only here. They
  remain mandatory before implementation is accepted.
- The five blocker fixes are design decisions and acceptance criteria; they are not claimed
  as implemented or passing until the §F tests run on a real-bwrap host.

### Revision 6: blocker resolution (review of revision 5)

Design-only revision: only this file was edited. Line numbers are in this file at revision 6;
source line numbers are in `pqreadiness/harness.py` at HEAD `4e6d37f`.

> **Historical (revision 6), superseded by revision 7 where they differ.** Several revision-6
> prose/source references below use the unstaged working-tree line numbers and repeat the
> false claim that `SeccompInstallError` exists at `harness.py:110` (it does not exist at HEAD
> `4e6d37f`). The operative revision-7 statements are in `### Revision 7: blocker resolution
> (review of revision 6)`, `### Revision 7 self-review` and `### Revision 7 error-path and
> FD-cleanup check` below. Revision-6 in-file line numbers refer to the revision-6 file.

| # | Blocker from the review of revision 5 | What was wrong in revision 5 | Revision-6 fix (sections and lines) | Acceptance test |
|---|---|---|---|---|
| 1 | SCM_RIGHTS cleanup order | `_recv_listener_fd` checked `data == b""` and `msg_flags` before collecting fds, so `data == b""` + `SCM_RIGHTS` and `MSG_CTRUNC` + delivered fd raised before collection and leaked the fd; the docstring claimed every received fd is closed on failure. | §B.2 step 5 (lines 276-312): collect every complete fd from every `SCM_RIGHTS` record (including truncated and partially malformed records) before any validation, all checks inside `try ... finally` closing every collected fd. §B.4 rows (lines 662-664): measured cases. §B.6.2 `_collect_handshake_anc` (lines 1136-1163, never raises) and `_recv_listener_fd` (lines 1165-1248, `fds.extend` before first check, `fds.pop()` only on success). | §F.1 item 3 (lines 2225-2244): `test_handshake_zero_length_data_with_rights_closes_fd`, `test_handshake_ctrunc_closes_delivered_fds`, `test_handshake_ctrunc_zero_fds_rejected`, `test_handshake_unexpected_flags_close_fd`, `test_handshake_malformed_rights_closes_all_fds`, `test_handshake_every_raise_path_closes_collected_fds`; `/proc/self/fd` count before == after; order asserted by a fake socket. §F.3 static check (lines 2412-2415). |
| 2 | Low-level ABI incomplete; `ID_VALID` wrong; symbols missing | Revision 5 had no ctypes structures, `_IOC` derivation, size checks, `EXECVE_SYSCALL`/`AUDIT_ARCH`, full `install_process_filter_notif()` listing or `_parse_notif`; `SECCOMP_IOCTL_NOTIF_ID_VALID` had the wrong direction; `EPERM` was negative and negated again in `_notif_send`. | §B.6.0 (lines 767-919): `_SockFilter`/`_SockFprog`/`_SeccompData`/`_SeccompNotif`/`_SeccompNotifResp`/`_SeccompNotifSizes`, `_ioc()` constants (`NOTIF_RECV 0xC0502100`, `NOTIF_SEND 0xC0182101`, `NOTIF_ID_VALID 0x40082102` = `_IOW('!', 2, __u64)`), `EXECVE_SYSCALL` 59/221, `AUDIT_ARCH` 0xC000003E/0xC00000B7, BPF/return constants, positive `errno` constants, `_assert_notif_abi(machine)` with `sizeof`/offset checks plus kernel `SECCOMP_GET_NOTIF_SIZES` (`(80, 24, 64)`). §B.6.1 `install_process_filter_notif()` (lines 1057-1101; worker call with `try/except SeccompInstallError: _fail` at lines 982-985, call at line 983). §B.6.3 `_parse_notif` (lines 1254-1258) and `_notif_send(error=-EPERM)` packing `-1`. | §F.1 item 8 (lines 2272-2297): `test_notif_abi_constants_and_struct_sizes`, `test_notif_abi_mismatch_raises_unsupported` (size/offset/ioctl, and `SECCOMP_GET_NOTIF_SIZES` failure or mismatch), negative-errno packing, builder `execve` rule; §F.2 item 1 (lines 2311-2317) requires `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)` on the real kernel. |
| 3 | `BLOCKED` list wrong; non-relaxation not proven | Revision 5 said target cannot call `seccomp`/`pidfd_getfd` because they are in `BLOCKED`; at HEAD `4e6d37f` `BLOCKED` (`harness.py:95-98`) holds only kill/ptrace/signal/process_vm/pidfd_send_signal syscalls. | §B.4 row (line 676) and new §B.4.1 (lines 685-745): fact-check table of `BLOCKED` at `harness.py:95-98`; four-point proof that a second filter cannot relax `USER_NOTIF` (lowest action wins: `USER_NOTIF 0x7fc00000 < ALLOW 0x7fff0000`; filters are irreversible; listener-less `USER_NOTIF` returns `ENOSYS`; a second `NEW_LISTENER` returns `EBUSY`; newest-wins note triggers re-review); `/proc/<relay>/fd` and `pidfd_getfd` denial by same uid + `PR_SET_DUMPABLE 0` + `CapEff` without `CAP_SYS_PTRACE`. No syscall is added to `BLOCKED` in revision 6. | §F.2 item 8 (lines 2334-2346): `test_real_bwrap_self_seccomp_cannot_relax_notification` cases (a)-(d) in an own confined target (`ALLOW` loses, `SECCOMP_RET_ERRNO`+`ENOSYS` denied, listener-less `USER_NOTIF` → `ENOSYS`, second `NEW_LISTENER` → `EBUSY`); §F.2 item 14 (lines 2364-2377). |
| 4 | Real-bwrap tests missing for `/proc/<relay>/fd`, `pidfd_getfd`, `CAP_SYS_PTRACE`/dumpable | Revision 5 had no real-bwrap test for `pidfd_open`+`pidfd_getfd`, `/proc/<relay>/fd`, `CAP_SYS_PTRACE` or `PR_SET_DUMPABLE`; the `MANDATORY` set had 13 names. | §B.4.1 (lines 685-745) states the dumpability/capability premises. §F.1 item 9 (lines 2298-2305): `_harden()` sets `PR_SET_DUMPABLE 0` and runs before worker spawn. §E preflight (lines 2022-2069): probes `pidfd_open`/`pidfd_getfd` 434/438 and `SECCOMP_GET_NOTIF_SIZES`; `MANDATORY` set and text list in §E (lines 2091-2163) now 15 names. | §F.2 item 14 `test_real_bwrap_target_cannot_open_relay_proc_fds` (lines 2364-2377): same uid, `NoNewPrivs: 1`, `Seccomp: 2`, `CapEff & (1<<19) == 0`, `EACCES` for `/proc/<relay>/fd/*` n=3..64, `/proc/<relay>/mem`, `/proc/<relay>/environ`, positive control own `/proc/self/fd`, no listener fd. §F.2 item 15 `test_real_bwrap_target_pidfd_getfd_denied` (lines 2378-2388): own pidfd+fd via 438 returns fd ≥ 0, relay `pidfd_open` succeeds, `pidfd_getfd(pidfd, n, 0)` for n=3..64 returns `EPERM` (never `ENOSYS`). |
| 5 | Worker revalidation after `READY` before `execv` | Revision 5 validated the executable only before filter install; §B.8 requires revalidation immediately before `execv` after the handshake. | §B.6.1 worker listing (lines 1007-1022): after `_recv_ready` and `_check_single_thread("before exec")`, checks `isinstance`/`isabs`/NUL/`os.path.realpath(resolved_exec) == resolved_exec`, `os.stat` regular file, `os.access(resolved_exec, os.X_OK)`, and fails with `confined exec: resolved executable changed...` before `os.execv(resolved_exec, argv)`; aligned with §B.8 (lines 1616-1806). | §F.1 item 2 (lines 2214-2224): `test_worker_revalidates_executable_after_ready_before_exec` — replacing `resolved_exec` after `_recv_ready` with a symlink, directory, non-executable or missing path fails closed with `resolved executable changed` and never calls `os.execv`/`os.execvp`; §F.1 item 9 and §F.3 (lines 2423-2425) assert the order. |

### Revision 6 acceptance criteria per blocker

All five must pass on the implementation PR and in the `real-bwrap-isolation` job; a subset
does not close P1-C.

1. **SCM_RIGHTS:** every §F.1 item 3 test passes; no fd leak (`/proc/self/fd` count equal
   before and after) for `data == b""` + `SCM_RIGHTS`, `MSG_CTRUNC` with 1 delivered fd,
   `MSG_CTRUNC` with 0 fds, unexpected flags, malformed `SCM_RIGHTS`, and every raise path;
   `_collect_handshake_anc` raises nothing; collection precedes the first check.
2. **ABI:** struct sizes 8/16/64/80/24/6 and offsets from §B.6.0 match on the build host;
   `SECCOMP_IOCTL_NOTIF_ID_VALID == 0x40082102`; `EPERM` positive and
   `struct.pack("Qqii", id, val, -EPERM, 0)` yields `error == -1`;
   `_assert_notif_abi(machine)` calls `SECCOMP_GET_NOTIF_SIZES` with `flags == 0` and accepts
   only `(80, 24, 64)`; any failure or mismatch raises `SeccompInstallError` prefixed
   `seccomp-user-notif-unsupported:` before `NEW_LISTENER`; the listing defines every symbol
   it uses and `install_process_filter_notif()` never returns `-1`; the real
   `NEW_LISTENER`+`CONTINUE` probe (F.2 item 1) passes.
3. **`BLOCKED`/non-relaxation:** the §B.4.1 fact-check table matches `harness.py:95-98`;
   `test_real_bwrap_self_seccomp_cannot_relax_notification` cases (a)-(d) all pass, with
   `EBUSY` for case (d); `BLOCKED` is unchanged (no 434/438 added).
4. **`/proc` and `pidfd_getfd`:** preflight proves `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)`,
   `os.pidfd_open` exists and syscall 438 is wired; tests 14 and 15 pass (same uid,
   `CapEff & (1<<19) == 0`, `PR_SET_DUMPABLE 0` via F.1 item 9, `EACCES` on all relay
   `/proc/<relay>/fd/<n>` and `/proc/<relay>/mem|environ`, `pidfd_getfd` `EPERM`); JUnit XML
   contains all 15 mandatory names with zero skip/xfail/failure/error.
5. **Revalidation:** `test_worker_revalidates_executable_after_ready_before_exec` passes for
   all four mutations, with `os.execv` never called; static check confirms the order
   `_recv_ready` → revalidation → `os.execv`; §B.8 contract unchanged.

### Revision 6 self-review

> **Historical (revision 6); superseded by `### Revision 7 self-review`.** The statements below
> that `SeccompInstallError` exists at `harness.py:110` and the working-tree line numbers
> (`113-190`, `192-231`, `862-879`, `95-98`, `1179-1185`) are false at HEAD `4e6d37f`: none of
> `SeccompInstallError`, `_build_process_filter`, `install_process_filter` exists there, and
> the real HEAD lines are `_install_child_filter` `harness.py:805-855`, `BLOCKED` `786-789`,
> bwrap argv `715-724`/`1332-1340`, `_harden` body `1073-1079` (call `1104`).

- All fenced `python` blocks in this file were parsed with Python 3.11 `ast.parse`: 0 syntax
  errors, all fences balanced. Undefined-name scan over the §B.6 blocks found only names that
  are defined in §B.6.0 or in non-`python` prose/proposed imports (`HANDSHAKE_TIMEOUT`,
  `IOCTL_RETRY_LIMIT`, `STATE_*`, harness globals, `_apply_limits`, `_harden`, `_fail`);
  every ABI symbol used by the listings (`_SECCOMP_*`, `SECCOMP_*`, `_Seccomp*`, `_ioc`,
  `AUDIT_ARCH`, `EXECVE_SYSCALL`, `PR_*`, `BPF_*`) has a definition in §B.6.0.
- The 15 `MANDATORY` names are identical in the §E inline set, the §E text list and §F.2
  items 1-15; the top "Revision 6 changes" summary matches this table.
- Inconsistencies found and fixed while writing revision 6: `_assert_notif_abi()` took no
  `machine` after the kernel-size query was added (call site and text now pass `machine`);
  §B.4.1 cited a non-existent `test_real_bwrap_second_listener_filter_rejected_ebusy` (now
  `test_real_bwrap_self_seccomp_cannot_relax_notification`, §F.2 item 8(d));
  `SeccompInstallError` already exists at `harness.py:110` as an `OSError`, so §B.6.0 reuses
  it instead of redefining it; `os` was missing from the §B.6.0 import line; the preflight
  `pidfd_getfd` probe required `EBADF`, but this computer's `4.19.0-gvisor` answers `EPERM`
  for syscall 438 and `EINVAL` for `SECCOMP_GET_NOTIF_SIZES` (now the preflight rejects only
  `ENOSYS`/`EINVAL` and leaves the real check to the in-sandbox positive control, while
  `SECCOMP_GET_NOTIF_SIZES` must succeed in the real-bwrap preflight).
- Deliberately unchanged: bwrap flags (`harness.py:862-879`, no `--unshare-user`, no
  `--cap-add`), `BLOCKED` (`harness.py:95-98`), `_harden()` (`harness.py:1179-1185`),
  `SECCOMP_RET_ERRNO|EPERM` (`0x00050001`) in the existing deny filter, and §B.8 path
  policy. `_recv_ready` keeps its zero-cmsg-space `recvmsg(16, 0)`: the kernel discards
  carried fds for lack of space and sets `MSG_CTRUNC`, which the worker rejects.

### Not verified in revision 6 and open assumptions

> **Historical (revision 6); the current unverified list is `### Not verified in revision 7 and
> remaining kernel/bwrap assumptions`.** `harness.py:862-879` below is a working-tree line; the
> HEAD line for the unchanged bwrap invocation is `harness.py:715-724` / `1332-1340`.

- Design-only: no production code, test, assertion, workflow, `pqreadiness-out/` artifact or
  Git state was changed; no pytest, `compileall`, `scripts/check_reports.py` or CI run was
  performed for this revision. The only executed checks were read-only on this computer:
  `ast.parse` over the report's python blocks, grep-based line/symbol checks, and two
  `ctypes` syscall shape probes (`seccomp(317, 3, 0, &sizes)` → `-1 EINVAL`; syscall 438
  with pidfd `-1` → `-1 EPERM` on `4.19.0-gvisor`).
- No real bwrap, unprivileged user namespace or `NEW_LISTENER` exists here (`unshare -Ur`
  returns `Operation not permitted`), so `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)`, the
  `EBUSY` second-listener result, `CapEff & (1<<19) == 0`, `PR_SET_DUMPABLE 0` `EACCES`,
  real `pidfd_getfd(relay_pidfd, n, 0) == EPERM`, and aarch64 are design/test expectations,
  not live results. They are mandatory before P1-C leaves PARTIALLY VERIFIED.
- Assumptions: the bwrap invocation stays as at `harness.py:862-879` (no `--unshare-user`,
  no `--cap-add`); the relay calls `_harden()` before spawning the worker (true at HEAD);
  the CI runner kernel is Linux ≥ 5.6 with `pidfd_getfd` and `SECCOMP_GET_NOTIF_SIZES`
  available inside an outer seccomp profile that allows them (an outer filter returning
  `EPERM` for 438 fails the §F.2 item 15 positive control and the job).
- A future kernel that allows multiple `USER_NOTIF` listener filters would invalidate the
  `EBUSY` argument (case (d) would fail); the design must then be re-reviewed before
  confinement is enabled on that kernel.

### Sections changed in revision 6

Header/status and "Revision 6 changes" (lines 1-60); §B.2 step 5 (lines 276-312); §B.4
rows (lines 662-664, 676) and new §B.4.1 (lines 685-745); §B.6 intro and new §B.6.0
(lines 756-919); §B.6.1 worker revalidation and full `install_process_filter_notif()`
listing (lines 921-1101); §B.6.2 (lines 1103-1248); §B.6.3 `_parse_notif` and notes (lines 1250-1338);
§E preflight and `MANDATORY` set/list (lines 2022-2163); §F.1 items 2, 3, 8, 9 (lines
2214-2305); §F.2 intro and items 1, 8, 14, 15 (lines 2306-2388); §F.3 (lines 2389-2428);
§G (this section and revision 5 row 5 corrected to 15 names, line 2542 area). §A, §B.1,
§B.3, §B.5, §B.7, §B.8, §C, §D, §H and the existing hidden-check table are unchanged.

Sources used for the facts above:

- seccomp(2): https://man7.org/linux/man-pages/man2/seccomp.2.html
- seccomp_unotify(2): https://man7.org/linux/man-pages/man2/seccomp_unotify.2.html
- `SECCOMP_USER_NOTIF_FLAG_CONTINUE` since Linux 5.5: https://github.com/nestybox/sysbox/issues/174
- bubblewrap default user namespace issue: https://github.com/containers/bubblewrap/issues/141
- Linux ucounts commit 21d1c5e386bc751f1953b371d72cd5b7d9c9e270:
  https://upd.dev/torvalds/linux/commit/21d1c5e386bc751f1953b371d72cd5b7d9c9e270.diff
- unix(7) (`SO_PASSCRED`, `SO_PEERCRED`, `SCM_CREDENTIALS`):
  https://man7.org/linux/man-pages/man7/unix.7.html
- recvmsg(2) (`MSG_CMSG_CLOEXEC`, `MSG_CTRUNC`):
  https://man7.org/linux/man-pages/man3/recvmsg.3.html
- Linux `scm_check_creds`, `scm_set_cred`, `__scm_send` (master and v4.19):
  https://github.com/torvalds/linux/blob/master/net/core/scm.c ,
  https://github.com/torvalds/linux/blob/v4.19/net/core/scm.c ,
  https://github.com/torvalds/linux/blob/v4.19/include/net/scm.h
- Linux AF_UNIX socketpair credentials (master and v4.19):
  https://github.com/torvalds/linux/blob/master/net/unix/af_unix.c ,
  https://github.com/torvalds/linux/blob/v4.19/net/unix/af_unix.c
- Linux seccomp listener fd: `anon_inode_getfile("seccomp notify", …)` and
  `get_unused_fd_flags(O_CLOEXEC)`: https://github.com/torvalds/linux/blob/master/kernel/seccomp.c
- bubblewrap `--unshare-pid` layout (PID-1 monitor forks the sandbox init):
  https://github.com/containers/bubblewrap/blob/main/bubblewrap.c
- Linux `seccomp_notify_recv`: `unotif.pid = task_pid_vnr(knotif->task)` (notification `pid`
  is the triggering thread's TID): https://github.com/torvalds/linux/blob/master/kernel/seccomp.c
- Linux `net/core/scm.c` (`task_tgid_vnr(current)` for `SCM_CREDENTIALS.pid`):
  https://github.com/torvalds/linux/blob/master/net/core/scm.c
- seccomp(2) filter inheritance by `clone(2)`/threads:
  https://man7.org/linux/man-pages/man2/seccomp.2.html

### Revision 7: blocker resolution (review of revision 6)

Design-only revision: only this file was edited. Every source line number below is in
`pqreadiness/harness.py` at HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (extracted with
`git show HEAD:pqreadiness/harness.py`, 1496 lines, sha256 `864dfff5…`). The audit baseline
paragraph at the top records which names exist at HEAD and which are proposed additions in
`_SECCOMP_SOURCE`.

| # | Blocker from the review of revision 6 | What was wrong in revision 6 | Revision-7 fix (section:lines) | Acceptance test |
|---|---|---|---|---|
| 1 | Pseudocode uses non-existent functions and misdescribes the harness architecture | Revision 6 claimed to reuse `_build_process_filter`, `install_process_filter`, `SeccompInstallError`, `_apply_limits`, `_harden`, `_fail` as module-level functions; at HEAD `4e6d37f` none of `SeccompInstallError`, `_build_process_filter`, `install_process_filter`, `install_process_filter_notif` exist, `_install_child_filter` is nested inside the `_SUPERVISOR` source string (`harness.py:778-1002`, function at `805-855`, used as `preexec_fn` at `967`), and `_apply_limits`/`_harden`/`_fail` are inside `_LAUNCHER` (`harness.py:1005-1168`, at `1020`, `1073`, `1066`). | §A:179-230 re-anchored to HEAD; §B.6 intro 882-912 (where each name lives: `_SECCOMP_SOURCE` composed by `_launcher_source()` into the generated `workdir/_pqr_launch.py` written at `harness.py:685` and `1284`; relay = `_pqr_launch.py --pqr-relay --pqr-confine`, worker = its `--pqr-exec` child); §B.6.0 placement table 914-957 (HEAD existence column, proposed definition site, how both processes get it); full `_build_process_filter(machine, deny_exec=False, notif_exec=False)` listing 1248-1338 with rule-by-rule comparison against HEAD `_install_child_filter` (default `ALLOW`, `execve` allowed, `clone3` not listed at HEAD); `install_process_filter_notif()` listing 1362-1399 defined in `_SECCOMP_SOURCE`, never "next to" a HEAD `install_process_filter`. | §F.3 static check lines 2925-2930: no operative section claims a HEAD definition for the proposed names; test imports obtain `SeccompInstallError` by `exec`ing `_SECCOMP_SOURCE` text, never `from harness import SeccompInstallError` (stated in §B.6.0 row 2). |
| 2 | Relay loop: payload EOF can bypass the initial-state check | Revision 6 processed payload EOF before checking whether the worker had exited before the successful `CONTINUE`, so an EOF could look like a normal exit from `INITIAL_EXEC_PENDING`. | §B.3 loop-exit invariant paragraph 690-696 (state checked before EOF; any exit before `CONTINUE` is `ABORTED`, empty/complete payload cannot hide missing initial exec); §B.6.4 `_relay_notif` 1701-1856, state-before-EOF block at 1798-1810: `exited_state` recorded before setting `ABORTED`, state checked before treating EOF as normal, `break` reachable only in `STATE_DENY` after successful `CONTINUE`. | §F.1 item 5 lines 2673-2695: `test_relay_aborts_on_payload_eof_before_first_notification`, `test_relay_worker_exit_before_continue_is_aborted_despite_eof`, `test_relay_empty_or_partial_payload_cannot_hide_missing_initial_exec`, `test_relay_normal_exit_requires_deny_all_after_continue`. |
| 3 | Not every relay setup error is under cleanup | Revision 6 had separate cleanup branches and could leave fds open or skip reaping when `socketpair`, `setsockopt`, `pipe`, `Popen`, handshake, `READY`, selector creation or `register` raised; `READY` could be sent before the selector was ready; `_launcher_path()` was undefined. | §B.6.2 `_kill_child` 1430-1451 (never raises: `None`, terminate/wait/kill/reap), `_recv_listener_fd` 1487-1549 (ancillary errors → `_NotifAbort`); §B.6.4 `_close_fd` 1693-1699, `_relay_notif` 1701-1856: one outer `try/except/finally` covering everything after the first fd, selector created and listener + `read_fd` registered before `READY`, `os.path.abspath(__file__)` instead of `_launcher_path()`, no `_fail` inside the `try`, `finally` closes selector/listener/read fd/all fds and calls `_kill_child(process)`, `_fail` only after `finally`; handler (`_handle_notification`, 1858-1911) never kills. | §F.1 item 11 lines 2757-2776: `test_relay_setup_error_closes_all_fds_and_reaps_worker` (parametrized over the nine setup points), `test_relay_cleanup_runs_once_for_abort_oserror_and_baseexception`, `test_handle_notification_sets_aborted_before_best_effort_send_and_never_kills`; §F.3 static checks 2900-2930. |
| 4 | AArch64 acceptance criteria contradict each other | Revision 6 both listed aarch64 as supported (constants, §F.2 coverage) and said the x86_64 job is the acceptance gate; it did not state whether aarch64 must pass. | Policy stated once and reconciled: `NOTIF_MACHINES = ("x86_64",)` at §B.6.0 line 966, `_build_process_filter` (1248-1338) rejects `notif_exec=True` for any machine not in `NOTIF_MACHINES`; `install_process_filter_notif()` 1362-1399 has the same gate before `_assert_notif_abi` and raises `SeccompInstallError("seccomp-user-notif-unsupported: machine aarch64 not enabled (x86_64-only until the aarch64 acceptance run)")` before `SECCOMP_GET_NOTIF_SIZES`/`NEW_LISTENER`; §B.1, §B.3, §B.6.0, §B.6.1, §E preflight step 4 and "Platform coverage (revision 7 policy …)" 2601-2615, §F.1, §F.2 item 1 (2782-2786), §F.3 (2904-2909) all say x86_64-only, aarch64 explicitly unsupported and fail-closed until a separate future `real-bwrap-isolation-aarch64` acceptance run is recorded before adding `"aarch64"` to `NOTIF_MACHINES`. | §F.1 item 10 lines 2738-2756: `test_install_process_filter_notif_rejects_aarch64_before_new_listener`, `test_notif_machines_is_x86_64_only`; §E step 4 fails at preflight unless `platform.machine()` is in `NOTIF_MACHINES`. |
| 5 | `_parse_notif()` does not check reserved `req.flags` | Revision 6 accepted any `req.flags` value. | §B.6.3 `_parse_notif` 1590-1656: rejects `req.flags != 0` with `_NotifAbort` before any state change or `SEND`; §B.6.3 notes (1932-1938) record the requirement. | §F.1 item 10: `test_parse_notif_rejects_nonzero_flags_before_state_change`. |
| 6 | `ABORTED` was set on return from `_handle_notification()`, not before the best-effort `SEND` | Revision 6 set abort state after returning to the loop, leaving a window where the state was still `INITIAL_EXEC_PENDING` while the `SEND` ioctl ran. | §B.6.3 `_handle_notification` 1858-1911: sets `STATE_ABORTED` before the best-effort `SEND`, never kills/closes; kill/close only in `_relay_notif` 1701-1856; §B.6.4 transitions table and notes use "cleanup" not "kill" for handler actions. | §F.1 item 10: `test_handle_notification_sets_aborted_before_best_effort_send_and_never_kills`; §F.1 item 5 state-machine check. |
| 7 | Ancillary-data collection errors need explicit tests | Revision 6 listed handshake checks but not malformed ancillary records on the collection path. | §B.6.2 `_collect_handshake_anc` 1458-1485 and `_recv_listener_fd` 1487-1549 collect all fds from all `SCM_RIGHTS` records before validation and close them in `finally`; §B.4 rows 781-784. | §F.1 item 11: `test_recv_listener_fd_ancillary_errors_leave_fd_count_unchanged` (non-multiple-of-4 cdata, two `SCM_RIGHTS` records, `MSG_CTRUNC`, empty data with fd, malformed `SCM_CREDENTIALS`, unknown cmsg with fd; `/proc/self/fd` count unchanged). |
| 8 | Closing tables missing or anchored to the working tree | Revision 6 closed with self-review and assumptions that cited working-tree lines (`harness.py:110`, `1179-1185`, `862-879`, `95-98`) and did not have a blocker→solution→line→test table or a separate error-path/fd-cleanup check. | This section (table above), `### Revision 7 self-review` below (every function/variable against HEAD), `### Revision 7 error-path and FD-cleanup check` below, `### Not verified in revision 7 and remaining kernel/bwrap assumptions` below; revision-6 sections marked historical and superseded where they differ. | This section; no code test. |

### Revision 7 self-review (every function and variable against HEAD `4e6d37f`)

Verified by reading `git show HEAD:pqreadiness/harness.py` (no working-tree copy used for
existence or line numbers) and by grep over that file for every proposed name.

**What exists at HEAD (referenced by revision 7):**

| Symbol at HEAD | Exact lines | Kind at HEAD | Used by revision 7 as |
|---|---|---|---|
| `PREAMBLE` | `harness.py:86-194` | module string, prepended to `probe.py` at `683` | unchanged; installs no seccomp filter, no `no_new_privs` |
| `MAX_STDOUT_BYTES`, `OBSERVATIONS_INTEGRITY`, `RELAY_FLAG` | `harness.py:69`, `72`, `74` | module constants | `RELAY_FLAG = "--pqr-relay"` reused for the relay process |
| `_SUPERVISOR` source string | `harness.py:778-1002` | module string, written to `workdir/_pqr_supervisor.py` at `684` | unchanged; its `BLOCKED` (`786-789`), `ARCH` (`791`), `DENY`/`ALLOW` (`784-785`), `_install_child_filter` (`805-855`), `prctl(PR_SET_NO_NEW_PRIVS, …)` (`851`) and `prctl(PR_SET_SECCOMP, …)` (`853`) are the comparison baseline in §B.6.0 |
| `_install_child_filter` | `harness.py:805-855` (nested in `_SUPERVISOR`; used as `preexec_fn` at `967`) | function in the generated supervisor | compared rule by rule with proposed `_build_process_filter`; not modified by the design |
| `_LAUNCHER` source string | `harness.py:1005-1168` | module string, written to `workdir/_pqr_launcher.py` at `685` (probes) and `1284` (programs) | `_SECCOMP_SOURCE` and the new relay/worker code are added as text to the generated launcher; `_exec_worker` (`1081-1101`) and `_relay` (`1103-1153`) are the HEAD baselines being extended |
| `MAX_PAYLOAD`, `_limits`, `_apply_limits`, `_parse`, `_write_all`, `_fail`, `_harden`, `_exec_worker`, `_relay`, `main` (inside `_LAUNCHER`) | `harness.py:1008`, `1011`, `1020`, `1036`, `1057`, `1066`, `1073`, `1081`, `1103`, `1155` | functions in the generated launcher | `_exec_worker`'s `dup2(0, 3)` (`1083`) and `os.execvp` (`1097-1101`) reused by `_exec_worker_notif`; `_harden()` called at `1104` before worker spawn; `_fail` unchanged; `_exec_worker`'s `except OSError: pass` (`1087-1090`) stays only in the non-notif path |
| bwrap argv (probe / program) | `harness.py:715-724` / `1335-1340` (`--unshare-net --unshare-pid --unshare-ipc --unshare-uts` at `715` / `1332`) | inline list | unchanged: no `--unshare-user`, no `--cap-add` |
| `PQR_LIMIT_NPROC` values | probe `harness.py:700`; program `1299`, `1306`, passed at `1317`; default in `_limits()` at `1016` | env/constant | unchanged (§C) |
| `Popen(..., preexec_fn=...)` for the probe child | `harness.py:963-967` | function call | reused by `_relay_notif` for the worker without `preexec_fn` (the worker installs its own filter) |

**Names absent at HEAD (grep count 0 in `git show HEAD:pqreadiness/harness.py`) — all are
proposed additions inside `_SECCOMP_SOURCE` or `_LAUNCHER` text, composed into
`workdir/_pqr_launch.py`:**

| Proposed symbol | Where revision 7 defines it (section:line) | Runs in which process | Passed to that process by |
|---|---|---|---|
| `SeccompInstallError` | §B.6.0:965, inside `_SECCOMP_SOURCE` (one-line class, `pass`; raised with a message, caught by the worker and turned into `_fail(str(exc))`) | worker (and unit tests via `exec` of `_SECCOMP_SOURCE`) | module text substituted into `_pqr_launch.py` by `_launcher_source()` |
| `NOTIF_MACHINES = ("x86_64",)`, `DENY`, `ENOSYS_RET`, `ALLOW`, `AUDIT_ARCH`, `BLOCKED`, `PRLIMIT64`, `SECCOMP_SYSCALL`, `CLONE_SYSCALL`, `CLONE3_SYSCALL`, `EXECVE_SYSCALL`, `EXECVEAT_SYSCALL`, `FORK_SYSCALL`, `VFORK_SYSCALL`, `CLONE_THREAD`, `PRLIMIT_WRITE_RESOURCES`, `PR_SET_NO_NEW_PRIVS`, `SECCOMP_*` flags/returns, `EPERM`…`EBUSY`, `_ioc()`, structs `_SockFilter`/`_SockFprog`/`_SeccompData`/`_SeccompNotif`/`_SeccompNotifResp`/`_SeccompNotifSizes` | §B.6.0:966-1119, inside `_SECCOMP_SOURCE` | both relay and worker (`_pqr_launch.py`) | written into `_pqr_launch.py`, executed as `__main__` by the bwrap target |
| `_build_process_filter` | §B.6.0:1248-1338, inside `_SECCOMP_SOURCE` | worker (builds BPF program before `NEW_LISTENER`/`seccomp`) | same module text |
| `install_process_filter_notif()` | §B.6.0:1362-1399, inside `_SECCOMP_SOURCE` | worker | same module text |
| `_HandshakeError`, `_NotifAbort`, `_reject_duplicate_keys`, `_collect_handshake_anc`, `_recv_listener_fd` | §B.6.2:1424-1549, inside `_LAUNCHER` text | relay | `_pqr_launch.py --pqr-relay --pqr-confine` (argv set by the parent `_execute_program`; `CONFINE_FLAG`/`--pqr-confine` does not exist at HEAD) |
| `_parse_notif`, `_notif_send`, `_kernel_notif_sizes`, `_assert_notif_abi`, `_notif_*` ioctl constants, `STATE_*` | §B.6.3:1586-1656, inside `_LAUNCHER` text | relay | same |
| `_kill_child`; `_close_fd`, `_relay_notif` | §B.6.2:1430-1451; §B.6.4:1693-1699 and 1701-1856 | relay | same |
| `_handle_notification` | §B.6.3:1858-1911 | relay | same |
| `_check_single_thread`, `_exec_worker_notif`, `_recv_ready` | §B.6.1:1136-1415 (`1136`, `1141`, `1225`), inside `_LAUNCHER` text | worker (child `python -s -B <same _pqr_launch.py> --pqr-exec --pqr-confine --pqr-resolved <abs> <argv>`) | argv built by `_relay_notif`; `__file__` is the workdir copy; `--pqr-resolved` and `--pqr-confine` do not exist at HEAD |

Variables checked for consistency across all listings: state names (`STATE_INITIAL`,
`STATE_CONTINUE_IN_FLIGHT`, `STATE_DENY`, `STATE_ABORTED` — no other spelling in §B.6),
`MAX_PAYLOAD` (HEAD `harness.py:1008`, not redefined), `ready_sent`/`selector`/`listener_fd`/
`process`/`read_fd` (all initialized before the `try` or inside it and referenced only after
assignment), `exited_state` (saved before `STATE_ABORTED` is written), `machine`
(`NOTIF_MACHINES` tuple, not a bare string), `deny_exec`/`notif_exec` (keyword defaults
`False`). `_relay_notif` takes `(argv, resolved_exec, payload_limit)`; `_handle_notification`
takes `(listener_fd, state, expected_tid, machine)` and returns no process object.

### Revision 7 error-path and FD-cleanup check

| Error point | Where it can raise | What is cleaned up | Pinned by |
|---|---|---|---|
| `socket.socketpair(AF_UNIX, SOCK_SEQPACKET)` | before any other fd exists | nothing to close; exception propagates to `_fail` after outer `finally` | F.1 item 11 `test_relay_setup_error_closes_all_fds_and_reaps_worker` |
| `setsockopt(SO_PASSCRED)` / `os.pipe()` | after socketpair, before `Popen` | both socket fds and pipe fds in outer `finally` via `_close_fd` | same |
| `subprocess.Popen` of worker | after pipe/socketpair | all fds closed; `process is None`, `_kill_child(None)` is a no-op | same |
| handshake `_recv_listener_fd` fails (`_HandshakeError`, EOF, timeout, `MSG_CTRUNC`, bad creds, malformed rights) | after `Popen` | collected fds closed inside `_recv_listener_fd` `finally`; outer `finally` closes socket/pipe and `_kill_child(process)` terminates, waits, kills, reaps | F.1 items 3, 11; F.2 items 3-11 |
| writing `READY` fails | after listener received, before selector loop | listener fd and all others closed; worker killed/reaped | F.1 item 11 |
| selector creation or `register(listener)` / `register(read_fd)` fails | before `READY`, after listener | all fds closed; worker killed/reaped; worker never gets `READY` and exits/times out (cannot call `execv`) | F.1 item 11; F.1 item 2 (revalidation order) |
| `_parse_notif` rejects size/`nr`/`flags` | inside loop, before state change | no fd touched in handler; outer `finally` closes all, worker killed/reaped | F.1 items 5, 10 |
| wrong `pid`/`arch`, `ID_VALID == 0`, second notification in `CONTINUE_IN_FLIGHT` | inside `_handle_notification`, state set to `ABORTED` before best-effort `SEND` | handler closes nothing and sends no signal; outer `finally` cleans up | F.1 item 10 |
| `SEND` (`CONTINUE`/`DENY`) errors `ENOENT`/`EINPROGRESS`/`EINVAL`/`ENOSYS`/`EINTR`/other | in loop | mapped per §B.6.3 matrix; abort paths reach outer `finally` | F.1 item 5 |
| `RECV` `EINTR`/`ENOENT`/`EINVAL`/`EAGAIN`/other | in loop | `EINTR` bounded retry; others abort; outer `finally` | F.1 item 5 |
| worker exits before successful `CONTINUE` (with or without payload EOF) | loop state check before EOF | `STATE_ABORTED`, no normal exit; outer `finally` reaps | F.1 item 5 |
| oversized payload | payload read | abort; outer `finally` closes read fd and reaps | F.1 item 5 |
| `_NotifAbort`, `OSError`, `BaseException` from handlers | loop | one outer `finally` closes selector/listener/all fds, `_kill_child(process)`; `BaseException` re-raised after cleanup; `_fail` called only after `finally` | F.1 item 11 |
| worker side: `NEW_LISTENER`/filter install fails, handshake EOF, `READY` never arrives | worker startup | worker exits before `execv`; parent sees EOF and cleans up | F.1 item 2; F.2 item 1 |

Static checks (F.3, lines 2900-2930) assert: `_handle_notification` has no `os.kill`/`close`/
`terminate`/`kill`; `_kill_child` and `_close_fd` appear only in `_relay_notif`/`_recv_listener_fd`;
`_relay_notif` has one `try` with a `finally` and no `_fail` inside it; `READY` is written after
both `register` calls; `_launcher_path` does not appear; `req.flags != 0` check precedes any
state assignment in `_parse_notif`.

### Not verified in revision 7 and remaining kernel/bwrap assumptions

- **Design-only, nothing executed against an implementation.** No production code, test,
  assertion, workflow, artifact or Git state was changed in revision 7; no pytest,
  `compileall`, `scripts/check_reports.py` or CI run was performed. The only checks run were
  read-only on this computer: `git show HEAD:pqreadiness/harness.py` line map and sha256,
  grep over that file for each proposed name (all 0), and a script over this file for balanced
  fences, `ast.parse` of every `python` block, table pipe counts and `harness.py:<line>`
  references (results in the final message of this task).
- **No real bwrap here.** This container has no `bwrap`, no unprivileged user/PID namespace
  (`unshare -Ur` is denied) and kernel `4.19.0-gvisor`, where `seccomp(SECCOMP_GET_NOTIF_SIZES)`
  returns `EINVAL` and syscall 438 returns `EPERM`. Therefore none of these are live results
  yet: `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)` on the CI runner, `NEW_LISTENER` +
  `CONTINUE` on a real `execve`, `EBUSY` for a second listener, `PR_SET_DUMPABLE 0` giving
  `EACCES` on `/proc/<relay>/fd/*`, `pidfd_getfd` returning `EPERM`, `SO_PASSCRED`
  credentials across the handshake, and the `x86_64` gate passing in a real sandbox. They are
  mandatory before P1-C leaves PARTIALLY VERIFIED.
- **Assumptions that remain to be confirmed on the CI runner (Linux ≥ 5.6, x86_64):**
  (a) the runner's kernel wires `SECCOMP_GET_NOTIF_SIZES` (syscall 317, `SECCOMP_FILTER_FLAG_GET_NOTIF_SIZES`
  or the `SECCOMP_GET_NOTIF_SIZES` operation) and allows it under the runner's outer seccomp
  profile; (b) the runner allows `NEW_LISTENER`, `pidfd_open` and `pidfd_getfd`;
  (c) `seccomp_unotify` continues to return `EBUSY` for a second `NEW_LISTENER` on the same
  thread (a future kernel allowing multiple listeners invalidates §B.4.1 and needs re-review);
  (d) the `bwrap` invocation stays as at HEAD `harness.py:715-724` / `1332-1340` (no
  `--unshare-user`, no `--cap-add`) and the bwrap `--unshare-pid` PID namespace keeps the
  relay as the identifiable parent of the worker; (e) `seccomp_notif.pid` remains the
  triggering TID while `SCM_CREDENTIALS.pid` remains the tgid, so the two identity checks in
  §B.2/§B.6.4 hold; (f) aarch64 behaviour is untested and deliberately fail-closed until its
  own acceptance run.
- **Known risk of revision 7 itself:** no implementation exists, so every listing may still
  contain a mechanical error that only compiling and running the proposed `_SECCOMP_SOURCE`
  / `_LAUNCHER` text will reveal; the first implementation step is to add these listings to
  `pqreadiness/harness.py` behind the `--pqr-confine` flag with no behaviour change unless the
  flag is passed, then run the §F.1 items on any x86_64 host and the real-bwrap job on CI.

### Sections changed in revision 7

Header/status, "Audit baseline" paragraph and "Revision 7 changes" list (lines 1-178);
§A (179-230); §B.1, §B.2, §B.3, §B.4, §B.4.1 reference fixes; §B.6 intro (882-912), §B.6.0
(placement table 914-957, `SeccompInstallError` 965, constants 966-1119,
`_build_process_filter` 1248-1338, `install_process_filter_notif` 1362-1399), §B.6.1
(1120-1415), §B.6.2 (1417-1584), §B.6.3 (1586-1687), §B.6.4 (1689-2012), §B.8 (manifest
source note, 2014-2395); §C references and `clone3` row (2207-2280); §D `ARCH` reference;
§E preflight step 4 and "Platform coverage (revision 7 policy …)" (2601-2615), `MANDATORY`
unchanged (15 names); §F.1 items 5, 10, 11 (2673-2776); §F.2 item 1 (2782-2788); §F.3
static checks (2863-2930); §G (this revision-7 block 3230-3366; revision-6 sections marked
historical and superseded where they differ). §H and the earlier revision-5/6 history text
are unchanged except that note.

## H. Incident: `<tmp>/pqreadiness-screenshots-sync` removed 2026-12-25 19:49:26 UTC (read-only investigation)

This section records the investigation requested after the harness final note "Also deleted in
this run, though the request did not ask for it: pqreadiness-screenshots-sync" appeared on the
upload turn. Read-only: nothing was restored, recreated or deleted by this investigation; no
code, test, assertion, artifact or Git state was changed. Only this section was added to this
report.

### Exact facts from the command record

- Path: `<tmp>/pqreadiness-screenshots-sync` (absolute; `/tmp` is a 9p mount, not part of the
  repository or any git worktree).
- Command, recorded at 2026-12-25 19:49:30 UTC (allow decision 19:49:26 UTC; record
  `1798228268488139408#24`, effect record `#20`, epoch 1798228170.14 / 1798228166.07):

```sh
cd /tmp && rm -rf pqreadiness-screenshots-sync && git clone -q "https://github.com/vladimirkiyan1256-design/pqreadiness-screenshots.git" pqreadiness-screenshots-sync && cd pqreadiness-screenshots-sync && git log --oneline -3 && ls -la | head -40 && sha256sum P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md 2>/dev/null; wc -l P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md 2>/dev/null
```

- Operation: `rm -rf pqreadiness-screenshots-sync` executed from `/tmp`, immediately followed
  in the same command by `git clone` into the same path. The path exists now as a fresh clone;
  its directory birth time is `2026-12-25 19:49:26.189932366 +0000`.
- Current `<tmp>/pqreadiness-screenshots-sync`: separate clone of
  `https://github.com/vladimirkiyan1256-design/pqreadiness-screenshots.git`; branches `main`,
  `remotes/origin/main` only; `HEAD == origin/main ==
  7c6b8e5e41a02ac953e566c24a231df2c95e5dbf` ("Update second-execve analysis report to revision
  3 ...", committed 19:49:49 UTC); `git status --porcelain` empty; no stashes. The same turn
  committed and pushed `7c6b8e5` over `79881c4` from this clone.

### What was deleted and what can be established

- Deleted object: the single directory `<tmp>/pqreadiness-screenshots-sync` and its contents,
  recursively. No other path was named in the command.
- Whether an old directory existed at that path before 19:49:26 UTC cannot be established now:
  `/tmp` is a 9p mount with no block-device access, no open deleted handles were found, and the
  name was recreated by the clone. The searchable chat record (since ~18:05 UTC) contains no
  reference to `pqreadiness-screenshots-sync` before that command. Earlier turns used other
  scratch clones, which still exist: `<tmp>/shots-sync` (birth 01:28 UTC, HEAD `9760187`),
  `<tmp>/pqshots` (01:49 UTC, `e1791c2`), `<tmp>/review-delta/screenshots` (12:57 UTC,
  `d2fb939` → `5cfa5c1`), `<tmp>/audits-repo` (18:22 UTC, `101ebc6`); `<tmp>/audit-upload-check`
  was `rm -rf` + fresh clone at 19:28 UTC for `79881c4` and explicitly removed with `rm -rf`
  at 19:29 UTC after the push — it does not exist now.
- The harness final note is not proof that a populated directory was lost: the same note style
  was emitted earlier for `<tmp>/ord-a` and `<tmp>/ord-b`, and both still exist on disk (birth
  2026-12-24 21:59 UTC). The note follows a delete command in the run, not verified data loss.
- The old path, if it existed, was not a git worktree of the main repository (`git worktree
  list` shows only `<repo>`, `<tmp>/ci-repro`, `<tmp>/pr58wt`). Its git nature
  cannot be checked now. The replacement is a separate clone with its own `.git` and remote
  `origin` = the URL above.
- Last known remote `main` before the clone: `79881c4` (19:28:51 UTC, printed by `git log
  --oneline -3` right after the clone). The last HEAD of any previous directory at that path is
  unknown; if it was a clone of the same remote, it could only have been at or behind
  `79881c4`, and only pushed commits are known.
- Untracked/modified/unpushed files in the deleted directory: unknown and not recoverable
  here. Mitigating evidence: before this report edit, every file in
  `examples/branch-audit-2026-12-24/` was compared against the current clone; all present
  files were byte-identical except `FINAL_READINESS_REAUDIT.md` (local 314 lines, sha256
  `fd0351e66b2bd9fdf4d60a00681f89143303be975dd55ad9b7e3dde6afc1a9a6`; clone 316 lines, sha256
  `4a003b5f6d24a3e5c0fe42472ce93268eff9cae1d785678fa6b00f5fc0377cf8`; the clone copy is newer
  and this discrepancy predates the incident; the local copy was path-normalized on
  2026-12-30, sha256 `65a7463171b8c26d4a99f5fdc61359d15082a3187fb75a075885d3dc6ef02312`). No audit content is visible only in the deleted
  path from the current clone and local directory.
- Recoverability: from this container, none for deleted contents (9p mount, no snapshot/block
  device access, no open fd, no Trash). The screenshots repository is safe and reproducible by
  `git clone`. If an old clone had untracked/unpushed work, only an outside workspace snapshot
  taken before 19:49:26 UTC could contain it.

### Safe recovery plan (not executed)

1. Do nothing destructive. `<tmp>/pqreadiness-screenshots-sync` currently holds a clean clone at
   pushed HEAD `7c6b8e5`; leave it alone until the remote is re-checked.
2. Read-only remote check: `git -C <tmp>/pqreadiness-screenshots-sync fetch --prune origin &&
   git -C <tmp>/pqreadiness-screenshots-sync log --all --oneline`; session commits `9760187`,
   `e1791c2`, `dcef84c`, `d2fb939`, `5cfa5c1`, `101ebc6`, `79881c4`, `7c6b8e5` are on
   `origin/main`; no other branch exists.
3. If the host/workspace provider keeps a snapshot or backup of `/tmp` from before
   2026-12-25 19:49:26 UTC, restore only `<tmp>/pqreadiness-screenshots-sync` from it to a new
   path (for example `<tmp>/recovered-pqreadiness-screenshots-sync`), then diff it against the
   fresh clone before copying anything; do not overwrite the current path.
4. If no snapshot exists, accept the loss of the scratch clone: committed data is on `origin`;
   untracked files are not recoverable. Check sibling scratch clones and
   `examples/branch-audit-2026-12-24/` for copies before assuming anything unique was lost.
5. Future safety: use a new scratch path per upload (`mktemp -d`), remove a scratch clone only
   after `git push` succeeds, and never `rm -rf` a reused name without first verifying it is a
   disposable clone (`test -d PATH/.git` and clean status).

### Reproduction evidence

- Command record `1798228268488139408#24` (19:49:30 UTC) and allow `#20` (19:49:26 UTC): exact
  command above.
- `stat <tmp>/pqreadiness-screenshots-sync`: birth `2026-12-25 19:49:26.189932366 +0000`;
  `git status --porcelain` 0 lines; HEAD `7c6b8e5e41a02ac953e566c24a231df2c95e5dbf`; origin/main
  same.
- `<tmp>/ord-a`, `<tmp>/ord-b` still exist (birth 2026-12-24 21:59 UTC): precedent for the note.
- After appending this section, this report differs from the clone and remote (which hold
  revision 3) until deliberately uploaded; this is the only file changed by revision 4.

---

## Revision 8: prlimit64 alignment and languages.py hidden-check audit (2026-12-25)

Design-only revision: only `examples/branch-audit-2026-12-24/P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md` was edited in this pass. `HEAD` remains `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`. No production code, tests, workflow, report artifacts, commits, pushes, PRs or merges were made. The tracked files already modified before this pass (`git status --short`) were `.github/workflows/crypto-readiness.yml`, `.mlai/CONVENTIONS.md`, `pqreadiness/harness.py`, `pqreadiness/verification/evidence.py`, `pqreadiness/xmodule/graph.py`, `pqreadiness/xmodule/languages.py`, `tests/conftest.py`, `tests/test_languages.py`, `tests/test_python_supervisor.py`, `tests/test_xmodule_graph.py`, `tests/test_xmodule_integration.py`; untracked files also existed (including `tests/test_p1c_process_isolation.py`, `examples/branch-audit-2026-12-24/`, `examples/pqreadiness-out/`, `docs/`, `benchmark/`, `SP1_*`). They were left as found.

### 8.1 Confirmed blocker fixed: `prlimit64` policy in the proposed filter

Revision 7 got the `prlimit64` rule wrong in three places: §B.6.0's listing had `PRLIMIT_WRITE_RESOURCES = (0, 6)` with the comment "RLIMIT_CPU, RLIMIT_NPROC (lowering only)", the comparison table said "RLIMIT_CPU / RLIMIT_NPROC (lowering only)", and the rules paragraph repeated the same claim. That is not what HEAD does, and a filter that allowed writes to `RLIMIT_NPROC` would be a policy divergence from HEAD (the target could change the process-count limit that the harness deliberately sets to 64).

HEAD `_install_child_filter()` (`harness.py:823-842`) is:

```python
    # pid 0 (the calling process; an explicit getpid() is denied like any
    # other pid).  Changing a limit is allowed only for RLIMIT_CPU (0); a
    # read-only query (new_limit == NULL) is allowed for any resource, so
    # getrlimit() keeps working.
    code = [Filter(0x20, 0, 0, 4),              # 0: load arch
            Filter(0x15, 1, 0, native_arch),    # 1: native arch -> 3, else DENY (2)
            Filter(0x06, 0, 0, DENY),           # 2
            Filter(0x20, 0, 0, 0),              # 3: load nr
            Filter(0x35, 9, 0, 0x40000000),     # 4: x32/high nr -> DENY (14)
            Filter(0x15, 0, 10, prlimit),       # 5: other syscall -> blocked loop (16)
            Filter(0x20, 0, 0, 16),             # 6: pid low
            Filter(0x15, 0, 6, 0),              # 7: pid != 0 -> DENY (14)
            Filter(0x20, 0, 0, 24),             # 8: resource low
            Filter(0x15, 5, 0, 0),              # 9: RLIMIT_CPU -> ALLOW (15)
            Filter(0x20, 0, 0, 32),             # 10: new_limit low
            Filter(0x15, 0, 2, 0),              # 11: new_limit low != 0 -> DENY (14)
            Filter(0x20, 0, 0, 36),             # 12: new_limit high
            Filter(0x15, 1, 0, 0),              # 13: new_limit high == 0 -> ALLOW (15)
            Filter(0x06, 0, 0, DENY),           # 14
            Filter(0x06, 0, 0, ALLOW)]          # 15
```

The exact HEAD policy is therefore:

- pid low 32 bits must be 0 (`harness.py:833-834`);
- `resource == 0` (`RLIMIT_CPU`) is allowed unconditionally (`harness.py:835-836`), so a CPU limit write is allowed;
- for every other resource, a read-only query is allowed only when both the low and high words of `new_limit` are 0 (`harness.py:837-840`), which is `new_limit == NULL` in `prlimit64(0, resource, NULL, old)`;
- every other `prlimit64` call is `DENY` (`EPERM`), in particular every write to `RLIMIT_NPROC` (6) and all other resources;
- there is **no lowering check**: the BPF program reads only the pointer values (`new_limit` low/high words at `seccomp_data.args[2]`). It cannot dereference the `struct rlimit` and HEAD does not claim to check whether a value is lowered. The comment at `harness.py:824-826` states the actual rule.

The ceiling is enforced by the kernel hard limit, not by the filter. `_apply_limits()` (`harness.py:1020-1034`, called by `_exec_worker` at `harness.py:1082` before the supervisor starts) calls `setrlimit` with `(value, value)` (`harness.py:1026`), or, if that raises, verifies the existing soft and hard limits are finite and not above the configured value and raises otherwise (`harness.py:1027-1034`). Defaults come from `_limits()` (`harness.py:1011-1018`: `RLIMIT_CPU` default 5 s; probe environment around `harness.py:145-147, 695-700`). The child filter is installed later on the probe child by `preexec_fn=_install_child_filter` (`harness.py:967`), after the launcher and supervisor have already inherited those limits. A target may lower `RLIMIT_CPU` (stricter, harmless) or set a value up to the inherited hard limit; the kernel refuses raising above the hard limit (`EPERM`). This matches the HEAD comment at `harness.py:149-150` ("The supervisor child filter only allows RLIMIT_CPU; the launcher has already applied the other limits before exec").

Revision 8 changes in this file:

- §B.6.0 comparison table row `prlimit64` now states the exact HEAD rule (pid low word 0; write only `RLIMIT_CPU`; query any resource when both pointer words are zero; no lowering check) and the proposed rule as identical;
- §B.6.0 constants block now has `PRLIMIT_WRITE_RESOURCES = (0,)` (RLIMIT_CPU only), replacing `(0, 6)`;
- §B.6.0 rules paragraph now states the same rule, why BPF cannot check lowering, and the hard-limit role with exact HEAD lines;
- §F.1 new mandatory item 12 specifies unit/adversarial tests for the policy and the HEAD comparison;
- the rest of revision 7 (USER_NOTIF design, handshake, FD cleanup, aarch64 fail-closed, x86_64 policy, etc.) is unchanged.

Comparison of the corrected `prlimit64` rule with HEAD:

| Request (`pid` low word, `resource`, `new_limit` low/high) | HEAD `_install_child_filter()` | Proposed `_build_process_filter()` | Verdict |
|---|---|---|---|
| pid != 0 (any resource) | `DENY` (`harness.py:833-834`) | `DENY` (same pid check at args[0] low) | match |
| pid 0, resource 0, `new_limit` pointer non-zero | `ALLOW` (`harness.py:835-836`) | `ALLOW` (`PRLIMIT_WRITE_RESOURCES = (0,)`) | match |
| pid 0, resource 6 (`RLIMIT_NPROC`), pointer non-zero | `DENY` (`harness.py:835` fails, low != 0) | `DENY` | match (revision 7 was wrong) |
| pid 0, resource != 0, pointer low != 0 | `DENY` (`harness.py:837-838`) | `DENY` | match |
| pid 0, resource != 0, pointer low == 0, high == 0 | `ALLOW` (`harness.py:839-840`) | `ALLOW` (query) | match |
| pid 0, resource != 0, pointer low == 0, high != 0 | `DENY` (`harness.py:840`, jump not taken → 14) | `DENY` | match |
| pid 0, resource 0, any pointer (including high != 0) | `ALLOW` (resource checked first at `harness.py:836`) | `ALLOW` `(0,)` loop emits `JEQ resource` → `allow` before pointer load | match |
| lowering vs raising | not inspected by BPF; hard limit blocks raising above hard (`_apply_limits`) | same; no lowering claim | match |

Revision 8 does not claim that absence of a lowering check is a weakness: because the hard limit is set to the configured value (or verified not to exceed it) before the untrusted probe starts, the kernel is the ceiling for every resource, and `RLIMIT_NPROC` and other resources cannot be written at all by the target.

### 8.2 `pqreadiness/xmodule/languages.py` hidden-check change: exact diff vs HEAD

Working tree `pqreadiness/xmodule/languages.py` blob is `14b73198fc0c9ae92d5cd8b5a77a95ae2fe89b23`; HEAD `4e6d37f` blob is `1dacdec`. `git diff HEAD -- pqreadiness/xmodule/languages.py` is 307 lines, sha256 `588a166193b7daaa0a5a7f9ad060b8de2d8bc2acd2811635e4c87a7687444704`, 144 insertions / 19 deletions. This is the exact diff as it exists in the working tree during this audit (not applied by revision 8):

```diff
diff --git a/pqreadiness/xmodule/languages.py b/pqreadiness/xmodule/languages.py
index 1dacdec..14b7319 100644
--- a/pqreadiness/xmodule/languages.py
+++ b/pqreadiness/xmodule/languages.py
@@ -11,12 +11,27 @@ Observation digests are SHA-256 (64 hex chars) over a domain-separated language
 value representation (Go ``%#v``, Java ``String.valueOf``/``Arrays``, Kotlin
 ``toString``/``java.util.Arrays``, C# ``Convert.ToString`` with recursive
 arrays, JS ``JSON.stringify`` with ``String`` fallback, Rust ``{:?}``, raw bytes
-for C/C++). Java and Kotlin emit the literal ``unhashable`` when a catchable
-digest operation fails; C/C++ also when hashing or buffer allocation fails.  Property
+for C/C++). Java and Kotlin record each observation name in a per-call set,
+cleared in ``reset()``, before rendering or hashing its value: a repeated name,
+including one whose first render threw, is omitted from observations and
+recorded in the call's ``observation_errors`` map as ``duplicate-observation``.
+A render failure or changed value cannot hide the duplicate or cause a later
+value to be accepted as the observation.  A catchable digest-operation failure
+is reported there as ``unhashable`` (never as an observation value); C/C++
+also do when hashing or
+buffer allocation fails.  Render/``toString`` failures are not typed observation
+errors.
+``unhashable`` is an observation failure, not an observed value: ``evidence.assess``
+rejects it as an observation value and treats an ``observation_errors`` entry for
+a mandatory observation as ``insufficient`` (inconclusive), never as a violation
+or a held property.  Property
 probes emit typed observations under protocol ``pqreadiness-probe/2`` with inputs,
 target, property and per-call observations; the verification engine evaluates the
 property and derives ``reproduced``/``not-reproduced`` from them, so the probe's own
-outcome text is never trusted.  Digest collisions are computationally infeasible
+outcome text is never trusted.  Worker observations are untrusted testimony: the
+probe-level verdict is exposed only as the advisory ``observations_verdict``, and
+the record outcome stays ``inconclusive`` unless a trusted oracle verifies the
+provenance.  Digest collisions are computationally infeasible
 under normal assumptions about SHA-256; the digest avoids including raw observed
 values in reports, but it does not guarantee that low-entropy values cannot be inferred.
 
@@ -627,6 +642,9 @@ public class __PqrProbe {
     public static final String TARGET_NAME = __PQR_TARGET_NAME__;
     public static final List<String[]> current = new ArrayList<>();
     public static final List<List<String[]>> calls = new ArrayList<>();
+    public static final List<String> duplicates = new ArrayList<>();
+    public static final Set<String> seenNames = new LinkedHashSet<>();
+    public static final List<List<String>> callDuplicates = new ArrayList<>();
     public static boolean started = false;
     public static boolean reached = false;
     public static String error = "";
@@ -660,16 +678,22 @@ public class __PqrProbe {
 
     public static void observe(String name, Object value) {
         reached = true;
-        String[] pair = new String[]{name, sha256(render(value))};
-        for (String[] item : current) {
-            if (item[0].equals(pair[0]) && item[1].equals(pair[1])) return;
+        if (!seenNames.add(name)) {
+            if (!duplicates.contains(name)) duplicates.add(name);
+            return;
         }
-        current.add(pair);
+        String digest = sha256(render(value));
+        current.add(new String[]{name, digest});
     }
 
     public static void reset() {
-        if (started) calls.add(new ArrayList<>(current));
+        if (started) {
+            calls.add(new ArrayList<>(current));
+            callDuplicates.add(new ArrayList<>(duplicates));
+        }
         current.clear();
+        duplicates.clear();
+        seenNames.clear();
         started = true;
     }
 
@@ -686,7 +710,11 @@ public class __PqrProbe {
     }
 
     public static void write() {
-        if (started) { calls.add(new ArrayList<>(current)); started = false; }
+        if (started) {
+            calls.add(new ArrayList<>(current));
+            callDuplicates.add(new ArrayList<>(duplicates));
+            started = false;
+        }
         String outcome = "ok", detail = "";
         if (!reached && !error.isEmpty()) { outcome = "error"; detail = error; }
         else if (!reached) { outcome = "not-reached"; }
@@ -707,14 +735,32 @@ public class __PqrProbe {
         for (int i = 0; i < calls.size(); i++) {
             if (i > 0) json.append(',');
             json.append("{\\"inputs\\":{\\"call\\":").append(i).append("},\\"observations\\":{");
+            Set<String> dup = i < callDuplicates.size()
+                ? new LinkedHashSet<>(callDuplicates.get(i)) : new LinkedHashSet<>();
             Map<String, String> seen = new LinkedHashMap<>();
             for (String[] pair : calls.get(i)) seen.putIfAbsent(pair[0], pair[1]);
             int j = 0;
             for (Map.Entry<String, String> item : seen.entrySet()) {
+                if (dup.contains(item.getKey())) continue;
+                if (item.getValue().equals("unhashable")) continue;
                 if (j++ > 0) json.append(',');
                 json.append("\\"").append(escape(item.getKey())).append("\\":\\"")
                     .append(escape(item.getValue())).append("\\"");
             }
+            json.append("},\\"observation_errors\\":{");
+            int k = 0;
+            for (String name : dup) {
+                if (k++ > 0) json.append(',');
+                json.append("\\"").append(escape(name))
+                    .append("\\":\\"duplicate-observation\\"");
+            }
+            for (Map.Entry<String, String> item : seen.entrySet()) {
+                if (dup.contains(item.getKey())) continue;
+                if (!item.getValue().equals("unhashable")) continue;
+                if (k++ > 0) json.append(',');
+                json.append("\\"").append(escape(item.getKey()))
+                    .append("\\":\\"unhashable\\"");
+            }
             json.append("}}");
         }
         json.append("]}");
@@ -1031,6 +1077,9 @@ import java.lang.reflect.*
 object __PqrProbe {
     val current = ArrayList<Array<String>>()
     val calls = ArrayList<ArrayList<Array<String>>>()
+    val duplicates = ArrayList<String>()
+    val seenNames = LinkedHashSet<String>()
+    val callDuplicates = ArrayList<ArrayList<String>>()
     var started = false
     var reached = false
     var error = ""
@@ -1063,16 +1112,22 @@ object __PqrProbe {
 
     fun observe(name: String, value: Any?) {
         reached = true
-        val pair = arrayOf(name, sha256(render(value)))
-        for (item in current) {
-            if (item[0] == pair[0] && item[1] == pair[1]) return
+        if (!seenNames.add(name)) {
+            if (name !in duplicates) duplicates.add(name)
+            return
         }
-        current.add(pair)
+        val digest = sha256(render(value))
+        current.add(arrayOf(name, digest))
     }
 
     fun reset() {
-        if (started) calls.add(ArrayList(current))
+        if (started) {
+            calls.add(ArrayList(current))
+            callDuplicates.add(ArrayList(duplicates))
+        }
         current.clear()
+        duplicates.clear()
+        seenNames.clear()
         started = true
     }
 
@@ -1091,7 +1146,11 @@ object __PqrProbe {
     }
 
     fun write() {
-        if (started) { calls.add(ArrayList(current)); started = false }
+        if (started) {
+            calls.add(ArrayList(current))
+            callDuplicates.add(ArrayList(duplicates))
+            started = false
+        }
         var outcome = "ok"
         var detail = ""
         if (!reached && error.isNotEmpty()) { outcome = "error"; detail = error }
@@ -1111,11 +1170,30 @@ object __PqrProbe {
                 if (i > 0) json.append(',')
                 json.append("{\"inputs\":{\"call\":").append(i).append("},\"observations\":{")
                 val call = calls[i]
+                val dup = if (i < callDuplicates.size) callDuplicates[i] else ArrayList<String>()
+                var firstObs = true
                 for (j in call.indices) {
-                    if (j > 0) json.append(',')
+                    if (call[j][0] in dup) continue
+                    if (call[j][1] == "unhashable") continue
+                    if (!firstObs) json.append(',')
+                    firstObs = false
                     json.append("\"").append(escape(call[j][0]))
                         .append("\":\"").append(escape(call[j][1])).append("\"")
                 }
+                json.append("},\"observation_errors\":{")
+                var firstErr = true
+                for (name in dup) {
+                    if (!firstErr) json.append(',')
+                    firstErr = false
+                    json.append("\"").append(escape(name)).append("\":\"duplicate-observation\"")
+                }
+                for (j in call.indices) {
+                    if (call[j][0] in dup) continue
+                    if (call[j][1] != "unhashable") continue
+                    if (!firstErr) json.append(',')
+                    firstErr = false
+                    json.append("\"").append(escape(call[j][0])).append("\":\"unhashable\"")
+                }
                 json.append("}}")
             }
             json.append("]}")
@@ -1549,10 +1627,14 @@ static int __pqr_call_count = 0;
 static int __pqr_call_len[__PQR_MAX_CALLS];
 static char __pqr_call_digest[__PQR_MAX_CALLS][__PQR_MAX_PAIRS][65];
 static char __pqr_call_name[__PQR_MAX_CALLS][__PQR_MAX_PAIRS][__PQR_NAME_LEN];
+static int __pqr_call_dup_len[__PQR_MAX_CALLS];
+static char __pqr_call_dup_name[__PQR_MAX_CALLS][__PQR_MAX_PAIRS][__PQR_NAME_LEN];
 
 static int __pqr_current_len = 0;
 static char __pqr_current_digest[__PQR_MAX_PAIRS][65];
 static char __pqr_current_name[__PQR_MAX_PAIRS][__PQR_NAME_LEN];
+static int __pqr_current_dup_len = 0;
+static char __pqr_current_dup_name[__PQR_MAX_PAIRS][__PQR_NAME_LEN];
 
 static void __pqr_sha_block(const unsigned char *p, unsigned int *h) {
     static const unsigned int k[64] = {
@@ -1632,8 +1714,21 @@ static void __pqr_observe(const char *name, const void *value, unsigned long lon
         free(buf);
     }
     for (int i = 0; i < __pqr_current_len; i++) {
-        if (strncmp(__pqr_current_name[i], name, __PQR_NAME_LEN - 1) == 0
-                && strcmp(__pqr_current_digest[i], digest) == 0) return;
+        if (strncmp(__pqr_current_name[i], name, __PQR_NAME_LEN - 1) == 0) {
+            int known = 0;
+            for (int k = 0; k < __pqr_current_dup_len; k++) {
+                if (strncmp(__pqr_current_dup_name[k], name, __PQR_NAME_LEN - 1) == 0) {
+                    known = 1;
+                    break;
+                }
+            }
+            if (!known && __pqr_current_dup_len < __PQR_MAX_PAIRS) {
+                snprintf(__pqr_current_dup_name[__pqr_current_dup_len], __PQR_NAME_LEN,
+                         "%s", name);
+                __pqr_current_dup_len++;
+            }
+            return;
+        }
     }
     if (__pqr_current_len < __PQR_MAX_PAIRS) {
         snprintf(__pqr_current_name[__pqr_current_len], __PQR_NAME_LEN, "%s", name);
@@ -1642,6 +1737,13 @@ static void __pqr_observe(const char *name, const void *value, unsigned long lon
     }
 }
 
+static int __pqr_call_duplicate(int call, const char *name) {
+    for (int d = 0; d < __pqr_call_dup_len[call]; d++) {
+        if (strncmp(__pqr_call_dup_name[call][d], name, __PQR_NAME_LEN - 1) == 0) return 1;
+    }
+    return 0;
+}
+
 static void __pqr_mark_inconclusive(const char *name, const char *reason) {
     __pqr_reached = 1;
     if (!__pqr_inconclusive[0]) {
@@ -1690,11 +1792,27 @@ static void __pqr_finish(void) {
         for (int i = 0; i < __pqr_call_count; i++) {
             if (i) fputc(',', file);
             fprintf(file, "{\\"inputs\\":{\\"call\\":%d},\\"observations\\":{", i);
+            int obs = 0;
             for (int j = 0; j < __pqr_call_len[i]; j++) {
-                if (j) fputc(',', file);
+                if (__pqr_call_duplicate(i, __pqr_call_name[i][j])) continue;
+                if (strcmp(__pqr_call_digest[i][j], "unhashable") == 0) continue;
+                if (obs++) fputc(',', file);
                 fprintf(file, "\\"%s\\":\\"%s\\"",
                         __pqr_call_name[i][j], __pqr_call_digest[i][j]);
             }
+            fputs("},\\"observation_errors\\":{", file);
+            int err = 0;
+            for (int d = 0; d < __pqr_call_dup_len[i]; d++) {
+                if (err++) fputc(',', file);
+                fprintf(file, "\\"%s\\":\\"duplicate-observation\\"",
+                        __pqr_call_dup_name[i][d]);
+            }
+            for (int j = 0; j < __pqr_call_len[i]; j++) {
+                if (__pqr_call_duplicate(i, __pqr_call_name[i][j])) continue;
+                if (strcmp(__pqr_call_digest[i][j], "unhashable") != 0) continue;
+                if (err++) fputc(',', file);
+                fprintf(file, "\\"%s\\":\\"unhashable\\"", __pqr_call_name[i][j]);
+            }
             fputs("}}", file);
         }
         fputs("]}\\n", file);
@@ -1727,15 +1845,22 @@ int main(void) {
     fcntl(3, F_SETFD, FD_CLOEXEC);
     for (int i = 0; i < CALL_COUNT; i++) {
         __pqr_current_len = 0;
+        __pqr_current_dup_len = 0;
         CALL_LINE;
         if (__pqr_call_count < __PQR_MAX_CALLS) {
             int n = __pqr_current_len;
+            int dn = __pqr_current_dup_len;
             __pqr_call_len[__pqr_call_count] = n;
+            __pqr_call_dup_len[__pqr_call_count] = dn;
             for (int j = 0; j < n; j++) {
                 memcpy(__pqr_call_digest[__pqr_call_count][j], __pqr_current_digest[j], 65);
                 memcpy(__pqr_call_name[__pqr_call_count][j], __pqr_current_name[j],
                        __PQR_NAME_LEN);
             }
+            for (int j = 0; j < dn; j++) {
+                memcpy(__pqr_call_dup_name[__pqr_call_count][j], __pqr_current_dup_name[j],
+                       __PQR_NAME_LEN);
+            }
             __pqr_call_count++;
         }
     }
```

`tests/test_languages.py` (working tree blob `79b3745682d3772c1ffad598d8962eb9cea395b4`, HEAD blob `f99376c`) adds 451 lines / 0 deletions: 18 new test functions, no existing assertion removed or weakened. New tests by line:

| Line | Test function | Purpose |
|---|---|---|
| 282 | `test_unhashable_observations_in_both_calls_are_inconclusive` | C and C++ unhashable observation errors → `insufficient`, not reproduced |
| 291 | `test_unhashable_observation_in_one_of_two_calls_is_inconclusive` | parametrized call 0/1; any unhashable mandatory observation → `insufficient` |
| 301 | `test_unhashable_observations_never_hold_or_violate_other_properties` | typed observation errors cannot produce `holds`/`violation` |
| 328 | `test_identical_sha256_digests_are_still_a_violation` | positive control: real digests still work |
| 401 | `test_observation_error_in_mandatory_field_is_inconclusive` | typed error on mandatory property/variable → `insufficient` |
| 417 | `test_observation_error_in_one_of_two_calls_with_other_real_digest_is_inconclusive` | error in one call, real digest in the other |
| 428 | `test_observation_error_beats_identical_real_digests` | error cannot be hidden by matching digests |
| 436 | `test_reserved_unhashable_value_is_rejected_by_contract` | literal `"unhashable"` is not a valid observation value |
| 458 | `test_forged_or_malformed_error_status_is_rejected` | unknown/malformed error codes rejected |
| 467 | `test_non_mapping_observation_errors_is_rejected` | non-dict `observation_errors` rejected |
| 475 | `test_same_name_with_value_and_error_is_rejected` | same name cannot carry value and error |
| 484 | `test_real_sha256_digests_remain_valid_with_typed_errors_supported` | positive control |
| 496 | `test_observation_error_on_unknown_name_is_rejected` | error key must be a known observation name |
| 505 | `test_observation_error_on_known_but_non_mandatory_name_is_rejected` | error key must be a mandatory observation |
| 514 | `test_observation_error_on_mandatory_output_is_inconclusive` | mandatory `output` error → `insufficient` |
| 530 | `test_duplicate_observation_error_is_inconclusive` | `duplicate-observation` → `insufficient` |
| 848 | `test_duplicate_observation_name_is_reported_as_error` | C, C++, Java duplicate name (`_DUPLICATE_SOURCES` line 835); Kotlin case exists but skipped locally |
| 989 | `test_duplicate_name_is_registered_before_render_and_hash` | Java/Kotlin scenarios (`_DUPLICATE_BEFORE_RENDER_SOURCES` line 865): `duplicate-precedes-render` (Java 867, Kotlin 929), `render-throws-on-repeat` (Java 882, Kotlin 942), `first-digest-fails` (Java 898, Kotlin 956), each with repeats 0/1 |

### 8.3 languages.py behavior analysis (first render/hash failure, duplicate, unhashable)

Per-language implementation in the working tree:

| Language | Duplicate tracking | First failure order | Typed error output |
|---|---|---|---|
| Java | `seenNames` (`LinkedHashSet`, `languages.py:646`), `duplicates` (`:645`), `callDuplicates` (`:647`); `observe()` (`:679-687`) calls `seenNames.add(name)` (`:681`) before `sha256(render(value))` (`:685`); repeated name goes to `duplicates` and returns without rendering (`:682-683`) | first render throwing leaves name in `seenNames`; first `sha256` failure returns `"unhashable"` and name is in `seenNames`; repetition finds it | `write()` emits `observation_errors` (`:750`), `duplicate-observation` (`:752-756`), and `unhashable` for non-duplicate names (`:757-763`); duplicate name is skipped in observations (`:744`) |
| Kotlin | `seenNames`/`duplicates`/`callDuplicates` (`languages.py:1080-1082`), `observe()` (`:1113-1121`) same order (`seenNames.add` at `:1115`, `render` at `:1119`); `reset()` clears both (`:1123-1132`) | same | `write()` (`:1148`) skips duplicate/unhashable in observations (`:1176-1177`) and emits `observation_errors` (`:1183`), `duplicate-observation` (`:1185-1189`), `unhashable` (`:1190-1196`) |
| C and C++ (shared `_C_RUNTIME`) | `__pqr_current_name` + `__pqr_current_dup_name` (`languages.py:1630-1636`); `__pqr_observe()` (`:1703-1738`) computes digest (`:1707-1715`), then finds repeated name and records duplicate (`:1716-1732`); duplicate is per call (`__pqr_call_dup_name`, `:1630-1631`; copy to call arrays `:1860-1863`) | no render exceptions in C/C++; if buffer allocation/hash fails, `digest` is `"unhashable"` (`:1708`) and the name is still registered in `__pqr_current_name` (`:1733-1737`), so a later same-name observation is a duplicate | `__pqr_finish()` (`:1792-1817`) skips duplicate names in observations (`:1797-1798`), emits `observation_errors` (`:1803`), `duplicate-observation` (`:1805-1809`) then `unhashable` for non-duplicate names (`:1810-1815`) |

Scenario check: first attempt at a name throws during render or fails hashing, later attempt uses the same name.

- Java: `seenNames.add(name)` runs at `:681` before `render(value)` is evaluated at `:685`. A `toString()` exception therefore leaves `name` in `seenNames`; a later `observe(name, value)` returns at `:682-683` after adding `name` to `duplicates`, and the emitted call has `observation_errors: {"iv": "duplicate-observation"}` and no observation value. `sha256()` catches digest exceptions and returns `"unhashable"` (HEAD/working tree Java `sha256`), so a digest failure does not throw; the name is already in `seenNames`, the first attempt is stored as `(name, "unhashable")`, and a later same-name call records `duplicate-observation`. In `write()` the duplicate name is skipped in observations (`:744`), and its `unhashable` status is suppressed (`:758`) because the duplicate error is emitted instead (`:752-756`).
- Kotlin: same structure (`:1113-1121`); `seenNames.add` precedes `render(value)`. The Kotlin tests exist but are skipped in this environment (no `kotlinc`), so Kotlin runtime behavior is **not verified here**; verified by Java (same algorithm) and code reading.
- C/C++: `__pqr_observe()` never throws; a failure to allocate the hash buffer yields `digest = "unhashable"` (`:1708`) and the name is still stored in `__pqr_current_name` with that digest (`:1733-1737`), so a subsequent observation with the same name hits the name check (`:1716-1717`) and records `duplicate-observation` (`:1725-1730`). Null-pointer observations call `__pqr_mark_inconclusive` (`languages.py:1747-1756`), so the probe outcome is `inconclusive` and later values cannot make it conclusive. There is no test that injects a `malloc` failure into the C runtime; that path is verified by reading the code only.
- `evidence.assess()` cross-check: `OBSERVATION_ERROR_CODES = {UNHASHABLE, DUPLICATE_OBSERVATION}` (`pqreadiness/verification/evidence.py:68-70`); an error status outside the allowlist is rejected (`:195`), an error key must be a mandatory observation name (`:207-220`), and any observation error on a mandatory observation or variable produces `verdict == "insufficient"`, never `holds` or `violation` (`:349-358` and tests 401, 417, 428, 514, 530). The protocol docstring (`pqreadiness/xmodule/languages.py:11-27`) matches this: a duplicate name is recorded as `duplicate-observation`, no value for that name is emitted, and a render/hash failure cannot hide the duplicate or let a later value be accepted.

Is this bending behavior to a hidden check? No. The protocol requires one unambiguous value per mandatory observation name per call; if the same name occurs twice (different value, or once after a failed render/hash), either emitting both or keeping the first silently would let the probe present a value that was not uniquely observed. Recording `duplicate-observation` is the fail-closed behavior consistent with `evidence.assess()` and with the existing `unhashable` contract. The only behavioral change from HEAD is that HEAD's Java/Kotlin `observe()` deduplicated only on `(name, digest)` pairs and did not emit duplicate names/errors; the working tree records every repeated name as `duplicate-observation` before rendering/hashing, while keeping the first attempt's name registered even when it failed. No assertion was weakened: `tests/test_languages.py` only adds 18 new tests (451 insertions, 0 deletions vs HEAD).

### 8.4 Checks actually run in this revision

Only read-only/test commands; no files other than this report were changed by this pass.

| Command | Result |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 timeout 120 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_languages.py -k 'duplicate'` (clean rerun with `set -o pipefail`) | `12 passed, 9 skipped, 211 deselected in 14.01s`, exit 0; skips: `toolchain for kotlin is unavailable (compiler/runtime missing or smoke test failed)` |
| `PYTHONDONTWRITEBYTECODE=1 timeout 120 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_languages.py -k 'observation_error or unhashable'` | `24 passed, 208 deselected in 1.66s`, exit 0 |
| Combined earlier run `-k 'duplicate or observation_error or unhashable'` | `35 passed, 9 skipped, 188 deselected` (the two clean runs above overlap in `test_duplicate_observation_error_is_inconclusive`; no Kotlin test executed in any run) |
| `git diff HEAD --numstat -- pqreadiness/xmodule/languages.py tests/test_languages.py pqreadiness/harness.py tests/test_p1c_process_isolation.py` | `144 19 languages.py`; `451 0 tests/test_languages.py`; `197 72 harness.py`; `tests/test_p1c_process_isolation.py` produced no output because it is untracked (absent from HEAD, `git status --short` shows `?? tests/test_p1c_process_isolation.py`) |
| `git diff HEAD -- pqreadiness/xmodule/languages.py` | 307 lines, sha256 `588a166193b7daaa0a5a7f9ad060b8de2d8bc2acd2811635e4c87a7687444704`; embedded verbatim in §8.2 |

Not run in this revision: the full pytest suite, compileall, CI, real bwrap, or kernel `USER_NOTIF` execution. This is design-only; `pqreadiness/harness.py` was not changed in this pass, so the P1-C implementation remains unverified on a real `x86_64` kernel with bubblewrap.

### 8.5 Revision 8 self-check

Blocker-to-fix table:

| # | Confirmed finding | Fix in revision 8 | Location in this file | Mandatory test / check |
|---|---|---|---|---|
| 1 | Revision 7 allowed `RLIMIT_NPROC` writes and claimed "lowering only" for `prlimit64`; HEAD `_install_child_filter()` (`harness.py:823-842`) allows writes only for `RLIMIT_CPU` and makes no lowering check | Restored exact HEAD rule: `PRLIMIT_WRITE_RESOURCES = (0,)`; query (`new_limit == NULL`) any resource; pid 0 only; documented pointer-only BPF and kernel hard-limit role | §B.6.0 table (see line index §8.6), constants block, rules paragraph; §8.1 above | §F.1 item 12: `test_build_process_filter_prlimit64_cpu_change_allowed`, `..._nproc_change_denied`, `..._query_allowed_for_any_resource`, `..._denies_nonzero_pid_and_high_word`, `..._has_no_lowering_claim_or_check`, `test_prlimit64_policy_matches_head_install_child_filter`, `test_installed_prlimit64_filter_enforces_head_policy` |
| 2 | Hidden-check change in `pqreadiness/xmodule/languages.py` (144/19 vs HEAD) needed exact diff and behavior review | No code changed; exact diff embedded; scenario analysis added; tests run | §8.2, §8.3 | targets: `tests/test_languages.py` duplicate/unhashable/observation_error tests; actual runs in §8.4 (12 passed / 9 Kotlin skipped; 24 passed) |
| 3 | Revision 7's other fixes must remain intact (USER_NOTIF handshake, one-shot `CONTINUE`, FD cleanup, fail-closed aarch64, x86_64-only policy) | No edits to those sections | revision 7 sections unchanged; §B.6.0 only `prlimit64` row/list updated | revision 7 tests/items remain as listed in §F.1/§F.2 |

Policy comparison of every changed policy with HEAD:

| Policy | HEAD `4e6d37f` | Revision 8 proposal | Verdict |
|---|---|---|---|
| `prlimit64` pid | low word must be 0 (`harness.py:833-834`) | same | match |
| `prlimit64` write resource | only `RLIMIT_CPU` (0) (`harness.py:835-836`) | `PRLIMIT_WRITE_RESOURCES = (0,)` | match |
| `prlimit64` query | `new_limit` low and high words 0, any resource (`harness.py:837-840`) | same | match |
| `prlimit64` lowering check | none; BPF checks pointer only | none; hard limit enforced by `_apply_limits` (`harness.py:1020-1034`, called `:1082`) | match |
| Other filter policies (execve, fork/clone, clone3, BLOCKED, arch) | as at HEAD | unchanged from revision 7 | match (revision 7) |
| languages.py hidden-check implementation | HEAD blob `1dacdec` | working tree blob `14b7319` (not applied by this pass) | reviewed in §8.2/§8.3; no defect found in duplicate/unhashable handling |

Remaining assumptions and open items:

- No real-kernel / real-bwrap verification was run in this pass: this machine is the gVisor environment where `USER_NOTIF`/bwrap are unavailable; P1-C remains **PARTIALLY VERIFIED** and not closed. The proposed `prlimit64` filter and USER_NOTIF design still need the x86_64 real-bwrap CI job (`§E`/`§F.2`).
- Kotlin toolchain is unavailable here (`9 skipped`), so Kotlin first-render/first-hash duplicate behavior is verified by code reading and Java tests only.
- C/C++ `unhashable` on allocation failure (`languages.py:1707-1708`, registration `:1733-1737`) is verified by code reading; no malloc-failure injection test exists.
- The hidden-check changes in the working tree (`languages.py`, `tests/test_languages.py`, `evidence.py`, etc.) are uncommitted and deliberately not committed or pushed by this pass.
- P1-C implementation, workflow changes, test additions and report regeneration are out of scope for this design revision; no command was run that changed project code or tests.

### 8.6 Location index for revision 8 edits in this file

Line numbers in the final file (4014 lines total):

| Item | Lines |
|---|---|
| Title and status (revision 8) | 1, 3 |
| Status/scope paragraph mentioning the exact languages.py diff | 7-12 |
| §B.6.0 `prlimit64` comparison table row | 946 |
| §B.6.0 constants block (`PRLIMIT_WRITE_RESOURCES = (0,)`) | 986 |
| §B.6.0 rules paragraph for `prlimit64` (exact HEAD rule, pointer-only BPF, hard limit) | 1342-1358 |
| §F.1 mandatory item 12 (`prlimit64` unit/adversarial tests) | 2794-2837 |
| §G hidden-check table rows corrected (languages.py 144/19, tests 451/0) | 3017, 3020 |
| §Revision 8 heading | 3527 |
| §8.1 confirmed blocker fixed: `prlimit64` | 3531 |
| §8.2 exact `pqreadiness/xmodule/languages.py` diff vs HEAD (heading through test inventory) | 3593-3928; diff fence 3597-3905 (307 content lines) |
| §8.3 languages.py behavior analysis | 3930-3947 |
| §8.4 checks actually run | 3949-3961 |
| §8.5 Revision 8 self-check | 3963-3990 |
| §8.6 this location index | 3992-4014 |

End of revision 8.

## Revision 9: independent check of revision 8 design, mandatory tests and hidden-check sync (2026-12-26)

Scope: design and audit documents only. No production code, `tests/*`, assertions, workflow,
generated reports, commits or pushes were changed. Edited files:

- this file: `AUDIT_ARCH` name fix in §B.6.0 listing, item 12 test wording (§F.1), this
  revision;
- `examples/branch-audit-2026-12-24/P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md`: stale
  `prlimit64` claim corrected (row 3, §3, sync notes).
  `HEAD` stays `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

### 9.1 Hidden-check document synchronized with revision 8

`P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` stated that the comment/constant
`PRLIMIT_WRITE_RESOURCES = (0, 6)` at `harness.py:108` matched HEAD policy. That was wrong:
HEAD `_install_child_filter()` (`harness.py:822-842` at `4e6d37f`) allows a write only for
resource 0 (`RLIMIT_CPU`), denies resource 6 (`RLIMIT_NPROC`) writes (`harness.py:835-842`)
and has no lowering check; revision 8 §B.6.0 sets `(0,)`. The document now says so in a sync
note, row 3, §3 and the conclusion. Only the docstring changes of hidden-check item 3 are
kept.

The unstaged working tree still has `PRLIMIT_WRITE_RESOURCES = (0, 6)` with the "lowering
only" comment (`pqreadiness/harness.py:108`). It was left untouched (this pass makes no code
edits); it is a behavior divergence from HEAD policy and must be changed to `(0,)` before
P1-C is committed. Existing tests do not pin the `(0, 6)` write: the new item 12 test does.

### 9.2 Listing defects found in revision 8 and fixed in place

1. `_build_process_filter` used `ARCH.get(machine)` and `install_process_filter_notif()`
   tested `machine not in ARCH`, but the proposed `_SECCOMP_SOURCE` preamble defines
   `AUDIT_ARCH` (§B.6.0 constants block). Executing the quoted constants and builder blocks
   raised `NameError: name 'ARCH' is not defined`; every item 12 builder test would have
   failed for that reason. Both references are changed to `AUDIT_ARCH` (same lines).
2. Item 12 test list, corrected in §F.1 (revision 9):
   - `..._has_no_lowering_claim_or_check`: "disassembly" replaced by an opcode check (the
     resolved program contains only `BPF_LD_W_ABS` at `seccomp_data` offsets
     `{0, 4, 16, 24, 32, 36}`); cBPF has no pointer dereference, so no load can read
     `*new_limit`. The test also reads `PRLIMIT_WRITE_RESOURCES` from `_SECCOMP_SOURCE`
     (it is not a module-level import).
   - `..._policy_matches_head_install_child_filter`: `git show HEAD` replaced by the pinned
     base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`; after P1-C lands, `HEAD` would
     compare the filter with itself. At `4e6d37f` `_install_child_filter()` is inside the
     `_SUPERVISOR` source string, so the extractor must exec that string or compare with a
     committed fixture. Moved to §F.3 static checks.
   - `..._installed_prlimit64_filter_enforces_head_policy`: made the listener-less install
     explicit (`prctl(PR_SET_NO_NEW_PRIVS, 1)` then `prctl(PR_SET_SECCOMP,
     SECCOMP_MODE_FILTER=2, &fprog)`) because `_SECCOMP_SOURCE` defines only
     `install_process_filter_notif()`; the test calls `libc.syscall(302, ...)` directly.
     Removing the suggestion to lower `RLIMIT_NPROC` to 64: `RLIMIT_NPROC` is counted per
     UID across all processes, and the earlier P1-C run hit `EAGAIN` when the UID already
     had 70 tasks against a limit of 64.
   - `..._nproc_change_denied` now asserts writes only; the query-allowed assertion is in
     `..._query_allowed_for_any_resource`, parametrized over `0..15`, `16`, `0xffffffff`.
     Each builder test states that it loads `_SECCOMP_SOURCE` into a namespace first.

### 9.3 prlimit64 equivalence: evidence

Method (scratch script in `<tmp>/rev8check/sim.py`, Python 3.11.2): extracted the constants
block and the builder block from this file, executed them, and evaluated both BPF programs
with a small cBPF interpreter over a packed `struct seccomp_data`. The HEAD program is a
hand transcription of `_install_child_filter()` from
`git show 4e6d37f:pqreadiness/harness.py:827-847` (x86_64; comment `822-826`).

- Requests compared: 880 = pids `{0, 1, 2, 0xffffffff, 0x100000000}` x resources
  `0..19` plus `0xffffffff`, `0x100000006` x `new_limit` `(low, high)` in `{(0,0), (1,0),
  (0,1), (1,1), (0xffffffff,0), (0,0xffffffff), (0xffffffff,0xffffffff), (0x12345678,9)}`.
  Result: **0 mismatches** between the HEAD program and the proposed builder.
- Proposed program: 45 instructions; HEAD program: 44 instructions (the difference is the
  new `clone3`/`fork`/`vfork`/`clone` rules, documented in §B.6.0; `prlimit64` decisions are
  unchanged).

| Request (`pid`, `resource`, `new_limit` low/high) | HEAD | proposed |
|---|---|---|
| `0, 0, 1/0` (set `RLIMIT_CPU`) | ALLOW | ALLOW |
| `0, 0, 0/1` (CPU, high word only non-zero) | ALLOW | ALLOW |
| `0, 0, 0/0` (query CPU) | ALLOW | ALLOW |
| `0, 6, 1/0` (set `RLIMIT_NPROC`) | DENY | DENY |
| `0, 6, 0/0` (query NPROC) | ALLOW | ALLOW |
| `0, 6, 0/1` (NPROC, high word only) | DENY | DENY |
| `0, 7, 1/0`; `0, 9, 1/0` (set NOFILE, AS) | DENY | DENY |
| `0, 16, 1/0` (out-of-range resource write) | DENY | DENY |
| `1, 0, 0/0` (non-zero pid) | DENY | DENY |
| any, wrong arch / x32 syscall number | DENY | DENY |

Control syscalls: `read` (0) ALLOW in both; `kill` (62) DENY in both; `clone3` (435)
ALLOW at HEAD and ENOSYS in the proposed filter (intended P1-C change); `execve` ALLOW in
both when `deny_exec=False, notif_exec=False`. Conclusion: the item 12 claim that the
proposed builder implements HEAD's `prlimit64` rule holds for the whole tested request
space; before the `AUDIT_ARCH` fix the quoted code could not run at all.

### 9.4 Mandatory real-bwrap tests (the 15 names in §E `MANDATORY`)

The set in §E and the 15 names listed in §F.2 are identical (15/15, checked by extracting
both lists from this file). Reviewed each against the design text and kernel behavior; no
blocking defect found in T1-T15:

| # | Test | Check |
|---|---|---|
| 1 | `required_features_present` | `SECCOMP_GET_NOTIF_SIZES == (80, 24, 64)` matches the struct sizes in §B.6.0; x86_64 `pidfd_open` 434 / `pidfd_getfd` 438; consistent |
| 2 | `pid_namespace_identity_gate` | matches §B.3 `req.pid`/expected-TID rules and §E gate |
| 3 | `handshake_fd_layout` | matches handshake `hs == 4` branch (`set_inheritable`, no `dup2(4, 4)`) and the fd layout in §B.3 |
| 4 | `ready_only_after_install` | matches §B.3 state machine (`READY` last, missing/truncated READY fails closed) |
| 5 | `initial_exec_succeeds_and_second_exec_denied` | matches `DENY_ALL` `-EPERM`; minor: payload detail `second-execve-blocked` is named only in this test line, not in the design's failure-detail table — the implementation PR should define that detail string or relax the assertion |
| 6 | `second_exec_methods_denied` | `execveat` denied in §B.6.0; `fexecve` uses `execveat` on glibc; consistent |
| 7 | `second_exec_from_pthread_denied` | `req.pid` is the TID (`task_pid_vnr`) and every thread's `execve` is notified; consistent |
| 8 | `self_seccomp_cannot_relax_notification` | (a) inherited `USER_NOTIF` wins over target `ALLOW`; (b) `ERRNO|ENOSYS` wins over `USER_NOTIF`; (c) a winning `USER_NOTIF` filter without a listener returns `ENOSYS`; (d) second `NEW_LISTENER` returns `EBUSY` with a re-review clause; consistent |
| 9 | `listener_fd_not_inherited_and_target_isolated` | matches §B.3/§B.6.1 close-before-exec and process-attestation fields |
| 10 | `relay_death_target_gets_enosys` | closing the listener wakes the blocked notification with `ENOSYS`; consistent |
| 11 | `resolution_rejects_env_and_shebang_scripts` | matches §B.8 resolution rules; direct shebang accepted, `env`/shell rejected |
| 12 | `existing_generated_run_commands` | the eight commands match the §B.8.5 table (lines 2205-2216) |
| 13 | `ready_notification_race_stress` | 50 iterations, assertions on outcomes; consistent |
| 14 | `target_cannot_open_relay_proc_fds` | matches §B.4.1 (same uid, relay non-dumpable, `CapEff` bit 19 clear, `EACCES`) |
| 15 | `target_pidfd_getfd_denied` | matches §B.4.1 (`PTRACE_MODE_ATTACH_REALCREDS`, `EPERM`) |

### 9.5 Revision 9 self-check

- `AUDIT_ARCH` references: `grep -n 'ARCH'` over the §B.6.0 builder/installer listing shows
  no remaining bare `ARCH` inside `_SECCOMP_SOURCE`.
- Re-ran the `<tmp>/rev8check/sim.py` comparison after the `AUDIT_ARCH` edit: the constants
  and builder blocks execute with no alias, 880/880 prlimit64 cases match HEAD.
- Item 12 edit grew §F.1 item 12 from 44 to 60 lines; the revision 8 location index (§8.6)
  stays valid for content before line 2794, and every index line after that shifts by +16
  (revision 8 index kept as written).
- Not verified in this pass: no real kernel/bwrap run of the design (it is not implemented);
  the unit tests in §F.1 items 1-11 were not re-executed or added (design-only pass).

## Revision 10: independent review of revision 9, editorial sync and implementation-PR plan (2026-12-26)

Scope: audit documents only. No production code, `tests/*`, assertions, skips/xfails, workflow,
generated reports, commits or pushes were changed. `HEAD` stays
`4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`; the unstaged working tree, including
`pqreadiness/harness.py:108`, is left as found.

### 10.1 Editorial sync (this revision)

- Title and Status now say revision 10 and state explicitly that revisions 8, 9 and 10
  changed design and audit documents only, not production code.
- The "Where the audit documents live" paragraph at the top names both repositories and
  both paths: the working-tree copies under `examples/branch-audit-2026-12-24/` and the
  published copies at the root of `vladimirkiyan1256-design/pqreadiness-screenshots`
  `main` (commit `66055f7`, 2026-12-26 07:18:50 UTC).
- Line numbers cited inside §Revision 8 and §Revision 9 keep their original values; the
  header edit above them shifted later content by +13 lines.
- Count sync (2026-12-26): `P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` said the
  `tests/test_languages.py` working-tree diff was 450 insertions; it was corrected to
  **451 insertions, 0 deletions** (`git diff --numstat HEAD -- tests/test_languages.py` →
  `451 0`), matching §Revision 8 of this document.

### 10.2 Independent review results carried into this document

An independent read-only review of revision 9 (commit `66055f7` in the audit repository)
and of the four post-hidden-check changes confirmed:

1. **Four hidden-check changes: keep.** `languages.py` docstring/observations contract
   describes fail-closed duplicate-name and unhashable handling; `test_xmodule_integration.py`
   and `test_languages.py` assertions match the trust boundary set in `integration.py`
   (`observations_trusted: False`, `advisory: True`) and still exercise `reproduced` /
   `not-reproduced` as the advisory `observations_verdict`; `harness.py` docstrings describe
   the untrusted-worker/workpiece boundary. Records with untrusted worker observations must
   not become `confirmed`; earlier assertions that allowed that should not be restored.
2. **`languages.py` duplicate-observation: behaviour change vs HEAD, kept.** Java/Kotlin
   now register the name before render/hash and report any duplicate name as an error
   instead of suppressing only equal `name + digest` pairs. Two different values under one
   name, a failing `toString()`/render, or an unhashable value can no longer hide behind a
   later value; a mandatory observation error must lead to `insufficient`, not `holds` or
   `violation`. Evidence limits: Kotlin runtime cases were skipped without `kotlinc`;
   C/C++ allocation-failure behaviour was verified by code reading only (no fault-injection
   test); the reviewer did not rerun the tests.
3. **`prlimit64` state separation.** Revision 9 design matches committed HEAD `4e6d37f`
   (see §10.3). The unstaged working-tree `(0, 6)` is an error in the implementation, not
   in the design.
4. **Revision 9 design fixes confirmed:** `ARCH` → `AUDIT_ARCH` in both places where a
   `NameError` would have occurred; the no-lowering test checks BPF opcodes; the HEAD
   comparison is pinned to `4e6d37f`; the listener-less filter install is explicit
   (`PR_SET_NO_NEW_PRIVS` then `PR_SET_SECCOMP`); write vs read-only `prlimit64` tests are
   split; the `RLIMIT_NPROC` lowering suggestion is removed.
5. **Mandatory tests 15/15 match §E ↔ §F.2.** Minor contract gap: test
   `initial_exec_succeeds_and_second_exec_denied` expects detail `second-execve-blocked`,
   which is not defined in the design outcomes table; the implementation PR must define it
   or relax that assertion.
6. **Kernel evidence limit.** The 880-case comparison in §9.3 is a local cBPF interpreter
   comparison of two filters, useful for `prlimit64` equivalence but not a kernel
   acceptance test for seccomp/`USER_NOTIF`.

Review verdict: the design documents are developed enough to start an implementation PR,
but P1-C is **not closed**; B1–B6 must not be merged into `main`. The next useful step is
a separate audit of the actual implementation diff before commit or merge.

### 10.3 `prlimit64` state table (do not mix these states)

| State | `PRLIMIT_WRITE_RESOURCES` | Verdict |
|---|---|---|
| Committed HEAD `4e6d37f` | write allowed only for `RLIMIT_CPU` (0); query allowed for any resource; no lowering check | reference policy |
| Unstaged working tree `pqreadiness/harness.py:108` | `(0, 6)` with "lowering only" comment | **error; must be `(0,)` before P1-C implementation lands** |
| Revision 9/10 design (§B.6.0) | `(0,)` | correct |

### 10.4 Implementation-PR plan (not started in this revision)

Ordered; each item is a gate for the next:

1. Fix working-tree `pqreadiness/harness.py:108`: `(0, 6)` → `(0,)`, remove the false
   "lowering only" comment. No committed test pins `(0, 6)`; the new item 12 test (§F.1)
   pins `(0,)`.
2. Add the item 12 tests from §F.1 (builder tests with `AUDIT_ARCH`, installed-filter policy
   test, opcode check, pinned base commit `4e6d37f`).
3. Implement §B.6 `USER_NOTIF` per design: `_SECCOMP_SOURCE`, builder/installer, relay,
   worker path, handshake, cleanup contour. Define the payload detail `second-execve-blocked`
   in the failure-detail table (or relax test 5's assertion in a documented way).
4. Pass the mandatory real-bwrap acceptance gate on x86_64 (§E, the 15 names in §F.2);
   `aarch64` stays fail-closed with `seccomp-user-notif-unsupported`.
5. Keep all existing tests; none deleted or weakened.
6. Independent audit of the actual implementation diff before commit and merge; B1–B6
   stay unmerged until that review passes.

### 10.5 Revision 10 self-check

- Not verified in this revision: no kernel/bwrap acceptance run (`USER_NOTIF` is not
  implemented); the 880-case comparison is an interpreter run, not kernel acceptance;
  Kotlin runtime cases remain skipped without `kotlinc`; the C/C++ malloc-failure path
  has no fault-injection test.
- The 12 passed / 9 skipped and 24 passed numbers cited in §Revision 8 are earlier
  agent-run results; the independent reviewer did not rerun them.
- Edited file: this document only. `P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` was unchanged
  in this revision.

End of revision 10.
