# Patch plan N1 — vulnerability cards complete and deduplicated, completeness enforced by `check_reports.py`

Status: revised plan (review resolutions of 2026-12-25 and follow-up review clarifications of 2026-12-25 applied). Not implemented; no source, test or artifact changed. Base commit `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

## 1. What is broken today (read from source at `4e6d37f`)

- Canonical numbering is complete: `canonical._unique` (`pqreadiness/canonical.py:141-157`) calls `identity.unique_ids` (`pqreadiness/identity.py:34`) and turns a repeated base id into `base` plus `-2` (numbered in order), adding `duplicate_of` on the entry (`:152`). `canonical_scan` (`:227-276`) applies `_unique` to asset findings (`:230`) and dependency findings (`:231`).
- Cards are not complete. Two independent id-dedup filters drop repeated sites:
  1. `_asset_records` (`pqreadiness/reporting.py:255-268`) keeps only the first record per `id` (`:265-266`); the same filter exists in the `assets` fallback (`:274-277`).
  2. `build_cards` (`:328-389`) re-deduplicates cards through `_add` (`:355-360`), including dependency records (`:362-367`) and promoted findings (`:368-370`).
- Result at `4e6d37f`: scan/SARIF/VEX/snapshot carry 41 findings, `report.md` / `report.html` / `report.pdf` carry 39 cards. Dropped: `PQ-27703c1ff1cb1e3c-2` and `PQ-5e75a29d90f62c36-2` (confirm exact strings from `pqreadiness-out/scan.json` before editing).
- Cards never carry `duplicate_of` and have no field telling a finding card from a hypothesis/user card: `CARD_FIELDS` (`reporting.py:18-...`) and `_card` (`:193-252`) do not include either. Cards come from four streams in `build_cards`: asset findings (`result.findings`), dependency findings, verification-engine findings (`analysis["findings"]`, `cli.py:1558`), and hypothesis cards (`analysis["hypotheses"]` not promoted; status class `ai_hypothesis` unless the engine confirmed it). Verification findings and hypothesis cards are **not** part of `scan["findings"]` / `scan["dependencies"]`, so a naive `len(cards) == len(findings)` comparison is wrong.
- Output wiring: `cli.write_outputs` builds cards at `:204-210`, passes them to `canonical_scan(..., cards=cards)` (`:229-232`; `canonical.py:272-276` writes `vulnerability_cards = reporting.export_cards(cards)`) and to `to_markdown` / `to_html` (`:236-239`).
- Rendered card headings: `cards_markdown` (`:474-507`) writes `### {id} — {title}` under `## Карточки уязвимостей` (`:478, :482`); `cards_html` (`:516-557`) writes `<article class="vuln-card status-..." ...><h3>{id} — {title} <span class="status-badge" ...>` (`:528-532`).
- `scripts/check_reports.py` cannot see the gap: `identity_differences` (`:719-833`) compares only scan/SARIF/VEX ids; `_metrics_markdown` (`:543-568`) and `_metrics_pdf` (`:570-615`) extract counters only; committed-vs-fresh text comparisons compare two outputs of the same generator, so 39 cards against 41 findings passes.

## 2. Review resolutions (changed decisions)

- **R1 — cards are classified by origin, not by count.** `_card(..., origin=...)` sets a new required card field `"origin"`, one of `"finding"` (asset scan findings), `"dependency"` (dependency findings), `"verification"` (verification-engine findings), `"hypothesis"` (unpromoted hypothesis cards). `export_cards` and `scan["vulnerability_cards"]` carry it.
- **R2 — the completeness contract is per stream, not total equality.** `check_reports.py` enforces:
  1. `Counter(id of cards with origin=="finding") == Counter(f["id"] for f in scan["findings"])`.
  2. `Counter(id of cards with origin=="dependency") == Counter(d["id"] for d in scan["dependencies"])`.
  3. Cards with origin `"verification"` and `"hypothesis"` are allowed extras; they are listed separately, have unique IDs, and **may not use any ID of a finding/dependency card** (a hypothesis card can never stand in for or hide a finding).
  4. All card IDs are globally unique; repeated IDs appear as `base`, `base-2`, … matching canonical numbering from the full record list with no pre-dedupe (identical record objects included, D3); `duplicate_of == base` on suffixed cards, `duplicate_of == ""` otherwise; `-N` only for N ≥ 2 and the per-base count matches the stream.
  5. Every card is rendered: the multiset of card IDs extracted from `report.md`, `report.html` and `report.pdf` equals the multiset of **all** `scan["vulnerability_cards"]` IDs; missing and extra IDs are separate errors.
