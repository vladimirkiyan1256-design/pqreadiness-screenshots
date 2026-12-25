# Patch plan P1-A — LLM endpoint classification vs. actual key transmission

Status: revised plan (review resolutions of 2026-12-25, follow-up review clarifications of 2026-12-25, the raw-string delimiter fix of 2026-12-25, the whitespace-strictness fix of 2026-12-25, and the full Cc control-character fix of 2026-12-25 applied). Not implemented; no source, test or artifact changed. Base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

## 1. What is broken today (read from source at `4e6d37f`)

- `is_local_client` (`pqreadiness/llm/discovery.py:300-306`) reads the self-declared `client.is_local` attribute first and trusts it; without the attribute it splits `base_url` by hand: `0.0.0.0` counts as local, `http://[::1]:11434/v1` splits to `[` and counts as external, and `http://localhost:<port>@127.0.0.1:<port>/v1` is classified from `localhost` while urllib sends the request (and the `Authorization` header) to `127.0.0.1` with `localhost:<port>` as userinfo.
- `OpenAICompatibleClient` (`pqreadiness/llm/client.py:35-49`) accepts any `base_url`; `_request` (`:56-117`) uses `urlopen`, which reads `HTTP_PROXY`/`ALL_PROXY` from the environment and follows 3xx redirects with the `Authorization` header copied to the new location.
- Consent is checked only in `run_mode` (`discovery.py:455-459`) and in `run_llm_discovery` (`pipeline.py:113-117`). `explain()` (`pqreadiness/llm/explain.py:131`) and `ExplainerAgent` (`pqreadiness/agents/stages.py:173-188`) call `llm_explanations` with no check at all; `cli.py:979` builds `client_from_env()` for `agent --explain` without any consent flag.
- Test fakes declare `is_local=True` without an endpoint (`tests/test_phase6_llm.py:79`, `tests/test_llm_discovery.py:77`); `ReplayClient` (`pqreadiness/llm/evals.py:128-136`) does the same.

## 2. Review resolutions (changed decisions)

- **R1 — `is_local=True` is no longer trusted when there is no `base_url`.** A client is local only when either (a) it has a non-empty `base_url` that passes `is_loopback_base_url`, or (b) it is an instance of `LocalLLMClient`, a marker base class defined in `pqreadiness/llm/client.py` whose contract is "no network I/O at all" (`complete()` answers in-process). A duck-typed object with an `is_local = True` attribute and no `base_url` is **external**. `ReplayClient` inherits `LocalLLMClient`; test fakes that mean to be local inherit it or carry a loopback `base_url`; external fakes carry neither.
- **R2 — O1 and O2 accepted.** One explicit flag (`--llm-allow-external` / `allow_external=True`); no second confirmation for plain `http://`. The loopback set stays exact: `localhost`, `127.0.0.1`, `::1`.
- **R3 — Proxy bypass and its negative test.** Loopback requests use `build_opener(ProxyHandler({}), _NoRedirect())`. The negative test (external endpoint, no consent, proxy env set) asserts zero requests reach the origin **and** zero requests reach the proxy.
- **R4 — Redirects are refused.** `_NoRedirect` returns `None` from `redirect_request`, so any 3xx becomes an `HTTPError` and then `LLMError(retryable=False)`; the `Authorization` header is never replayed to another origin (an HTTP loopback stub can otherwise redirect to an external host).
- **R5 — Every transmission path goes through one consent helper.** `require_consent(client, allow_external, action)` is called by `run_mode`, `run_llm_discovery`, `run_eval` (per case, before any call), and `explain()` / `ExplainerAgent`; `agent --explain` gains `--llm-allow-external` and exits 2 without it for an external client.
- **R6 — Query and fragment delimiters are rejected on the raw URL string, not on `urlsplit` fields.** `urllib.parse.urlsplit("http://127.0.0.1:11434/v1?").query` is `""` — identical to a URL with no query — so a check on `parts.query` cannot see a bare trailing `?` (the same holds for `urlsplit("http://127.0.0.1:11434/v1#").fragment == ""`). `parse_endpoint` therefore inspects the raw string `s` before `urlsplit`: let `q = s.find("?")` and `h = s.find("#")`. If `h != -1` and (`q == -1` or `h < q`) → reject as a fragment (any `#`, including a bare trailing one; a `?` after `#` is never inspected as a query delimiter). Otherwise, if `q != -1` → reject as a query string (any `?`, including a bare trailing one). A URL with both, `...?x=1#frag`, is classified by the first delimiter (`?` → query). Percent-encoded `%3F` and `%23` are path characters, not delimiters, and stay in `path`. Both rejections are `LLMError(retryable=False)` at construction, for every scheme and consent value. The request URL is still built only from scheme, host, port and path, so a query can never be silently dropped or sent; rejecting it is the single rule (no merging or forwarding of query parameters).

