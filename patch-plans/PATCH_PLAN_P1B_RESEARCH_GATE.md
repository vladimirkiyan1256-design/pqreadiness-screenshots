# Patch plan P1-B — research approval bound to candidate content

Status: revised plan (review resolutions of 2026-12-25 and follow-up review clarifications of 2026-12-25 applied). Not implemented; no source, test or artifact changed. Base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

## 1. What is broken today (read from source at `4e6d37f`)

- `pqreadiness/research/gate.py`: `SCHEMA = "pqreadiness-research-db/1"` (`:31`). `verify_db` (`:137-166`) verifies only the audit chain and gate history chains; it never checks the schema. `load` (`:228-236`) is the only schema check.
- `add_candidate` (`:244`), `advance` (`:270`) record human decisions in `gate[cid]["history"]` (hash-chained) and `_audit`; neither binds the record to the candidate content. Changing a candidate after `approved_rule_pack` passes `verify_db`.
- `export_rule_pack` (`:322-374`) builds `source_index` silently (`if sid in source_index`, last duplicate wins; unknown referenced sources are dropped from `source_provenance`), appends an audit entry, and returns `{"schema": "pqreadiness-rulepack-approved/1", ...}` with no external anchor.
- `external_anchor(db)` / `verify_external_anchor(db, audit_count=, audit_head=)` already exist (`:46-74`) and are tested (`tests/test_remediation_phase7_8.py:578+`), but the exported rule pack does not carry or check the anchor values.
- Sources are not validated for duplicate or missing `source_id`, and a candidate that cites an unknown source is not rejected centrally.

## 2. Threat model — explicit choice (required by review)

**TM-1 (in scope).** An attacker or faulty tool that can edit the research DB or the exported rule pack after review must not be able to obtain an approved rule pack for content no reviewer saw, nor present a rule pack as belonging to a DB audit state it does not match. Binding a digest of the candidate and its referenced sources into every history entry and into the export, plus an external anchor in the exported pack, defeats edits that keep the hash chain or re-chain it *without* anchoring. A writer who can rewrite the whole DB consistently **and** the externally published anchor is out of scope (that is the existing `verify_external_anchor` boundary).
**TM-1 boundary pinned by a test**: `test_consistent_rewrite_with_recomputed_digest_fails_external_anchor` — attacker re-chains history and recomputes every `candidate_sha256`, DB passes `verify_db`, exported `approval_anchor` differs from the published anchor and `verify_external_anchor` raises.

## 3. Review resolutions (changed decisions)

- **R1 — schema checked centrally in `verify_db`.** `verify_db` starts with the schema check (`db.get("schema") != SCHEMA` → `ValueError("... schema ...")`) before `verify_audit_chain`. Every gate operation (`load`, `save`, `add_candidate`, `advance`, `export_rule_pack`, `scan --research-db`) calls `verify_db`; the schema check in `load` is removed as a duplicate. A `/1` DB cannot be exported even if it has a valid audit chain.
- **R2 — O1 accepted: no automatic migration.** `/1` reviews are never promoted to `/2` and never exported as approved. `load(path, *, allow_legacy_read=False)`:
  - default: `/1` raises `ValueError` with the message that schema-1 reviews are not content-bound and must be re-run on schema 2;
  - `allow_legacy_read=True` on a `/1` file: parse it, verify the old audit chain and history chains (`verify_audit_chain`, old history checks), and return the dict **for viewing only**; the dict keeps `"schema": "pqreadiness-research-db/1"`, so any `verify_db`-guarded operation (`save`, `advance`, `add_candidate`, `export_rule_pack`) rejects it. On a `/2` file the flag has no effect and the file loads normally. No CLI flag or new command is added for this; `research review` / `research export` use the default `load` and exit 2.
- **R3 — source identity is validated in `verify_db`, not silently resolved.** Before any digest:
  - every entry in `db["sources"]` is a Mapping with a non-empty string `source_id`; duplicate `source_id` → `ValueError` naming the id;
  - every candidate has `"sources"` as a list of non-empty strings, no duplicates inside the list, and every id exists in the validated source index (unknown source → `ValueError` naming candidate and source);
  - `_candidate_digest` builds `src_index` from the already-unique index and raises on unknown/duplicate instead of overwriting.
