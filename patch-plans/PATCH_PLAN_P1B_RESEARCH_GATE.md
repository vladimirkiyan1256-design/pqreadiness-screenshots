# Patch plan P1-B — research approval bound to candidate content

Status: revised plan (review resolutions of 2026-12-25, follow-up review clarifications of 2026-12-25, and the rule-pack integrity redesign of 2026-12-25 applied). Not implemented; no source, test or artifact changed. Base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

## 1. What is broken today (read from source at `4e6d37f`)

- `pqreadiness/research/gate.py`: `SCHEMA = "pqreadiness-research-db/1"` (`:31`). `verify_db` (`:137-166`) verifies only the audit chain and gate history chains; it never checks the schema. `load` (`:228-236`) is the only schema check.
- `add_candidate` (`:244`), `advance` (`:270`) record human decisions in `gate[cid]["history"]` (hash-chained) and `_audit`; neither binds the record to the candidate content. Changing a candidate after `approved_rule_pack` passes `verify_db`.
- `export_rule_pack` (`:322-374`) builds `source_index` silently (`if sid in source_index`, last duplicate wins; unknown referenced sources are dropped from `source_provenance`), appends an audit entry, and returns `{"schema": "pqreadiness-rulepack-approved/1", ...}` with no external anchor.
- `external_anchor(db)` / `verify_external_anchor(db, audit_count=, audit_head=)` already exist (`:46-74`) and are tested (`tests/test_remediation_phase7_8.py:578+`), but the exported rule pack does not carry or check the anchor values.
- Sources are not validated for duplicate or missing `source_id`, and a candidate that cites an unknown source is not rejected centrally.

## 2. Threat model — explicit choice (required by review)

**TM-1 (in scope).** An attacker or faulty tool that can edit the research DB, the exported rule pack, or both after review must not be able to obtain an approved rule pack for content no reviewer saw, nor present a rule pack as belonging to a DB audit state it does not match. The chain of trust is:

```
published (audit_count, audit_head)          <- independent of the pack; recorded out of band
  -> export_audit_entry.hash == audit_head   <- verifier recomputes _entry_hash(entry)
  -> export_audit_entry.pack_sha256          <- sha256 over the pack body (everything except anchor + export entry)
  -> approved[] records                      <- candidate, candidate_sha256, source_provenance, approved_review
  -> approved_review.hash                    <- verifier recomputes _entry_hash(review)
  -> candidate_sha256                        <- sha256 over candidate content + referenced source provenance
  -> approved_review.candidate_sha256 == candidate_sha256
```

Copying `approval_anchor` into the pack is **not** a trust anchor: the pack is editable, so an attacker who changes `candidate.title`, recomputes `candidate_sha256`, updates it in the record and in `approved_review`, and recomputes the review hash leaves `approval_anchor`, `approved_review` and the published `audit_count`/`audit_head` untouched — an anchor-only comparison passes. The redesign therefore commits the pack body from inside the audit chain (`rule_pack_exported` carries `pack_sha256` and per-record review hashes and is the anchored head) and verifies that entry against the published pair.

**Trust boundary (what the verifier must obtain independently of the pack).** Only the pair `(audit_count, audit_head)` printed by `research export` and recorded outside the pack (append-only log, signed release note, WORM bucket). With the pack and that pair `verify_rule_pack(pack, audit_count=..., audit_head=...)` is self-contained and does not need the research DB. Out of scope: an attacker who can also modify the published anchor values or the channel that publishes them, a verifier who accepts no independent anchor, SHA-256 collisions, and re-export/version semantics below.

**TM-1 boundary pinned by a test**: `test_consistent_rewrite_with_recomputed_digest_fails_external_anchor` — attacker re-chains history, recomputes every `candidate_sha256`, recomputes every review hash, emits a new export entry committing to the rewritten pack and sets a matching new `approval_anchor`, so `verify_db` passes and the rewritten pack verifies against the attacker's new head, but `verify_external_anchor(db, audit_count=published_count, audit_head=published_head)` and `verify_rule_pack(pack, audit_count=published_count, audit_head=published_head)` raise.

