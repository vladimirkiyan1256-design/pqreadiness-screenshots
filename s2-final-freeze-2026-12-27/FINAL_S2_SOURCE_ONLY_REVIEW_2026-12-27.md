# S2 final freeze and source-only diff review (2026-12-27 UTC)

Audit baseline: `pqreadiness` HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`, unchanged.
No commit, push, or Git ref change was made in `pqreadiness`; all S2 work is in the working tree.
The published package reviewed by the auditor is `f4fd4501858cc068d7a7bea7a8999a34b12df55c`
in `vladimirkiyan1256-design/pqreadiness-screenshots` (`s2-remediation-2026-12-27/`).

## 1. Frozen final diff

| Item | Value |
| --- | --- |
| Diff file | `FINAL_S2_SOURCE_ONLY_DIFF_4e6d37f.diff` |
| SHA-256 | `c62c86225de5942c4888163faf21934be7388b2f9a7f113030a1bafcdd3176ac` |
| Size | 13,704 lines |
| Paths | 17: 12 modified, 5 new, 0 deleted |
| Report artifacts | 0 `pqreadiness-out/*`, 0 `benchmarks/report.*` |
| vs published diff | byte-identical (same SHA-256) |
| vs published per-file hashes | 17/17 MATCH, 0 mismatches (`FREEZE_VS_PUBLISHED_f4fd450.txt`) |

The 17 frozen paths:

- `.github/workflows/crypto-readiness.yml` (M)
- `docs/architecture-contract.md` (M)
- `pqreadiness/harness.py` (M)
- `pqreadiness/verification/evidence.py` (M)
- `pqreadiness/xmodule/graph.py` (M)
- `pqreadiness/xmodule/languages.py` (M)
- `scripts/check_reports.py` (M)
- `tests/conftest.py` (M)
- `tests/test_languages.py` (M)
- `tests/test_python_supervisor.py` (M)
- `tests/test_xmodule_graph.py` (M)
- `tests/test_xmodule_integration.py` (M)
- `pqreadiness/data/report_history_registry.json` (A)
- `tests/test_p1c_notif.py` (A)
- `tests/test_p1c_process_isolation.py` (A)
- `tests/test_p1c_real_bwrap.py` (A)
- `tests/test_report_history_registry.py` (A)

The diff was generated with a temporary index (`git read-tree HEAD` + intent-to-add for the
five new files); the real index and working tree were not touched.
Supporting manifests: `FILE_HASHES_SHA256.txt`, `S2_SOURCE_ONLY_NAME_STATUS.txt`,
`S2_SOURCE_ONLY_STAT.tracked.txt`, `S2_SOURCE_ONLY_SCOPE_CHECK.txt`, `S2_SOURCE_ONLY_DIFF.sha256`.

## 2. Final review of the full S2 source-only diff

Result: **no blocking findings**. No source or test file was changed during this review, and
remediation was not expanded. The diff is frozen as listed above.

Areas reviewed in the diff and the properties confirmed from source:

- `pqreadiness/harness.py` — process confinement:
  - notification ABI is asserted (sizes `(80, 24, 64)`, syscall/arch numbers) at `:423`,
    `:456`; only `x86_64` is enabled (`NOTIF_MACHINES = ("x86_64",)` at `:114`) and an
    unsupported machine raises `SeccompInstallError` (fail-closed).
  - worker is checked single-threaded before filter install, after install and before exec
    (`:1814`, `:1820`, `:1854`); the initial `execve` is granted exactly one `CONTINUE`,
    later `execve` notifications are denied with `-EPERM` (`_handle_notification`, `:582`).
  - notification size/id validation and pid check accompany the SCM_CREDENTIALS handshake
    (`:582-623`, `:2109`).
  - process filter denies `fork`/`vfork`, `clone3` (ENOSYS), `clone` outside the
    `CLONE_THREAD` allow-list, and namespace/mount syscalls from a fail-closed table
    (`:120-183`, `:188-293`).
  - run phase executes from the read-only trusted mount (`:2537`, `:2586`, `:2594-2599`);
    manifest validation requires canonical `workdir`/roots, denies `/tmp`, `/proc`, `/dev`
    outside the workdir, and rejects symlinks, non-regular files, and shell wrappers
    (`:1928-2058`).
- `scripts/check_reports.py` — report-history registry and publication:
  - `derive_history` follows first-parent only; `registry_problems` validates records and
    the grandfathered boundary (`:961`, `:1048`).
  - dirty-source and dirty-report guards are separate (`:1231`, `:1244`).
  - `_stage_and_publish` creates a holder, keeps staging on publication failure, removes it
    on generator/validation failure, and ignores only its own `holder` during the
    leftover scan (`:1257`, `:1372`, `:1417`).
  - `s2_commit_problems`, `source_commit_in_rev` and `validate_r2_commit` encode the
    S2/R2 ordering (`:1471`, `:1478`, `:1502`).
- `pqreadiness/xmodule/languages.py`, `pqreadiness/verification/evidence.py`,
  `pqreadiness/xmodule/graph.py`: JVM fatal errors (`VirtualMachineError`, `ThreadDeath`,
  `LinkageError`) after observation remain fatal; ordinary observation/render errors are
  typed in `observation_errors`; JS/TS run policy stays 2048 MiB with ordinary JIT.
- `.github/workflows/crypto-readiness.yml`, `docs/architecture-contract.md`: contract text
  and CI step agree with the source above.
- `tests/*`: assertions are preserved or strengthened; changes are documented in
  `s2-remediation-2026-12-27/ASSERTIONS_CHANGES.md`.

Residual limits (documented, not new defects, no source change made):

- USER_NOTIF confinement is proven on `x86_64` only; `aarch64` fails closed by design
  (`harness.py:114`, `:423`). No aarch64 run was made.
- `bwrap` is absent on this host, so the real-bwrap tests are part of the 106 skipped tests
  in the local suite; Instabox results from the published package were not rerun this turn.
- `scripts/check_reports.py` exits 1 on the current uncommitted tree with
  `в HEAD нет реестра pqreadiness/data/report_history_registry.json` because the registry
  exists only in the working tree. This is the expected state before the S2 commit; the
  working-tree registry itself passes `registry_problems()` with `[]`.

## 3. Checks run on the frozen tree

| Check | Result |
| --- | --- |
| `.venv/bin/python -m pytest -q -p no:cacheprovider` | exit 0 — `1911 passed, 106 skipped in 221.57s` (`FULL_PYTEST.log`) |
| `tests/test_report_history_registry.py -k 'stage_and_publish or publish_reports or leftover'` | exit 0 — `6 passed, 22 deselected` (`STAGING_PUBLICATION_TESTS.log`) |
| `.venv/bin/python -m compileall -q pqreadiness tests scripts` | OK (`COMPILEALL.txt`) |
| `git diff --check 4e6d37f` (S2 paths) | OK (`GIT_DIFF_CHECK.txt`) |
| `registry_problems(ROOT, working-tree registry)` | `[]`; 63 records, 0 active, 63 grandfathered (`REGISTRY_AND_MIGRATION_STATE.txt`) |
| `migration_state(ROOT)` | `('NO_S2', None, None)` |
| `leftover_publication_problems(ROOT)` | `[]` |
| `scripts/check_reports.py` | exit 1, expected before S2 commit (`CHECK_REPORTS.*.txt`) |

Environment: `x86_64`, `bwrap` absent (`ENVIRONMENT.txt`), HEAD
`4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`, `git status --short` unchanged apart from this
freeze folder (`GIT_STATUS_SHORT.txt`).

## 4. Controlled next stage (not started; needs explicit permission)

1. **S2 commit** — requires explicit user authorization. Proposed single commit on top of
   `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` containing exactly the 17 frozen paths
   (including the new registry and 5 test files), no report artifacts.
2. **Post-S2 gate** — in a clean detached worktree at S2 (registry now in HEAD): verify
   `source_commit_in_rev(root, S2) == S2`, `s2_commit_problems(root, S2) == []`,
   `migration_state(root)` reports S2, and `scripts/check_reports.py` exit 0.
3. **R2** — only after step 2 passes: separate commit touching only the report paths,
   validated by `validate_r2_commit`.

## 5. Acceptance matrix

| Stage item | Status | Evidence |
| --- | --- | --- |
| Freeze final diff and hashes | done | `FINAL_S2_SOURCE_ONLY_DIFF_4e6d37f.diff`, `FILE_HASHES_SHA256.txt`, `FREEZE_VS_PUBLISHED_f4fd450.txt` |
| Final review of full S2 source-only diff | done | this document; no blocking findings |
| S2 commit | blocked: explicit permission required | not created |
| `source_commit(S2) == S2` check | pending S2 commit | not run |
| R2 | pending S2 gate | not started |
