# pqreadiness-screenshots

Audit reports, patch plans, and diffs for `vladimirkiyan1256-design/pqreadiness`.

## Latest updates (2026-12-25)

- `P1C_REAUDIT_2026-12-25.md` — P1-C re-audit: kernel process-creation filter, fail-closed bwrap checks, full suite `1832 passed, 72 skipped`; real-bwrap check cannot run in the container (`bwrap` absent, `clone(CLONE_NEWUSER)` returns EPERM, `Seccomp: 2`).
- `P1C_HIDDEN_CHECK_CHANGES_2026-12-25.md` — review of the four edits made to docstrings/assertions after the hidden acceptance check failed; none needs restoring.
- `P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md` — design-only analysis of the second `execve` in the run phase (seccomp USER_NOTIF proposal, ptrace fallback, RLIMIT_NPROC/bwrap policy).
- `P1C_diff.diff` — full working-tree diff for the five P1-C files vs `HEAD` `4e6d37f` (1546 lines, 62751 bytes).
- `INTEGRATION_BRANCHES_AUDIT_2026-12-25.md` — audit of the remaining integration branches.
- `FOLLOWUP_DIFF_FOR_REVIEW.diff` — diff for `evidence.py`, `languages.py`, `test_languages.py`, plus committed `harness.py` and integration-test changes.
- `patch-plans/` — N1, P1-A, P1-B, P1-C patch plans.

Older reports and diffs remain in the repository root.