## 3. Decisions

- **D1 Endpoint grammar.** `parse_endpoint(base_url)` → `Endpoint(scheme, host, port, path)`. Only `http`/`https`; lowercase scheme and host; reject empty input, any character with Unicode general category `Cc` (every control character: C0 `U+0000`–`U+001F` including NUL/TAB/LF/CR/ESC, and C1 `U+007F`–`U+009F` including DEL `U+007F` and NEL `U+0085`) — checked with `unicodedata.category(c) == "Cc"`, not `ord(c) < 0x20`; any character for which `str.isspace()` is true (Unicode whitespace in the raw string, leading, trailing or inner, e.g. space, TAB/LF/CR, U+0085, U+00A0 NBSP, U+2028, U+3000; the input is never stripped, trimmed or normalized before validation) — the forbidden set is the union `Cc ∪ isspace() ∪ {"\\"}`; backslashes; any raw `#` (including a bare trailing `#`); any raw `?` before the first `#` (including a bare trailing `?`) — R6; missing host; invalid ports (`parts.port` raises). Loopback = `host in {"localhost", "127.0.0.1", "::1"}`; `0.0.0.0` is external; `[::1]` works via `parts.hostname` and is formatted back as `[::1]:port` in `format_netloc`.
- **D2 Userinfo**: any `username`/`password` or `@` in netloc is rejected for every scheme and every consent value (`LLMError(retryable=False)` at construction and in `parse_endpoint`).
- **D3 Schemes**: only `http` and `https`; anything else is rejected.
- **D4 Local classification (revised).**
  ```
  def is_local_client(client) -> bool:
      base = getattr(client, "base_url", None)
      if isinstance(base, str) and base.strip():
          return is_loopback_base_url(base)
      return isinstance(client, LocalLLMClient)
  ```
  The `is_local` attribute is never read. `LocalLLMClient` is a plain marker base class (`class LocalLLMClient: is_local = True` — the attribute exists only for introspection, `is_local_client` checks the class).
- **D5 Transport.** `_request` re-parses `self.base_url` on every call (the attribute may be mutated), builds the URL from the parsed parts, uses `ProxyHandler({})` for loopback and `_NoRedirect` for all schemes. Proxies are still honoured for consented external endpoints (standard urllib behaviour).
- **D6 Consent.** `require_consent` raises `LLMError(..., retryable=False)` before any transport call when `client is not None and not is_local_client(client) and not allow_external`. CLI messages keep the existing wording (`--llm-allow-external` / `allow_external=True`).
- **D7 Error type and validation order.** `OpenAICompatibleClient(...)` validates `base_url` in `__post_init__`; `client_from_env()` validates via the constructor; missing `PQREADINESS_LLM_API_KEY` keeps its existing message. URL errors are `LLMError(retryable=False)`.

## 4. Files and functions

