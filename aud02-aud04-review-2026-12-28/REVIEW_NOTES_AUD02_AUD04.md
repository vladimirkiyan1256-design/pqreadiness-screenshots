# AUD-02 / AUD-04 review package (2026-12-28)

Base: `d4899d3aadb983111ccb6f901083f1ab10dcafb3` (`feat/stage6-dependency-reporting`), uncommitted working tree.
No commit, no push of `pqreadiness`, no PR update, no CI trigger, no Stage 2.
Scope: only AUD-04 (secret masking at legacy-asset boundaries), AUD-02 (local endpoint
classification and HTTP redirect refusal), and their regression tests.

## Working tree

- 18 modified tracked files (+677 / -67), plus one new test file
  `tests/test_aud02_endpoint_policy.py` (488 lines, mode 100644): 19 files in total,
  +1165 / -67 (`FULL_DIFF_d4899d3.diff`, 19 `diff --git` sections). `GIT_STATUS_SHORT.txt`
  shows the same 18 `M` tracked files and the one new `??` test file.
- `COMMIT_REVIEW.diff`: the precise commit-review diff — the exact same 19 file sections
  produced by `git add -N tests/test_aud02_endpoint_policy.py && git diff d4899d3 -- pqreadiness tests`
  (in `git diff` path order; the content of every section is byte-identical to
  `FULL_DIFF_d4899d3.diff`, which only places the new file last). `COMMIT_REVIEW_STAT.txt`:
  `git diff --stat` and `git diff --name-status` for that range. `git apply --check` against a
  clean `d4899d3` worktree succeeds, and applying it reproduces the working-tree content of
  all 19 files.
- `REDACT_FULL_AS_NEW.diff`: `pqreadiness/redact.py` shown in full as a new file, because the
  token-masking patterns (`_TOKEN_PATTERNS`, `mask_secrets`) are the core of AUD-04 and are hard
  to review from a small hunk.
- `GIT_STATUS_SHORT.txt`: `git status --short` at package time. The 272 pre-existing untracked
  files are untouched; the only new untracked file is `tests/test_aud02_endpoint_policy.py`.
- `TEST_RESULTS_AUD02_AUD04.txt`: exact commands and their real output.

## New file: necessity

- `tests/test_aud02_endpoint_policy.py` — regression suite for AUD-02: IP/DNS endpoint
  classification, `is_local_client` ignoring `is_local`, fail-closed consent, pinned loopback
  connection and peer check, and refusal of 301/302/303/307/308 redirects without resending
  POST/Authorization to another origin or another local port. No existing test file covers the
  transport, redirect and DNS-fake matrix, so it was added alongside the existing LLM test files.

No new production module was added.

## AUD-04: masking at every legacy-asset → Finding boundary

- `pqreadiness/redact.py:20,58` — `_TOKEN_PATTERNS`/`mask_secrets` mask secret-shaped literals
  (GitHub `ghp_`, AWS, Slack, etc.) in place, keeping the surrounding context and length marker
  (`token = "<masked 40 chars>"`).
- `pqreadiness/finding.py:269` — `Finding.to_dict()` serializes `evidence` through
  `mask_secrets`, so JSON serialization never contains a synthetic secret even if the in-memory
  field was set directly.
- `pqreadiness/finding.py:312` — `from_crypto_asset()` masks evidence into the record, and when
  masking changed the evidence recomputes the record id from the masked evidence (so
  `record.id == masked asset.id` and the stable-id invariant is kept). It does not mutate the
  input asset.
- `pqreadiness/finding.py:301` — `refresh_from_crypto_asset()` re-reads fields through
  `from_crypto_asset()` and masks the attached `asset.evidence` in place when present.
- `pqreadiness/models.py:192` — `ScanResult._sync()` masks record evidence (and direct edits to
  `Finding.evidence`) before comparing with baseline, so a mutated legacy asset cannot carry a
  raw secret back through `result.findings`; `_project_to_asset()` then writes the masked value
  back so `result.assets` is masked too.
- `pqreadiness/models.py:230` — `assets` setter masks evidence on every asset (existing and new)
  before it is stored or synced.
- `pqreadiness/models.py:269` — `add_finding(record, asset=None)` masks `record.evidence` and
  also a pre-attached `record.legacy_asset.evidence` so passing a `Finding` that already carries
  a legacy asset cannot bypass the boundary.
- `pqreadiness/llm/explain.py` — `_mask_line` / payload building masks evidence and history
  before they can be placed in an LLM prompt; non-secret evidence and ids are unchanged.