- **R4 — exported rule pack carries the external anchor.** After `_audit(db, "rule_pack_exported", ...)`, `export_rule_pack` adds top-level `"approval_anchor": external_anchor(db)` = `{"audit_count": str, "audit_head": str}` for the post-export audit state. Rule pack schema becomes `pqreadiness-rulepack-approved/2` (a pack without a valid anchor is no longer the current contract). New `verify_rule_pack(rule_pack, *, audit_count, audit_head)`: both anchor values are required (R7; the values are published outside the pack by the operator/release note), recomputes each approved record's `candidate_sha256` from its embedded content + `source_provenance` provenance keys with `_content_payload` (R8), checks every record has a valid digest, and requires `approval_anchor` to equal the supplied `audit_count`/`audit_head`. `cli research export` prints the anchor values so they can be recorded out of band.
- **R5 — `trust_status` / `trust_rank` excluded from the digest, kept in export.** They are a current trust assessment, not an approved fact: re-evaluating trust never invalidates an approval, and the exported `source_provenance` carries the values present at export time. Documented in the module docstring and `verify_rule_pack` docstring.
- **R6 — O2 accepted: one combined digest.** `candidate_sha256` covers candidate content and referenced-source provenance; no separate digest fields in the history record (optional diagnostics later).
- **R7 — `verify_rule_pack` requires an external anchor; an internal digest alone is never an approval.** Signature: `verify_rule_pack(rule_pack, *, audit_count, audit_head)`. Both arguments are keyword-only and required; omitting either raises `TypeError`, and `None`/empty/non-string values raise `ValueError`. It raises `ValueError` unless the pack's `approval_anchor` matches the supplied `audit_count` and `audit_head` exactly and every approved record's `candidate_sha256` matches its embedded `candidate` and `source_provenance`. There is no mode that returns success on the self-digest alone.
- **R8 — The digest is computed over exactly the structure the export carries.** One helper `_content_payload(candidate, sources)` builds the digest input; the export embeds `_candidate_clean(candidate)` (all candidate fields except `review_stage`/`review_status`, no field whitelist) under `"candidate"`, and `verify_rule_pack` recomputes the digest from that embedded object and `source_provenance` with the same helper. Dropping or adding any candidate field in the pack changes the digest, and there is no second field list that can drift from the exported shape.

## 4. Decisions

- **D1 Digest scope.** `candidate_sha256 = _candidate_digest(db, candidate)` = SHA-256 over canonical JSON (`sort_keys=True`, `separators=(",", ":")`, `ensure_ascii=False`, `allow_nan=False`) of `{"candidate": candidate without review_stage/review_status, "sources": [provenance for each referenced source sorted by source_id]}` where provenance keys are `source_id, title, url, publisher, source_type, version, published_at, updated_at, retrieved_at, checksum`. `_candidate_clean` drops only `review_stage`/`review_status` (no field whitelist); `_content_payload(candidate, sources)` is the single digest-input helper shared by `_candidate_digest`, `export_rule_pack` and `verify_rule_pack`, and its `"candidate"` member is the exact object the export stores under `"candidate"` (R8).
- **D2 Where the digest is stored.** `candidate_sha256` in every history record (`add_candidate` `:244`, `advance` `:308`) covered by `_entry_hash`, and in the `candidate_added` / `stage_advanced` audit details. No mutable field on the candidate.
- **D3 Schema `/2`.** `SCHEMA = "pqreadiness-research-db/2"`. `verify_db` requires `/2` and every history record to have a well-formed 64-hex `candidate_sha256` equal to the digest recomputed from current content. Legacy read only via R2.
- **D4 Duplicate / orphan records.** `verify_db` rejects duplicate `candidate_id` and candidates without a gate entry or gate entries without a candidate (as before, plus R3).
- **D5 Correction workflow.** Editing an approved candidate is refused; a correction is a new candidate through the full gate.
- **D6 Export contract.** Each approved record is `{"candidate": _candidate_clean(candidate), "candidate_sha256": ..., "source_provenance": [...], "approved_review": ...}`: `"candidate"` carries every candidate field except `review_stage`/`review_status` (no whitelist) and is the exact object the digest was computed over; `source_provenance` is built from the validated unique index, sorted by `source_id` (no silent drop); pack schema `/2` with `approval_anchor` (R4). `verify_db` is called again at the start of `export_rule_pack`; digest is re-checked per record before appending. `verify_rule_pack(rule_pack, *, audit_count, audit_head)` requires the external anchor (R7) and recomputes each digest from the embedded `"candidate"` and `"source_provenance"` with `_content_payload` (R8); it rejects a record whose candidate is not a mapping or carries `review_stage`/`review_status`, a malformed digest, or an unknown/duplicate `source_id`.

