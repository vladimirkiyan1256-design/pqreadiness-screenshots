# Post-review fixes for legacy cryptography remediation (2026-12-29)

Both blockers raised in `REVIEW_SUMMARY_2026-12-29.md` are closed in the
working tree on `feat/stage6-dependency-reporting` (HEAD `d4899d3`, no commit).

## 1. Redundant OSV ranges after alias merge

- `pqreadiness/ecosystems.py`: new `prune_ranges()` (with `_windows`,
  `_window_covered`, `_covered`) drops exact duplicate ranges and ranges whose
  vulnerable versions are fully covered by a wider range. Version comparison
  reuses `ecosystems.compare`; `fixed`/`limit` close exclusively, `last_affected`
  inclusively, so `[introduced 1.0, last_affected 2.0]` is not pruned against
  `[introduced 1.0, fixed 2.0]`.
- `_advisory()` runs `prune_ranges()` when reading records, and
  `scripts/fetch_osv.py:merge_aliases` runs it before writing snapshots.
- Rebuilt `pqreadiness/data/osv/*.json.gz` from `/tmp/osv-cache-2026-12-29`.
  `ic-cdk` / `CVE-2024-7884` now carries 1 combined range instead of 9
  (8 single-window ranges + duplicate subset + combined range); `inside()`
  answers are identical for 0.8.1, 0.8.2, 0.9.0, 0.15.0, 0.16.0.
- `tests/test_ecosystems.py`: replaced `assert len(advisory.ranges) >= 2` with an
  exact assertion of the single combined range; added
  `test_prune_ranges_drops_duplicates_and_covered_ranges`.

## 2. TLS NULL cipher and anonymous DH classification

- `pqreadiness/registry.py`: new critical, deprecated asset `null-cipher`
  (label `NULL cipher`).
- `pqreadiness/detect/tls.py`: suites containing `NULL` now emit `null-cipher`;
  anonymous key exchange (`ADH-*`, `AECDH-*`, `*_anon_*`) now maps to `DH` or
  `ECDH` and no longer falls into the OpenSSL short-name fallback that added a
  spurious `RSA`.
- `tests/test_tls.py`: the existing `test_cipher_assets_null_export_not_reported_as_des`
  asserted `tls._cipher_assets("TLS_NULL_WITH_NULL_NULL") == []`, i.e. it pinned
  the gap; it now asserts `{"NULL cipher"}` and `{"NULL cipher", "RSA"}` for
  `TLS_RSA_WITH_NULL_SHA256`, keeping the "not DES" intent. Added
  `test_cipher_assets_anonymous_key_exchange_is_not_rsa`.

## Checks (final tree)

- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_tls.py tests/test_ecosystems.py`
  -> `55 passed in 19.14s`
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_cbom_score.py tests/test_planning.py tests/test_patterns_config.py tests/test_legacy_detectors.py tests/test_check_reports.py`
  -> `160 passed in 14.66s`

`PYTEST_FULL_2026-12-29.log` (`2062 passed, 110 skipped`) was recorded before
these two fixes and was not re-run on the post-fix tree.

See `DIAG_ecosystems_ranges_AFTER_FIX.txt` and `DIAG_tls_cipher_suites_AFTER_FIX.txt`.
`FULL_WORKING_TREE_DIFF_vs_d4899d3.diff`, `DIFFSTAT.txt`, `DIFF_NUMSTAT.txt`,
`CHANGED_TRACKED_FILES.txt`, `GIT_STATUS_SHORT.txt`, `SHA256SUMS.txt` and
`FREEZE_METADATA.txt` are regenerated for the post-fix tree. The untracked plan
document is copied as `legacy-audit-remediation-2026-12-29.md`.