- **R3 — O1 accepted:** strict ID comparison, with whitespace/line-break normalization for PDF text only. Missing or extra ID = error; a heading whose ID is malformed or unknown = error (never silently ignored).
- **R4 — O2 accepted:** keep `duplicate_of` as a JSON field in cards and scan; a visible text label in the report is optional and not required (the `-2` suffix in the heading is the visible distinction).

## 3. Decisions

- **D1 One numbering rule for findings and cards.** Both `canonical_scan` and `build_cards` number the asset stream and the dependency stream with `identity.unique_ids` over the *same ordered list* of base ids: asset stream = every record from `result.findings` in order (no pre-dedupe of any kind, D3); dependency stream = every `dependency_findings` item in order. Shared helper (`reporting.iter_asset_records(result)`) consumed by both so they cannot drift. Verification findings are numbered with `unique_ids` over their own ordered list; they are a separate card origin and never change the finding/dependency numbering.
- **D2 Repeated site becomes its own card.** The second card gets `id = base-2`, `duplicate_of = base`, `origin` of its stream, and keeps its own `location` / `related_locations` / evidence. No finding is dropped.
- **D3 No dedupe at all in the finding and dependency streams.** Remove id-based dedupe from `_asset_records` and from the asset/dependency/verification loops in `build_cards`, and do not route finding or dependency records through `_add`: `number_records` applies `identity.unique_ids` to the full ordered list and emits one card per numbered record, so two identical record objects yield `base` and `base-2` in `canonical_scan`, `scan["vulnerability_cards"]` and all three report formats. Verification records likewise get one card per record. `_add` (if kept) applies only to the separate hypothesis card stream and can never add, replace or merge a finding/dependency/verification card; a hypothesis card colliding with a finding ID is an error at check time.
- **D4 `duplicate_of` and `origin` in card output.** Add `"duplicate_of"` (default `""`) and `"origin"` to `CARD_FIELDS` (`reporting.py:18`) and `_card` (`:193-252`); `tests/schemas/` card schema gains two fields (`origin` required, `duplicate_of` with default `""`).
- **D5 `check_reports.py` gets a card completeness check.** New `card_differences(...)` called from `check_reports()` right after `identity_differences(committed_json)` (`:862-942`), checking R2 items 1–5 on the committed documents and reporting in the script's Russian problem style; `--write` regenerates as today (`:835-844`).
- **D6 Extraction rules (robust, tested):**
  - Markdown: lines matching `^### (.+?) — ` (em dash U+2014) inside the cards section starting at `## Карточки уязвимостей`; the captured ID must be a known card ID.
  - HTML: extract from raw markup **before** `normalize_html_markup` / `html_text` strip it: `<article class="vuln-card ...">` followed by `<h3>(.+?) — `; compare the unescaped ID.
  - PDF: `pdf_text(path)` (`:334`) → normalized text: NBSP → space, collapse runs of whitespace inside a heading line, join a line-broken `PQ-[0-9a-f]{16}(?:-\d+)?` token (hyphen/newline inside the token is normalized; the token itself never contains whitespace); take heading-position tokens after the "Карточки уязвимостей" section marker. Validate against a real `render(...)` output with the CI font (Liberation Sans); if layout splits an ID, normalization must join it before matching, and the extractor unit tests are built from real generated text samples.
  - A heading with an ID not present in `scan["vulnerability_cards"]` is an "extra/unknown" error; a scan card ID absent from the text is a "missing" error.
