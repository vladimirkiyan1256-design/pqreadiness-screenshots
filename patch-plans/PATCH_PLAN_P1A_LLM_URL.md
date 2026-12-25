# Patch plan P1-A — LLM endpoint classification vs. actual key transmission

Status: proposal only. Baseline `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (`feat/stage6-dependency-reporting`, PR #65). No code, test or artifact was changed for this plan.

## 1. What is broken today (read from source at `4e6d37f`)

Two separate defects, and they must stay separate fixes:

1. **Classification trusts the wrong thing.** `is_local_client` (`pqreadiness/llm/discovery.py:300-306`) returns `bool(client.is_local)` first (lines 301-303), before looking at `base_url` at all. Only when `is_local` is missing does it split the string:
   `base_url.split("://", 1)[-1].split("/", 1)[0].split(":", 1)[0].lower()` and check it against `{"localhost", "127.0.0.1", "[::1]", "::1", "0.0.0.0"}`.
   Consequences (all present at `4e6d37f`):
   - `http://localhost:11434@attacker.example/v1` splits to `localhost` → classified local, while `urllib` connects to `attacker.example` (userinfo handling disagrees between the gate's split and the HTTP client).
   - `http://[::1]:11434/v1` splits to `[` → misclassified external (fail-safe direction, broken UX; already noted at `docs/AUDIT_BACKLOG.md:384`).
   - Any object with `is_local=True` and any `base_url` is treated as local.
   - `0.0.0.0` is treated as local.

2. **The gate is not applied on every path that can send data.**
   - Gated: `run_mode` (`pqreadiness/llm/discovery.py:443-459`: `local = is_local_client(client)` at :455, refusal at :456-458) and `LLMEngine` (`:570-586`); `pipeline.py:101-131` (`external = client is not None and not is_local_client(client)` at :101, refusal at :123, passes `allow_external` to `DiscoveryAgent` at :131); CLI `scan --llm` passes `--llm-allow-external` (`cli.py:1519-1539`); `llm-eval --client env` passes `--allow-external` (`cli.py:929-959`).
   - **Ungated:** `--explain` builds `client_from_env()` at `cli.py:979`, passes it through `agents/orchestrator.py:101` → `agents/stages.py:176-184` → `explain()` (`pqreadiness/llm/explain.py:187-197`), which calls `llm_explanations(findings, client, history)` with no `is_local_client` / `allow_external` check anywhere. A `PQREADINESS_LLM_BASE_URL=https://external.example/v1` + key sends findings to the external provider with no consent flag.

3. **Transmission ignores proxy env for loopback.** `_request` builds `f"{self.base_url.rstrip('/')}/chat/completions"` (`pqreadiness/llm/client.py:77`) and calls `urllib.request.urlopen` (`:87`). `urllib` honors `HTTP_PROXY` / `ALL_PROXY`; a request classified "local" can be routed through a proxy that sees the `Authorization` header (see `examples/branch-audit-2026-12-24/SECURITY_AUDIT.md`, scenario 1).

Requirement from review: classification and actual key transmission are separate concerns. The fix must make both read one parsed endpoint and be proven end-to-end that, with consent absent, the key is never transmitted anywhere (direct or proxy).

## 2. Decisions (defaults chosen here)

- **D1 Loopback set**: exact hostname in `{"localhost", "127.0.0.1", "::1"}` after `urllib.parse.urlsplit(url).hostname` (lowercased, IPv6 brackets stripped by the parser). Not local: `0.0.0.0`, `::`, any other `127.0.0.0/8` address (e.g. `127.0.0.2`, `127.1`), `::ffff:127.0.0.1`, `localhost.` (trailing dot), subdomains like `localhost.example.com`.
- **D2 Userinfo**: any `username`/`password` or `@` in netloc is **rejected** for every scheme and every consent value. This is a hard input-validation error, not a classification question.
- **D3 Schemes**: only `http` and `https`; reject anything else. Reject whitespace/control characters, backslashes, fragments, invalid ports (`parts.port` raising `ValueError`), empty hostname. External `http://` stays allowed with `allow_external=True` (LAN inference servers); loopback `http://` allowed without consent.
- **D4 Classification**: when the client exposes a non-empty `base_url` string, classification is `is_loopback_base_url(base_url)` only. An explicit `client.is_local` attribute is consulted **only** when there is no `base_url`, and an explicit `is_local=True` with a non-loopback `base_url` never overrides the URL. Invalid URL → classified external.
- **D5 Proxy bypass**: loopback endpoints use an opener with `urllib.request.ProxyHandler({})`, so the `Authorization` header cannot leave via an environment proxy. External endpoints keep default proxy behaviour (consent already required).
- **D6 Consent for `--explain`**: add `--llm-allow-external` to the agent/explain command, default `False`; refuse an external client with the same message as `run_mode` when the flag is absent.
- **D7 Error type**: `client_from_env()` and `OpenAICompatibleClient(...)` raise `LLMError(..., retryable=False)` for a rejected `base_url`; `is_local_client()` returns `False` (never raises) for invalid URLs.