| File | Change |
|---|---|
| `pqreadiness/llm/client.py` | `Endpoint`, `parse_endpoint`, `format_netloc`, `is_loopback_base_url`, `LocalLLMClient` marker, `_NoRedirect`; validate in `OpenAICompatibleClient.__post_init__` (`:35-49`); `_request` (`:56-117`) uses the parsed URL and loopback opener; `client_from_env` (`:149-157`) unchanged in shape. |
| `pqreadiness/llm/discovery.py` | Rewrite `is_local_client` (`:300-306`) per D4; add `require_consent(client, allow_external, action)`; call it in `run_mode` (`:455-459`, same error text) and keep the `run_llm_discovery` blocked payload (`pipeline.py:113-117`). |
| `pqreadiness/llm/evals.py` | `ReplayClient(LocalLLMClient)` (`:128`); `run_eval` computes consent once per client and records a blocked/error case without calling `client.complete`. |
| `pqreadiness/llm/explain.py` | `explain(..., allow_external: bool = False)`; `require_consent(client, allow_external, "explain")` at the top of `explain` (`:187-192`) before `llm_explanations`. |
| `pqreadiness/agents/stages.py`, `pqreadiness/agents/orchestrator.py`, `pqreadiness/cli.py` | Thread `allow_external` from the new `agent --explain --llm-allow-external` flag into `Orchestrator` (`:31,101`) and `ExplainerAgent` (`:176-184`); on refusal print `error: ...` and return 2 before building or calling the client with external denies. |
| `pqreadiness/llm/__init__.py` | Export `parse_endpoint`, `is_loopback_base_url`, `LocalLLMClient`, `require_consent`. |
| `pqreadiness/llm/pipeline.py` | No logic change beyond using the shared helper; `external = client is not None and not is_local_client(client)` (`:101`). |
| `README.md`, `docs/AUDIT_BACKLOG.md:384` | Document userinfo rejection, raw query/fragment delimiter rejection incl. bare trailing `?`/`#` (R6), exact loopback set, `0.0.0.0` external, loopback proxy bypass, no redirects, `agent --explain` consent flag. |

## 5. Algorithm

```
def parse_endpoint(base_url):
    s = str(base_url or "")                          # no .strip(): whitespace is rejected, not normalized (D1)
    if not s or any(c.isspace() or unicodedata.category(c) == "Cc" or c == "\\"
                    for c in s): reject                  # Cc covers C0 0x00-0x1F and C1 0x7F-0x9F (D1)
    q = s.find("?")                                  # raw delimiters, not urlsplit fields (R6)
    h = s.find("#")
    if h != -1 and (q == -1 or h < q): reject("fragment is not allowed")
    if q != -1: reject("query string is not allowed")  # incl. bare trailing "http://h/p?" and "http://h/p?&"
    parts = urlsplit(s)                              # ValueError -> reject; parts.query == "" and parts.fragment == "" here
    if parts.scheme.lower() not in {"http", "https"}: reject
    if "@" in parts.netloc or parts.username is not None or parts.password is not None: reject
    host = parts.hostname                            # lowercased, brackets stripped
    if not host: reject
    port = parts.port                                # ValueError -> reject
    return Endpoint(parts.scheme.lower(), host.lower(), port, parts.path)
```
`parts.path` keeps `%3F` / `%23`; no `parts.query` or `parts.fragment` branch exists, because those fields are empty for bare delimiters and the raw check above already rejected every `?`/`#` delimiter.
Request URL: `urlunsplit((ep.scheme, format_netloc(ep), ep.path.rstrip("/") + "/chat/completions", "", ""))`.
`is_loopback_base_url(s)`: `parse_endpoint`;
`host in {"localhost", "127.0.0.1", "::1"}`; parse error → `False`.

## 6. Tests

