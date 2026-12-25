# Patch plan P1-B — research approval bound to candidate content

Status: proposal only. Baseline `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (`feat/stage6-dependency-reporting`, PR #65). No code, test or artifact was changed for this plan.

## 1. What is broken today (read from source at `4e6d37f`)

`pqreadiness/research/gate.py` chains the human-review history and binds stage order, reviewer and evidence, but nothing binds the **content** that was reviewed:

- `add_candidate` (`:244-268`) stores `stored = dict(candidate)` with `review_stage` / `review_status = "candidate"` (`:253-254`) in `db["candidates"]` and creates a gate entry whose first history record is written with `_append_history` (`:128`).
- `advance` (`:270-319`) calls `verify_db` (`:273`) and appends `{"stage", "reviewer", "note", "evidence"}` without any digest of the candidate (`:308-309`), then updates the candidate's `review_stage` / `review_status` (`:312-315`) — the only mutation of a candidate.
- `verify_db` (`:137-166`) validates the audit chain, each gate history hash chain (`_entry_hash` at `:82`, `prev_hash`, `seq`) and that the last stage matches; it never reads `db["candidates"]` content.
- `export_rule_pack` (`:322-375`) calls `verify_db`, then exports every candidate whose gate stage is `approved_rule_pack` (`:344-363`), pulling `detection_conditions`, `positive_tests`, `negative_tests`, etc. live from `db["candidates"]` and `source_provenance` live from `db["sources"]` (`:327-343, :359-361`).

Consequence: after a legitimate approval, editing any substantive field of a candidate in the research DB JSON (pattern, tests, description, sources list) keeps `verify_db`, `load`, `save`, `advance` and `export_rule_pack` green, and the edited content is exported as approved. The existing external-anchor helpers (`external_anchor` `:46-56`, `verify_external_anchor` `:59-72`) already document the chain's limit: a writer who controls the whole file can re-chain everything.

## 2. Threat model — explicit choice (required by review)

**Chosen model TM-1: tamper-evident binding inside the DB, anchored by the existing external anchor.**

- Trusted: the reviewer's approval action at review time; the DB file as written by `gate.save`; the external anchor (`audit_count` / `audit_head` published outside the file, e.g. committed export manifest or signed note) taken after approval.
- In scope: (a) post-approval edits to candidate fields or to the provenance of a candidate's sources, made without rewriting the whole DB; (b) replay of an older approval onto changed content; (c) duplicate candidate records with the same `candidate_id` smuggling un-reviewed content into export; (d) a DB written by an older schema that never bound content.
- Out of scope (stated in the docstring and README/research docs): an adversary who can rewrite the entire DB file consistently **and** publish a new external anchor. That is the same boundary `external_anchor` already declares; closing it requires reviewer signatures (TM-2), which is not part of P1-B.
- Consequence for exports: the approved rule pack carries `candidate_sha256` and the approval history hash, so a downstream consumer or CI can pin them with `verify_external_anchor` / a committed manifest and get an external anchor for free.

## 3. Decisions

- **D1 Digest scope.** `_candidate_digest(db, candidate)` = SHA-256 over canonical JSON (`sort_keys=True`, `separators=(",", ":")`, `ensure_ascii=False`, `allow_nan=False`) of:
  - `candidate` without the two gate-owned lifecycle keys `review_stage`, `review_status` (the only fields `advance` changes at `:312-315`); all other keys included as-is;
  - plus the candidate's referenced sources reduced to their provenance identity fields, sorted by `source_id`: `source_id, title, url, publisher, source_type, version, published_at, updated_at, retrieved_at, checksum`. Trust fields (`trust_status`, `trust_rank`) are **excluded** so re-evaluating trust does not invalidate an approval; provenance cannot be swapped after approval.
- **D2 Where the digest is stored.** In every gate history record (`candidate_sha256` passed into `_append_history` at both call sites: `add_candidate` `:244` and `advance` `:308`), so it is covered by `_entry_hash`; and in the audit details of `candidate_added` / `stage_advanced` (`_audit` `:89`). No separate mutable field on the candidate itself.
- **D3 Schema bump.** `SCHEMA = "pqreadiness-research-db/1"` (`:31`) becomes `"pqreadiness-research-db/2"`. `load` (`:228-236`) rejects `/1` with an explicit message: reviews from schema 1 are not content-bound and must be re-run on schema 2; no silent migration (a migration that stamped today's content onto old approvals would defeat the binding). `verify_db` also rejects any history entry missing a well-formed `candidate_sha256`.
- **D4 Duplicate / orphan records.** `verify_db` rejects duplicate `candidate_id` values in `db["candidates"]` and candidates without a matching gate entry (and gate entries without a candidate).
- **D5 Correction workflow after approval.** Editing an approved candidate is refused; a correction is a new candidate (new `candidate_id`) reviewed through the full gate. Documented in the gate docstring.
- **D6 Export contract.** Each approved record in `export_rule_pack` gains additive `"candidate_sha256"` and `"candidate_sources_sha256"` (or one combined digest plus the component values) and keeps `approved_review` as today. Rule pack schema string `pqreadiness-rulepack-approved/1` stays, because the change is additive; if any test compares the full dict, update it to expect the new keys.

## 4. Files and functions

| File | Change |
|---|---|
| `pqreadiness/research/gate.py` | Add `_candidate_digest(db, candidate) -> str`; bump `SCHEMA` (`:31`); extend `verify_db` (`:137-166`) after the history loop with candidate/gate symmetry + duplicate check + digest comparison for every history entry; `add_candidate` (`:244`) computes and records digest in the history record and audit; `advance` (`:270`) recomputes, compares against `entry["history"][0]["candidate_sha256"]` **before** appending (raises `ValueError` naming candidate, stage and both digests if content changed mid-review), records the same digest in the new record and audit; `export_rule_pack` (`:322`) already calls `verify_db` and additionally asserts the recomputed digest equals `entry["history"][-1]["candidate_sha256"]` before appending each approved record (defense against a caller that mutated `db` between `verify_db` calls), and adds the digest fields to each approved record. Module docstring gains the TM-1 threat-model paragraph. |
| `pqreadiness/cli.py` | No new commands. `research review` (`:848-858`) and `research export` (`:742, :854-857`) already catch `ValueError` and exit 2 with `error: research ...`; the new messages flow through. `scan --research-db` (`:1585-1588`) already catches and prints the error. Verify exit code stays non-zero for a tampered DB on `research export`. |
| `docs/` / README research section | Document schema `/2`, the digest binding, the TM-1 boundary and the "new candidate for corrections" workflow. Update any example DB schema text. |

## 5. Algorithm in detail

```
def _candidate_clean(candidate):
    return {k: v for k, v in candidate.items() if k not in ("review_stage", "review_status")}