## 3. Files and functions

| File | Change |
|---|---|
| `pqreadiness/llm/client.py` | New `parse_endpoint(base_url: str) -> Endpoint` (dataclass: scheme, host, port, path) raising `LLMError(retryable=False)`; `is_loopback_base_url(base_url: str) -> bool`; validate in `OpenAICompatibleClient.__post_init__` (`:35-49`); `_request` (`:56-117`) builds the URL from the parsed parts and uses `build_opener(ProxyHandler({}))` for loopback; `client_from_env` (`:149-157`) validates via constructor. |
| `pqreadiness/llm/discovery.py` | Rewrite `is_local_client` (`:300-306`) on top of `is_loopback_base_url` per D4. `run_mode` gate (`:455-459`) unchanged in shape. |
| `pqreadiness/llm/__init__.py` | Export `parse_endpoint`, `is_loopback_base_url` (optional, for tests/CLI). |
| `pqreadiness/llm/pipeline.py` | No logic change; relies on new `is_local_client`. Verify `:101-131`. |
| `pqreadiness/llm/explain.py`, `pqreadiness/agents/stages.py`, `pqreadiness/agents/orchestrator.py`, `pqreadiness/cli.py` | Add `allow_external: bool = False` to `explain()` (`explain.py:187`); check `client is not None and not is_local_client(client) and not allow_external` before `llm_explanations`; thread the flag from `cli.py` `run_agent_command` (`:979`) through `Orchestrator` (`orchestrator.py:31,101`) and `ExplainerAgent` (`stages.py:176-184`); new CLI flag `--llm-allow-external` on that command. |
| `README.md` (LLM section around `:342`), `docs/AUDIT_BACKLOG.md:384` | Document: userinfo URLs rejected; loopback set exact; `0.0.0.0` no longer local; env proxies bypassed for loopback; `--explain` requires consent for external endpoints. Mark backlog item :384 resolved if `[::1]` works after the change. |

## 4. Algorithm

```
def parse_endpoint(base_url):
    s = str(base_url or "").strip()
    if not s or any(ord(c) < 0x20 or c in "\\ " for c in s): reject
    parts = urlsplit(s)                       # may raise ValueError -> reject
    if parts.scheme.lower() not in {"http", "https"}: reject
    if parts.username is not None or parts.password is not None or "@" in parts.netloc: reject
    if parts.fragment: reject
    host = parts.hostname                      # raises/derives per urlsplit
    if not host: reject
    port = parts.port                          # ValueError -> reject
    return Endpoint(scheme.lower(), host.lower(), port, parts.path)
```
`is_loopback_base_url(s)`: try `parse_endpoint`; on error return `False`; return `host in {"localhost", "127.0.0.1", "::1"}`.

`is_local_client(client)`:
```
base = getattr(client, "base_url", None)
if isinstance(base, str) and base:
    return is_loopback_base_url(base)
flag = getattr(client, "is_local", None)
if flag is not None:
    return bool(flag)          # duck-typed test clients without base_url
return False                   # fail closed
```
`_request`:
```
ep = parse_endpoint(self.base_url)        # re-validate on every call (base_url may be mutated)
url = urlunsplit((ep.scheme, format_netloc(ep), ep.path.rstrip("/") + "/chat/completions", "", ""))
opener = build_opener(ProxyHandler({})) if is_loopback_base_url(self.base_url) else build_opener()
with opener.open(request, timeout=self.timeout) as response: ...
```
HTTP status/retry/JSON parsing and secret redaction stay as they are.

## 5. Tests (new and updated)