## 5. Files and functions

| File | Change |
|---|---|
| `pqreadiness/research/gate.py` | `SCHEMA` (`:31`) → `/2`; `_check_schema`; `verify_db` (`:137-166`) schema check first, then source validation (R3), then existing audit/history loops, then candidate/gate symmetry, duplicate checks, digest loop; `_candidate_digest(db, candidate)`; `add_candidate` (`:244`) records digest; `advance` (`:270`) recomputes and compares with `history[0]["candidate_sha256"]` **before** appending; `_candidate_clean` and `_content_payload` (single digest input); `export_rule_pack` (`:322`) writes records `{"candidate": _candidate_clean(candidate), "candidate_sha256", "source_provenance", "approved_review"}` and adds `approval_anchor`, returns schema `/2`; new `verify_rule_pack(rule_pack, *, audit_count, audit_head)` (both required, R7); `load` (`:228-236`) with `allow_legacy_read`; module docstring TM-1 paragraph. |
| `pqreadiness/cli.py` | No new commands/flags. `research review` (`:848-858`) and `research export` (`:742, :854-857`) catch `ValueError` and exit 2; `research export` prints `approval_anchor` (`audit_count`, `audit_head`) to stdout for out-of-band recording. `scan --research-db` (`:1585-1588`) refuses `/1` via `load`. |
| `docs/` / README research section | Schema `/2`, digest binding, TM-1 boundary, legacy read rule, external anchor publication, "new candidate for corrections". |
| `tests/test_remediation_phase7_8.py`, new `tests/test_research_gate.py` | See section 7. |

## 6. Algorithm

