# Independent read-only review: legacy cryptography remediation (2026-12-29)

Frozen state: `HEAD = d4899d3aadb983111ccb6f901083f1ab10dcafb3`, branch
`feat/stage6-dependency-reporting`. No commit, push, PR or index change was made
in the `pqreadiness` repository during this review.

Package contents:
- `FULL_WORKING_TREE_DIFF_vs_d4899d3.diff` — full text diff of tracked files vs HEAD.
- `DIFFSTAT.txt`, `DIFF_NUMSTAT.txt`, `CHANGED_TRACKED_FILES.txt`, `GIT_STATUS_SHORT.txt`.
- `SHA256SUMS.txt` — sha256 of every modified tracked file and every untracked file.
- `FREEZE_METADATA.txt`, `PROCESS_CHECK.txt`.
- `DIAG_ecosystems_ranges.txt`, `DIAG_nvd_ecosystems.txt`, `DIAG_tls_cipher_suites.txt`.
- `PYTEST_FULL_2026-12-29.log` — full `pytest -q tests` run on the frozen tree.

## Verdict

Not ready to commit as-is because of two item-level gaps found by this review:

1. `tests/test_ecosystems.py` changed `assert len(advisory.ranges) == 2` to
   `>= 2`, and the merged CVE-2024-7884 record now has **9** ranges instead of 2.
   Ranges 0–7 are individual windows from RUSTSEC-2024-0372; range 8 is the
   superset window array from the CVE record. Range 0 is an exact duplicate and
   ranges 1–7 are subsumed by range 8. `ecosystems.inside()` results are correct
   (verified per version), so runtime behaviour is right, but the test no longer
   pins the data shape and hides the redundancy. Either deduplicate/subsumption-
   prune ranges in the OSV merge (`scripts/fetch_osv.py` merge step) or assert
   the exact expected range list; do not keep `>= 2`.
2. Live TLS probing does not flag NULL-encryption suites:
   `TLS_NULL_WITH_NULL_NULL -> []`, `TLS_RSA_WITH_NULL_SHA256 -> ['RSA']`
   (`pqreadiness/detect/tls.py:133-172`). A server negotiating a NULL cipher is
   effectively unencrypted and produces no finding. Also OpenSSL short name
   `ADH-AES128-SHA` (anonymous DH) gets a spurious `RSA` asset via the fallback
   at `tls.py:163-168`.

Other reviewed points are sound (details below).

## 1. Test changes in the working tree

| File | Change | Assessment |
|---|---|---|
| `tests/test_ecosystems.py` | `== 2` -> `>= 2` for CVE-2024-7884 ranges; new duplicate-record merge test | **Weakens the check** — see verdict item 1. New test only covers `ecosystems.advisories` record-level merge, not `fetch_osv` range union. |
| `tests/test_patterns_config.py` | Go `des.NewTripleDESCipher` expected `DES` -> `3DES`; extra AEAD/legacy asserts | Legitimate classification refinement. Verified `DES-CBC3-SHA`/`SSL_RSA_WITH_3DES_EDE_CBC_SHA` -> `3DES` only, `TLS_RSA_EXPORT_WITH_DES40_CBC_SHA` -> `DES`. |
| `tests/test_benchmark_dataset.py` | `excluded_cases == 1` -> `== 0`, `unsupported == []`; adds `python/cryptography` 1 tp / 1 tn | Consistent with new detector coverage; dataset/report regenerated from the same generator. |
| `tests/test_integration_smoke.py` | Fake client: `is_local = True` -> `base_url = "http://127.0.0.1:11434/v1"` | AUD-02 endpoint policy follow-up (loopback without flag). |
| `tests/test_phase6_llm.py` | Monkeys `pqreadiness.llm.client._open_url`, passes `allow_external=True` for external fake URLs | AUD-02 endpoint guard; behaviour preserved for external opt-in. |
| `tests/test_lexer_and_redact.py`, `test_finding_model.py`, `test_llm*.py`, `test_stage3_llm.py` | New tests for redact/finding_id/endpoint policy | AUD-02/AUD-04, not legacy remediation. |