- **D7 Regeneration.** `pqreadiness/reporting.py`, `pqreadiness/canonical.py` and the generator change, so the eight files in `pqreadiness-out/` must be rebuilt with `python scripts/check_reports.py --write` in a clean checkout (no untracked `examples/pqreadiness-out/report.html`, origin URL `https://github.com/vladimirkiyan1256-design/pqreadiness`) and committed together. Expected: `report.md`, `report.html`, `report.pdf` gain 2 finding cards (39 → 41); `scan.json["vulnerability_cards"]` goes 39 → 41 with `duplicate_of` and `origin`.

## 4. Files and functions

| File | Change |
|---|---|
| `pqreadiness/reporting.py` | `CARD_FIELDS` (`:18`): add `duplicate_of`, `origin`; `_card` (`:193-252`): `origin` parameter, copy `duplicate_of`; `_asset_records` (`:255-278`): remove id-dedupe, expose `iter_asset_records`; `build_cards` (`:328-389`): number asset stream and dependency stream identically to `canonical._unique`, origin per stream, drop `_add` id-dedupe for finding/dependency/verification streams entirely (one card per numbered record, D3), keep `_add` only for the separate hypothesis stream with `origin="hypothesis"`. |
| `pqreadiness/canonical.py` | `_unique` (`:141-157`) reuses `identity.unique_ids`; share the record iteration with `build_cards`; `canonical_scan` output grows by 2 cards and gains `duplicate_of`/`origin`. |
| `pqreadiness/cli.py` | No CLI change; `write_outputs` (`:203-239`) already passes the same `cards` to scan and renderers. |
| `scripts/check_reports.py` | `card_ids_markdown`, `card_ids_html_markup`, `card_ids_pdf`, `card_differences`, called from `check_reports()` after `identity_differences`. |
| `tests/schemas/` (cards) | Required `origin` enum; `duplicate_of` string default `""`. |
| `docs/` (report format / cards description) | Every finding has exactly one card; repeated sites suffixed `-2` with `duplicate_of`; cards carry `origin`; verification/hypothesis cards are listed separately. |

## 5. Algorithm

```
ORIGINS = ("finding", "dependency", "verification", "hypothesis")

def number_records(records):
    ids = [str(r.get("id") or "") for r in records]
    for record, uid in zip(records, identity.unique_ids(ids)):
        if uid != record["id"]:
            record["duplicate_of"] = record["id"]
            record["id"] = uid
    return records

def card_differences(scan, md_text, html_raw, pdf_text):
    cards = scan["vulnerability_cards"]
    by_origin = {o: [c for c in cards if c.get("origin") == o] for o in ORIGINS}
    # 1-2 exact stream coverage
    eq(by_origin["finding"], scan["findings"])
    eq(by_origin["dependency"], scan["dependencies"])
    # 3-4 uniqueness / no substitution / numbering
    all_ids = [c["id"] for c in cards]
    dup = duplicates(all_ids)                      # error per duplicate ID
    find_ids = {f["id"] for f in scan["findings"]} | {d["id"] for d in scan["dependencies"]}
    for c in by_origin["verification"] + by_origin["hypothesis"]:
        if c["id"] in find_ids: error(f"карточка {c['id']} ({c['origin']}) подменяет находку")
    for c in by_origin["finding"] + by_origin["dependency"]:
        base, n = split_suffix(c["id"])            # "PQ-...-2" -> (base, 2)
        if n == 1: dup_of_must_be_empty(c)
        else:      dup_of_must_equal(c, base)
    # 5 every card rendered in all three formats
    for name, extracted in (("report.md", card_ids_markdown(md_text)),
                            ("report.html", card_ids_html_markup(html_raw)),
                            ("report.pdf", card_ids_pdf(pdf_text))):
        eq(Counter(extracted), Counter(all_ids), name)   # missing and extra reported separately
```

## 6. Tests