## 3. Review resolutions (changed decisions)

- **R1 — schema checked centrally in `verify_db`.** `verify_db` starts with the schema check (`db.get("schema") != SCHEMA` → `ValueError("... schema ...")`) before `verify_audit_chain`. Every gate operation (`load`, `save`, `add_candidate`, `advance`, `export_rule_pack`, `scan --research-db`) calls `verify_db`; the schema check in `load` is removed as a duplicate. A `/1` DB cannot be exported even if it has a valid audit chain.
- **R2 — O1 accepted: no automatic migration.** `/1` reviews are never promoted to `/2` and never exported as approved. `load(path, *, allow_legacy_read=False)`:
  - default: `/1` raises `ValueError` with the message that schema-1 reviews are not content-bound and must be re-run on schema 2;
  - `allow_legacy_read=True` on a `/1` file: parse it, verify the old audit chain and history chains (`verify_audit_chain`, old history checks), and return the dict **for viewing only**; the dict keeps `"schema": "pqreadiness-research-db/1"`, so any `verify_db`-guarded operation (`save`, `advance`, `add_candidate`, `export_rule_pack`) rejects it. On a `/2` file the flag has no effect and the file loads normally. No CLI flag or new command is added for this; `research review` / `research export` use the default `load` and exit 2.
- **R3 — source identity is validated in `verify_db`, not silently resolved.** Before any digest:
  - every entry in `db["sources"]` is a Mapping with a non-empty string `source_id`; duplicate `source_id` → `ValueError` naming the id;
  - every candidate has `"sources"` as a list of non-empty strings, no duplicates inside the list, and every id exists in the validated source index (unknown source → `ValueError` naming candidate and source);
  - `_candidate_digest` builds `src_index` from the already-unique index and raises on unknown/duplicate instead of overwriting.
- **R4 — exported rule pack is committed from inside the audit chain and verified against the published anchor.** The pack's own `approval_anchor` is editable and proves nothing on its own; the binding is the `rule_pack_exported` audit entry:
  1. `export_rule_pack` computes `pack_sha256 = sha256(canonical_json(body))`, where `body` is the pack object without `"approval_anchor"` and `"export_audit_entry"` — i.e. `schema`, `approved`, `withheld`, `blocked_by_conflicts`, `note`, and any other top-level key — using the repository helper `canonical_json` (`pqreadiness/rulepack.py:28`: `sort_keys=True, ensure_ascii=False, separators=(",", ":")`); the body is JSON data round-tripped through the pack, so no `default=str` is needed (gate.py imports `canonical_json` from `pqreadiness.rulepack`).
  2. `_audit(db, "rule_pack_exported", approved=len(approved), withheld=withheld, blocking_conflicts=len(blocking), pack_sha256=pack_sha256, approved_reviews=[{"candidate_id", "candidate_sha256", "review_hash"}, ... sorted by candidate_id])` appends that entry as the new audit head. `approved_reviews` is built from the exported records; `review_hash == approved_review["hash"]`.
  3. The returned pack (schema `pqreadiness-rulepack-approved/2`) carries exactly the keys `schema`, `approval_anchor`, `export_audit_entry`, `approved`, `withheld`, `blocked_by_conflicts`, `note`. `export_audit_entry` is a copy of that head entry; `approval_anchor` is `external_anchor(db)` for the post-export state, i.e. `{"audit_count": str(seq), "audit_head": entry["hash"]}`.
  4. `verify_rule_pack(rule_pack, *, audit_count, audit_head)` (R7) treats `approval_anchor` and `export_audit_entry` as untrusted input: it requires the exact top-level key set, `approval_anchor == {"audit_count": audit_count, "audit_head": audit_head}`, `export_audit_entry["action"] == "rule_pack_exported"`, `_entry_hash(export_audit_entry) == export_audit_entry["hash"] == audit_head`, `str(export_audit_entry["seq"]) == audit_count`, the recomputed body digest equal to `export_audit_entry["pack_sha256"]`, and `export_audit_entry["approved_reviews"]` equal to the list rebuilt from the records (sorted by `candidate_id`). Because the export entry is the anchored head, its inclusion proof under the published state is the entry itself (suffix length one); an export later in time produces a new entry, a new `pack_sha256` and a new anchor pair, which the old pack does not match.
  `cli research export` prints `audit_count` and `audit_head` next to the pack path so the operator records them out of band (the published pair is the only input the verifier needs besides the pack).
