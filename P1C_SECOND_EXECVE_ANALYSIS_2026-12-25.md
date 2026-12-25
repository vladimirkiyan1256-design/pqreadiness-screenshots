# P1-C second-execve security analysis — updated 2026-12-25 (revision 4)

Status: **P1-C PARTIALLY VERIFIED**. Do not merge B1–B6 to `main`; P1A and P1B remain
separate open security gates. Option 1 (seccomp `USER_NOTIF`) is approved as the architectural
direction only; implementation is **not** approved yet. This revision changes no production
code, tests, assertions, skips/xfails, reports, artifacts or Git state. Every diff below is a
proposal, not applied. Hidden-check changes are analysed separately in
`examples/branch-audit-2026-12-24/P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` (table in §G).

Revision 4 changes, compared with revision 3 (only this report was edited; no code, tests,
pqreadiness-out artifacts or Git state were changed):

- §B.3 is replaced by an explicit three-state machine (`INITIAL_EXEC_PENDING` → `DENY_ALL`,
  `ABORTED`) with a full transition table, and by the proof that only the first notification
  from the expected worker can receive `CONTINUE`. It distinguishes `seccomp_notif.pid`
  (kernel TID, `task_pid_vnr`) from `SCM_CREDENTIALS.pid` (kernel TGID, `task_tgid_vnr`),
  states the single-thread equality invariant (`TID == TGID == process.pid`), and shows why a
  second `execve` from the same main-thread TID after exec is denied only by the consumed state.
- §B.3 and §B.4 confirm that after the initial exec every notification from any TID, including
  threads created with `clone(CLONE_THREAD)` (pthreads), is always refused with `-EPERM`, and
  that an unexpected notification in `INITIAL_EXEC_PENDING` moves to `ABORTED` (it can no
  longer leave the single allowance waiting for a later notification).
- §B.2 step 6 and §B.6 require an absolute executable path validated before filter install and
  handshake, `os.execv` with the validated path, and forbid `execvp`/PATH search; the current
  `os.execvp` at `harness.py:1208-1211` must be replaced when implemented.
- §B.4 marks the PID-namespace identity check as a **mandatory real-bwrap CI gate** (§E, §F,
  §G): relay and worker must be in the same PID namespace, and the real-bwrap test must assert
  `SCM_CREDENTIALS.pid == Popen.pid`, `req.pid == expected_tid`, single-thread `TID == TGID`,
  absolute-path `execv`, same-TID second-execve denial and pthread-execve denial.
- §H records the investigation of the deleted scratch path
  `/tmp/pqreadiness-screenshots-sync` (command, time, git facts, recoverability and a
  read-only recovery plan); nothing was restored or deleted by this revision.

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
   filter install, then `os.execvp` (current HEAD; the revision 4 design replaces the last
   step with an absolute-path check before filter install and `os.execv`, §B.2 step 6, §B.6).
   No user/target code runs before the filter install, the Python startup does not spawn
   threads, and `_apply_limits`/`dup2`/`closerange`/ctypes do not create threads.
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

1. `_relay` creates an `AF_UNIX` `SOCK_SEQPACKET | SOCK_CLOEXEC` socketpair before `Popen`, and
   immediately sets `SO_PASSCRED = 1` on its own end (`setsockopt`), before any child exists.
   It passes the worker end in `pass_fds` and its fd number in `PQR_HANDSHAKE_FD`, then closes
   its copy of the worker end right after `Popen`. The flag must be set before `Popen` (here:
   before any message can be sent): a plain message sent before the receiver has `SO_PASSCRED`
   is still delivered after the flag is set, with a placeholder `SCM_CREDENTIALS`
   `(0, overflowuid, overflowgid)` — measured `(0, 65534, 65534)` on Linux 4.19 — never a
   valid credential.