def _candidate_digest(db, candidate):
    sids = [str(s) for s in candidate.get("sources") or ()]
    src_index = {str(s.get("source_id")): s for s in db.get("sources") or ()}
    sources = []
    for sid in sorted(set(sids)):
        s = src_index.get(sid)
        if s is None:
            raise ValueError(f"candidate {candidate.get('candidate_id')!r} cites unknown source {sid!r}")
        sources.append({k: s.get(k) for k in PROVENANCE_KEYS})
    payload = {"candidate": _candidate_clean(candidate), "sources": sources}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()
```
`verify_db` addition (inside the existing per-entry loop, so every gate entry is covered):
```
cid = str(entry.get("candidate_id") or candidate_id)
cand = by_id.get(cid)                      # built once, duplicates rejected
expected = _candidate_digest(db, cand)
for index, item in enumerate(history, 1):
    recorded = item.get("candidate_sha256")
    if not (isinstance(recorded, str) and len(recorded) == 64 and all(c in "0123456789abcdef" for c in recorded)):
        raise ValueError(f"gate history for {candidate_id!r} entry {index} is not bound to candidate content")
    if recorded != expected:
        raise ValueError(
            f"candidate {candidate_id!r} content changed after review entry {index} "
            f"(stage {item.get('stage')!r}): recorded {recorded}, actual {expected}")