- `tests/test_identity.py`:
  - `test_every_finding_has_exactly_one_card` (new, synthetic scan with a repeated site): scan has `base` and `base-2`; cards have both with `origin="finding"`, `duplicate_of` `""` and `base`; `Counter` equality holds.
  - Extend `test_identical_sites_carry_one_id_per_finding_in_every_format` (`:82`): assert `report.md` contains `### {base}-2 — `, `report.html` contains `<h3>{base}-2 — `, both `-2` IDs appear in the PDF text, `scan.json["vulnerability_cards"]` has both with the right `duplicate_of` and `origin`.
  - `test_hypothesis_and_verification_cards_are_origin_tagged_and_separate`: cards with `origin="hypothesis"` and `"verification"` coexist with finding cards; finding Counter equality still holds; a hypothesis card whose ID equals a finding ID is rejected by `card_differences`.
  - `test_exact_duplicate_finding_object_yields_two_cards` (new): `result.findings` holds two equal dict objects with the same ID and fields (and the dependency stream the same); `canonical_scan` and `build_cards` emit `base` and `base-2` cards with `origin="finding"` (nothing collapsed by `_add`), and `report.md`, `report.html` and `report.pdf` each contain both IDs; the card ID multiset equals the record multiset.
  - `test_no_dedupe_in_finding_or_dependency_streams` (new): `_add` is never called for finding, dependency or verification records (checked with a spy or by source inspection of the stream loop); an identical record object in the dependency stream likewise yields `base` and `base-2` with `origin="dependency"`; a hypothesis card reusing a finding ID is still rejected by `card_differences`.
- `tests/test_check_reports.py` (new/extended):
  - `card_differences` passes on a synthetic complete set; fails with "missing" when one card is dropped from md/html/pdf; fails with "extra" when an unknown heading is added; fails when a card is missing from `scan["vulnerability_cards"]` although its text heading exists; fails when a hypothesis card reuses a finding ID; fails on duplicate card IDs; fails on wrong `duplicate_of`.
  - PDF normalization unit tests from real generated samples: wrapped line inside the cards section, NBSP between words, ID at line start, a broken `-2` token.
  - `test_committed_reports_match_card_contract` — `card_differences` on the freshly generated reports passes after regeneration.
- `tests/test_phase10_reporting.py`, `tests/test_stage6_reporting.py`: verify card counts and new fields in existing fixtures; counter assertions are updated only where the old count encoded the bug (39 cards vs 41 findings), not weakened; a case with hypotheses asserts separate origins.
- No existing security assertion is weakened: identity uniqueness, SARIF/VEX/scan ID checks, tamper and audit tests stay intact.

## 7. Architecture impact

Card stream semantics are explicit (`origin`); `check_reports.py` enforces the finding-card contract independently of hypothesis/verification cards. Report format gains 2 cards; scan card schema gains `duplicate_of` and `origin`.

## 8. Side effects and compatibility

- Committed reports generated before this change fail the new check (`cards 39, findings 41`) until regenerated; regenerate all eight artifacts in one commit (D7).
- JSON consumers of `vulnerability_cards` see two new fields and up to N extra cards for repeated sites; no field is removed.
- Report-only consumers see `-2` card headings (no visible duplicate label required).

## 9. CI and acceptance criteria

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_identity.py tests/test_check_reports.py tests/test_phase10_reporting.py tests/test_stage6_reporting.py`.
2. Regenerate and verify: `.venv/bin/python scripts/check_reports.py --write && .venv/bin/python scripts/check_reports.py` — exit 0 on committed `pqreadiness-out/`.
3. Count check on committed artifacts: `scan.json` findings count 41 == finding-origin cards count 41; `report.md` `### PQ-` heading count 41 and includes the two `-2` IDs; `report.html` `<h3>PQ-` count 41; PDF contains both `-2` IDs; `card_differences` reports no missing/extra.
4. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures.
5. GitHub Actions `Crypto readiness` on the pushed SHA: "Run the test suite" and "Committed reports match the scanner" green.
6. Evidence: (a) `card_differences` unit tests for missing/extra/substitution/duplicate_of; (b) extraction tests on real md/html/pdf output; (c) committed artifacts pass the new check; (d) hypothesis/verification cards proven not to mask a finding.

## 10. Resolved choices

- O1: compare card IDs strictly (PDF text normalized for whitespace/line breaks); missing or extra ID is an error.
- O2: keep `duplicate_of` as a JSON field; visible text label optional.

No open choices remain for this plan.
