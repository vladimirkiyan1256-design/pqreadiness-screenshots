# SHA256SUMS.txt and frozen-diff verification addendum (2026-12-27 UTC)

`pqreadiness` HEAD is `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (unchanged).
No commit, push, ref change, or source/test edit was made; S2 remains frozen in the working tree.

## 1. SHA256SUMS.txt: what was deleted and what is present

- No tracked file was deleted: `git diff --summary HEAD` is empty,
  `git diff --name-status --diff-filter=D HEAD` is empty, and the whole audit tree
  `examples/branch-audit-2026-12-24/` is untracked in `pqreadiness` (`git ls-files` = 0).
  `git status --porcelain=v1` has no `D` entries (`GIT_DELETION_STATE.txt`).
- `examples/branch-audit-2026-12-24/s2-final-freeze-2026-12-27/SHA256SUMS.txt` exists:
  1,964 bytes, 21 entries, sha256
  `d080c98a0d2fbad41f3c077a9a2e3bdd3270545723bf57f04831123e9eaa0421`.
  `sha256sum -c SHA256SUMS.txt` -> 21 OK, 0 failures.
- The local file hash equals `git show 8d283315201bddff5577e70b0813fb03eff3d7ec:s2-final-freeze-2026-12-27/SHA256SUMS.txt`,
  and `diff -rq` between the local freeze folder and the published folder is identical
  (22 files) (`SHA256SUMS_STATE.txt`).
- Cause of the run-record line "Also deleted in this run ... SHA256SUMS.txt": during
  creation of the new freeze folder the manifest was generated in one command as
  `rm -f SHA256SUMS.txt && sha256sum $(ls -1 | sort) > SHA256SUMS.txt`. The folder did
  not exist before that run; the `rm -f` was a no-op/regeneration step so the manifest
  would list the other 21 files sorted without hashing itself. The run record recorded
  the `rm` as a deletion. The file was rewritten in the same command and published in
  commit `8d283315`. Nothing was lost and no restore was needed.
- Other packages verified from the repository root:
  - `s2-remediation-2026-12-27/SHA256SUMS.txt`: 59 OK, 0 mismatch, 0 missing.
  - `verification-package-2026-12-27/SHA256SUMS.txt`: 10 OK, 0 mismatch, 0 missing.

## 2. Working tree vs frozen S2 diff

- Regenerated the 17-file diff with a temporary index (real index untouched):

  ```sh
  tmpidx=$(mktemp)
  GIT_INDEX_FILE=$tmpidx git read-tree HEAD
  GIT_INDEX_FILE=$tmpidx git add -N pqreadiness/data/report_history_registry.json \
    tests/test_p1c_notif.py tests/test_p1c_process_isolation.py \
    tests/test_p1c_real_bwrap.py tests/test_report_history_registry.py
  GIT_INDEX_FILE=$tmpidx git diff 4e6d37f -- .github/workflows/crypto-readiness.yml \
    docs/architecture-contract.md pqreadiness/data/report_history_registry.json \
    pqreadiness/harness.py pqreadiness/verification/evidence.py \
    pqreadiness/xmodule/graph.py pqreadiness/xmodule/languages.py \
    scripts/check_reports.py tests/conftest.py tests/test_languages.py \
    tests/test_p1c_notif.py tests/test_p1c_process_isolation.py \
    tests/test_p1c_real_bwrap.py tests/test_python_supervisor.py \
    tests/test_report_history_registry.py tests/test_xmodule_graph.py \
    tests/test_xmodule_integration.py
  ```

- Regenerated diff sha256 `c62c86225de5942c4888163faf21934be7388b2f9a7f113030a1bafcdd3176ac`,
  identical (`cmp`) to `s2-final-freeze-2026-12-27/FINAL_S2_SOURCE_ONLY_DIFF_4e6d37f.diff`.
  The same bytes are kept in all three evidence folders:
  `s2-remediation-2026-12-27/S2_SOURCE_ONLY_DIFF_4e6d37f.diff`,
  `s2-final-freeze-2026-12-27/FINAL_S2_SOURCE_ONLY_DIFF_4e6d37f.diff` and
  `s2-verification-addendum-2026-12-27/REGENERATED_S2_SOURCE_ONLY_DIFF_4e6d37f.diff`.
- 17/17 paths match `FILE_HASHES_SHA256.txt`; 0 tracked deletions vs `4e6d37f`
  (`WORKTREE_VS_FROZEN_DIFF.txt`, `REGENERATED_S2_SOURCE_ONLY_DIFF_4e6d37f.diff`).

## 3. Existing test assertions vs `4e6d37f`

`git diff 4e6d37f -- tests/`: 6 removed assert lines, 137 added assert lines,
0 added `@pytest.mark.skip`/`xfail` (`ASSERTIONS_RECHECK.txt`). Each removed assertion
is replaced by an equal or stricter check:

- `memory_mb == 1024` -> `== 2048` (JS/TS run policy).
- `DUMPABLE_FD_OPEN_OK/ERR` (used `os.fork`) -> fork is now denied (`FORK_ERR 1`);
  replaced by `OWN_FD_OPEN_OK` / not `OWN_FD_OPEN_ERR` and `SUPERVISOR_FD_OPEN_ERR 13`,
  plus new `test_supervisor_is_non_dumpable_and_target_is_dumpable` (probe dumpable 1,
  supervisor dumpable 0, supervisor fd3/mem EPERM 13, own mem OK).
- `scope["_install_child_filter"]() == 0` -> `scope["install_process_filter"](deny_exec) == 0`
  plus exact seccomp syscall tuple `(317, 1, 1)` on x86_64 / `(277, 1, 1)` otherwise.
- `CHILD_WRITE_ERR 9` (forked grandchild) -> fork blocked: no `FORK_OK`, `FORK_ERR 1`.
- `fork SIGNAL_ERR 1` -> `FORK_ERR 1` from `libc.fork()` returning -1 with errno 1.
- `tests/test_xmodule_integration.py` renames now-advisory tests and adds
  `observations_trusted is False`, `observations_integrity == "untrusted-worker"`,
  `finding(asset)["verification_status"] != verify.CONFIRMED`.

## 4. Clone-filter wording note

- The summary comment at `pqreadiness/harness.py:98` says "allows only pthread-style
  clone(2) threads (allow-listed flags with CLONE_THREAD)".
- The precise contract is at `:116-119` and enforced at `:243-249`: high 32 bits of
  `flags` must be zero, `CLONE_THREAD` must be set, and every bit outside
  `CLONE_THREAD_ALLOWED` must be zero. It does not require every allowed pthread flag
  to be present simultaneously.
- Not edited: the diff is frozen and accepted; changing `harness.py` now would break
  the frozen hash `c62c8622...`. Suggested as a separate post-S2 wording-only change.

## 5. Status

- Frozen diff and working tree match; no evidence file is missing locally or in the
  published package.
- S2 commit not created; it needs explicit permission. After S2 exists: verify
  `source_commit_in_rev(root, S2) == S2` and `scripts/check_reports.py` exit 0 in a
  clean detached worktree, then R2 only after that gate passes.