- `pqreadiness/llm/evals.py` — `ReplayClient` now declares a loopback `base_url`
  (`http://127.0.0.1:11434/v1`) instead of the trusted `is_local = True` attribute.

Required regression tests (present in `tests/test_finding_model.py`):
`test_sync_masks_legacy_asset_evidence_after_mutation`,
`test_add_finding_masks_preattached_legacy_asset`,
`test_assets_setter_masks_existing_mutated_asset`,
`test_report_serialization_never_contains_synthetic_secret_after_asset_mutation`,
plus `test_refresh_from_crypto_asset_masks_evidence`, the existing
`test_non_secret_evidence_and_id_are_unchanged_by_masking`, and redaction tests in
`tests/test_lexer_and_redact.py`.

## AUD-02: endpoint classification, consent, pinned transport, redirects

- `pqreadiness/llm/client.py:30-127`:
  - `_is_loopback_ip`: `ipaddress` check for loopback IPv4 (127.0.0.0/8), `::1`, and
    IPv4-mapped IPv6 (`::ffff:127.0.0.1`); `0.0.0.0` and `::` are not local.
  - `_parse_endpoint`: strict http/https URL; rejects whitespace/control chars, userinfo (`@`),
    missing host, bad port and malformed IPv6 brackets → `None` (external/fail closed).
  - `_looks_like_numeric_host`: decimal (`2130706433`), hex (`0x7f000001`), octal
    (`0177.0.0.1`), short (`127.1`) and trailing-dot numeric forms are treated as external.
  - `_resolve_local_targets`: IP literals are validated without DNS and returned as sockaddr
    tuples; hostnames are resolved with `socket.getaddrinfo(host, port, type=SOCK_STREAM)` and
    every answer must be loopback, otherwise `LLMError(retryable=False)` asks for consent. DNS
    errors and mixed answers fail closed. `localhost` is only accepted when resolution proves
    loopback.
  - `is_local_endpoint(url)` wraps this and returns `False` on any error.
- `pqreadiness/llm/discovery.py:300` — `is_local_client(client)` only reads
  `client.base_url`; the `is_local` attribute is ignored with **no fallback**. Missing/empty/
  malformed `base_url` is external. `_complete_with_retry()` forwards `allow_external` to clients
  that accept it.
- `pqreadiness/llm/client.py:149-210` — for non-consented endpoints the opener pins the resolved
  loopback sockaddr in a custom `HTTPConnection`/`HTTPSConnection`;
  `_connect_pinned()` connects only to the validated sockaddr and re-checks `getpeername()`
  is loopback. Proxies are disabled (`ProxyHandler({})`). Consent (`allow_external=True`) skips
  the loopback pin but still refuses redirects. Note: DNS pinning applies to this client's
  transport path; it is not claimed as full DNS-rebinding protection for code that uses another
  HTTP stack.
- `pqreadiness/llm/client.py:130` — `_RedirectRefusedHandler` overrides
  `http_error_301/302/303/307/308` and raises non-retryable
  `LLMError("model endpoint returned HTTP <code> redirect; redirects are refused", status=code)`
  after closing the response; no `Location` URL is echoed, no second request is made, and the
  original POST/Authorization is never re-sent (including to another port on the same host).
  200 responses continue to work.
- `pqreadiness/llm/client.py:238` — `_request()` classifies the endpoint before building or
  sending the request, converts malformed-URL construction errors to `LLMError(retryable=False)`
  and has no retry path for redirects. `complete()` and `complete_structured()` accept
  `allow_external=False`.
- `pqreadiness/cli.py`, `pqreadiness/agents/stages.py`, `pqreadiness/agents/orchestrator.py` —
  explicit `--llm-allow-external` opt-in plumbed to `explain(..., allow_external=...)`.
- `pqreadiness/llm/explain.py:133` — `_external_call_allowed()` uses `is_local_client()`;
  without consent or a verified loopback endpoint explanations fall back to rule-based output
  and the external client is not called.

## Existing "Worth checking" points from the prior review

- IPv6 loopback classification: now handled by `_is_loopback_ip`/`_parse_endpoint`; covered by
  `test_loopback_literals_are_local_without_consent` (`::1`, `::ffff:127.0.0.1`) and
  `test_malformed_or_ambiguous_urls_fail_closed`.
