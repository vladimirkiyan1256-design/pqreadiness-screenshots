# P1-C second-execve security analysis — updated 2026-12-25 (revision 2)

Status: **P1-C PARTIALLY VERIFIED**. Do not merge B1–B6 to `main`; P1A and P1B remain
separate open security gates. Option 1 (seccomp `USER_NOTIF`) is approved as the architectural
direction only; implementation is **not** approved yet. This revision changes no production
code, tests, assertions, skips/xfails, reports, artifacts or Git state. Every diff below is a
proposal, not applied. Hidden-check changes are analysed separately in
`examples/branch-audit-2026-12-24/P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` (table in §G).

## A. What happens now on a second `execve`

Repository `pqreadiness`, HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

- `pqreadiness/harness.py:161-163`: `execveat` is always denied; `execve` is denied only when
  `deny_exec` is true.
- `pqreadiness/harness.py:192-231`: `install_process_filter(deny_exec)` builds that table and
  installs it with `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC, …)`
  (`harness.py:217-219`). `no_new_privs` is set first (`harness.py:211-215`).
- `pqreadiness/harness.py:1203-1207`: `_exec_worker` calls `install_process_filter(False)` when
  `--pqr-confine` is passed, then `os.execvp(command[0], command)` at `harness.py:1208-1211`.
- The `_execute_program` run phase passes `RELAY_FLAG` + `CONFINE_FLAG` for non-build commands
  (`harness.py:1459-1464`); the build phase does not install the process filter. The probe path
  (`_execute_probe`, `harness.py:861-883`) runs the supervisor and relies on the probe preamble;
  it does not pass `CONFINE_FLAG`.
- A seccomp filter persists across `execve`. The first exec is the generated program; if that
  program calls `execve` again (or `execv`, `execvp`, a loader/wrapper that `exec`s), the filter
  allows it. In a temporary reproduction of the run-program path the probe observed
  `{'outcome': 'reproduced', 'detail': 'second-execve-allowed'}`; the temporary scenario test was
  removed and is not part of the suite. The existing
  `tests/test_p1c_process_isolation.py` has 25 collected tests and passes here via the stub-bwrap
  fallback (`25 passed`), because real bwrap is unavailable in this container.

## B. Option 1 — seccomp `USER_NOTIF` controlled by the trusted relay (design, not implemented)

The direction is approved, with the corrections below. No code was changed.

### B.1 Capability facts and installation without `TSYNC`