```
Order inside `verify_db`: audit chain → gate_map shape → existing history chain loop → duplicate/symmetry checks → digest loop. Any failure raises `ValueError`, so `load`, `save`, `advance`, `export_rule_pack` all fail closed and `save` does not overwrite the file.

## 6. Tests

New tests in `tests/test_phase8_research.py` (and `tests/test_stage6_research.py` where the gate pipeline lives):

- `test_verify_db_detects_candidate_edit_after_approval` — build DB, `add_candidate`, advance through `technical_review` → `benchmark` → `regression_tests` (with valid evidence) → `approved_rule_pack`; mutate one field each of: `detection_conditions`, `positive_tests`, `technical_description`, `sources` list; assert `verify_db` raises `ValueError` mentioning "content changed", and `export_rule_pack` raises too.
- `test_save_and_load_refuse_tampered_db` — write DB to disk with `gate.save`, edit the JSON file directly (candidate field changed, hashes untouched), assert `load` raises and `save` on a tampered in-memory DB does not modify the file (compare bytes before/after).
- `test_advance_refuses_content_change_mid_review` — mutate candidate between `technical_review` and `benchmark`; `advance` raises, history length and `audit_count` unchanged.
- `test_cli_research_export_refuses_tampered_candidate` — run the CLI `research export` path on the tampered DB (in-process `main(...)` capture); non-zero exit, stderr contains the mismatch, no approved pack printed.
- `test_rule_pack_carries_content_digest` — approved export contains `candidate_sha256` equal to `_candidate_digest`; `save` → `load` round trip passes; modifying an unreferenced source does not change the digest; modifying a referenced source's `url`/`checksum` makes `verify_db` fail; changing only `trust_status` does not.
- `test_schema_v1_db_is_rejected_and_missing_digest_history_is_rejected` — `/1` payload fails `load` with an actionable message; a `/2` DB whose history entry lacks `candidate_sha256` fails `verify_db`.
- `test_duplicate_candidate_id_is_rejected` — append a second record with the same `candidate_id` (different content); `verify_db` raises before export can include it.
- `test_full_consistent_rewrite_is_outside_tm1_but_fails_external_anchor` — take `external_anchor(db)` after approval, then simulate a full rewrite (edit candidate, re-chain history and audit hashes); show `verify_db` passes (inherent limit) and `verify_external_anchor(db, **old_anchor)` raises. This pins the documented threat boundary in an executable test.
- Existing gate tests must stay green: `tests/test_phase8_research.py::test_review_gate_refuses_automated_reviewer_and_exports_provenance` (`:259`), `::test_gate_requires_passed_exactly_true` (`:282`); `tests/test_stage6_research.py::test_review_gate_requires_order_reviewer_and_evidence` (`:114`), `::test_unapproved_candidate_is_never_exported` (`:143`), `::test_cli_research_pipeline_grounded_and_gated` (`:153`). Only additive-field assertions may need updating; no assertion about refusal, ordering, evidence or automated reviewers may be weakened.
- `tests/test_phase10_reporting.py:241` writes `gate.empty_db()`; verify still passes.

## 7. Architecture impact

The gate remains the single authority for what may be exported. Content binding is enforced in `verify_db`, which every read/write/advance/export path already calls (`load :228`, `save :238`, `add_candidate :245`, `advance :273`, `export_rule_pack :324`), so no call site can bypass it. The existing `external_anchor` helpers get a practical partner (digest in every export) without a new command or schema for the rule pack.

## 8. Side effects and compatibility

- Research DBs written by the current code (schema `/1`, e.g. local `research-db.json` files) are rejected by `load` until re-created; pending reviews must be redone. No silent upgrade.
- Approved rule packs grow two fields per approved candidate (`candidate_sha256`, and the same value inside `approved_review`, which is the history record).
- Correcting an approved candidate now requires a new candidate ID.
- `pqreadiness-out/` committed artifacts are not built from a research DB in this repo unless `--research-db` is configured; run `python scripts/check_reports.py` to confirm nothing changed, regenerate only if it reports a mismatch.
- No scan/SARIF/VEX/CBOM/report format change.

## 9. CI and acceptance criteria

For the implementation commit (after approval to commit/push):

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_phase8_research.py tests/test_stage6_research.py tests/test_phase10_reporting.py` — all pass.
2. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
3. Reports: `.venv/bin/python scripts/check_reports.py` exits 0.
4. GitHub Actions `Crypto readiness` on the pushed SHA: `completed / success`; "Run the test suite" and "Committed reports match the scanner" green.
5. Acceptance evidence for P1-B: a tampered post-approval candidate is refused by `verify_db`, `load`, `save`, `export_rule_pack` and CLI `research export`; legitimate approval/export unchanged; the TM-1 boundary test shows a full rewrite is caught only by the external anchor, matching the written threat model.

## 10. Open choices for you

- O1: Schema `/2` rejects `/1` DBs outright (D3). Alternative: read-only inspection of `/1` with a warning — rejected here because every approved record in `/1` is unbound.
- O2: Should referenced-source provenance be bound in the same digest (D1) or kept as a separate field? Plan binds it in one digest to keep a single comparison and one clear error message.