`tests/test_llm_discovery.py`:
- `test_is_local_client_classifies_only_exact_loopback` — parametrized local: `http://127.0.0.1:11434/v1`, `http://localhost:11434/v1`, `http://[::1]:11434/v1`, `https://LOCALHOST/v1`; non-local/invalid: `http://localhost:11434@attacker.example/v1`, `http://user:pw@127.0.0.1:11434/v1`, `http://127.0.0.1.attacker.example/`, `http://localhost.attacker.example/`, `http://127.0.0.2/`, `http://127.1/`, `http://[::ffff:127.0.0.1]/`, `http://0.0.0.0:11434/`, `ftp://localhost/`, `http://localhost:99999/`, `http:///v1`, `http://localhost\\@attacker.example/`, `http://localhost:11434/v1 @attacker.example`.
- `test_explicit_local_flag_cannot_override_remote_base_url` — client with `is_local=True` and `base_url="https://external.example/v1"` is external; a bare fake with `is_local=True` and no `base_url` stays local.
- `test_external_provider_requires_consent` (`:234`) stays and extends to the userinfo URL: `run_mode(..., allow_external=False)` raises before any request is attempted.
- **End-to-end proof of transmission** `test_key_reaches_only_the_url_the_gate_classified`:
  1. Start two `http.server` stubs on `127.0.0.1` ephemeral ports: `origin` (answers a valid chat completion, records `Authorization` and body) and `attacker` (records every request, answers the same).
  2. `client = OpenAICompatibleClient(api_key="test-key", base_url=f"http://localhost:{origin_port}@127.0.0.1:{attacker_port}/v1", model=...)` must raise at construction (D2) — assert `attacker.requests == []` and `origin.requests == []`.
  3. Without construction rejection the raw classification of that string would be local (small control assertion on `is_local_client`-style split to document the pre-fix path); with the fix no socket is opened.
  4. Positive case: `http://127.0.0.1:{origin_port}/v1` + `allow_external=False` → `run_mode` succeeds, `origin` receives exactly one `Authorization: Bearer test-key`, `attacker` receives nothing.
  5. Gate refusal with an external stub: `https://`/`http://127.0.0.1` is loopback, so use a client without `base_url` and `is_local=False` (or a stub with a non-loopback host that is never resolved) → `run_mode(..., allow_external=False)` raises and neither stub sees a request.
- `test_loopback_request_bypasses_env_proxy` — stub `HTTP_PROXY`/`ALL_PROXY=http://127.0.0.1:<proxy_port>`, send to loopback origin via the client; assert proxy captured no request containing the key and origin received it. Set env with `monkeypatch.setenv`, never touch real network.
- `test_explain_requires_consent_for_external_client` — `cli.py:979` path with external fake client and no flag → refuses; with `--llm-allow-external` → calls `llm_explanations`.
- `test_audit_log_has_no_prompt_or_secret` (`:284`) must still pass.

`tests/test_llm.py`: construction rejects userinfo/malformed URLs with `LLMError(retryable=False)`; `client_from_env()` propagates; missing-key message unchanged.

All new tests use loopback stubs only (no internet, no DNS for non-loopback hosts).

## 6. Architecture impact

One policy function (`parse_endpoint` / `is_loopback_base_url`) is the single source of truth read by both the consent gate and the transport. The `LLMClient` protocol is unchanged; duck-typed fakes without `base_url` keep working. No new module, no new command; `--llm-allow-external` on the agent/explain command mirrors the existing `scan --llm` flag.

## 7. Side effects and compatibility

- Previously "working" userinfo URLs and `0.0.0.0` base URLs are now rejected or require consent. Document in README.
- Loopback calls stop using environment proxies (`ProxyHandler({})`); this is intended.
- `--explain` against an external endpoint now needs explicit consent.
- No scan/SARIF/VEX/CBOM schema change and no report format change; committed reports in `pqreadiness-out/` should not change. Still run `python scripts/check_reports.py` after implementation and regenerate only if the check reports a mismatch.

## 8. CI and acceptance criteria

For the implementation commit (after your approval to commit/push):

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_llm.py tests/test_llm_discovery.py tests/test_agents.py` — all pass.
2. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures (baseline: 1820 passed in run 51624819215; local venv may skip bwrap/toolchain tests depending on environment).
3. Reports: `.venv/bin/python scripts/check_reports.py` exits 0 against committed `pqreadiness-out/`.
4. GitHub Actions `Crypto readiness` on the pushed SHA: `completed / success`; job `scan` steps "Run the test suite" and "Committed reports match the scanner" green.
5. Acceptance evidence for P1-A: (a) unit classification matrix; (b) e2e loopback-stub test showing zero requests to the attacker/proxy with consent absent and key present at the origin in the allowed case; (c) `--explain` consent test; (d) no config/docs text still telling users that `0.0.0.0` or userinfo URLs are local.

## 9. Open choices for you

- O1: Should external plain `http://` require a second confirmation beyond `--llm-allow-external`? Plan keeps it allowed with the existing flag (D3).
- O2: Should `127.0.0.0/8` all count as loopback? Plan keeps only `127.0.0.1` to stay strict (D1).