```
def _candidate_clean(candidate):
    return {k: v for k, v in candidate.items() if k not in ("review_stage", "review_status")}

def source_index(db):                     # raises on duplicate or malformed
    index = {}
    for s in db.get("sources") or ():
        if not isinstance(s, Mapping): raise ValueError("source entry is not a mapping")
        sid = s.get("source_id")
        if not isinstance(sid, str) or not sid: raise ValueError("source_id must be a non-empty string")
        if sid in index: raise ValueError(f"duplicate source_id {sid!r}")
        index[sid] = s
    return index

def _content_payload(candidate, sources):
    return {"candidate": _candidate_clean(candidate),     # drops only review_stage/review_status
            "sources": [{k: s.get(k) for k in PROVENANCE_KEYS} for s in sorted(sources, key=lambda s: s["source_id"])]}

def _candidate_digest(db, candidate):
    index = source_index(db)
    sids = candidate.get("sources")
    if not isinstance(sids, list) or any(not isinstance(x, str) or not x for x in sids):
        raise ValueError(f"candidate {candidate.get('candidate_id')!r} has invalid sources")
    if len(set(sids)) != len(sids):
        raise ValueError(f"candidate {candidate.get('candidate_id')!r} cites a source twice")
    sources = []
    for sid in sorted(sids):
        if sid not in index:
            raise ValueError(f"candidate {candidate.get('candidate_id')!r} cites unknown source {sid!r}")
        sources.append(index[sid])
    return sha256(canonical_json(_content_payload(candidate, sources))).hexdigest()

def verify_db(db):
    if not isinstance(db, Mapping) or db.get("schema") != SCHEMA:
        raise ValueError(f"unsupported research database schema {db.get('schema')!r}; expected {SCHEMA!r}")
    verify_audit_chain(db)
    index = source_index(db)
    # each candidate: valid sources list, unique in list, each in index
    # existing audit + history chain checks stay unchanged
    # candidate/gate symmetry + duplicate candidate_id
    for candidate_id, entry in gate.items():
        expected = _candidate_digest(db, by_id[candidate_id])
        for i, item in enumerate(entry["history"], 1):
            recorded = item.get("candidate_sha256")
            if not (isinstance(recorded, str) and len(recorded) == 64 and all(c in hex for c in recorded)):
                raise ValueError(f"gate history for {candidate_id!r} entry {i} is not bound to candidate content")
            if recorded != expected:
                raise ValueError(f"candidate {candidate_id!r} content changed after review entry {i} "
                                 f"(stage {item.get('stage')!r}): recorded {recorded}, actual {expected}")
```
`export_rule_pack`:
```
verify_db(db)                          # includes schema == /2 and digests
index = source_index(db)
... for each approved candidate:
    approved.append({"candidate": _candidate_clean(candidate),          # exact digest input member
                     "candidate_sha256": _candidate_digest(db, candidate),
                     "source_provenance": [index[sid] for sid in sorted(candidate["sources"])],
                     "approved_review": entry["history"][-1]})
_audit(db, "rule_pack_exported", approved=len(approved), withheld=withheld,
       blocking_conflicts=len(blocking))
return {"schema": "pqreadiness-rulepack-approved/2",
        "approval_anchor": external_anchor(db),     # post-export audit state
        "approved": approved, "withheld": withheld,
        "blocked_by_conflicts": len(blocking), "note": "..."
        }
```
`verify_rule_pack(pack, *, audit_count, audit_head)` (both anchor arguments are required, R7):
```
if not isinstance(audit_count, str) or not audit_count or not isinstance(audit_head, str) or not audit_head:
    raise ValueError("verify_rule_pack requires the published audit_count and audit_head")
if pack.get("schema") != "pqreadiness-rulepack-approved/2": raise ValueError(...)
anchor = pack.get("approval_anchor")
if not (isinstance(anchor, dict) and set(anchor) == {"audit_count", "audit_head"}): raise ValueError(...)
if anchor["audit_count"] != audit_count or anchor["audit_head"] != audit_head:
    raise ValueError("rule pack does not match the externally anchored state ...")
for rec in pack.get("approved") or ():
    candidate = rec.get("candidate")
    if not isinstance(candidate, Mapping): raise ValueError(...)
    if "review_stage" in candidate or "review_status" in candidate: raise ValueError(...)
    prov = rec.get("source_provenance")
    if not isinstance(prov, list) or any(not isinstance(s, Mapping) for s in prov): raise ValueError(...)
    if len({s.get("source_id") for s in prov}) != len(prov): raise ValueError(...)
    payload = _content_payload(candidate, prov)            # same helper as _candidate_digest (R8)
    if sha256(canonical_json(payload)).hexdigest() != rec.get("candidate_sha256"): raise ValueError(...)
```
There is no branch that accepts the internal digest without the matching external anchor: omitting either keyword raises `TypeError` at call time.
`load` (R2): default calls `verify_db` (rejects `/1`); `allow_legacy_read=True` on `/1` verifies the legacy audit/history chains only and returns the raw dict.

## 7. Tests

