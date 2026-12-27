# Old / new assertions (S2 remediation, 2026-12-27)

Existing assertions were kept; none was removed, deleted or weakened. New/stricter assertions are listed below.

## tests/test_p1c_process_isolation.py

| Test | Old assertion | New assertion | Reason |
|---|---|---|---|
| clone strict-allow-list | `clone(CLONE_THREAD \| 17, 0, 0, 0, 0) == _ALLOW` | `clone(CLONE_THREAD \| 17, 0, 0, 0, 0) == _DENY` | Strict allow-list: low word must be a pthread-style set, signal bits (bit 0-7) are no longer allowed. |
| clone strict-allow-list | (none) | `clone(pthread_flags) == _ALLOW`, `clone(pthread_flags \| 0x01000000) == _ALLOW` (exact pthread flag set: VM, FS, FILES, SIGHAND, THREAD, SYSVSEM, SETTLS, PARENT_SETTID, CHILD_CLEARTID) | Positive control for the allow-list; glibc pthread fallback must keep working. |
| clone strict-allow-list | (none) | `for flag in (0x80, 0x20000, 0x02000000, 0x04000000, 0x08000000, 0x10000000, 0x20000000, 0x40000000): clone(CLONE_THREAD \| flag) == _DENY and clone(pthread_flags \| flag) == _DENY` | Every namespace flag (NEWTIME/NEWNS/NEWCGROUP/NEWUTS/NEWIPC/NEWUSER/NEWPID/NEWNET) is denied in combination with allowed thread flags. |
| clone strict-allow-list | (none) | `clone(pthread_flags \| (1 << 32)) == _DENY` | Fail-closed on non-zero high word of 64-bit flags. |
| test_syscall_numbers_match_kernel_headers | looped over 8 syscall names | loop now covers the same 8 plus all 13 `NAMESPACE_MOUNT_SYSCALLS` names, compared with kernel header numbers | All pinned namespace/mount numbers are checked against installed kernel headers. |
| test_filter_denies_namespace_and_mount_syscalls (new, x86_64 + aarch64) | (new) | exact sorted name list of 13 syscalls; each number `> _DENY` in strict and lax filters; numbers unique per arch | Fail-closed denial independent of `deny_exec`. |
| test_namespace_mount_mapping_missing_arch_fails_closed (new) | (new) | removing `setns`/aarch64 and unknown `riscv64` raises `SeccompInstallError("... not pinned for ...")` | Missing arch mapping fails closed instead of skipping a syscall. |

## tests/test_p1c_notif.py

| Test | Old assertion | New assertion | Reason |
|---|---|---|---|
| notif filter `clone` | `_run_filter(notif, arch, 56, (0x00010000 \| 17,)) == scope["ALLOW"]` | same call `== scope["DENY"]`; `pthread_flags == scope["ALLOW"]`; each of 8 namespace flags with `pthread_flags` `== scope["DENY"]` | USER_NOTIF filter uses the same strict clone allow-list. |
| notif filter syscalls | (none) | all 13 `NAMESPACE_MOUNT_SYSCALLS` numbers (x86_64) `== scope["DENY"]` | Namespace/mount syscalls are denied while USER_NOTIF filter is installed. |
| `clone3` | `== scope["ENOSYS_RET"]` | unchanged (kept) | Fail-closed. |

## tests/test_p1c_real_bwrap.py

| Test | Old assertion | New assertion | Reason |
|---|---|---|---|
| `_assert_boundary_facts` (used by probe and program-run boundary tests) | cap/no_new_privs/mount/fd/symlink/fork/second_execve checks | existing checks kept + `Seccomp == "2"`, `ns_mnt_before/after` equal (`mnt:[...]`), mountinfo sha256 before == after, `/run/pqr-trusted` mountinfo line unchanged, `statvfs(ST_RDONLY)` before/after, 18 raw syscall results `== [-1, EPERM]` (unshare mount/user ns, setns mnt/any, raw mount/umount2/pivot_root/chroot/open_tree/move_mount/fsopen/fsconfig/fsmount/fspick/mount_setattr, clone NEWUSER\|SIGCHLD, clone THREAD\|NEWNS\|VM\|SIGHAND, clone high-word), `clone3 == [-1, ENOSYS]`, `pthread_ok is True` | Target cannot create/enter namespaces, mount/move mounts, or change mount topology; lifecycle survives pthread creation. |
| test_real_bwrap_confined_relay_user_notif_exec_once_and_second_exec_denied (new) | (new) | `payload["facts"] == {"execve": "errno-1", "execveat": "errno-1", "runs": 1, "second_ran": False, "seccomp": "2"}`; `second_executed` absent | Production confined relay (RELAY_FLAG + CONFINE_FLAG -> USER_NOTIF): initial exec once, subsequent execve/execveat rejected. |
| test_real_bwrap_user_notif_repeated_continue_rejected_by_kernel (new) | (new) | after first CONTINUE: `_notif_id_valid(fd, first.id) is False`; second `_notif_send(fd, first.id, ..., CONTINUE)` returns non-None error; second notification has a new id, same pid, nr=59; deny -> payload facts as above | Kernel refuses a second CONTINUE for one notification id. |
| test_real_bwrap_user_notif_relay_error_fails_closed (new) | (new) | error response (`-EACCES`) to initial exec -> worker exits non-zero, no `runs.log`, no `second_ran` | Relay error yields fail-closed refusal. |