- **R5 — `trust_status` / `trust_rank` excluded from the candidate digest, kept in export.** They are a current trust assessment, not an approved fact: re-evaluating them in the DB never invalidates an approval (`candidate_sha256` is unchanged; a new export is needed and gets its own `pack_sha256` and anchor). In an already exported pack, however, changing them changes the pack body, so `pack_sha256` no longer matches `export_audit_entry["pack_sha256"]` and `verify_rule_pack` raises — that is intentional (the pack is an immutable exported artifact). Documented in the module docstring and `verify_rule_pack` docstring.
- **R6 — O2 accepted: one combined digest.** `candidate_sha256` covers candidate content and referenced-source provenance; no separate digest fields in the history record (optional diagnostics later).
- **R7 — `verify_rule_pack` requires an independent anchor; an internal digest alone is never an approval.** Signature: `verify_rule_pack(rule_pack, *, audit_count, audit_head)`. Both arguments are keyword-only and required; omitting either raises `TypeError`, and `None`/empty/non-string values raise `ValueError`. It raises `ValueError` unless: the pack matches the published pair through the anchored export entry (R4), every approved record's `candidate_sha256` matches its embedded `candidate` and `source_provenance`, every `approved_review` has `stage == "approved_rule_pack"`, `candidate_sha256 == record.candidate_sha256`, `hash == _entry_hash(review)` and is committed by `export_audit_entry["approved_reviews"]`, and `source_provenance` matches `candidate.sources` exactly (R9). There is no mode that verifies from the pack's own `approval_anchor` or digest alone: without the independent pair the pack is rejected, not accepted.
- **R9 — exact source identity in the pack.** `verify_rule_pack` requires: `candidate["sources"]` is a list of non-empty strings with no duplicates; `source_provenance` is a list of mappings, each with a non-empty string `source_id`, no duplicate `source_id`; and `[s["source_id"] for s in source_provenance] == sorted(candidate["sources"])`. Same set, same count, no missing, extra, repeated or reordered ID; any mismatch raises `ValueError` naming the candidate and the differing IDs. The export writes `source_provenance` sorted by `source_id`, so this is exact equality with the export shape.
- **R8 — The digest is computed over exactly the structure the export carries.** One helper `_content_payload(candidate, sources)` builds the digest input; the export embeds `_candidate_clean(candidate)` (all candidate fields except `review_stage`/`review_status`, no field whitelist) under `"candidate"`, and `verify_rule_pack` recomputes the digest from that embedded object and `source_provenance` with the same helper. Dropping or adding any candidate field in the pack changes the digest, and there is no second field list that can drift from the exported shape.

## 4. Decisions