- `test_schema_v1_db_is_rejected_by_every_gate_operation`: `/1` DB read through raw JSON → `verify_db`, `save`, `advance`, `add_candidate`, `export_rule_pack` each raise with schema message; `load(path)` raises with actionable re-run message; `load(path, allow_legacy_read=True)` returns the view dict and any follow-up gate operation on it raises.
- `test_verify_db_detects_candidate_edit_after_approval` (already planned; keep): edit field / `sources` list / a referenced source's `title` or `checksum` after approval → `verify_db`, `load`, `save`, `export_rule_pack` raise; editing only `trust_status`/`trust_rank` on a source passes `verify_db`.
- `test_duplicate_source_id_rejected`: two sources with the same `source_id` → `verify_db`, `_candidate_digest`, `export_rule_pack` raise naming the id; unknown source cited by a candidate → raises naming candidate and source; duplicate source in a candidate's list → raises.
- `test_history_entry_without_or_bad_digest_rejected`: missing / wrong-length / non-hex `candidate_sha256` → raises; a `/2` history entry with a digest recorded at `add_candidate` survives `advance` through the full gate; tampering a candidate after `add_candidate` makes `advance` raise before appending anything.
- `test_export_rule_pack_contains_anchor_and_digests`: pack schema `/2`; `approval_anchor` equals `external_anchor(db)` after export; each approved record is `{"candidate", "candidate_sha256", "source_provenance", "approved_review"}`, `candidate` equals `_candidate_clean(candidate)` (no `review_stage`/`review_status`, every approved field present), and `candidate_sha256` matches; `source_provenance` contains `trust_status`/`trust_rank` (outside the digest: changing them in the pack still passes `verify_rule_pack`); `verify_rule_pack(pack, audit_count=..., audit_head=...)` passes; a different anchor fails; `verify_rule_pack(pack)` without anchor arguments raises `TypeError`; `verify_rule_pack(pack, audit_count=None, audit_head=...)` raises `ValueError`; a record with a changed `title` or a dropped/added candidate field fails `verify_rule_pack`.
- `test_verify_rule_pack_requires_external_anchor` (new): the same pack returns success only with the published `(audit_count, audit_head)`; anchor mismatch, wrong types, empty strings, missing `approval_anchor`, malformed candidate (not a mapping, or carrying `review_stage`/`review_status`), duplicate/unknown `source_id` in `source_provenance`, and wrong-length or non-hex digests all raise `ValueError`; no call path returns success from the internal digest alone.
- `test_consistent_rewrite_with_recomputed_digest_fails_external_anchor` (TM-1 boundary): attacker rewrites candidate, re-chains history with recomputed digests; `verify_db` passes, but exported `approval_anchor` differs from the published `audit_count`/`audit_head` and `verify_external_anchor(db, **published)` and `verify_rule_pack(pack, audit_count=published_count, audit_head=published_head)` raise.
- Existing tests unchanged in intent: `test_external_anchor_detects_full_consistent_rewrite`, audit/history tamper tests, CLI exit-2 tests keep all their assertions; rule-pack tests asserting schema `/1` or an exact dict are updated to `/2`, the new keys (`approval_anchor`, nested `candidate`, `source_provenance`, `approved_review`) and the required anchor arguments.

## 8. Architecture impact

No new command or module. One content digest and one central verifier; `external_anchor` (already present) is reused inside the exported pack. TM-1 is stated in the `gate` module docstring.

## 9. Side effects and compatibility

- All `/1` research DBs become read-only for viewing and cannot be exported until candidates are re-reviewed under `/2`. No silent upgrade.
- Exported rule pack schema is `/2`; consumers must require it and record the anchor values outside the pack.
- `trust_status`/`trust_rank` changes do not invalidate approvals; they are exported as current values.

## 10. CI and acceptance criteria

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_remediation_phase7_8.py tests/test_research_gate.py`.
2. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
3. `.venv/bin/python scripts/check_reports.py` exits 0 (no report change expected).
4. GitHub Actions `Crypto readiness` on the pushed SHA: job `scan` green.
5. Evidence: (a) `/1` refused by every operation including `export_rule_pack` and central `verify_db`; (b) candidate/source edit after approval detected; (c) duplicate and unknown `source_id` refused; (d) exported pack anchor and digests verified; (e) TM-1 boundary test.

## 11. Resolved choices

- O1: no automatic migration of `/1` approvals; legacy read only for viewing, never exportable.
- O2: one combined digest (`candidate_sha256`).

No open choices remain for this plan.