`tests/test_llm.py` / `tests/test_llm_discovery.py`:
- Classification matrix: `localhost`, `127.0.0.1`, `[::1]` → local; `0.0.0.0`, `127.0.0.2`, external host → external; malformed URL → external; `is_local=True` object **without** `base_url` and not a `LocalLLMClient` → **external**; `LocalLLMClient` subclass without `base_url` → local; `ReplayClient` → local; any client with a loopback `base_url` → local (loopback wins over class).
- Construction rejects userinfo (`http://user:pass@127.0.0.1:11434/v1`, `http://localhost:11434@127.0.0.1:9/v1`), non-http schemes, whitespace/controls, backslashes, bad ports with `LLMError(retryable=False)`; `client_from_env()` propagates; missing-key message unchanged.
- `test_parse_endpoint_rejects_raw_query_and_fragment_delimiters` (new; the trailing-`?` case fails on a `if parts.query: reject` implementation, so it pins the fix):
  - rejected as query (`LLMError`, `retryable=False`, message mentions query): `http://127.0.0.1:11434/v1?x=1`, `http://127.0.0.1:11434/v1?`, `http://127.0.0.1:11434?`, `http://127.0.0.1:11434/v1?&`, `http://127.0.0.1:11434/v1?x=1#frag`, `http://127.0.0.1:11434/v1?#frag`.
  - rejected as fragment (message mentions fragment; the `?` inside the fragment is not reported as a query): `http://127.0.0.1:11434/v1#frag`, `http://127.0.0.1:11434/v1#`, `http://127.0.0.1:11434/v1#frag?x=1`.
  - accepted and parsed: `http://127.0.0.1:11434/v1` → path `/v1`; `http://127.0.0.1:11434/v1%3Fx=1` → path `/v1%3Fx=1` (`%3F` is not a delimiter); `http://[::1]:11434/v1` → host `::1`.
  - the same rejected URLs through `OpenAICompatibleClient(base_url=..., api_key="k")` raise `LLMError(retryable=False)`; `is_loopback_base_url("http://127.0.0.1:11434/v1?")` and `is_loopback_base_url("http://127.0.0.1:11434/v1#")` are `False`; `client_from_env()` with `PQREADINESS_LLM_BASE_URL=http://127.0.0.1:11434/v1?` propagates the error.
- `test_parse_endpoint_rejects_whitespace_without_stripping` (new; the leading- and trailing-space cases fail on a `.strip()`-first implementation, so they pin the fix):
  - rejected with `LLMError(retryable=False)`, message mentions whitespace: `" http://127.0.0.1:11434/v1"` (leading space), `"http://127.0.0.1:11434/v1 "` (trailing space), `"\thttp://127.0.0.1:11434/v1"`, `"http://127.0.0.1:11434/v1\n"`, `"http://127.0.0.1:11434 /v1"` (inner space), `"http://127.0.0.1:11434/v1\u00a0"` (non-ASCII whitespace).
  - `is_loopback_base_url(" http://127.0.0.1:11434/v1")` and `is_loopback_base_url("http://127.0.0.1:11434/v1 ")` are `False`; the same values through `OpenAICompatibleClient(base_url=..., api_key="k")` raise `LLMError(retryable=False)`; `client_from_env()` with `PQREADINESS_LLM_BASE_URL=" http://127.0.0.1:11434/v1"` propagates the error.
  - raw `?`/`#` handling stays as specified above: bare trailing `?`/`#` are rejected, and `#frag?x=1` is classified as a fragment.
- `test_parse_endpoint_rejects_all_cc_control_characters` (new; `\x7f`, `\x80`, `\x9f` and the other C1/Cc cases fail on a rule limited to `c.isspace() or ord(c) < 0x20`, so they pin the Cc check):
  - rejected with `LLMError(retryable=False)`, message mentions control character or whitespace: DEL `\x7f` (in the host, path and trailing position), C1 controls `\x80`, `\x81`, `\x85` (NEL), `\x9f`, and the ordinary ASCII/C0 controls `\x00` (NUL), `\x01`, `\x07` (BEL), `\x08` (BS), `\x09` (TAB), `\x0b` (VT), `\x0c` (FF), `\x0d` (CR), `\x1b` (ESC), `\x1f` (US), each embedded in `http://127.0.0.1:11434/v1` (e.g. `"http://127.0.0.1:11434/v1\x7f"`, `"http://127.0.0.1\x8011434/v1"`, `"http://127.0.0.1:11434/v\x1b1"`).
  - `is_loopback_base_url(...)` is `False` for every one of those values; `OpenAICompatibleClient(base_url=..., api_key="k")` raises `LLMError(retryable=False)`; `client_from_env()` with `PQREADINESS_LLM_BASE_URL=http://127.0.0.1:11434/v1\x7f` propagates the error.
  - every character in `U+0000–U+001F` and `U+007F–U+009F` (65 code points: 32 C0 + 33 C1) is rejected by a table-driven loop; accept cases are unchanged (`http://127.0.0.1:11434/v1`, `http://127.0.0.1:11434/v1%3Fx=1` → path `/v1%3Fx=1`, `http://[::1]:11434/v1` → host `::1`), proving percent-encoded `%3F` is still not a delimiter and no stripping or normalization was introduced.
  - raw `?`/`#` classification is unchanged: bare trailing `?`/`#` rejected, `?` before `#` is a query, and `?` inside a fragment (`#frag?x=1`) is classified as a fragment.