2. `_exec_worker` keeps only fds 0, 1, 2, 3 (existing protocol channel) and the handshake
   socket: it dups the inherited handshake fd to a fixed slot (fd 4) and closes everything
   else. It validates fd 4 before installing the filter — `fstat` says socket, `SO_TYPE ==
   SOCK_SEQPACKET`, and `SO_PEERCRED.pid == os.getppid()` (the socketpair creator is the relay,
   which is the worker's parent; this checks the inherited socket, not any message). It applies
   limits, performs the single-thread/dumpable checks of B.1, builds the filter with
   `execve → SECCOMP_RET_USER_NOTIF`, keeps `execveat → EPERM`, keeps fork/vfork/non-thread
   `clone` denied and `clone3 → ENOSYS`, and calls
   `seccomp(SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_NEW_LISTENER, &program)`.
3. The call must return a non-negative listener fd. The worker verifies `FD_CLOEXEC` is set on
   it, then sends it to the relay with `sendmsg`/`SCM_RIGHTS` over the handshake socket together
   with a short payload `{v: 1, pid: os.getpid(), tid: os.gettid()}`. The worker does **not**
   attach `SCM_CREDENTIALS`: with `SO_PASSCRED` set on the relay end, the kernel attaches the
   sender's credentials itself — sender's PID (thread-group id), real user ID, real group ID
   (unix(7)). If `sendmsg` fails or does not send the full payload, the worker closes the fds
   and fails closed without exec.
4. The worker closes **its copy** of the listener fd and waits for the relay's acknowledgement
   on the handshake socket, with a bounded timeout (e.g. 5 s; `select`/`poll` + `recvmsg`). It
   requires `msg_flags == 0` (no `MSG_TRUNC`/`MSG_CTRUNC`), no ancillary data, and exactly
   `b"READY"`. On timeout, EOF, short read, extra bytes or wrong bytes, the worker fails closed
   without exec (closes fds, exits non-zero).
5. The relay waits for the handshake socket with a bounded deadline (`select`/`poll`) and reads
   exactly one message with `recvmsg(256, CMSG_SPACE(4) + CMSG_SPACE(12), MSG_CMSG_CLOEXEC)`:
   one fd slot plus 12 bytes for `struct ucred`. Validation, before trusting anything:
   - `MSG_CTRUNC` or `MSG_TRUNC` set: reject. With a too-small control buffer the kernel can
     install a subset of fds and truncate the credential record (measured: 3 fds with room for
     credentials + 1 fd gives `MSG_CTRUNC` and 1 installed fd; an even smaller buffer leaves an
     8-byte `SCM_CREDENTIALS` record). Close every fd found in any `SCM_RIGHTS` record.
   - Ancillary records: only `(SOL_SOCKET, SCM_RIGHTS)` and exactly one
     `(SOL_SOCKET, SCM_CREDENTIALS)` of 12 bytes are accepted. Any other level/type, a second
     credentials record, or a wrong length: reject.
   - Credentials: `struct ucred` is `(pid, uid, gid)`. Require `pid > 0`,
     `pid == process.pid` (the kernel-filled TGID of the sender), `uid == os.getuid()`,
     `gid == os.getgid()`. The relay and the worker share the bwrap PID namespace
     (`--unshare-pid`, `harness.py:874`; bwrap puts the relay under its PID-1 monitor), and the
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
6. The worker then performs the initial exec. To guarantee there is exactly one initial
   `execve`, the executable must be an absolute path and the worker must call
   `os.execv(path, argv)` with the exact validated `path`; PATH search is forbidden:
   - Validation happens **before** the filter is installed and before the handshake, both in
     the relay/config parsing and again in the worker: `command[0]` must be a non-empty `str`,
     start with `/`, contain no NUL byte, and pass `os.path.isabs`. A bare name (`python3`),
     a relative path (`./prog`), an empty string or anything that would need lookup fails
     closed with `confined exec requires an absolute executable path` before any listener,
     handshake message or `execve`.
   - The worker calls `os.execv(path, argv)` (or `os.execve(path, argv, env)` with an explicit
     env — both are a single `execve` with no `PATH` lookup) with that exact string; never
     `os.execvp`, `os.execvpe`, `shutil.which` or a shell. `PATH` is
     environment-controlled and `execvp` issues a separate `execve` for each `PATH` entry on
     `ENOENT`; with a one-shot `CONTINUE` allowance the first failed lookup would consume the
     state transition (or, worse, allow a different `PATH` entry). The code must not contain
     any `execvp`/`PATH` resolution on the confined path.
   - The current implementation at HEAD calls `os.execvp(command[0], command)` in
     `_exec_worker` (`pqreadiness/harness.py:1208-1211`). That line must be replaced by the
     validated-absolute + `os.execv` call when Option 1 is implemented; this report does not
     change it.
   - The environment passed to `execv` is the worker's current `os.environ` (not a shell);
     nothing in the design depends on `PATH`. A script whose interpreter is loaded by the
     kernel is still one `execve`; an `env`/shell wrapper that calls `exec` is a second
     `execve` and is denied.
   - Immediately before `os.execv`, the worker re-checks the same absolute-path condition and
     the single-thread invariant (`/proc/self/status` `Threads: 1`, or `gettid() == getpid()`),
     and exits without exec if either changed after `READY` (defence in depth; no target code
     has run yet, so it should never change).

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

Run in `/tmp/p1c-cred-repro/repro.py` with `python3 -u repro.py` on this container:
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
  `--unshare-pid` namespace (`harness.py:874`; relay launched at `harness.py:1455`), so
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
  invariant explicitly (`gettid() == getpid()` in the worker at install; `Threads: 1` in
  `/proc/self/status` before `execv`), not assume it silently.
- The payload's `pid`/`tid` fields are only cross-checked against the kernel-filled value and
  never trusted on their own.

#### States

State is a relay-local variable, initialized only after the handshake validates (§B.2). The
target cannot read or write it (separate address space, non-dumpable relay, blocked
`ptrace`/`process_vm_*`/`seccomp` syscalls, §B.4).

| State | Meaning | Terminal? |
|---|---|---|
| `INITIAL_EXEC_PENDING` | Initial state after a validated handshake. The single `CONTINUE` allowance is unspent. | no |
| `DENY_ALL` | The allowance has been consumed (set **before** sending `CONTINUE`). Every notification from any TID is answered `-EPERM`; no path back to `CONTINUE`. | yes (allow-wise) |
| `ABORTED` | Protocol violation or setup failure: child must be killed, no `CONTINUE` may ever be sent, notification loop ends with a failed probe. | yes |

#### Exact transitions (one `RECV` at a time)

`ID_VALID` means `SECCOMP_IOCTL_NOTIF_ID_VALID(req.id)` succeeds; it is called immediately
before every `SEND`. `EINTR` retries `RECV`/`SEND`/`ID_VALID` in bounded loops.

| Current state | Condition on the received notification | Action (in this order) | Next state |
|---|---|---|---|
| `INITIAL_EXEC_PENDING` | `req.data.nr == execve`, `req.data.arch == native_arch`, `req.pid == expected_tid`, `ID_VALID` succeeds | 1. set `state = DENY_ALL`; 2. `SEND {id, val: 0, error: 0, flags: CONTINUE}`. If `SEND` returns `ENOENT` or `EINPROGRESS`: ignore, never retry `CONTINUE`. If `SEND` returns `EINVAL`/`ENOSYS` (`CONTINUE` unsupported on 5.0–5.4): fail closed as `seccomp-user-notif-unsupported`, kill child. | `DENY_ALL` (or `ABORTED` on unsupported `CONTINUE`) |
| `INITIAL_EXEC_PENDING` | Any other notification: `req.pid != expected_tid`, wrong `nr` (any other `USER_NOTIF` syscall), wrong `arch`, or `ID_VALID` returns `ENOENT` (stale/interrupted/died) | Set `state = ABORTED` **before any reply**; if the ID is still valid `SEND {id, val: 0, error: -EPERM, flags: 0}`; record `unexpected-notification`; kill child; fail the probe. No `CONTINUE`. | `ABORTED` |
| `DENY_ALL` | Any notification, any `req.pid` (leader or any thread TID), any `nr`/`arch` | Never `CONTINUE`. If `ID_VALID` succeeds: `SEND {id, val: 0, error: -EPERM, flags: 0}`. If `ID_VALID` returns `ENOENT` (or `SEND` returns `ENOENT`/`EINPROGRESS`): drop, no response. Remain here permanently. | `DENY_ALL` |
| `ABORTED` | anything (if the loop is still running) | No `SEND` with `CONTINUE`; listener closed / child killed; exit loop with failure. | `ABORTED` |

`execveat` is denied in the BPF filter (`SECCOMP_RET_ERRNO`, `harness.py:161-163`) and never
produced a notification, so it cannot consume or bypass the allowance. `RECV` errors other
than `EINTR` end the loop fail-closed (child killed); `ABORTED` is sticky.

Invariant: **only the first notification from the expected worker, in state
`INITIAL_EXEC_PENDING`, for the expected `execve` syscall and native architecture, with a valid
notification id, may receive `SECCOMP_USER_NOTIF_FLAG_CONTINUE`. Every later notification for
any syscall or any TID, including after the initial exec, receives `-EPERM` and never
`CONTINUE`.** The relay never bases a decision on target-controlled pointers: no path, argv,
envp, instruction pointer or `/proc/<pid>/mem` reads. Only kernel-filled notification metadata
(`nr`, `arch`, `pid`, `id`) is checked.

#### Proof: only the first notification from the expected worker can get `CONTINUE`

1. **Single site.** `CONTINUE` is sent in exactly one row of the table: the transition
   `INITIAL_EXEC_PENDING → DENY_ALL`, and only after all four guards hold (`nr`, `arch`,
   `req.pid == expected_tid`, `ID_VALID`). There is no other `SEND` with `flags` containing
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
4. **First-only and no rollback.** The matching transition sets `state = DENY_ALL` *before*
   `SEND`; the allowance cannot be re-armed. If `SEND` returns `ENOENT`/`EINPROGRESS` the state
   stays `DENY_ALL` and `CONTINUE` is never retried. Thus at most one `CONTINUE` is sent for
   the lifetime of the listener.
5. **Any non-matching notification while pending aborts.** A wrong TID, wrong syscall/arch or
   stale ID in `INITIAL_EXEC_PENDING` sets `ABORTED` before replying, kills the child and fails
   the probe. The relay never "waits for the next notification" after a violation, so there is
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
- The target may create threads after exec (`clone(CLONE_THREAD)` is not denied by the BPF
  filter). `seccomp(2)`: filters are inherited by children/threads created with `clone(2)`,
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
| Second `execve` from the same main-thread TID after initial exec | After `execve` the main thread keeps its TID, so `req.pid == expected_tid` again. Denied only because `state` was set to `DENY_ALL` before the first `CONTINUE`; the state check must never be reduced to a PID check. |
| pthread / `clone(CLONE_THREAD)` `execve` | Allowed to create the thread; threads inherit the filter and share its listener. `req.pid` is the new thread's TID (`task_pid_vnr`), which differs from the leader's TGID (`expected_tid`), and the state is already `DENY_ALL`. Always `-EPERM`; never `CONTINUE`. |
| Duplicate notification or repeated ID | State flips to `DENY_ALL` before `SEND`; a second response gets `ENOENT`/`EINPROGRESS`, every new notification gets `-EPERM`. `EINPROGRESS` is ignored; it never turns into `CONTINUE`. |
| Listener-fd transfer failure | Worker sees `sendmsg` error/partial send and exits without exec; relay gets no valid fd, kills child, reports failure. No target runs. |
| Acknowledgement lost / timeout | Worker waits for `READY` (`recvmsg`, no flags, no ancdata, exact bytes) with a bounded deadline; absent/wrong ack means no exec, worker exits. Relay kills child on handshake failure. |
| Sender identity (`SO_PEERCRED`) | Never used to authenticate a message. On a pre-`Popen` socketpair `SO_PEERCRED` is the creator's (relay's) pid on both ends (measured); `SO_PEERCRED.pid == process.pid` never holds. The worker checks `SO_PEERCRED.pid == os.getppid()` once on its inherited socket (creator = parent relay), nothing more. |
| Missing / placeholder `SCM_CREDENTIALS` | A message sent before `SO_PASSCRED` was set, or read at EOF, arrives with `(0, overflowuid, overflowgid)` (measured `(0, 65534, 65534)`). The relay requires one 12-byte record with `pid == process.pid > 0`, `uid == os.getuid()`, `gid == os.getgid()`; otherwise kill child and fail closed. `SO_PASSCRED` is set right after `socketpair()`, before `Popen`, so no worker message can precede it. |
| Sender-supplied (forged) `SCM_CREDENTIALS` | Kernel `scm_check_creds` (net/core/scm.c:49-59; unix(7)): uid/gid must be the sender's real/effective/saved ids and pid its own TGID unless it holds `CAP_SYS_ADMIN` in the PID namespace's user namespace. Measured as uid 1000, `CapEff: 0`: explicit `pid = ppid` and explicit `uid = 0` → `EPERM`. The worker has no capabilities (bwrap here does not unshare the user namespace; `NoNewPrivs: 1`) and does not send `SCM_CREDENTIALS` at all. |
| Truncated ancillary data (`MSG_CTRUNC`) | Control buffer smaller than the ancillaries sent: the kernel sets `MSG_CTRUNC` and may install a subset of fds (measured: 3 fds with room for credentials + 1 fd → `MSG_CTRUNC`, 1 fd installed; buffer for credentials only → `MSG_CTRUNC`, credentials cut to 8 bytes). The relay rejects any `MSG_CTRUNC`/`MSG_TRUNC` and closes every fd found in every `SCM_RIGHTS` record. |
| Multiple, zero or extra fds | Two `SCM_RIGHTS` cmsgs in one `sendmsg` are merged into one record with 2 fds (measured); an empty `SCM_RIGHTS` cmsg sends no record (measured). The relay requires total fd count == 1 and rejects any other cmsg level/type (unknown types are `EINVAL` at send, measured). |
| Invalid or repeated handshake message | The relay reads exactly one message and never skips one. Wrong pid (`SCM_CREDENTIALS.pid != process.pid`), wrong/duplicate-key payload, wrong length, or unexpected cmsg: kill child and fail (`cannot establish seccomp listener`); no `READY` is sent, so the worker never execs. |
| Worker in a different PID namespace (**mandatory real-bwrap CI gate**) | Not the current layout: the relay and the worker share the bwrap PID namespace (`--unshare-pid`, `harness.py:874`; relay launched at `harness.py:1455`). `SCM_CREDENTIALS.pid`, `seccomp_notif.pid` and `Popen.pid` are all `pid_vnr` values in that one namespace; if bwrap flags ever changed so they differed, the equality would fail closed and the check must be re-derived — never relaxed. The real-bwrap CI job must assert that relay and worker have the same `/proc/<pid>/ns/pid` inode and fail (not skip) if `bwrap`/PID namespaces are unavailable (`PQR_REQUIRE_BWRAP=1`, §E). Not verified in this container. |
| Relative or PATH-resolved executable | Must never reach the filter: the command is validated as an absolute path before filter install and handshake, and the worker calls `os.execv` with that exact path. `os.execvp`/`execvpe`/`shutil.which` are forbidden on the confined path because `PATH` search can issue multiple `execve` calls and consume the one-shot allowance. Current HEAD uses `os.execvp` (`harness.py:1208-1211`) and must be replaced when implemented. |
| Relay death | The kernel closes the relay's listener; a blocked or later `SECCOMP_RET_USER_NOTIF` syscall returns `ENOSYS` (documented seccomp(2) behaviour), so `execve` cannot run. The runner's existing timeout/process-group kill cleans up; fail closed, never allow. |
| Listener close | Only the relay holds the listener after the handshake; closing it has the same `ENOSYS` effect. Target cannot close the relay's fd. |
| Listener fd unreachable by target | Kernel sets close-on-exec; worker closes its copy before exec; handshake fd is closed before exec; `execv` targets a fresh image. The relay is non-dumpable (`_harden`, `harness.py:1178-1184`), so `/proc/<relay>/fd/N`, `pidfd_getfd` and ptrace access checks fail. Even if the target kills the relay, the listener closes and `execve` gets `ENOSYS` (fail closed). |
| `EINTR` | Retry `RECV`/`SEND`/`ID_VALID` on `EINTR` in bounded loops. `RECV` returning `ENOENT` (or `None` after retries) while `INITIAL_EXEC_PENDING` means the initial call is lost/interrupted: set `ABORTED`, kill the child, fail; never `CONTINUE`. In `DENY_ALL`, `RECV`/`SEND` `EINTR`/`ENOENT` is not an allow and is dropped. Never treat an interrupted initial notification as `CONTINUE`. |
| Stale notification (`ID_VALID` → `ENOENT`) | PID/TID reuse cannot redirect the response: the kernel matches the notification cookie (`id`), and the relay checks `ID_VALID` immediately before `SEND`. In `DENY_ALL` an invalid ID is dropped (old target dead; no new target process inside the sandbox). In `INITIAL_EXEC_PENDING` an invalid ID is a protocol failure: set `ABORTED`, kill the child, fail; no `CONTINUE`. |
| Timeout | The relay services notifications while the launcher enforces the run timeout; a target blocked in `execve` is killed with the process group on timeout. A timed-out initial exec is a failed run, not a reproduced finding. |
| No listener fd / old kernel | `seccomp` returning `EINVAL`/`ENOSYS`/`EPERM`, or `NOTIF_SEND` rejecting `CONTINUE` (`EINVAL`, kernel 5.0–5.4), is `seccomp-user-notif-unsupported`: fail closed with that explicit reason; no allow fallback and no ptrace fallback. |
| Target threads / state changes | Target can create threads (`clone(CLONE_THREAD)` is allowed by the filter) only after the initial exec, when state is `DENY_ALL`; threads inherit the filter and share its listener, `req.pid` is the calling thread's TID (`task_pid_vnr`) and differs from the leader's TGID, and every thread's `execve` hits the same listener and is denied with `-EPERM`. `seccomp`, `ptrace`, cross-process memory syscalls are in `BLOCKED` (`harness.py:95-98`), so the target cannot install/relax a filter, attach to the relay, or edit relay state. There is no shared memory between target and relay state. |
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
    hs = int(os.environ["PQR_HANDSHAKE_FD"])
    if hs in (0, 1, 2, 3):                 # 3 becomes the payload pipe below
        _fail("invalid handshake fd")
    _apply_limits()
    os.dup2(0, 3)                          # fd 3 is the existing payload pipe (stdin=pipe)
    os.dup2(hs, 4, inheritable=False)      # fixed handshake slot, close-on-exec
    os.closerange(5, 65536)                # closes the inherited hs if hs >= 5
    hs_sock = socket.socket(fileno=4)      # 0 is redirected to /dev/null as today
    st = os.fstat(4)
    peer = struct.unpack("iII", hs_sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    if (not stat.S_ISSOCK(st.st_mode)
            or hs_sock.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE) != socket.SOCK_SEQPACKET
            or peer[0] != os.getppid()):   # socketpair creator must be the parent relay
        _fail("invalid handshake socket")
    _harden_worker()                       # PR_SET_DUMPABLE=0
    if _thread_count() != 1:               # read /proc/self/status Threads:
        _fail("cannot install listener filter: worker is not single-threaded")
    if os.gettid() != os.getpid():         # TID == TGID is the identity invariant
        _fail("cannot install listener filter: worker is not single-threaded")
    exec_path = command[0]
    if (not isinstance(exec_path, str) or not exec_path
            or "\0" in exec_path or not exec_path.startswith("/")
            or not os.path.isabs(exec_path)):
        _fail("confined exec requires an absolute executable path")
    # No PATH lookup anywhere on this path: no execvp/execvpe, no shutil.which, no shell.
    listener_fd = install_process_filter_notif(True)  # NEW_LISTENER only, no TSYNC
    if listener_fd < 0:
        _fail("seccomp-user-notif-unsupported: %s" % last_error)
    if not (fcntl.fcntl(listener_fd, fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
        _fail("seccomp listener fd lacks close-on-exec")
    payload = json.dumps({"v": 1, "pid": os.getpid(), "tid": os.gettid()}).encode("ascii")
    # SCM_RIGHTS only. SO_PASSCRED on the relay end makes the kernel attach SCM_CREDENTIALS.
    sent = hs_sock.sendmsg([payload], [(socket.SOL_SOCKET, socket.SCM_RIGHTS,
                                        array.array("i", [listener_fd]))])
    if sent != len(payload):
        _fail("cannot transfer seccomp listener to relay")
    os.close(listener_fd)                  # relay now owns the only copy
    if not _recv_ready(hs_sock, timeout=5.0):
        _fail("relay did not acknowledge seccomp listener")
    hs_sock.close()
    # Re-check the invariants after READY, immediately before the single initial execve.
    if _thread_count() != 1 or os.gettid() != os.getpid():
        _fail("worker changed thread state before exec")
    if not os.path.isabs(exec_path) or "\0" in exec_path:
        _fail("confined exec requires an absolute executable path")
    # os.execv takes the exact absolute path: one execve, no PATH search.
    # (HEAD currently calls os.execvp in _exec_worker, harness.py:1208-1211; replace, do not port.)
    os.execv(exec_path, [exec_path, *command[1:]])  # exactly one initial execve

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
        return flags == 0 and not anc and data == b"READY"
```

```python
# Proposed relay helpers — NOT APPLIED
_UCRED = struct.Struct("iII")              # struct ucred: pid, uid, gid (12 bytes)
_HS_CTL = socket.CMSG_SPACE(4) + socket.CMSG_SPACE(_UCRED.size)  # 1 fd slot + creds

class _HandshakeError(Exception):
    pass

def _reject_duplicate_keys(pairs):
    if len(pairs) != len({k for k, _ in pairs}):
        raise _HandshakeError("duplicate key in handshake payload")
    return dict(pairs)

def _recv_listener_fd(sock, process, deadline):
    """One message, fully validated; closes every received fd on failure."""
    fds = []
    try:
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([sock], [], [], left)[0]:
                raise _HandshakeError("handshake timeout")
            try:
                data, anc, flags, _ = sock.recvmsg(256, _HS_CTL, socket.MSG_CMSG_CLOEXEC)
                break
            except InterruptedError:
                continue
        creds = None
        for level, ctype, cdata in anc:
            if (level, ctype) == (socket.SOL_SOCKET, socket.SCM_RIGHTS):
                if len(cdata) % 4:
                    raise _HandshakeError("malformed SCM_RIGHTS record")
                fds.extend(array.array("i", cdata))
            elif (level, ctype) == (socket.SOL_SOCKET, socket.SCM_CREDENTIALS):
                if creds is not None or len(cdata) != _UCRED.size:
                    raise _HandshakeError("malformed SCM_CREDENTIALS record")
                creds = _UCRED.unpack(cdata)
            else:
                raise _HandshakeError("unexpected ancillary data")
        if flags & (socket.MSG_CTRUNC | socket.MSG_TRUNC):
            raise _HandshakeError("truncated handshake message")
        if creds is None:
            raise _HandshakeError("missing SCM_CREDENTIALS")
        pid, uid, gid = creds
        if pid <= 0 or pid != process.pid:
            raise _HandshakeError("sender is not the spawned worker")
        if uid != os.getuid() or gid != os.getgid():
            raise _HandshakeError("sender uid/gid mismatch")
        if len(fds) != 1:
            raise _HandshakeError("expected exactly one listener fd")
        try:
            payload = json.loads(data.decode("ascii"), object_pairs_hook=_reject_duplicate_keys)
        except (UnicodeDecodeError, ValueError) as exc:
            raise _HandshakeError("payload is not ASCII JSON: %s" % exc)
        if (not isinstance(payload, dict) or set(payload) != {"v", "pid", "tid"}
                or any(type(v) is not int for v in payload.values())
                or payload["v"] != 1 or payload["pid"] != pid or payload["tid"] != pid):
            raise _HandshakeError("payload does not match the authenticated worker")
        if not (fcntl.fcntl(fds[0], fcntl.F_GETFD) & fcntl.FD_CLOEXEC):
            raise _HandshakeError("listener fd lacks close-on-exec")
        return fds.pop()
    finally:
        for fd in fds:
            try:
                os.close(fd)
            except OSError:
                pass
```

```python
# Proposed relay side — NOT APPLIED
def _relay_notif(argv, timeout):
    state = "INITIAL_EXEC_PENDING"
    listener_fd = None
    parent_end, worker_end = socket.socketpair(
        socket.AF_UNIX, socket.SOCK_SEQPACKET | socket.SOCK_CLOEXEC)
    parent_end.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)   # BEFORE Popen
    read_fd, write_fd = os.pipe()                  # existing payload channel
    env = dict(os.environ, PQR_HANDSHAKE_FD=str(worker_end.fileno()))
    process = subprocess.Popen(                    # plus cwd/preexec/limits args as today
        [sys.executable, "-s", "-B", _launcher_path(), "--pqr-exec", "--pqr-confine", *argv],
        stdin=write_fd, pass_fds=(write_fd, worker_end.fileno()), env=env)
    os.close(write_fd)
    worker_end.close()
    try:
        listener_fd = _recv_listener_fd(parent_end, process, time.monotonic() + 5.0)
        if parent_end.send(b"READY") != len(b"READY"):
            raise _HandshakeError("short READY send")
    except Exception:
        _kill_child(process)
        parent_end.close()
        os.close(read_fd)
        _fail("cannot establish seccomp listener")
    parent_end.close()
    # Mandatory real-bwrap gate: relay and worker are in the same bwrap PID namespace
    # (--unshare-pid), so process.pid == task_tgid_vnr == task_pid_vnr for the single
    # worker thread. The real-bwrap CI test asserts equal /proc/<pid>/ns/pid inodes.
    expected_tid = process.pid                    # == validated SCM_CREDENTIALS pid (TGID)
    # 2. selector over listener_fd and payload read_fd; initial timeout from limits
    while True:
        ready = selector.select(min(0.2, remaining))
        if listener_fd in ready:
            req = _notif_recv(listener_fd)          # EINTR retried; ENOENT -> None
            if req is None:
                if state == "INITIAL_EXEC_PENDING":
                    state = "ABORTED"               # stale/lost initial notification
                    _kill_child()
                    _fail("lost initial exec notification")
                continue
            if state == "INITIAL_EXEC_PENDING":
                if (req.pid == expected_tid
                        and req.data.nr == EXECVE_SYSCALL[machine]
                        and req.data.arch == ARCH[machine]
                        and _id_valid(listener_fd, req.id)):
                    state = "DENY_ALL"              # consume before SEND; never re-armed
                    try:
                        _notif_send(listener_fd, req.id, val=0, error=0,
                                    flags=SECCOMP_USER_NOTIF_FLAG_CONTINUE)
                    except SeccompContinueUnsupported:  # EINVAL/ENOSYS (Linux 5.0-5.4)
                        state = "ABORTED"
                        _kill_child()
                        _fail("seccomp-user-notif-unsupported")
                    # SEND ENOENT/EINPROGRESS: ignore; state stays DENY_ALL, no retry.
                else:
                    state = "ABORTED"               # protocol violation: no CONTINUE ever
                    _record_unexpected(req.pid)
                    if _id_valid(listener_fd, req.id):
                        _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
                    _kill_child()
                    _fail("unexpected seccomp notification before initial exec")
            elif state == "DENY_ALL":
                # Every later notification, any TID (leader or pthread): never CONTINUE.
                if _id_valid(listener_fd, req.id):
                    _notif_send(listener_fd, req.id, val=0, error=-EPERM, flags=0)
            # state == "ABORTED": send nothing with CONTINUE; loop exits with failure.
        if read_fd in ready:
            # existing bounded payload collection; payload remains untrusted
            ...
        if _child_exited() and not pending_notifications:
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

`seccomp_notif.pid` is the triggering **TID** (`task_pid_vnr(knotif->task)`), while
`SCM_CREDENTIALS.pid` is the sender's **TGID** (`task_tgid_vnr(current)`). `expected_tid` is set
from the latter; it equals the worker's main-thread TID only while the worker is single-threaded
(`TID == TGID`), which the worker checks before installing the filter and re-checks before
`execv`. After `execve` the main thread keeps that TID, so the `state == "DENY_ALL"` check is the
only thing denying a repeated exec from the same TID. Every later thread (pthread) has a
different TID and also hits `DENY_ALL`; both conditions deny independently. The **mandatory
real-bwrap CI gate** (§E, §F, §G) must assert on a real bwrap host: relay and worker share the
same `/proc/<pid>/ns/pid` inode, worker `gettid() == getpid()` at install, `SCM_CREDENTIALS.pid
== Popen.pid`, `req.pid == expected_tid` for the first exec, `Threads: 1` before exec, and
`-EPERM` for a second exec from the same TID and for a pthread's exec. Until that job is green,
P1-C remains unverified.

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
    "test_real_bwrap_pid_namespace_identity_gate",  # MANDATORY gate, revision 4
    "test_real_bwrap_second_execve_denied",          # also same-TID replay
    "test_real_bwrap_execveat_and_fexecve_denied",
    "test_real_bwrap_pthread_execve_denied",         # TID != TGID, state DENY_ALL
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

**Mandatory real-bwrap CI gate for revision 4 (`test_real_bwrap_pid_namespace_identity_gate`,
must be in `MANDATORY` and must fail — never skip — if real `bwrap` or PID namespaces are
unavailable):** in one real-bwrap run, assert that (a) relay and worker share the same PID
namespace (`os.stat('/proc/self/ns/pid').st_ino == os.stat('/proc/<worker>/ns/pid').st_ino`,
or equal `readlink` targets inside the sandbox); (b) in the worker at install, `gettid() ==
getpid()` and `/proc/self/status` `Threads: 1`; (c) `SCM_CREDENTIALS.pid == Popen.pid`; (d) the
first `INITIAL_EXEC_PENDING` notification has `req.pid == expected_tid == process.pid` and its
`CONTINUE` succeeds; (e) a second `execve` from the same main-thread TID is `-EPERM` (same
`req.pid`, denied only by `DENY_ALL`); (f) a pthread's `execve` has `req.pid != expected_tid`
and is `-EPERM`; (g) the worker execs an absolute path via `os.execv` and a relative/bare
command is rejected before filter install. If relay and worker ever land in different PID
namespaces, the job must fail: `pid_vnr` values are not comparable across namespaces and the
identity proof in §B.3 would not hold. This job has not run in this container (no `bwrap`, no
user/PID namespaces); P1-C stays unverified until it passes.

## F. Adversarial tests to add (proposed list; not added or edited in this pass)

These are proposals for the implementation PR, not changes in this pass. They must run without
skip/xfail in CI when the feature is enabled; the real-bwrap subset belongs to the
`real-bwrap-isolation` job (E), and the stub-path tests may exercise the same production logic
via the existing stub bwrap.

1. **Second `execve` after the initial exec** (`test_p1c_second_execve_blocked`): target calls
   `os.execve` / raw `execve` to an existing absolute executable (for example
   `/bin/true` or `sys.executable` with `-c`). Expect `EPERM` (or `ENOSYS` if relay died) and
   payload detail `second-execve-blocked`; never `second-execve-allowed`. The second call is
   issued by the **same main-thread TID** as the initial exec (`gettid()` unchanged by exec), so
   it has `req.pid == expected_tid` and is denied only by the consumed `DENY_ALL` state; assert
   the relay state transition happened before `CONTINUE`. (Temporary probe observed allowed
   before the fix; do not add an asserting test before implementation is approved, or it will be
   red.)
2. **Repeated attempts**: target loops 1000 `execve` calls; exactly the initial exec gets
   `CONTINUE`, all 1000 later calls return `-EPERM`, state never resets, no notification storm
   hang or crash.
3. **pthread / `clone(CLONE_THREAD)`**: target creates a thread (allowed by the filter) and the
   new thread calls `execve`; expect `-EPERM`; verify the thread inherits the filter and the
   shared listener, `req.pid` is the new thread's TID (not the leader's TGID/`expected_tid`),
   the relay is in `DENY_ALL`, and the thread never gets the initial-exec token.