- **D1 Digest scope.** `candidate_sha256 = _candidate_digest(db, candidate)` = SHA-256 over canonical JSON (`sort_keys=True`, `separators=(",", ":")`, `ensure_ascii=False`, `allow_nan=False`) of `{"candidate": candidate without review_stage/review_status, "sources": [provenance for each referenced source sorted by source_id]}` where provenance keys are `source_id, title, url, publisher, source_type, version, published_at, updated_at, retrieved_at, checksum`. `_candidate_clean` drops only `review_stage`/`review_status` (no field whitelist); `_content_payload(candidate, sources)` is the single digest-input helper shared by `_candidate_digest`, `export_rule_pack` and `verify_rule_pack`, and its `"candidate"` member is the exact object the export stores under `"candidate"` (R8).
- **D2 Where the digest is stored.** `candidate_sha256` in every history record (`add_candidate` `:244`, `advance` `:308`) covered by `_entry_hash`, and in the `candidate_added` / `stage_advanced` audit details. No mutable field on the candidate.
- **D3 Schema `/2`.** `SCHEMA = "pqreadiness-research-db/2"`. `verify_db` requires `/2` and every history record to have a well-formed 64-hex `candidate_sha256` equal to the digest recomputed from current content. Legacy read only via R2.
- **D4 Duplicate / orphan records.** `verify_db` rejects duplicate `candidate_id` and candidates without a gate entry or gate entries without a candidate (as before, plus R3).
- **D5 Correction workflow.** Editing an approved candidate is refused; a correction is a new candidate through the full gate.
- **D6 Export contract.** Each approved record is exactly `{"candidate": _candidate_clean(candidate), "candidate_sha256": ..., "source_provenance": [...], "approved_review": ...}`: `"candidate"` carries every candidate field except `review_stage`/`review_status` (no whitelist) and is the exact object the digest was computed over; `source_provenance` is built from the validated unique index, sorted by `source_id` (no silent drop); approved records are sorted by `candidate_id`. Pack schema `pqreadiness-rulepack-approved/2`, top-level keys exactly `{"schema", "approval_anchor", "export_audit_entry", "approved", "withheld", "blocked_by_conflicts", "note"}`; `export_audit_entry` is the `rule_pack_exported` audit entry carrying `pack_sha256` and `approved_reviews` (R4); `approval_anchor` is the post-export `external_anchor(db)` (R4). `verify_db` is called again at the start of `export_rule_pack`; digest is re-checked per record before appending. `verify_rule_pack(rule_pack, *, audit_count, audit_head)` requires the independently published anchor pair (R7), checks `export_audit_entry` against it and the recomputed body digest and rebuilt `approved_reviews`, then recomputes each digest from the embedded `"candidate"` and `"source_provenance"` with `_content_payload` (R8); it rejects a record whose candidate is not a mapping or carries `review_stage`/`review_status`, a malformed digest, an `approved_review` whose `stage`/`candidate_sha256`/`hash` does not check out, or `source_provenance` that does not match `candidate["sources"]` exactly (R9).

## 5. Files and functions