- e2e loopback-stub tests (one stub origin on 127.0.0.1, one attacker stub and one proxy stub on 127.0.0.1, all on ephemeral ports):
  1. local loopback endpoint, key set: key arrives at the origin; proxy stub receives nothing (`HTTP_PROXY=http://127.0.0.1:<proxy>`); stub proxy request count == 0.
  2. external endpoint (a non-loopback name in `base_url`, requests intercepted) without consent: `run_mode` raises before transport; origin stub and proxy stub receive **zero** requests while `PQREADINESS_LLM_API_KEY` is set.
  3. `llm-eval --client env` with external endpoint and no `--allow-external`: zero requests; with the flag, requests go to the stub.
  4. `agent --explain` external client, no flag: exit 2, zero requests; with `--llm-allow-external`: calls `llm_explanations`.
  5. Redirect: loopback origin answers 302 to attacker stub; client raises `LLMError` and attacker receives zero requests.
- Existing security assertions stay: `test_audit_log_has_no_prompt_or_secret` (`:284`) and the consent-refusal assertions in `tests/test_llm_discovery.py` are kept (message text unchanged). Only fakes whose intent is "local in-process client" are changed to inherit `LocalLLMClient`; no assertion is weakened or removed. `tests/test_stage3_llm.py`, `tests/test_phase6_llm.py`, `tests/test_integration_smoke.py` fakes get the marker or a loopback `base_url`.
All new tests use loopback stubs only (no internet, no DNS for non-loopback hosts).

## 7. Architecture impact

One policy (`parse_endpoint` / `is_loopback_base_url`) and one gate (`require_consent`) are the single source of truth. The `LLMClient` protocol is unchanged; local in-process clients are identified by the `LocalLLMClient` class, not by an attribute. No new module, no new command; `--llm-allow-external` on the agent command mirrors `scan --llm`.

## 8. Side effects and compatibility

- Duck-typed clients with `is_local=True` and no `base_url` now need `LocalLLMClient` (in-repo: `ReplayClient` and test fakes) or a loopback `base_url`.
- Userinfo URLs and `0.0.0.0` now require explicit consent / are rejected; loopback calls ignore environment proxies; redirects from the LLM endpoint are refused.
- No scan/SARIF/VEX/CBOM/report change; run `python scripts/check_reports.py` after implementation.

## 9. CI and acceptance criteria

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_llm.py tests/test_llm_discovery.py tests/test_agents.py tests/test_stage3_llm.py tests/test_phase6_llm.py`.
2. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
3. `.venv/bin/python scripts/check_reports.py` exits 0 against committed `pqreadiness-out/`.
4. GitHub Actions `Crypto readiness` on the pushed SHA: job `scan` green, including "Run the test suite" and "Committed reports match the scanner".
5. Evidence: (a) classification matrix including the untrusted `is_local=True` object; (b) e2e zero-request tests for origin and proxy without consent; (c) redirect refusal; (d) `agent --explain` consent; (e) raw query/fragment delimiter matrix incl. bare trailing `?` and `#`, leading/trailing whitespace rejection without stripping, and full Unicode `Cc` rejection including `\x7f`, `\x85` and C0/C1 controls; (f) docs no longer call `0.0.0.0` or userinfo URLs local.

## 10. Resolved choices

- O1: explicit `--llm-allow-external` only (no second flag for plain `http://`).
- O2: strict loopback set `localhost`, `127.0.0.1`, `::1`.

No open choices remain for this plan.
