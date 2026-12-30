# S2 evidence index (2026-12-27 UTC)

Audit baseline: `pqreadiness` HEAD `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

| Folder | Contents |
|---|---|
| `s2-final-freeze-2026-12-27/` | Frozen 4e6d37f source-only diff, test logs, file hashes, `SHA256SUMS.txt` (21 entries, sha256 `d080c98a0d2fbad41f3c077a9a2e3bdd3270545723bf57f04831123e9eaa0421`) |
| `s2-remediation-2026-12-27/` | Acceptance matrix, follow-up staging contract, runtime evidence, `TEST_RESULTS.txt`, diffs, `SHA256SUMS.txt` |
| `s2-verification-2026-12-27/` | Verification diffs (`S2_FULL_DIFF_HEAD.diff`, `S2_FULL_DIFF_4e6d37f_WITH_NEW_FILES.diff`, `S2_TESTS_DIFF_4e6d37f.diff`), hashes and check outputs |
| `s2-verification-addendum-2026-12-27/` | `SHA256SUMS.txt` verification addendum, `SHA256SUMS_STATE.txt`, regenerated source-only diff |
| `verification-package-2026-12-27/` and `verification-package-2026-12-27.tar.gz` | Packaged evidence: `P1C_EVIDENCE.txt`, `REGISTRY_AND_MIGRATION_CHECKS.txt`, `SHA256SUMS.txt` |

Duplicate source-only diff: the same bytes (sha256
`c62c86225de5942c4888163faf21934be7388b2f9a7f113030a1bafcdd3176ac`) are kept
in three folders so each evidence package stays self-contained:
`s2-remediation-2026-12-27/S2_SOURCE_ONLY_DIFF_4e6d37f.diff`,
`s2-final-freeze-2026-12-27/FINAL_S2_SOURCE_ONLY_DIFF_4e6d37f.diff` and
`s2-verification-addendum-2026-12-27/REGENERATED_S2_SOURCE_ONLY_DIFF_4e6d37f.diff`.