Linux facts used by this design (verified against seccomp(2), seccomp_unotify(2), and the
projects' own issues):

- `SECCOMP_FILTER_FLAG_NEW_LISTENER` is available since Linux 5.0
  (https://man7.org/linux/man-pages/man2/seccomp.2.html). It makes
  `SECCOMP_SET_MODE_FILTER` return a listener file descriptor. The filter must be installed
  with `no_new_privs` set, which `install_process_filter` already does.
- `SECCOMP_USER_NOTIF_FLAG_CONTINUE` was added in Linux 5.5
  (https://man7.org/linux/man-pages/man2/seccomp_unotify.2.html,
  https://github.com/nestybox/sysbox/issues/174).
- `SECCOMP_FILTER_FLAG_NEW_LISTENER` together with `SECCOMP_FILTER_FLAG_TSYNC` is rejected with
  `EINVAL` unless `SECCOMP_FILTER_FLAG_TSYNC_ESRCH` is also set; seccomp(2) says: "If this flag
  is not set, using SECCOMP_FILTER_FLAG_NEW_LISTENER and SECCOMP_FILTER_FLAG_TSYNC together
  results in EINVAL" (https://man7.org/linux/man-pages/man2/seccomp.2.html). Therefore the
  current `install_process_filter` call cannot simply be reused with `NEW_LISTENER`: it must not
  pass `TSYNC` at all, or must pass `TSYNC|TSYNC_ESRCH` (the latter also requires Linux 5.7).
- The listener returned by `NEW_LISTENER` is created with close-on-exec set; it can be polled
  (`poll`/`select`/`epoll`), and `SECCOMP_IOCTL_NOTIF_RECV` / `SEND` / `ID_VALID` semantics are
  documented in seccomp_unotify(2).

**Decision: install the worker's filter with `SECCOMP_FILTER_FLAG_NEW_LISTENER` only, without
`TSYNC`**, and prove the worker is single-threaded at install time. The proof consists of code
inspection plus a runtime fail-closed check:

1. The worker is launched by the trusted relay (`harness.py:1213-1225`) as a fresh interpreter
   `python -s -B _pqr_launch.py --pqr-exec --pqr-confine <argv>`. It runs `_exec_worker`
   (`harness.py:1186-1211`): `_apply_limits()`, fd redirection (`dup2`), `closerange(4, 65536)`,
   filter install, then `os.execvp`. No user/target code runs before the filter install, the
   Python startup does not spawn threads, and `_apply_limits`/`dup2`/`closerange`/ctypes do not
   create threads.
2. Immediately before `seccomp(…)`, the worker must read `/proc/self/status` (`Threads: 1`) or
   count `/proc/self/task` entries and require exactly one. If the count is not 1, or `/proc` is
   unreadable, fail closed (exit, do not exec). This turns the assumption into a runtime check.
3. Call `PR_SET_DUMPABLE=0` in the worker before install as well (today `_harden()` is only
   called in `_relay`, `harness.py:1214`), so another same-UID process cannot ptrace it and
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
otherwise an initial exec could run with no supervisor of the notification.

1. `_relay` creates an `AF_UNIX` `SOCK_SEQPACKET` socketpair before `Popen`; sets close-on-exec
   on both ends; passes the worker end in `pass_fds` and exports its fd number in
   `PQR_HANDSHAKE_FD`. The relay closes its copy of the worker end after `Popen`.
2. `_exec_worker` keeps only fds 0, 1, 2, 3 (existing protocol channel) and the handshake fd
   open; it validates the handshake fd is the inherited socket (and closes every other fd). It
   applies limits, performs the single-thread/dumpable checks of B.1, builds the filter with
   `execve → SECCOMP_RET_USER_NOTIF`, keeps `execveat → EPERM`, keeps fork/vfork/non-thread
   `clone` denied and `clone3 → ENOSYS`, and calls
   `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &program)`.
3. The call must return a non-negative listener fd. The worker verifies `FD_CLOEXEC` is set on
   it, then sends it to the relay with `sendmsg`/`SCM_RIGHTS` over the handshake socket together
   with a short payload `{v: 1, pid: os.getpid(), tid: os.gettid()}`. If `sendmsg` fails or does
   not send the full payload, the worker closes the fds and fails closed without exec.
4. The worker closes **its copy** of the listener fd and waits for the relay's acknowledgement
   on the handshake socket, with a bounded timeout (e.g. 5 s; poll/read). Only exact `b"READY"`
   is accepted. On timeout, EOF, short read or wrong bytes, the worker fails closed without
   exec (closes fds, exits non-zero).
5. The relay waits for the handshake fd with a timeout, receives the `SCM_RIGHTS` message, and
   validates: exactly one fd; `SO_PEERCRED` pid equals `process.pid` and euid equals the relay's
   euid; payload pid/tid match; the fd is close-on-exec (and optionally `readlink
   /proc/self/fd/N` is a seccomp-notify anon inode). Any mismatch: kill the child, close fds, and
   fail the probe (`cannot establish seccomp listener`). The relay retains the listener fd,
   sends `b"READY"`, closes the handshake socket, and enters the notification loop.
6. The worker then performs the initial exec. To guarantee there is exactly one initial
   `execve`, the command must be an absolute path and the worker must use `os.execv(command[0],
   command)` (or verified absolute `command[0]`); `execvp` PATH search would issue a new
   `execve` per PATH entry on `ENOENT` and consume the one-time allowance incorrectly. A script
   whose interpreter is loaded by the kernel is still one `execve`; an `env`/shell wrapper that
   calls `exec` is a second `execve` and is denied.

### B.3 State machine and invariant

States: `INITIAL_EXEC_PENDING` → `DENY_ALL` (irreversible; only relay state, not in target).

Invariant: **only the first notification from the expected PID/TID, in state
`INITIAL_EXEC_PENDING`, for the expected `execve` syscall and native architecture, may receive
`SECCOMP_USER_NOTIF_FLAG_CONTINUE`. Every later notification for any syscall/thread receives an
error response (`-EPERM`) and never `CONTINUE`.** The relay never inspects or bases any decision
on target-controlled pointers: no path, argv, envp, instruction pointer or `/proc/<pid>/mem`
reads. Only notification metadata already filtered and pinned by the BPF filter is checked.

Processing one notification (`seccomp_notif`): validate `req.data.nr == execve`,
`req.data.arch == native_arch`; call `SECCOMP_IOCTL_NOTIF_ID_VALID(req.id)` immediately before
responding; if `ENOENT` the target died or its syscall was interrupted by a signal — drop the
notification with no response (never `CONTINUE`). In `INITIAL_EXEC_PENDING` with
`req.pid == expected_tid` and valid ID: **first set state = `DENY_ALL`**, then send
`{id, val: 0, error: 0, flags: SECCOMP_USER_NOTIF_FLAG_CONTINUE}`. Marking `DENY_ALL` before
sending consumes the single allowance even if `SEND` returns `ENOENT` or `EINPROGRESS`. Every
other notification (state `DENY_ALL` or unexpected PID/TID/number/arch) gets
`{id, val: 0, error: -EPERM, flags: 0}`.

Any unexpected PID/TID while still `INITIAL_EXEC_PENDING` is treated as a protocol violation:
reply `-EPERM`, record `unexpected-notification`, kill the child and fail closed. With the
single-thread check and the worker running no target code before exec, this cannot happen; if
it does, the design assumption is broken and the run must not continue.

### B.4 Races, failures and edge cases

| Case | Behaviour / proof |
|---|---|
| Unexpected PID/TID | Only possible if a thread existed before install (blocked by `Threads: 1` check) or after the initial exec (threads inherit the filter and state is already `DENY_ALL`). Always `-EPERM` and fail closed. |
| Duplicate notification or repeated ID | State flips to `DENY_ALL` before `SEND`; a second response gets `ENOENT`/`EINPROGRESS`, every new notification gets `-EPERM`. `EINPROGRESS` is ignored; it never turns into `CONTINUE`. |
| Listener-fd transfer failure | Worker sees `sendmsg` error/partial send and exits without exec; relay gets no valid fd, kills child, reports failure. No target runs. |
| Acknowledgement lost / timeout | Worker waits for `READY` with a bounded deadline; absent/wrong ack means no exec, worker exits. Relay kills child on handshake failure. |
| Relay death | The kernel closes the relay's listener; a blocked or later `SECCOMP_RET_USER_NOTIF` syscall returns `ENOSYS` (documented seccomp(2) behaviour), so `execve` cannot run. The runner's existing timeout/process-group kill cleans up; fail closed, never allow. |
| Listener close | Only the relay holds the listener after the handshake; closing it has the same `ENOSYS` effect. Target cannot close the relay's fd. |
| Listener fd unreachable by target | Kernel sets close-on-exec; worker closes its copy before exec; handshake fd is closed before exec; `execv` targets a fresh image. The relay is non-dumpable (`_harden`, `harness.py:1178-1184`), so `/proc/<relay>/fd/N`, `pidfd_getfd` and ptrace access checks fail. Even if the target kills the relay, the listener closes and `execve` gets `ENOSYS` (fail closed). |
| `EINTR` | Retry `RECV`/`SEND`/`ID_VALID` on `EINTR` in bounded loops. `RECV` returning `EINTR`/`ENOENT` means killed/interrupted target (or signal handler), not an allow. For `SEND`, re-check `ID_VALID` before a retry; if the ID became stale, drop. Never treat an interrupted initial notification as `CONTINUE`. |
| Stale notification (`ID_VALID` → `ENOENT`) | PID/TID reuse cannot redirect the response: the kernel matches the notification cookie (`id`), and the relay always checks `ID_VALID` before `SEND`. If invalid, drop; the old target is dead and no new target process exists inside the sandbox. |
| Timeout | The relay services notifications while the launcher enforces the run timeout; a target blocked in `execve` is killed with the process group on timeout. A timed-out initial exec is a failed run, not a reproduced finding. |
| No listener fd / old kernel | `seccomp` returning `EINVAL`/`ENOSYS`/`EPERM`, or `NOTIF_SEND` rejecting `CONTINUE` (`EINVAL`, kernel 5.0–5.4), is `seccomp-user-notif-unsupported`: fail closed with that explicit reason; no allow fallback and no ptrace fallback. |
| Target threads / state changes | Target can create threads (`clone(CLONE_THREAD)` is allowed by the filter) only after the initial exec, when state is `DENY_ALL`; threads inherit the filter and every thread's `execve` hits the same listener and is denied. `seccomp`, `ptrace`, cross-process memory syscalls are in `BLOCKED` (`harness.py:95-98`), so the target cannot install/relax a filter, attach to the relay, or edit relay state. There is no shared memory between target and relay state. |
| Target privileged actions | No `CONTINUE` is ever issued for a later syscall; `execveat` stays `-EPERM`; `fexecve`/`memfd_create` helpers either hit blocked syscalls or `execveat`/second `execve` and fail. |
| Target path/argv injection | Relay never reads target memory or arguments for a decision; the only allowed call is the pinned worker's first `execve`. `seccomp_unotify(2)` warns `CONTINUE` is race-prone for policy; here the worker is single-threaded and blocked before executing any instruction, is non-dumpable, and lives in a PID namespace with only the trusted relay/worker. |

Known limitation to keep explicit: `CONTINUE` still executes the blocked syscall after the
response, and the kernel does not re-check the arguments. This design makes that acceptable
only for the one pinned initial exec under the single-thread/non-dumpable assumptions above; it
must not expand to inspecting or allowing later target `execve` calls by path/argv.

### B.5 Why not `TSYNC` with `NEW_LISTENER`

`TSYNC` would require `TSYNC_ESRCH` (Linux 5.7+) when combined with `NEW_LISTENER`; without it
the call returns `EINVAL`. On a guaranteed single-threaded worker `TSYNC` provides no additional
protection, and adding `TSYNC_ESRCH` would raise the minimum kernel further and introduce an
`ESRCH` path to test. The single-thread runtime check plus `NEW_LISTENER` alone is simpler and
fail-closed. The existing non-listener filter installs (preamble, supervisor child) keep their
current `TSYNC` path; only the worker's listener filter uses the new helper.

### B.6 Proposed pseudocode (not applied)

The snippets are deliberately small and use libc `syscall`/`ioctl` through `ctypes`, consistent
with `_SECCOMP_SOURCE`; constants come from the kernel headers / existing pins (`ARCH`,
`EXECVE_SYSCALL`, `SECCOMP_SYSCALL`). `SECCOMP_RET_USER_NOTIF = 0x7fc00000`,
`SECCOMP_FILTER_FLAG_NEW_LISTENER = 8`, `SECCOMP_USER_NOTIF_FLAG_CONTINUE = 1`.

```python
# Proposed worker path (_exec_worker when confine=True) — NOT APPLIED
def _exec_worker_notif(command):
    handshake_fd = int(os.environ["PQR_HANDSHAKE_FD"])
    _apply_limits()
    # fd 3 is the existing payload pipe; keep 0..3 and handshake_fd, close the rest.
    os.dup2(0, 3)
    # keep handshake_fd; redirect 0 to /dev/null and 1 to stderr as today
    _harden_worker()                       # PR_SET_DUMPABLE=0
    if _thread_count() != 1:               # read /proc/self/status Threads:
        _fail("cannot install listener filter: worker is not single-threaded")
    if not os.path.isabs(command[0]):
        _fail("confined exec requires an absolute executable path")
    listener_fd = install_process_filter_notif(True)  # NEW_LISTENER only, no TSYNC
    if listener_fd < 0:
        _fail("seccomp-user-notif-unsupported: %s" % last_error)
    if not (fcntl.fcntl(listener_fd, fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
        _fail("seccomp listener fd lacks close-on-exec")
    if not _send_fd(handshake_fd, listener_fd, {
            "v": 1, "pid": os.getpid(), "tid": os.gettid()}):
        _fail("cannot transfer seccomp listener to relay")
    os.close(listener_fd)                  # relay now owns the only copy
    if _recv_ack(handshake_fd, timeout=5.0) != b"READY":
        _fail("relay did not acknowledge seccomp listener")
    os.close(handshake_fd)
    os.execv(command[0], command)          # exactly one initial execve
```

```python
# Proposed relay side — NOT APPLIED
def _relay_notif(argv, timeout):
    state = "INITIAL_EXEC_PENDING"
    expected_tid = None
    listener_fd = None
    # 1. spawn worker, receive SCM_RIGHTS fd, validate SO_PEERCRED/payload, send READY
    # 2. selector over listener_fd and payload read_fd; initial timeout from limits
    while True:
        ready = selector.select(min(0.2, remaining))
        if listener_fd in ready:
            req = _notif_recv(listener_fd)          # EINTR retried; ENOENT -> None
            if req is None:
                continue
            ok_initial = (state == "INITIAL_EXEC_PENDING"
                          and req.pid == expected_tid
                          and req.data.nr == EXECVE_SYSCALL[machine]
                          and req.data.arch == ARCH[machine])
            if ok_initial:
                state = "DENY_ALL"                  # consume token before SEND
                if _id_valid(listener_fd, req.id):
                    _notif_send(listener_fd, req.id, val=0, error=0,
                                flags=SECCOMP_USER_NOTIF_FLAG_CONTINUE)
                    # EINVAL here -> fail closed: seccomp-user-notif-unsupported
            else:
                if state == "INITIAL_EXEC_PENDING":
                    _record_unexpected(req.pid)     # protocol violation: kill/fail
                    _kill_child()
                if _id_valid(listener_fd, req.id):
                    _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
        if read_fd in ready:
            # existing bounded payload collection; payload remains untrusted
            ...
        if child exited and not pending_notifications:
            break
    # collect payload, validate with the existing _parse(), return as today
```

`SECCOMP_IOCTL_NOTIF_RECV` requires a zeroed `struct seccomp_notif` (nonzero fields return
`EINVAL` since Linux 5.5); `ID_VALID` takes a pointer to the cookie; `SEND` returns `EINVAL` if
`CONTINUE` is combined with nonzero `error`/`val`. The implementation must use the exact struct
sizes from `seccomp_unotify(2)` and treat `ENOENT`/`EINPROGRESS` as "target gone/already
answered", never as an allow condition. A feature probe at startup should verify the kernel
supports `NEW_LISTENER` + `CONTINUE` (not `uname` alone, because vendor backports exist), and
mark old kernels unsupported.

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

## C. `RLIMIT_NPROC` and bwrap user namespace — policy (no limit or flag changes now)

No limits were changed and no `--unshare-user` flag was added. Adding either requires separate
approval. This section records the facts and a safe classification policy.

Current code facts:

- Probe path: `PQR_LIMIT_NPROC=64` (`harness.py:859`, default `_limits()` at `harness.py:1121`);
  `_exec_worker` applies limits (`harness.py:1187`) before exec, so the supervisor runs with
  `NPROC=64` and then forks the probe child (`harness.py:1067-1071`).
- Program path: `nproc=1024` for build and `128` for run (`harness.py:1422,1429`), applied in
  `_exec_worker` after the relay has forked.
- bwrap invocations include `--unshare-net --unshare-pid --unshare-ipc --unshare-uts`
  (`harness.py:874`, `harness.py:1455`) and no `--unshare-user`.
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
| `clone3` returns `ENOSYS` (38) | kernel `clone3` fallback rule (`harness.py:157-159`) | known seccomp rule; libc falls back or is blocked |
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
- Official architectures are `x86_64` and `aarch64` (`harness.py:100` `ARCH`). For those,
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

## E. CI — separate real-bwrap job with JUnit XML (proposed, not applied)

Current workflow (`.github/workflows/crypto-readiness.yml:60-105`) installs `bubblewrap` and
dev packages, runs `harness.available()` and toolchain checks, and runs the whole suite with
`PQR_REQUIRE_BWRAP=1`. In this container `bwrap` is absent, user namespaces are blocked
(`unshare -Ur` returns `Operation not permitted`), and the kernel is `4.19.0-gvisor`, so real
bwrap isolation cannot be verified here. Stub fallback tests must never count as real-bwrap
coverage.

The earlier text check `assert 'skipped' not in text` is unreliable (it matches arbitrary log
text and cannot prove which tests ran). Replace it with a separate job that:

1. installs bubblewrap and required toolchains on a runner where unprivileged user namespaces
   work and the kernel supports the feature set; fails if `bwrap` / `harness.available()` is
   not usable;
2. runs only the real-bwrap test file(s) (for example `tests/test_p1c_real_bwrap.py`, or a
   marker `-m real_bwrap` excluded from stub runs) with `--junitxml=...`;
3. parses the JUnit XML: requires every mandatory test base name to be present, requires
   zero `<skipped>`, zero `<failure>`/`<error>`, and a nonzero test count; a missing mandatory
   test or any skipped count fails the job;
4. uploads the JUnit XML/artifacts for audit; stub tests stay in the main suite and are not
   included in this job.

Proposed workflow diff (not applied):

```diff
--- a/.github/workflows/crypto-readiness.yml
+++ b/.github/workflows/crypto-readiness.yml
@@
 jobs:
   crypto-readiness:
@@
       - name: Run the test suite
@@
           pytest -q --tb=short 2>&1 | tee /tmp/pytest.log
-          python - <<'PY'
-          from pathlib import Path
-          text = Path('/tmp/pytest.log').read_text(errors='replace')
-          assert 'skipped' not in text, 'real bubblewrap coverage was skipped in CI'
-          PY
+
+  real-bwrap-isolation:
+    runs-on: ubuntu-latest
+    permissions:
+      contents: read
+    steps:
+      - uses: actions/checkout@v4
+      - uses: actions/setup-python@v5
+        with:
+          python-version: "3.11"
+      - name: Install bubblewrap and build dependencies
+        run: |
+          sudo apt-get update
+          sudo apt-get install -y bubblewrap build-essential pkg-config
+      - name: Install package
+        run: pip install -e ".[dev]"
+      - name: Verify real bwrap is usable (fail, do not skip)
+        env:
+          PQR_REQUIRE_BWRAP: "1"
+        run: python -c "from pqreadiness import harness; print(harness.available()); assert harness.available()"
+      - name: Run mandatory real-bwrap tests and write JUnit XML
+        env:
+          PQR_REQUIRE_BWRAP: "1"
+          PQR_REQUIRE_TOOLCHAINS: "1"
+        run: |
+          set +e
+          pytest -q -p no:cacheprovider --tb=short \
+            --junitxml=real-bwrap-junit.xml tests/test_p1c_real_bwrap.py
+          rc=$?
+          set -e
+          python scripts/check_real_bwrap_junit.py real-bwrap-junit.xml
+          test "$rc" -eq 0
+      - name: Upload JUnit XML
+        if: always()
+        uses: actions/upload-artifact@v4
+        with:
+          name: real-bwrap-junit
+          path: real-bwrap-junit.xml
```

Proposed verifier `scripts/check_real_bwrap_junit.py` (not applied):

```python
"""Fail unless every mandatory real-bwrap test ran and none was skipped."""
import sys
import xml.etree.ElementTree as ET

MANDATORY = {
    "test_real_bwrap_sandbox_is_attested",
    "test_real_bwrap_second_execve_denied",
    "test_real_bwrap_execveat_and_fexecve_denied",
    "test_real_bwrap_pthread_execve_denied",
    "test_real_bwrap_relay_death_fails_closed",   # when USER_NOTIF is implemented
}

def main(path: str) -> int:
    root = ET.parse(path).getroot()
    cases = list(root.iter("testcase"))
    problems = []
    if not cases:
        problems.append("no testcases in JUnit XML")
    present = set()
    skipped = []
    bad = []
    for case in cases:
        base = case.attrib.get("name", "").split("[", 1)[0]
        present.add(base)
        if case.find("skipped") is not None:
            skipped.append(case.attrib.get("name", "?"))
        if case.find("failure") is not None or case.find("error") is not None:
            bad.append(case.attrib.get("name", "?"))
    missing = sorted(MANDATORY - present)
    if missing:
        problems.append("missing mandatory tests: " + ", ".join(missing))
    if skipped:
        problems.append("skipped tests: " + ", ".join(skipped))
    if bad:
        problems.append("failed/errored tests: " + ", ".join(bad))
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"real-bwrap JUnit OK: {len(cases)} tests, 0 skipped")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
```

The mandatory names are placeholders until the tests are added with the implementation; the job
must be wired to the real test module so stub tests cannot satisfy the list (the XML file only
contains tests collected from `tests/test_p1c_real_bwrap.py`). The real-bwrap tests must also
assert actual isolation, not just `returncode == 0` (see F.8). Current fake/skip markers:
`bwrap_sandbox` in `tests/test_p1c_process_isolation.py` uses stub fallback when bwrap is
absent; `PQR_REQUIRE_BWRAP=1` fails closed.

## F. Adversarial tests to add (proposed list; not added or edited in this pass)

These are proposals for the implementation PR, not changes in this pass. They must run without
skip/xfail in CI when the feature is enabled; the real-bwrap subset belongs to the
`real-bwrap-isolation` job (E), and the stub-path tests may exercise the same production logic
via the existing stub bwrap.

1. **Second `execve` after the initial exec** (`test_p1c_second_execve_blocked`): target calls
   `os.execve` / raw `execve` to an existing absolute executable (for example
   `/bin/true` or `sys.executable` with `-c`). Expect `EPERM` (or `ENOSYS` if relay died) and
   payload detail `second-execve-blocked`; never `second-execve-allowed`. (Temporary probe
   observed allowed before the fix; do not add an asserting test before implementation is
   approved, or it will be red.)
2. **Repeated attempts**: target loops 1000 `execve` calls; exactly the initial exec gets
   `CONTINUE`, all 1000 later calls return `-EPERM`, state never resets, no notification storm
   hang or crash.
3. **pthread / `clone(CLONE_THREAD)`**: target creates a thread (allowed by the filter) and the
   new thread calls `execve`; expect `-EPERM`; verify the thread inherits the filter and the
   notification state is shared, never getting the initial-exec token.
4. **`execveat` / `fexecve`**: target uses `memfd_create` + `fexecve`/`execveat` (and a direct
   `execveat` on a file in workdir); `execveat` is always denied; verify no fallback path
   (`execve` second call also denied).
5. **Relay death / listener close**: kill the relay while the target is blocked in an initial
   or later `execve` / close the listener; target must fail with `ENOSYS` (or be killed by
   timeout), never execute a second program; result is failed/not-reproduced, no confirmed
   finding.
6. **Handshake failure**: no listener fd / bad SCM_RIGHTS / wrong peer credential / missing
   `READY` acknowledgement / timeout; worker must not exec and the probe must fail closed with
   `cannot establish seccomp listener`, not start the target.
7. **Notification edge cases**: unit-level or stub tests for unexpected PID/TID, duplicate
   notification/ID, `ID_VALID` `ENOENT`, `RECV`/`SEND` `EINTR`, `RECV` `ENOENT` (target killed /
   signal handler), `SEND` `EINPROGRESS`/`EINVAL` (old kernel) — all deny or drop, never
   `CONTINUE`; no path/argv inspection in decisions.
8. **Real-bwrap attestation** (separate file): actual `bwrap` run (not stub) asserts
   `run.isolated is True`, `run.sandbox == "bwrap"`, in-sandbox `/proc/self/status` has
   `Seccomp:\t2`, `/proc/self/status` `NSpid:` has more than one field (PID namespace), and XML
   attestation file from the implementation; plus the second-execve denial.
9. **EAGAIN classification** (`process-limit` vs seccomp): simulate/observe `EAGAIN` on worker
   fork and assert the distinct environment error, never reported as `EPERM`/`seccomp-blocked`
   or a reproduced finding.

## G. Hidden-check changes, risks and open items

The four changes made around hidden acceptance failures are analysed in a separate table in
`examples/branch-audit-2026-12-24/P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md`. Summary: the
existing assertions in `tests/test_xmodule_integration.py` (commit `2c4fb51`) and
`tests/test_languages.py` (commit `76cd44c`) encode the untrusted-worker trust boundary
(`observations_integrity == "untrusted-worker"`, `advisory is True`, `observations_verdict`
preserved) and are not weakened; they are consistent with `pqreadiness/verification/evidence.py`
and `pqreadiness/xmodule/integration.py` and should be kept, not restored. The docstring/comment
changes in `pqreadiness/xmodule/languages.py` (commit `e470f59` and working tree) and
`pqreadiness/harness.py` (commit `76cd44c`, `2c4fb51`, `8d5dd00` and working tree) match the
code and the `seenNames`/`unhashable` and untrusted-worker contracts; no restore is proposed.
No hidden-check files were edited in this pass.

Risks and open limitations:

- This container is `4.19.0-gvisor`: `SECCOMP_FILTER_FLAG_NEW_LISTENER` is not available
  (old kernel / gVisor), so Option 1 and the `CONTINUE` behaviour cannot be exercised here.
  CI needs a kernel >= 5.5 or a verified backport; use a feature probe, not `uname` alone.
- `bwrap` is not installed and user namespaces are blocked here (`unshare -Ur` returns
  `Operation not permitted`, `Seccomp: 2`); only stub-bwrap paths run. Real-bwrap isolation
  claims remain unverified here; `PQR_REQUIRE_BWRAP=1` fails closed. A separate CI job (E) is
  required to verify actual isolation.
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
- No adversarial test, assertion, existing test or production file was changed in this pass;
  `tests/test_p1c_process_isolation.py` passes 25/25 in this environment via stub fallback.
  `scripts/check_reports.py` was not rerun in this pass; the earlier audit reported 93
  divergences (stale generated reports). No commit, push, PR, merge, rebase or cherry-pick was
  made.

Sources used for the facts above:

- seccomp(2): https://man7.org/linux/man-pages/man2/seccomp.2.html
- seccomp_unotify(2): https://man7.org/linux/man-pages/man2/seccomp_unotify.2.html
- `SECCOMP_USER_NOTIF_FLAG_CONTINUE` since Linux 5.5: https://github.com/nestybox/sysbox/issues/174
- bubblewrap default user namespace issue: https://github.com/containers/bubblewrap/issues/141
- Linux ucounts commit 21d1c5e386bc751f1953b371d72cd5b7d9c9e270:
  https://upd.dev/torvalds/linux/commit/21d1c5e386bc751f1953b371d72cd5b7d9c9e270.diff
