# AUD-02 / AUD-04 review package (2026-12-28)

Base: `d4899d3aadb983111ccb6f901083f1ab10dcafb3` (`feat/stage6-dependency-reporting`), uncommitted working tree. No commit, no push of pqreadiness, no Stage 2.

## Files

- `FULL_DIFF_d4899d3.diff` — full working-tree diff vs `d4899d3` (10 files, +248/−18 after the late setter fix).
- `REDACT_FULL_AS_NEW.diff` — `pqreadiness/redact.py` as a complete new file (requested form; the file is tracked and modified, so the full diff also contains it).
- `GIT_STATUS_SHORT.txt` — `git status --short` at packaging time.

## Reviewer questions, answered with probes (2026-12-28)

1. **IPv6 loopback (`[::1]`) in `is_local_client` (AUD-09 concern).** The known AUD-09 defect is still present in `pqreadiness/llm/discovery.py:300` (string split, no IPv6 awareness): `http://[::1]:8080/v1` and `http://[::ffff:127.0.0.1]:8080/v1` are classified **external**. Direction is fail-closed, not a bypass: such endpoints now require `--llm-allow-external` consent. Probed values (all "False" = treated external = fail closed): `[::1]`, `[::ffff:127.0.0.1]`, `https://localhost@evil.example/v1`, `http://2130706433/v1` (decimal 127.0.0.1), `http://127.0.0.2:8080`, `not-a-url`, ``. Fail-open residual risk (pre-existing, out of AUD-02 scope): a literal `localhost`/`127.0.0.1` whose DNS resolves elsewhere. `pqreadiness/llm/client.py` sets no `is_local` attribute, so the base-url path is the only classification.
2. **Consent coverage.** The only LLM network call is `client.complete(...)` at `pqreadiness/llm/explain.py:176`, behind `_external_call_allowed()` (explain.py:134-150: local endpoint or explicit `allow_external`, any exception → refuse). `grep -n '\.complete(' pqreadiness/` shows no other call site. `scan --allow-external` (cli.py:959) already gated before this change.
3. **Masking bypass via other entry points.** Found and fixed during packaging: `ScanResult.assets` setter (models.py:224) inserted new assets via `from_crypto_asset(asset)` without masking — probe showed `UNMASKED` before the fix. Fixed in the working tree (models.py setter now masks `asset.evidence` like `add()`/`add_finding()`), regression test `test_assets_setter_masks_secret_shaped_evidence` added to `tests/test_finding_model.py`. Other entry points: `add()` (masked, pre-existing), `add_finding()` (masked, this change), `detect/semantic.py:362` → `add_finding` (covered). `from_hypothesis` (finding.py:504) only builds standalone records for verification serialization, it does not insert into `ScanResult`.
4. **LLM payload fields.** Payload contains key, algorithm, severity, surface, location, line, replacement, references (rule/template data, not scanned source) plus `evidence` and `history`, which are the only free-text fields and are now masked (`mask_secrets`).

## Checks on the final code

- `pytest tests/test_llm.py tests/test_lexer_and_redact.py tests/test_finding_model.py tests/test_llm_discovery.py tests/test_phase6_llm.py tests/test_stage3_llm.py tests/test_library_models.py tests/test_cli_and_source.py tests/test_agents.py` → 161 passed, exit 0 (65 of them after the late setter fix).
- Full suite on the pre-setter-fix tree: 1954 passed, 110 skipped, exit 0.
- `python -m compileall -q pqreadiness tests scripts` → OK.
- `scripts/check_reports.py` → exit 0 (checks the committed HEAD in a detached worktree, unaffected by working-tree changes).