## 2. NVD ecosystem normalization on real data

`pqreadiness/ecosystems.py:62-64` `normalize_ecosystem()` vs the shipped snapshot
`cve-nvd-full.json.gz` (generated 2026-12-29, 478,539 records):

- Actual `eco` values in the snapshot: `c` 465,339; `php` 10,586; `pypi` 597;
  `perl` 485; `maven` 393; `rust` 364; `go` 292; `rubygems` 270; `npm` 213.
- Normalization: `php->composer`, `pypi->pip`, `go->golang`, `rust->cargo`,
  `rubygems->gem`; `npm`, `maven`, `c`, `perl` unchanged.
- Real records matched through manifest ecosystem names (see
  `DIAG_nvd_ecosystems.txt`): pypi/python, php/php, go/thrift, rust/rust-openssl,
  rubygems/omniauth-oauth2, npm/node_packaged_modules, maven/enterprise_security_api_for_java
  all matched through `bankdata.match_versions()` with manifest ecosystem names.
- Pre-existing gaps (not introduced by this change, worth a backlog item):
  - `scripts/fetch_nvd.py` `eco_of()` mislabels non-package products by title/vendor
    regex: e.g. `CVE-2004-1489 opera_browser -> maven`, `CVE-2000-1240 anyportal_php -> php`,
    `CVE-2000-0883 mandrake_linux -> perl`.
  - No NuGet rule in `scripts/fetch_nvd.py` `ECO_RULES`; 0 records with `eco='nuget'`.
    .NET packages stay `eco='c'` (still match through the `c` fallback, but no
    normalized example exists).
  - Major targets (`django`, `lodash`, `express`, `rack`) are `eco='c'`, not the
    new aliases; normalization only affects the subset fetch_nvd classified.

## 3. Live TLS

- Probe covers TLS 1.0–1.3 only (`TLS_VERSIONS`, `tls.py:23-34`). Python/OpenSSL
  3 cannot negotiate SSLv2/SSLv3; the `VERSIONS` entries for `SSLv2`/`SSLv3` are
  unreachable from live probing, and `SSLv2` is mapped to the `sslv3` label
  (`tls.py:13-20`) — harmless today, misleading if ever reached.
- Cipher classification (`DIAG_tls_cipher_suites.txt`): 3DES/DES distinct, RC4/RC2
  flagged, EXPORT suites flagged by inner algorithm, AEAD vs CBC distinguished,
  TLS 1.3 names OK.
- Gap: NULL-encryption and anonymous suites (see verdict item 2).
- Process cleanup: no `openssl s_server` process is running; `/proc/3010` does
  not exist; no listener owned by openssl (`PROCESS_CHECK.txt`). Nothing left to stop.

## 4. AUD-02/AUD-04 separation

AUD-02/AUD-04 files (endpoint policy, redaction, finding_id): `pqreadiness/llm/client.py`,
`discovery.py`, `evals.py`, `explain.py`, `redact.py`, `finding.py`, `identity.py`,
`models.py`, `agents/orchestrator.py`, `agents/stages.py`, `docs/architecture-contract.md`
and their tests. Verified none of these diffs contain legacy-audit detector/corpus rules
and none of the legacy diffs contain AUD-02/AUD-04 hooks (0 hits each).
`pqreadiness/models.py` adds AUD-04 redaction around the pre-existing
`record.legacy_asset` field; that is AUD-04 code, not legacy crypto detection.
Only `pqreadiness/cli.py` contains both feature sets, in separate hunks
(`--tls-no-verify` on `scan` and `baseline` vs `--llm-allow-external`/endpoint
options). Legacy remediation did not lose or mix AUD-02/AUD-04 changes.

## 5. Test run

Full suite on the frozen working tree: `2062 passed, 110 skipped in 237.77s` (exit 0).
Command: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests`.
Log: `PYTEST_FULL_2026-12-29.log`. `HEAD` and the 76 working-tree status entries
(59 modified tracked + 17 untracked) were unchanged after the run.