| File | Change |
|---|---|
| `pqreadiness/research/gate.py` | `SCHEMA` (`:31`) → `/2`; `_check_schema`; `verify_db` (`:137-166`) schema check first, then source validation (R3), then existing audit/history loops, then candidate/gate symmetry, duplicate checks, digest loop; `_candidate_digest(db, candidate)`; `add_candidate` (`:244`) records digest; `advance` (`:270`) recomputes and compares with `history[0]["candidate_sha256"]` **before** appending; `_candidate_clean` and `_content_payload` (single digest input); `export_rule_pack` (`:322`) writes records `{"candidate": _candidate_clean(candidate), "candidate_sha256", "source_provenance", "approved_review"}` sorted by `candidate_id`, computes `pack_sha256`, audits `rule_pack_exported` with `pack_sha256` + `approved_reviews`, returns schema `/2` with `export_audit_entry` and `approval_anchor`; `_pack_body_digest(pack)`; new `verify_rule_pack(rule_pack, *, audit_count, audit_head)` (both required, R7; checks export entry against published pair, body digest, `approved_reviews`, exact sources R9); `load` (`:228-236`) with `allow_legacy_read`; module docstring TM-1 paragraph. |
| `pqreadiness/cli.py` | No new commands/flags. `research review` (`:848-858`) and `research export` (`:742, :854-857`) catch `ValueError` and exit 2; `research export` prints the published pair (`audit_count`, `audit_head`, equal to the pack's `approval_anchor` and to `export_audit_entry.seq`/`.hash`) to stdout for out-of-band recording — not `pack_sha256`; the verifier needs only the pack and that pair. `scan --research-db` (`:1585-1588`) refuses `/1` via `load`. |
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
EXPORT_SCHEMA = "pqreadiness-rulepack-approved/2"
PACK_KEYS = {"schema", "approval_anchor", "export_audit_entry", "approved",
             "withheld", "blocked_by_conflicts", "note"}

def _pack_body_digest(pack):
    body = {k: v for k, v in pack.items() if k not in ("approval_anchor", "export_audit_entry")}
    return sha256(canonical_json(body)).hexdigest()      # canonical_json from pqreadiness.rulepack

verify_db(db)                          # includes schema == /2 and digests
index = source_index(db)
... for each approved candidate:
    approved.append({"candidate": _candidate_clean(candidate),          # exact digest input member
                     "candidate_sha256": _candidate_digest(db, candidate),
                     "source_provenance": [index[sid] for sid in sorted(candidate["sources"])],
                     "approved_review": entry["history"][-1]})
approved.sort(key=lambda rec: str(rec["candidate"]["candidate_id"]))
body = {"schema": EXPORT_SCHEMA, "approved": approved, "withheld": withheld,
        "blocked_by_conflicts": len(blocking), "note": "..."}
pack_sha256 = _pack_body_digest(body)
reviews = [{"candidate_id": str(rec["candidate"]["candidate_id"]),
            "candidate_sha256": rec["candidate_sha256"],
            "review_hash": rec["approved_review"]["hash"]} for rec in approved]
_audit(db, "rule_pack_exported", approved=len(approved), withheld=withheld,
       blocking_conflicts=len(blocking), pack_sha256=pack_sha256,
       approved_reviews=reviews)                    # new head, chained by _audit as usual
entry = db["audit"][-1]
export_entry = json.loads(json.dumps(entry))        # detached JSON copy; mutating the pack cannot mutate the DB
return {**body, "export_audit_entry": export_entry,
        "approval_anchor": external_anchor(db)}     # post-export: count == entry.seq, head == entry.hash
```
`verify_rule_pack(pack, *, audit_count, audit_head)` (both anchor arguments are required, R7; the anchor pair is trusted input from outside the pack):
```
if not isinstance(audit_count, str) or not audit_count or not isinstance(audit_head, str) or not audit_head:
    raise ValueError("verify_rule_pack requires the published audit_count and audit_head")
if not isinstance(pack, Mapping) or pack.get("schema") != EXPORT_SCHEMA: raise ValueError(...)
if set(pack) != PACK_KEYS: raise ValueError("rule pack has missing or unknown top-level keys")
anchor = pack.get("approval_anchor")
if not (isinstance(anchor, dict) and set(anchor) == {"audit_count", "audit_head"}): raise ValueError(...)
if anchor["audit_count"] != audit_count or anchor["audit_head"] != audit_head:
    raise ValueError("rule pack does not match the externally anchored state ...")
entry = pack.get("export_audit_entry")
if not isinstance(entry, Mapping): raise ValueError(...)
if entry.get("action") != "rule_pack_exported": raise ValueError(...)
if entry.get("hash") != _entry_hash(entry) or entry.get("hash") != audit_head:
    raise ValueError("export audit entry is not the anchored audit head")
if str(entry.get("seq")) != audit_count: raise ValueError(...)
if _pack_body_digest(pack) != entry.get("pack_sha256"):
    raise ValueError("rule pack content does not match the anchored export")
expected = []
seen_ids = set()
for rec in pack.get("approved") or ():
    if not isinstance(rec, Mapping) or set(rec) != {"candidate", "candidate_sha256", "source_provenance", "approved_review"}:
        raise ValueError(...)
    candidate = rec.get("candidate")
    if not isinstance(candidate, Mapping): raise ValueError(...)
    if "review_stage" in candidate or "review_status" in candidate: raise ValueError(...)
    cid = candidate.get("candidate_id")
    if not isinstance(cid, str) or not cid or cid in seen_ids: raise ValueError(...)
    seen_ids.add(cid)
    sids = candidate.get("sources")
    if not isinstance(sids, list) or any(not isinstance(x, str) or not x for x in sids) or len(set(sids)) != len(sids):
        raise ValueError(f"candidate {cid!r} has invalid or duplicate sources")
    prov = rec.get("source_provenance")
    if not isinstance(prov, list) or any(not isinstance(s, Mapping) for s in prov): raise ValueError(...)
    pids = [s.get("source_id") for s in prov]
    if any(not isinstance(x, str) or not x for x in pids) or len(set(pids)) != len(pids):
        raise ValueError(f"candidate {cid!r} source_provenance has invalid or duplicate source_id")
    if pids != sorted(sids):                               # exact: no missing, extra, repeated or reordered (R9)
        raise ValueError(f"candidate {cid!r}: source_provenance {pids} != candidate sources {sorted(sids)}")
    digest = rec.get("candidate_sha256")
    if not (isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)):
        raise ValueError(...)
    payload = _content_payload(candidate, prov)            # same helper as _candidate_digest (R8)
    if sha256(canonical_json(payload)).hexdigest() != digest: raise ValueError(...)
    review = rec.get("approved_review")
    if not isinstance(review, Mapping) or review.get("stage") != "approved_rule_pack": raise ValueError(...)
    if review.get("candidate_sha256") != digest: raise ValueError(...)
    if review.get("hash") != _entry_hash(review): raise ValueError(...)
    expected.append({"candidate_id": cid, "candidate_sha256": digest, "review_hash": review["hash"]})