- Consent coverage: `is_local_client()` now needs a verified loopback endpoint from `base_url`;
  `is_local` is ignored, so fakes no longer bypass consent by attribute. Updated fakes:
  `tests/test_llm.py`, `tests/test_llm_discovery.py`, `tests/test_phase6_llm.py`,
  `tests/test_stage3_llm.py`, `tests/test_integration_smoke.py`. Tests that intentionally mock
  transport in `tests/test_phase6_llm.py` pass `allow_external=True` for the external test URL
  and monkeypatch `pqreadiness.llm.client._open_url`.
- The old failing `tests/test_llm.py::test_undecidable_endpoint_fails_closed` passes: the
  undecidable fake carries `base_url="not-a-url"`, which fails closed to external, no consent,
  so no call is made.

## Test results (real)

See `TEST_RESULTS_AUD02_AUD04.txt` for exact commands and output.

- `tests/test_aud02_endpoint_policy.py` — 51 passed in 8.27s (includes the three live-TLS tests).
- AUD-04 targeted `tests/test_finding_model.py tests/test_lexer_and_redact.py` — 55 passed in 1.92s.
- Affected LLM/finding sweep (8 files: finding_model, lexer_and_redact, aud02_endpoint_policy,
  llm, library_models, semantic, stage2_semantic, stage5_xmodule) — 164 passed, 2 skipped in 5.86s.
- Full `tests` suite (rerun on the final working tree after the last edit) — 2014 passed,
  110 skipped in 263.07s (0:04:23), exit 0. Full log: `FULL_PYTEST.log`.
- Tracked diff vs `d4899d3` is byte-identical to `FULL_DIFF_d4899d3.diff` (18 modified tracked
  files, +677 / -67; 19 sections including the new test file).
- `python -m compileall -q pqreadiness tests scripts` — exit 0.
- `git diff --check` — exit 0.
- `scripts/check_reports.py` — exit 0:
  `отчёты соответствуют генератору: 8 файлов, 41 находок`. Its own output notes it verified
  the committed HEAD in a clean detached worktree because the working tree has uncommitted
  changes; `pqreadiness-out/*` was not modified.

## Limitations / not verified

- No real external service is contacted. Network tests use a local `http.server` on 127.0.0.1
  and a mocked `socket.getaddrinfo`; external URLs use TEST-NET `203.0.113.10` literals.
- HTTPS pinning **is** runtime-verified in round 2 against a real local TLS server with a
  self-signed certificate carrying an IP SAN for 127.0.0.1: pinned round trip through a client
  `ssl_context` (`OpenAICompatibleClient.ssl_context`), untrusted certificate fails closed with
  `LLMError` before any payload is delivered, and a redirect over TLS is refused without a
  second request (`test_https_pinned_local_endpoint_round_trip`,
  `test_https_untrusted_certificate_fails_closed`, `test_https_redirect_is_refused_over_tls`).
- DNS pinning protects `OpenAICompatibleClient._request()`; custom transports passed to other
  code paths are outside this change.
- `scripts/check_reports.py` evaluated only the committed HEAD (d4899d3), not the uncommitted
  working tree; generated reports were deliberately left untouched.
- No commit/push/PR/CI/Stage 2 was performed; PR #65 remains blocked pending review of this diff.

## Round 2 — reviewer P2 follow-ups (2026-12-28, same working tree)

- **Finding id identity policy.** `from_hypothesis()` (used by `semantic.add_finding`),
  `from_semantic()` and `from_xmodule()` now mask evidence *before* computing
  `finding_id`, so the fingerprint always agrees with the stored evidence; a deterministic
  mask means a secret and its masked form never yield different ids for the same call site.
  The policy is documented in `pqreadiness/identity.py`. Tests:
  `test_hypothesis_id_is_taken_from_masked_evidence`, updated
  `test_add_finding_masks_secret_shaped_evidence` (see TEST_RESULTS note on the one
  changed assertion).
- **`/`-containing secrets.** `redact._CANDIDATE` now includes `/` and `_looks_like_secret`
  accepts upper+lower with `+`/`=`/`, so 40-char AWS-style secret access keys containing
  `/` are masked. Test: `test_mask_secrets_covers_slash_containing_secrets`.
- **HTTPS pinning runtime check.** See Limitations above — now verified, not assumed.

## Historical hidden-check changes (2026-12-28)

`HISTORICAL_CHANGES_COMMITS.md` lists the exact commits, parents and ranges behind the four
earlier flagged items (`properties.py`, `fuzzing.py`, `test_stage5_xmodule.py`,
`test_phase7_verification.py`) and checks each against `docs/architecture-contract.md`.
The hidden acceptance checker is not in the repository, so its first-failure SHA is unknown;
the ranges are reconstructed from git history before `27a09ee`.