## tests/test_report_history_registry.py

| Test | Old assertion | New assertion | Reason |
|---|---|---|---|
| test_publish_second_rename_exception_restores_backup_and_keeps_staging (new) | (new) | exception at second rename: original `pqreadiness-out` restored (`old.txt`), no `scan.json` in report, staging kept, no backup dirs left; `os.replace` call order backup->staging->report | Publication is not crash-atomic; failure during second rename rolls back from backup. |
| test_publish_rollback_failure_keeps_backup_and_blocks_next_publish (new) | (new) | rollback failure raises `CheckError` naming backup and "не удалён"; backup keeps old content; next publish refuses with `CheckError` | Backup is never deleted when rollback fails. |
| test_publish_success_replaces_report_and_removes_backup (new) | (new) | success: report replaced, staging removed, `leftover_publication_problems == []` | Happy path. |
| test_stage_and_publish_keeps_temporary_staging_after_publication_error (new, 2026-12-27 follow-up) | (new) | through `_stage_and_publish()` with second rename failing: original `OSError` propagates, old report restored (`old.txt`), no `scan.json` in report, no backup dirs, exactly one `STAGE_PREFIX` holder kept with `report/scan.json`; `os.replace` order backup->staging->report; `leftover_publication_problems(root)` has 1 problem naming the holder; next `_stage_and_publish()` raises `CheckError` before calling generator | Contract: staging is preserved on publication error not only in direct `publish_reports()` but also through the production wrapper, and the leftover blocks the next publish. |
| test_stage_and_publish_keeps_backup_and_staging_when_rollback_fails (new, 2026-12-27 follow-up) | (new) | through `_stage_and_publish()` where both second rename and rollback fail: `CheckError` names backup and "не удалён"; backup keeps `old.txt`; report absent; one `STAGE_PREFIX` holder with `report/scan.json`; `leftover_publication_problems` has 2 problems (backup + holder); next `_stage_and_publish()` raises `CheckError` before generator | Contract: on rollback failure neither backup nor staging is lost, both fail closed. |
| test_stage_and_publish_publishes_and_removes_temporary_holder (new, 2026-12-27 follow-up) | (new) | through `_stage_and_publish()` success path: report gets `scan.json`, old file gone, no `STAGE_PREFIX`/`BACKUP_PREFIX` dirs remain, `leftover_publication_problems == []` | Regression guard for the active-holder bug fixed in this round (`publish_reports` used to see the wrapper's own `STAGE_PREFIX` holder as a leftover). |
| test_publish_reports_ignores_only_the_active_holder (new, 2026-12-27 follow-up) | (new) | `publish_reports(..., holder=holder)` with the active holder plus another `STAGE_PREFIX` dir: raises `CheckError` naming only the other dir; report unchanged | Only the active holder created by `_stage_and_publish()` is exempt; all other staging leftovers still fail closed. |
| test_crash_between_two_renames_leftover_refuses_and_no_auto_repair (new) | (new) | simulated crash leftovers: 2 problems, each mentions `rename(2)`; `publish_reports`, `_stage_and_publish` (generator not called) and `migrate_reports` refuse; backup and staging preserved | Leftovers fail closed, no automatic repair. |
| test_s2_precondition_source_commit_equals_s2 (new) | (new) | `source_commit_in_rev(root, s2) == s2`, `s2_commit_problems == []`, `migration_state == ("S2_ONLY", s2, None)` | Contract: source_commit(S2) == S2. |
| test_s2_precondition_rejects_empty_commit_and_blocks_r2 (new) | (new) | empty commit -> problems mention `source_commit(S2)` / `source-несущих`; `migration_state()[0] == "AMBIGUOUS"`; `migrate_reports` status 1, no report change/staging/backup | Violation blocks R2. |
| test_s2_precondition_rejects_excluded_only_change (new) | (new) | commit touching only `benchmarks/report.json` (excluded source path) -> `source_commit_in_rev != s2`, problems, AMBIGUOUS, status 1, no changes | Excluded paths are not source for S2. |
| test_s2_precondition_rejects_report_path_touch (new) | (new) | commit touching `pqreadiness-out/scan.json` -> problem "отчётные артефакты", AMBIGUOUS, status 1, report tree restored after test setup | S2 must not touch REPORT_PATHS. |
| test_s2_precondition_rejects_merge_commit (new) | (new) | merge commit S2 -> problem "единственного родителя", AMBIGUOUS, status 1 | S2 must be a single-parent commit over T. |
| test_s2_precondition_rejects_wrong_parent (new) | (new) | S2 with parent `tip~1` (not T): test asserts parent != tip, `s2_commit_problems` contains "единственного родителя" and no `source_commit(S2)` problem, `migrate_reports` raises `CheckError`, report tree unchanged, no staging/backup created | S2 must have T (`4e6d37f`) as its single parent; any other parent blocks R2. |

## tests/test_languages.py

No assertion was changed in this remediation. Two docstrings were added to separate evidence without renaming tests:

- `test_critical_jvm_error_after_observation_is_rejected_by_relay`: states it is the ordinary relay branch (`RELAY_FLAG` without `CONFINE_FLAG`, no USER_NOTIF) and points to the confined USER_NOTIF / sandbox tests.
- `test_critical_jvm_error_is_not_accepted_as_a_result_in_sandbox`: states that `harness.run_program` runs the run phase through the confined relay (`RELAY_FLAG` + `CONFINE_FLAG`, seccomp USER_NOTIF).

## Existing assertions changed relative to 4e6d37f (whole S2 diff, not only this remediation round)

All old assertions in these tests were kept unless a row says "replaced"; no assertion was deleted without a replacement, and no behaviour check was replaced with `returncode == 0`.

### tests/test_languages.py

| Test | Old assertion (4e6d37f) | New assertion | Reason | Not weaker because |
|---|---|---|---|---|
| `test_sandbox_program_env_and_node_memory_budget` | `assert program["commands"][0]["memory_mb"] == 1024` (old line 327) | `assert program["commands"][0]["memory_mb"] == 2048` (line 625) | Approved JS/TS policy: 2048 MiB, ordinary JIT. | Still an exact equality on the memory limit; value follows the approved policy. |
| `test_node_based_programs_have_two_gb_run_budget` (new) | (new) | `js_run == [2048]`; `ts_run == [2048]`; run argv `["node", "probe.js"]` / `["node", "out/probe.js"]` | Pins memory policy and absence of `--jitless`/extra flags for JS and TS. | Exact equality on values and argv. |

### tests/test_python_supervisor.py

| Test | Old assertion (4e6d37f) | New assertion | Reason | Not weaker because |
|---|---|---|---|---|
| `test_supervisor_hardening_blocks_fd_open_while_dumpable_open_is_allowed` -> `..._while_own_fd_open_is_allowed` | `"DUMPABLE_FD_OPEN_OK" in proc.stderr`; `"DUMPABLE_FD_OPEN_ERR" not in proc.stderr` (required `os.fork()` to succeed) | `"FORK_OK" not in proc.stderr`; `"FORK_ERR 1" in proc.stderr`; `"OWN_FD_OPEN_OK" in proc.stderr`; `"OWN_FD_OPEN_ERR" not in proc.stderr`; existing `SUPERVISOR_FD_OPEN_*` and payload assertions kept | Worker seccomp now blocks `fork` (EPERM), so the old probe's fork-and-open-dumpable-child step cannot exist; the check now asserts fork denial and opening one's own fd. | Replaces a check on a now-impossible dumpable child with a direct check that fork is denied (EPERM); own-fd and supervisor-fd behaviour are still asserted. |
| `test_child_forked_grandchild_also_gets_no_fd3` -> `test_child_fork_is_blocked_so_no_grandchild_can_write_fd3` | `"CHILD_WRITE_ERR 9" in proc.stderr` | `"FORK_OK" not in proc.stderr`; `"FORK_ERR 1" in proc.stderr`; payload assertion kept | Fork is denied at the seccomp filter, so a grandchild never exists to attempt the fd 3 write. | Stronger: asserts the fork itself fails with EPERM instead of letting the child run and checking its fd 3 write error. |
| `_child_filter_program` helper (used by several filter tests) | `assert scope["_install_child_filter"]() == 0` (built from `harness._SUPERVISOR` AST) | `assert scope["install_process_filter"](deny_exec) == 0` plus `assert (seccomp_nr, mode, flags) == (317, 1, 1)` on x86_64 / `(277, 1, 1)` on aarch64 | Supervisor now runs the shared `harness._SECCOMP_SOURCE` filter installer via `syscall(SYS_seccomp, ...)`. | Adds the exact seccomp syscall number, mode and flags to the return-value check. |
| `test_child_cannot_signal_kill_or_stop_supervisor` | `assert "fork SIGNAL_ERR 1" in proc.stderr` | `assert "fork FORK_ERR 1" in proc.stderr` (probe uses `ctypes.CDLL(None, use_errno=True)` and prints `fork FORK_ERR` when `pid < 0`); `SIGNAL_OK`/`kill SIGNAL_ERR 1`/`stop SIGNAL_ERR 1` kept | `fork` now fails with EPERM before creating a child, so no `os.kill` is attempted; the probe reports the fork errno directly. | Still asserts the fork failed with errno 1 (EPERM); kill/stop assertions are unchanged. |
| `test_supervisor_is_non_dumpable_and_target_is_dumpable` (new) | (new) | `TARGET_DUMPABLE 1`; `supervisor-fd3 OPEN_ERR 13`; `supervisor-mem OPEN_ERR 13`; `self-mem OPEN_OK`; `reports["probe.py"] == 1`; `reports["_pqr_supervisor.py"] == 0` | Pins the privilege drop of the supervisor process and that the target remains dumpable. | Exact values. |

### tests/test_xmodule_integration.py

| Test | Old assertion (4e6d37f) | New assertion | Reason | Not weaker because |
|---|---|---|---|---|
| `test_a_static_iv_is_reproduced_by_running_the_function` -> `test_a_static_iv_produces_an_advisory_reproduced_observation` | existing assertions kept: one record, `kind == "nonce-constant"`, `status == "needs-manual-review"`, `observations_verdict == "reproduced"`, `advisory is True`, `limits["timeout"] == harness.DEFAULT_TIMEOUT` | same assertions plus `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `finding(asset)["verification_status"] == verify.MANUAL`, `!= verify.CONFIRMED` | Generated-probe observations are untrusted and advisory; status must stay manual review. | Additive only: a reproduced observation can no longer silently be treated as trusted/confirmed. |
| `test_a_fresh_iv_is_refuted_and_the_value_never_reaches_the_record` -> `test_a_fresh_iv_is_advisory_not_reproduced_and_never_leaks_into_the_record` | existing assertions kept: `outcome == "inconclusive"`, `status == "needs-manual-review"`, `observations_verdict == "not-reproduced"`, `advisory is True`, payload contains no `\x00` and no `IV = ` | same assertions plus `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `verification_status == verify.MANUAL`, `!= verify.CONFIRMED` | Same. | Additive only; the leak check is unchanged. |
| `test_a_static_nonce_is_confirmed_end_to_end` -> `test_a_static_nonce_stays_advisory_needs_manual_review_end_to_end` | existing assertions kept: `records[0]["status"] == "needs-manual-review"`, `observations_verdict == "reproduced"`, `advisory is True`, `finding(asset)["verification_status"] == "needs-manual-review"` | same assertions plus `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `verification_status == verify.MANUAL`, `!= verify.CONFIRMED` | Test name said "confirmed" while the assertion was `needs-manual-review`; name corrected to match the asserted behaviour. No assertion removed. | Additive only. |

### tests/conftest.py, tests/test_xmodule_graph.py

- `tests/conftest.py`: new `require_bwrap` session fixture (`pytest.fail` when `PQR_REQUIRE_BWRAP=1` and bwrap is unavailable, otherwise `pytest.skip`); no existing fixture or assertion changed.
- `tests/test_xmodule_graph.py`: only new test `test_build_accepts_a_single_file_root`; no existing assertion changed.