expected.sort(key=lambda r: r["candidate_id"])
if entry.get("approved_reviews") != expected:
    raise ValueError("rule pack approvals do not match the anchored export entry")
```
There is no branch that accepts the pack's own `approval_anchor`, `export_audit_entry` or internal digest without the independently published pair: omitting either keyword raises `TypeError` at call time, and `export_audit_entry` is always re-hashed and compared with the supplied `audit_head`. Why this passes/fails the concrete attack: change `candidate.title` → `_content_payload` digest no longer equals `candidate_sha256` (fails against `approved_review.candidate_sha256` and the record digest); recompute `candidate_sha256` and write it into the record → `approved_review.candidate_sha256` and `approved_reviews` disagree; also rewrite `approved_review` with a new hash → `approved_reviews` and `pack_sha256` in `export_audit_entry` disagree; also update both in `export_audit_entry` → `_entry_hash(export_audit_entry) != audit_head` because the published head commits to the old entry bytes; also recompute its hash and replace `approval_anchor` → supplied `(audit_count, audit_head)` still differ (TM-1 boundary). Every one of these stages raises `ValueError`.

**Trust model and limits.**

- Root of trust: the published pair `(audit_count, audit_head)` obtained independently of the pack (e.g. an append-only release record or signed note written from `research export` stdout). This is the only thing the verifier needs beyond the pack; it does not need the research DB.
- What is proven: this exact pack body was exported by the gate at audit position `audit_count` whose chained head is `audit_head`, and every approved candidate matches the digest and approval history record committed there. The chain is `anchor -> export entry hash -> pack_sha256 + approved_reviews -> candidate_sha256 / approved_review hash -> candidate content + provenance`.
- Not covered: an attacker who can also alter the published pair or the channel that carries it (out of scope, same as the existing `verify_external_anchor` boundary); a verifier who skips the independent pair (no API path accepts that); SHA-256 collision resistance and JSON canonicalization assumptions; confidentiality of the pack; revocation or expiry; and replay of an older pack against its own older pair — a pack verifies only against the pair printed at the export that produced it, and a consumer that needs the latest state must use the latest published pair (each new export appends a new `rule_pack_exported` entry with a new `pack_sha256`, hence a new head). If the gate performs other audited actions after export, the DB head moves past the export entry; `verify_external_anchor` then applies to the newer published pair, while the pack still verifies against its export-time pair. A verifier that also holds the DB and the newest published pair can additionally run `verify_external_anchor(db, audit_count=latest_count, audit_head=latest_head)` and `verify_db(db)` and compare `db["audit"][int(pack_anchor_count) - 1]` to `export_audit_entry`; this is optional and never replaces the pack check.
`load` (R2): default calls `verify_db` (rejects `/1`); `allow_legacy_read=True` on `/1` verifies the legacy audit/history chains only and returns the raw dict.

## 7. Tests

- `test_schema_v1_db_is_rejected_by_every_gate_operation`: `/1` DB read through raw JSON → `verify_db`, `save`, `advance`, `add_candidate`, `export_rule_pack` each raise with schema message; `load(path)` raises with actionable re-run message; `load(path, allow_legacy_read=True)` returns the view dict and any follow-up gate operation on it raises.
- `test_verify_db_detects_candidate_edit_after_approval` (already planned; keep): edit field / `sources` list / a referenced source's `title` or `checksum` after approval → `verify_db`, `load`, `save`, `export_rule_pack` raise; editing only `trust_status`/`trust_rank` on a source passes `verify_db`.
- `test_duplicate_source_id_rejected`: two sources with the same `source_id` → `verify_db`, `_candidate_digest`, `export_rule_pack` raise naming the id; unknown source cited by a candidate → raises naming candidate and source; duplicate source in a candidate's list → raises.
- `test_history_entry_without_or_bad_digest_rejected`: missing / wrong-length / non-hex `candidate_sha256` → raises; a `/2` history entry with a digest recorded at `add_candidate` survives `advance` through the full gate; tampering a candidate after `add_candidate` makes `advance` raise before appending anything.
- `test_export_rule_pack_contains_anchor_and_digests`: pack schema `/2` and top-level keys exactly `PACK_KEYS`; `export_audit_entry` equals `db["audit"][-1]`, has `action == "rule_pack_exported"`, `_entry_hash(entry) == entry["hash"] == audit_head`, `str(seq) == audit_count`; `approval_anchor == external_anchor(db) == {"audit_count": str(entry["seq"]), "audit_head": entry["hash"]}`; `entry["pack_sha256"] == _pack_body_digest(pack)`; `entry["approved_reviews"]` is sorted by `candidate_id` and equals the rebuilt list; records are sorted by `candidate_id`, each is `{"candidate", "candidate_sha256", "source_provenance", "approved_review"}`, `candidate` equals `_candidate_clean(candidate)` (no `review_stage`/`review_status`, every approved field present), `candidate_sha256` matches, `approved_review` has `stage == "approved_rule_pack"`, `candidate_sha256 == digest`, `hash == _entry_hash(review)`; `source_provenance` contains `trust_status`/`trust_rank` and is sorted by `source_id`; `verify_rule_pack(pack, audit_count=..., audit_head=...)` passes. Changing `trust_status`/`trust_rank` in the DB still passes `verify_db` (re-export yields a new pack digest and anchor); changing them inside an exported pack fails `verify_rule_pack` (body digest mismatch). A record with a changed `title` or a dropped/added candidate field fails `verify_rule_pack`.
- `test_adversarial_pack_edit_with_recomputed_digest_fails` (new; pins the reported gap): start from a valid pack; (1) change `approved[0]["candidate"]["title"]`; (2) recompute `candidate_sha256` from the edited candidate + provenance and write it into the record; (3) also copy it into `approved_review["candidate_sha256"]` and recompute `approved_review["hash"]`; (4) leave `approval_anchor` and the published `(audit_count, audit_head)` untouched. `verify_rule_pack(pack, audit_count=published_count, audit_head=published_head)` raises `ValueError`. Then extend the attack step by step, each still raising: update `export_audit_entry["pack_sha256"]` and `approved_reviews` (fails `_entry_hash(entry) != audit_head`); recompute `export_audit_entry["hash"]` (fails `entry["hash"] != audit_head` and `_entry_hash` vs supplied head); replace `approval_anchor` with the attacker's new `(seq, hash)` (fails against the published pair). A helper builds each variant from the real export, not hand-typed pack dicts.
- `test_rule_pack_sources_match_exactly` (new, R9): a valid pack passes; for the same candidate, each of — missing ID in `source_provenance`, extra ID in `source_provenance`, duplicate `source_id` in `source_provenance`, duplicate in `candidate["sources"]`, unknown ID, same IDs in a different order — raises `ValueError` naming the candidate (and the differing IDs where applicable); after updating the body digest in `export_audit_entry` so only the exact-source check can fire, the mismatch still raises (proves the check is not masked by the digest check).
- `test_verify_rule_pack_requires_external_anchor`: the same pack returns success only with the published `(audit_count, audit_head)`; other pairs, wrong types, empty strings, missing `approval_anchor`, missing/extra top-level key, wrong `export_audit_entry["action"]`, wrong `seq`, malformed candidate (not a mapping, or carrying `review_stage`/`review_status`), duplicate `candidate_id` across records, wrong-length or non-hex digests, and `approved_review` with wrong `stage` or `candidate_sha256` or bad `hash` all raise `ValueError`; `verify_rule_pack(pack)` without anchor arguments raises `TypeError`; `verify_rule_pack(pack, audit_count=None, audit_head=...)` raises `ValueError`; no call path returns success from the internal digest, `approval_anchor` or `export_audit_entry` alone.
- `test_consistent_rewrite_with_recomputed_digest_fails_external_anchor` (TM-1 boundary): attacker rewrites candidate, re-chains history with recomputed digests, re-approves, runs `export_rule_pack`, and gets a pack that passes `verify_db` and verifies against its own new head; but `verify_external_anchor(db, audit_count=published_count, audit_head=published_head)` and `verify_rule_pack(pack, audit_count=published_count, audit_head=published_head)` raise.
- Existing tests unchanged in intent: `test_external_anchor_detects_full_consistent_rewrite`, audit/history tamper tests, CLI exit-2 tests keep all their assertions; rule-pack tests asserting schema `/1` or an exact dict are updated to `/2`, the new keys (`approval_anchor`, `export_audit_entry`, nested `candidate`, `source_provenance`, `approved_review`) and the required anchor arguments.

## 8. Architecture impact

No new command or module. One content digest, one pack-body digest and one central verifier; `external_anchor` and the hash-chained `_audit` / `_entry_hash` (already present) carry the pack commitment, so no Merkle tree or new audit structure is added. TM-1 and the trust boundary are stated in the `gate` module docstring.

## 9. Side effects and compatibility

- All `/1` research DBs become read-only for viewing and cannot be exported until candidates are re-reviewed under `/2`. No silent upgrade.
- Exported rule pack schema is `/2`; consumers must require it and record the published anchor pair outside the pack. The pack now embeds one audit entry (`export_audit_entry`, including `pack_sha256` and `approved_reviews`) with no source content or reviewer secrets beyond what the pack already carried.
- Each `research export` appends a `rule_pack_exported` audit entry with `pack_sha256` and `approved_reviews`, so an audit log written by `/2` records one extra entry per export; `/1` audit logs are never exported.
- `trust_status`/`trust_rank` changes in the DB do not invalidate approvals; in an exported pack they are frozen by `pack_sha256`, so a changed pack is rejected until re-exported and re-anchored.

## 10. CI and acceptance criteria

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_remediation_phase7_8.py tests/test_research_gate.py`.
2. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
3. `.venv/bin/python scripts/check_reports.py` exits 0 (no report change expected).
4. GitHub Actions `Crypto readiness` on the pushed SHA: job `scan` green.
5. Evidence: (a) `/1` refused by every operation including `export_rule_pack` and central `verify_db`; (b) candidate/source edit after approval detected; (c) duplicate and unknown `source_id` refused; (d) export entry, `pack_sha256`, `approved_reviews` and record digests verified against the published anchor pair; (e) the concrete edit/recompute-digest attack and each stronger variant rejected; (f) missing/extra/duplicate/reordered source IDs rejected; (g) TM-1 boundary test.

## 11. Resolved choices

- O1: no automatic migration of `/1` approvals; legacy read only for viewing, never exportable.
- O2: one combined digest (`candidate_sha256`).

No open choices remain for this plan.