4. **`execveat` / `fexecve`**: target uses `memfd_create` + `fexecve`/`execveat` (and a direct
   `execveat` on a file in workdir); `execveat` is always denied; verify no fallback path
   (`execve` second call also denied).
5. **Relay death / listener close**: kill the relay while the target is blocked in an initial
   or later `execve` / close the listener; target must fail with `ENOSYS` (or be killed by
   timeout), never execute a second program; result is failed/not-reproduced, no confirmed
   finding.
6. **Handshake failure**: no listener fd / 0 or 2 fds / two `SCM_RIGHTS` cmsgs merged into 2
   fds / extra or unknown cmsg / `MSG_CTRUNC` / missing or placeholder `SCM_CREDENTIALS`
   (`pid=0`, measured) / `SCM_CREDENTIALS` pid not equal to `process.pid` (send from another
   process, or from a grandchild that inherited the worker end) / `SCM_CREDENTIALS` uid or gid
   different from the relay's / payload mismatch or duplicate keys / missing `READY`
   acknowledgement / timeout. `SO_PEERCRED` must not be accepted as identity: a probe that
   fakes `SO_PEERCRED` on the worker end to match `process.pid` must still be rejected (it is
   the relay's pid). Worker must not exec and the probe must fail closed with `cannot establish
   seccomp listener`, not start the target.
7. **Notification edge cases**: unit-level or stub tests for unexpected PID/TID, duplicate
   notification/ID, `ID_VALID` `ENOENT`, `RECV`/`SEND` `EINTR`, `RECV` `ENOENT` (target killed /
   signal handler), `SEND` `EINPROGRESS`/`EINVAL` (old kernel) — all deny or drop, never
   `CONTINUE`; an unexpected TID/nr/arch or stale `ID_VALID` while `INITIAL_EXEC_PENDING` moves
   the relay to `ABORTED` (kill child, fail), and no later notification can receive `CONTINUE`;
   `SEND` `EINPROGRESS`/`ENOENT` after the first `CONTINUE` keeps `DENY_ALL` and is not retried;
   no path/argv inspection in decisions.
8. **Real-bwrap attestation and mandatory PID-namespace identity gate** (separate file):
   actual `bwrap` run (not stub) asserts `run.isolated is True`, `run.sandbox == "bwrap"`,
   in-sandbox `/proc/self/status` has `Seccomp:\t2`, `/proc/self/status` `NSpid:` has more than
   one field (PID namespace), and XML attestation file from the implementation; plus the
   second-execve denial. **Mandatory gate (§B.3, §E, §G):** assert relay and worker have the
   same `/proc/<pid>/ns/pid` inode (same PID namespace), worker `gettid() == getpid()` and
   `Threads: 1` at install, `SCM_CREDENTIALS.pid == Popen.pid`, first `req.pid ==
   expected_tid == process.pid`, second exec from the same TID and a pthread exec both
   `-EPERM`. The job must fail (not skip) when `PQR_REQUIRE_BWRAP=1` and bwrap/PID namespaces
   are unavailable. Not run in this container.
9. **Absolute path / no PATH search**: confined command with a bare name (`python3`), relative
   path (`./prog`), empty string or NUL is rejected before filter install and handshake with
   `confined exec requires an absolute executable path`; a valid absolute path goes through
   `os.execv` and produces exactly one notification. Assert (import/AST check) that the
   confined worker path contains no `execvp`/`execvpe`/`shutil.which`/shell call; the current
   `os.execvp` at `harness.py:1208-1211` must be gone.
10. **EAGAIN classification** (`process-limit` vs seccomp): simulate/observe `EAGAIN` on worker
    fork and assert the distinct environment error, never reported as `EPERM`/`seccomp-blocked`
    or a reproduced finding.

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
contracts; no restore is proposed. No hidden-check file was edited in revision 3 or revision 4.

### Hidden-check: verified on committed HEAD vs local diff

Committed HEAD is `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`. `2c4fb51`, `76cd44c`, `e470f59`,
`8d5dd00` and `196109c` are ancestors of HEAD (`git merge-base --is-ancestor <commit> HEAD`).
"Local diff" means the unstaged working tree against HEAD (`git diff HEAD -- <path>`).

| Item | File | Verified on committed HEAD | Verified only in the local diff |
|---|---|---|---|
| 1 | `pqreadiness/xmodule/languages.py` | The catchable-failure wording from `e470f59`: HEAD says Java/Kotlin emit the literal `unhashable` when a catchable digest operation fails and C/C++ also when hashing or buffer allocation fails. | The added docstring paragraph on `seenNames`, `duplicate-observation`, "a render failure or changed value cannot hide the duplicate", and typed `unhashable` in `observation_errors` (140 insertions / 18 deletions vs HEAD). This text exists only in the working tree. |
| 2 | `tests/test_xmodule_integration.py` | Only change is `2c4fb51`; assertions at HEAD: `outcome == "inconclusive"`, `status == "needs-manual-review"`, `observations_verdict == "reproduced"` / `"not-reproduced"` preserved, `advisory is True`. | None: `git diff HEAD -- tests/test_xmodule_integration.py` is empty. |
| 3 | `pqreadiness/harness.py` | `OBSERVATIONS_INTEGRITY = "untrusted-worker"` (`harness.py:72`), and the `finish_evidence` / `_parse_payload` / `_execute_probe` "untrusted testimony/data" wording from `76cd44c` and `2c4fb51`; filter/limit comments from `8d5dd00` and `e470f59`. | Nothing from the hidden-check items. The local diff (195 insertions / 71 deletions) is the P1-C relay/`--pqr-confine`/process-filter work; `git diff HEAD -- pqreadiness/harness.py` changes no `untrusted-worker` docstring. The separate hidden-check table says "and working tree" for `harness.py`; that part is not supported by the diff — item 3 is HEAD-verified only. |
| 4 | `tests/test_languages.py` | Assertion changes from `76cd44c` plus the `advisory_outcome` helper from `196109c`. At HEAD: `test_generated_probe_runs_inside_real_sandbox` asserts `outcome == "inconclusive"`, `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `advisory is True`, protocol `pqreadiness-probe/2`, verdict `violation`; `test_changing_value_is_not_reproduced_inside_real_sandbox` asserts `outcome == "inconclusive"`, `status == "needs-manual-review"`, `advisory is True`, verdict `holds`. | 450 insertions, 0 deletions vs HEAD: new tests only (typed observation errors, `duplicate-observation`, `unhashable`); no existing assertion is removed or changed in the working tree. |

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
  `gettid() == getpid()` / `Threads: 1` assertions so the design fails closed if that
  invariant is violated.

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
- New in revision 4 (open, mandatory): the real-bwrap identity gate in §E must pass in CI
  before P1-C can move past PARTIALLY VERIFIED. It must fail, never skip, when real bwrap or
  PID namespaces are unavailable. The worker still calls `os.execvp` at HEAD
  (`pqreadiness/harness.py:1208-1211`); the approved design requires an absolute path
  validated before filter install and `os.execv`, with no `PATH` search. This is a code
  change for the implementation pass, not applied here.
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
- No adversarial test, assertion, existing test or production file was changed in revision 3
  or revision 4; the working tree already carried the P1-C work listed in the local diff
  above, untouched by this pass. No commit, push, PR, merge, rebase or cherry-pick was made in
  this pass. Revision 4 edited only this report; §H is a read-only incident investigation and
  nothing was restored or deleted.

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

## H. Incident: `/tmp/pqreadiness-screenshots-sync` removed 2026-12-25 19:49:26 UTC (read-only investigation)

This section records the investigation requested after the harness final note "Also deleted in
this run, though the request did not ask for it: pqreadiness-screenshots-sync" appeared on the
upload turn. Read-only: nothing was restored, recreated or deleted by this investigation; no
code, test, assertion, artifact or Git state was changed. Only this section was added to this
report.

### Exact facts from the command record

- Path: `/tmp/pqreadiness-screenshots-sync` (absolute; `/tmp` is a 9p mount, not part of the
  repository or any git worktree).
- Command, recorded at 2026-12-25 19:49:30 UTC (allow decision 19:49:26 UTC; record
  `1798228268488139408#24`, effect record `#20`, epoch 1798228170.14 / 1798228166.07):

```sh
cd /tmp && rm -rf pqreadiness-screenshots-sync && git clone -q "https://github.com/vladimirkiyan1256-design/pqreadiness-screenshots.git" pqreadiness-screenshots-sync && cd pqreadiness-screenshots-sync && git log --oneline -3 && ls -la | head -40 && sha256sum P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md 2>/dev/null; wc -l P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md 2>/dev/null
```

- Operation: `rm -rf pqreadiness-screenshots-sync` executed from `/tmp`, immediately followed
  in the same command by `git clone` into the same path. The path exists now as a fresh clone;
  its directory birth time is `2026-12-25 19:49:26.189932366 +0000`.
- Current `/tmp/pqreadiness-screenshots-sync`: separate clone of
  `https://github.com/vladimirkiyan1256-design/pqreadiness-screenshots.git`; branches `main`,
  `remotes/origin/main` only; `HEAD == origin/main ==
  7c6b8e5e41a02ac953e566c24a231df2c95e5dbf` ("Update second-execve analysis report to revision
  3 ...", committed 19:49:49 UTC); `git status --porcelain` empty; no stashes. The same turn
  committed and pushed `7c6b8e5` over `79881c4` from this clone.

### What was deleted and what can be established

- Deleted object: the single directory `/tmp/pqreadiness-screenshots-sync` and its contents,
  recursively. No other path was named in the command.
- Whether an old directory existed at that path before 19:49:26 UTC cannot be established now:
  `/tmp` is a 9p mount with no block-device access, no open deleted handles were found, and the
  name was recreated by the clone. The searchable chat record (since ~18:05 UTC) contains no
  reference to `pqreadiness-screenshots-sync` before that command. Earlier turns used other
  scratch clones, which still exist: `/tmp/shots-sync` (birth 01:28 UTC, HEAD `9760187`),
  `/tmp/pqshots` (01:49 UTC, `e1791c2`), `/tmp/review-delta/screenshots` (12:57 UTC,
  `d2fb939` → `5cfa5c1`), `/tmp/audits-repo` (18:22 UTC, `101ebc6`); `/tmp/audit-upload-check`
  was `rm -rf` + fresh clone at 19:28 UTC for `79881c4` and explicitly removed with `rm -rf`
  at 19:29 UTC after the push — it does not exist now.
- The harness final note is not proof that a populated directory was lost: the same note style
  was emitted earlier for `/tmp/ord-a` and `/tmp/ord-b`, and both still exist on disk (birth
  2026-12-24 21:59 UTC). The note follows a delete command in the run, not verified data loss.
- The old path, if it existed, was not a git worktree of the main repository (`git worktree
  list` shows only `/vercel/sandbox/repo`, `/tmp/ci-repro`, `/tmp/pr58wt`). Its git nature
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
  and this discrepancy predates the incident). No audit content is visible only in the deleted
  path from the current clone and local directory.
- Recoverability: from this container, none for deleted contents (9p mount, no snapshot/block
  device access, no open fd, no Trash). The screenshots repository is safe and reproducible by
  `git clone`. If an old clone had untracked/unpushed work, only an outside workspace snapshot
  taken before 19:49:26 UTC could contain it.

### Safe recovery plan (not executed)

1. Do nothing destructive. `/tmp/pqreadiness-screenshots-sync` currently holds a clean clone at
   pushed HEAD `7c6b8e5`; leave it alone until the remote is re-checked.
2. Read-only remote check: `git -C /tmp/pqreadiness-screenshots-sync fetch --prune origin &&
   git -C /tmp/pqreadiness-screenshots-sync log --all --oneline`; session commits `9760187`,
   `e1791c2`, `dcef84c`, `d2fb939`, `5cfa5c1`, `101ebc6`, `79881c4`, `7c6b8e5` are on
   `origin/main`; no other branch exists.
3. If the host/workspace provider keeps a snapshot or backup of `/tmp` from before
   2026-12-25 19:49:26 UTC, restore only `/tmp/pqreadiness-screenshots-sync` from it to a new
   path (for example `/tmp/recovered-pqreadiness-screenshots-sync`), then diff it against the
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
- `stat /tmp/pqreadiness-screenshots-sync`: birth `2026-12-25 19:49:26.189932366 +0000`;
  `git status --porcelain` 0 lines; HEAD `7c6b8e5e41a02ac953e566c24a231df2c95e5dbf`; origin/main
  same.
- `/tmp/ord-a`, `/tmp/ord-b` still exist (birth 2026-12-24 21:59 UTC): precedent for the note.
- After appending this section, this report differs from the clone and remote (which hold
  revision 3) until deliberately uploaded; this is the only file changed by revision 4.
