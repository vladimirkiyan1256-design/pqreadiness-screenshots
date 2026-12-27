# Runtime evidence — S2 remediation (2026-12-27 UTC)

HEAD: `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (unchanged; no commit, push or ref change in `pqreadiness`).
All source/test changes are in the working tree. See `TEST_RESULTS.txt` for commands and exit codes.

## Runtimes used

| Runtime | Facts |
|---|---|
| Local cloud workspace (`/vercel/sandbox/repo`) | `Linux 4.19.0-gvisor`; Python 3.11.2 (`.venv`); Node v24.23.0; OpenJDK 21.0.13.1 LTS; **no `bwrap`**, no `kotlinc`, no `tsc` (`command -v` prints nothing for all three) |
| Instabox machine `traffic-sim-3` (`m_agqw2taf4exx6olmklnyufpzb4`), workspace `/tmp/pqr-s2-check-20261227-d` | Debian GNU/Linux 13 (trixie); `Linux 6.18.60-instabox`; `/usr/bin/bwrap` **bubblewrap 0.12.0**; `/usr/bin/java` OpenJDK 21.0.13.1; `/usr/local/bin/kotlinc`; Node v22.23.3; `/usr/local/bin/tsc`; full-history clone (`git rev-list --count HEAD` = 494) at `4e6d37f`. The 17 S2 files were synced and their sha256 compared equal to local (see `TEST_RESULTS.txt`). |

Because the local host has no `bwrap`, every test marked `require_bwrap` skips locally with the message
`bubblewrap OS sandbox is unavailable; dynamic probes are refused as unsupported`
(`tests/test_p1c_real_bwrap.py:1009`). Those tests ran for real on Instabox.

## Real bwrap / USER_NOTIF / boundary runs (Instabox)

Command (workspace `/tmp/pqr-s2-check-20261227-d`):
`PYTHONDONTWRITEBYTECODE=1 PQR_REQUIRE_BWRAP=1 python3 -m pytest -q -p no:cacheprovider tests/test_p1c_real_bwrap.py --tb=short -rf`
Result: exit 0, `21 passed in 22.26s` — log `INSTABOX_BWRAP_TARGETED.log`.

Later, after the last two test edits (docstrings in `tests/test_languages.py`, `test_s2_precondition_rejects_wrong_parent` in `tests/test_report_history_registry.py`), the synced workspace was rerun on:
`PYTHONDONTWRITEBYTECODE=1 PQR_REQUIRE_BWRAP=1 python3 -m pytest -q -p no:cacheprovider tests/test_languages.py tests/test_report_history_registry.py tests/test_p1c_real_bwrap.py --tb=short -rf`
Result: exit 0, `303 passed in 272.27s` — log `INSTABOX_TARGETED_RERUN.log`.

The full suite on Instabox with `PQR_REQUIRE_BWRAP=1` (before those two edits) was
exit 0, `2012 passed in 415.60s` — log `INSTABOX_FULL_PYTEST.log` (no skips; real-bwrap tests included).

### After the staging-contract follow-up (final files, synced by sha256)

- Targeted rerun (real bwrap): `tests/test_check_reports.py tests/test_report_history_registry.py tests/test_p1c_real_bwrap.py`
  → exit 0, `112 passed in 28.28s` — `INSTABOX_TARGETED_RERUN_STAGING.log`.
- Full suite: `PQR_REQUIRE_BWRAP=1 python3 -m pytest -q -rsf -p no:cacheprovider --tb=short`
  → exit 0, `1990 passed, 27 skipped in 388.62s` — `INSTABOX_FULL_PYTEST_STAGING.log`.
  All 27 skips were `tests/test_languages.py:122: toolchain for kotlin is unavailable` even though
  `kotlinc 2.5.0` is installed and a fresh `_run_smoke("kotlinc")` probe returned True in 4.1s;
  treated as a transient smoke failure during that run, not a missing toolchain.
- `tests/test_languages.py` rerun on the same files: exit 0, `258 passed in 206.74s`, 0 skipped
  (includes the 27 kotlin cases and 21 real-bwrap cases) — `INSTABOX_LANGUAGES_RERUN_STAGING.log`.
- Local skips (no bwrap/kotlinc/tsc/csharp): 106 instances from 58 SKIPPED lines, per-file and
  per-reason table plus raw lines in `LOCAL_SKIPPED_TESTS.txt`.
- USER_NOTIF runtime evidence is x86_64 only (kernel 6.18.60-instabox); aarch64 was not run and is
  not proven.

### New tests in `tests/test_p1c_real_bwrap.py`

| Test | Line | What it proves at runtime |
|---|---|---|
| `test_real_bwrap_confined_relay_user_notif_exec_once_and_second_exec_denied` | 704 | Generated program runs through the confined relay (`--pqr-relay --pqr-confine`, seccomp USER_NOTIF); payload facts `{"execve":"errno-1","execveat":"errno-1","runs":1,"second_ran":False,"seccomp":"2"}`, no `second_executed`. First exec runs exactly once; later `execve` and `execveat` (thread case) return EPERM. |
| `test_real_bwrap_user_notif_repeated_continue_rejected_by_kernel` | 716 | Hand-driven listener: `_notif_id_valid` is True before CONTINUE and False after; a second `_notif_send(..., CONTINUE)` returns a non-None error; the second notification has a new id, same pid, syscall 59; denying it yields the same payload facts and `second_ran` is absent. |
| `test_real_bwrap_user_notif_relay_error_fails_closed` | 756 | Relay answers the initial exec with error `-EACCES`: worker exits non-zero, no `runs.log`, no `second_ran`. |
| existing second-exec tests (pre-existing) | 559, 618 | Kept without weakening; now run against the hardened filter. |

### Boundary assertions (`_assert_boundary_facts`, `tests/test_p1c_real_bwrap.py:1660`)

Inside the same namespace as the target, the boundary payload now asserts:
`cap_eff` zero, `no_new_privs == "1"`, `seccomp_mode == "2"` (filter mode), `unshare(CLONE_NEWNS)` and `mount` on the trusted path fail with EPERM/EACCES;
namespace and mountinfo before/after: `ns_mnt_before`/`ns_mnt_after` start with `mnt:[`, `ns_mnt_unchanged is True`, `mountinfo_unchanged is True`, `mountinfo_sha256_before == mountinfo_sha256_after`, `trusted_mount_line_unchanged is True`;
`statvfs_rdonly_before/after is True`; trusted mount point `/run/pqr-trusted` with `ro` in mount options; write/unlink/chmod/rename/hardlink against the trusted launcher fail (EROFS/EACCES/EPERM/EXDEV); no fd points at `/run/pqr-trusted`, `seccomp` or a socket;
18 raw syscalls (`unshare` ×2, `setns` ×2, `mount`, `umount2`, `pivot_root`, `chroot`, `open_tree`, `move_mount`, `fsopen`, `fsconfig`, `fsmount`, `fspick`, `mount_setattr`, `clone` with namespace flags, `clone` thread+newns, `clone` high word) return `[-1, EPERM]`; `clone3` returns `[-1, ENOSYS]`; `pthread_ok is True`.

The Instabox bwrap run's log shows `21 passed`, which includes these boundary tests plus the three new USER_NOTIF tests.

## NOT RUN (with reason)

- **Creating a real S2 commit and checking `source_commit(S2) == S2` against that commit**: NOT RUN — the task forbids commits, push and ref changes. Verified structurally (`SOURCE_ONLY_PATH_CHECK.txt`: S2 diff touches 17 files, 0 of the 8 `REPORT_PATHS`, 0 deletions) and by unit tests over temporary repositories in `tests/test_report_history_registry.py` (`test_s2_precondition_*`, lines 437–514).
- **Real bwrap/USER_NOTIF tests on the local cloud workspace**: NOT RUN locally — `bwrap` is not installed on the gVisor host (`command -v bwrap` empty; 21 tests skip with the reason above). They were run on Instabox (bubblewrap 0.12.0, kernel 6.18.60-instabox).
- **Hosted GitHub Actions CI**: NOT RUN — the review forbids push/commit; the workflow only runs on pushed commits.
- **aarch64 USER_NOTIF**: NOT RUN — no aarch64 host/emulator available; evidence is x86_64 only.
- **R2 generation / report rebuild / `check_reports.py --write`**: NOT RUN — forbidden by the task (reports must not be regenerated or changed).
