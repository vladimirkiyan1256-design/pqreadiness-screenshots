# Patch plan N1 — vulnerability cards complete and deduplicated, completeness enforced by `check_reports.py`

Status: proposal only. Baseline `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (`feat/stage6-dependency-reporting`, PR #65). No code, test or artifact was changed for this plan.

## 1. What is broken today (read from source at `4e6d37f`)

- Canonical numbering is complete: `canonical._unique` (`pqreadiness/canonical.py:141-157`) calls `identity.unique_ids` (`pqreadiness/identity.py:34`) and turns a repeated base id into the same base id plus `-2` (numbered in order), adding `duplicate_of` on the entry (`:152`). `canonical_scan` (`:227-...)` applies `_unique` to asset findings (`:230`) and dependency findings (`:231`).
- Cards are not complete. Two independent id-dedup filters drop repeated sites:
  1. `_asset_records` (`pqreadiness/reporting.py:255-268`) keeps only the first record per `id` (`if record.get("id") and record["id"] not in seen`, `:265-266`); the same filter exists in the `assets` fallback (`:274-277`).
  2. `build_cards` (`:328-389`) re-deduplicates cards through `_add` (`:355-360`, `if key in seen: return`), including dependency records (`:364-368`) and promoted findings (`:369-371`).
- Result at `4e6d37f`: scan/SARIF/VEX/snapshot carry 41 findings, `report.md` / `report.html` / `report.pdf` carry 39 cards. The dropped cards are the repeated-site findings `PQ-27703c1ff1cb1e3c-2` (`pqreadiness/verification/evidence.py`, sites 361 and 368) and `PQ-5e75a29d90f62c36-2` (`pqreadiness/xmodule/properties.py`, sites 181 and 199) — IDs from `FINAL_READINESS_REAUDIT.md`; confirm the exact strings from `pqreadiness-out/scan.json` before editing.
- Cards also never carry `duplicate_of`; it exists only on scan entries (`canonical.py:152`). `CARD_FIELDS` (`reporting.py:18-...`) and `_card` (`:193-252`) do not include it.
- Output wiring: `cli.write_outputs` builds cards at `:204-210` (`build_cards(result, dependency_findings=dep_findings, findings=analysis["findings"], hypotheses=..., verification=..., risk=...)`), passes them to `canonical_scan(..., cards=cards, sections=sections)` for `scan.json` at `:229-232` (`canonical.py:272-276` writes `vulnerability_cards = reporting.export_cards(cards)`) and to `to_markdown` / `to_html` at `:236-239`.
- Rendered card headings: `cards_markdown` (`:474-507`) writes `### {id} — {title}` under `## Карточки уязвимостей` (`:478, :482`); `cards_html` (`:516-557`) writes `<article class="vuln-card status-..." ...><h3>{id} — {title} <span class="status-badge" ...>` (`:528-532`).
- `scripts/check_reports.py` cannot see the gap: `identity_differences` (`:719-833`) compares only scan/SARIF/VEX ids; `_metrics_markdown` (`:543-568`) and `_metrics_pdf` (`:570-615`) extract counters only; the committed-vs-fresh text comparisons compare two outputs of the same generator, so 39 cards against 41 findings passes. Main check flow: `check_reports` (`:862-942`), regeneration `generate` (`:835-844`).

## 2. Decisions

- **D1 One numbering rule for findings and cards.** Both `canonical_scan` and `build_cards` number the asset stream and the dependency stream with `identity.unique_ids` over the *same ordered list of base ids*:
  - asset stream: every record from `result.findings` in order (no id-based pre-dedupe);
  - dependency stream: every `dependency_findings` item in order (base id from `finding_id_for_dependency`, as today in `canonical.py`).
  Extract a shared helper (for example `reporting.iter_asset_records(result)` returning all records without dedupe, and `canonical._unique` / `build_cards` both calling it and `identity.unique_ids`) so the two can never drift.
- **D2 Repeated site becomes its own card.** The second card gets `id = base-2`, `duplicate_of = base`, and keeps its own `location` / `related_locations` / evidence of the second site. No finding is dropped from the report.
- **D3 Dedupe only where ids are genuinely unique.** Remove id-based dedupe from `_asset_records` and from the asset/dependency loops in `build_cards`. Keep `_add` only for promoted `findings` and `hypotheses` streams (hypothesis id is unique), or dedupe only exact duplicate objects there.
- **D4 `duplicate_of` in card output.** Add `"duplicate_of"` to `CARD_FIELDS` (`reporting.py:18`) with default `""` in `_card` (`:250-251`), so `export_cards` (`:589-593`) and `scan.json["vulnerability_cards"]` carry it. If `tests/schemas/` enumerates card fields, add the optional field without making it required for old data.
- **D5 `check_reports.py` gets a card completeness check.** New `card_differences(...)` called from `check_reports()` right after `identity_differences(committed_json)` (`:862-942`), run on the committed documents and reported in the same Russian problem style as the rest of the script. Checks:
  1. `scan.json` internal: `Counter(v["id"] for v in scan["vulnerability_cards"]) == Counter(f["id"] for f in scan["findings"])`; duplicates reported.
  2. report text vs scan: ordered-insensitive multiset of card IDs extracted from `report.md`, `report.html`, `report.pdf` equals the ID multiset of `scan["findings"]` (and of `vulnerability_cards`). Missing and extra IDs are both errors.
- **D6 Extraction rules (robust, tested):**
  - Markdown: lines matching `^### (PQ-[0-9a-f]{16}(?:-\d+)?) — ` (the em dash U+2014) inside the cards section starting at `## Карточки уязвимостей`.
  - HTML: extract from the raw markup **before** `normalize_html_markup` / `html_text` strip it — every `<article class="vuln-card ...">` followed by `<h3>(PQ-[0-9a-f]{16}(?:-\d+)?) — `; regex over the raw string, not the rendered text.
  - PDF: `pdf_text(path)` (`:334`) -> normalized text; take IDs matching `PQ-[0-9a-f]{16}(?:-\d+)?` occurring after the "Карточки уязвимостей" section marker and at heading positions (`^` line start after whitespace), tolerating a wrapped title (the ID itself never contains spaces). During implementation, validate against a real `render(...)` output with the CI font; if the PDF layout ever splits an ID across lines, normalize line-break hyphenation before matching. Keep the extractor in one function with unit tests built from real generated text samples.
  - Regex accepts only `PQ-` + 16 hex + optional `-N`; a malformed heading (e.g. typo in ID) is reported as a mismatch, never silently ignored.
- **D7 Regeneration.** Because `pqreadiness/reporting.py`, `pqreadiness/canonical.py` and the generator change, the eight files in `pqreadiness-out/` must be rebuilt with `python scripts/check_reports.py --write` in a clean checkout (no untracked `examples/pqreadiness-out/report.html`, origin URL `https://github.com/vladimirkiyan1256-design/pqreadiness`) and committed together as CONVENTIONS require. Expected: `report.md`, `report.html`, `report.pdf` gain 2 cards (39 -> 41); `scan.json["vulnerability_cards"]` gains the matching 2 entries and `duplicate_of` on the `-2` cards; `sarif.json`, `vex.json`, `cbom.json` unchanged in content; `snapshot.json` only if it embeds card data (verify).

## 3. Files and functions

| File | Change |
|---|---|
| `pqreadiness/reporting.py` | `CARD_FIELDS` (`:18`): add `"duplicate_of"`; `_card` (`:193-252`): copy `duplicate_of` (default `""`) from record; `_asset_records` (`:255-278`): remove id-dedupe, rename to `iter_asset_records` or keep name with new contract and docstring; new `_number_records(records)` applying `identity.unique_ids` to `id`s and setting `duplicate_of`; `build_cards` (`:328-389`): number asset stream and dependency stream identically to `canonical._unique`, drop `_add` dedupe for those streams, keep it for hypotheses/promoted findings only; `cards_markdown` (`:474-507`) / `cards_html` (`:516-557`): optionally show "duplicate of ..." text — not required for identity, decide when editing (D4 keeps data; rendering a short line is optional). |
| `pqreadiness/canonical.py` | `_unique` (`:141-157`) stays the canonical implementation; factor the record-iteration used at `:230-231` into the shared helper so `build_cards` consumes the same list; `canonical_scan` (`:227-276`) unchanged in output shape except `vulnerability_cards` now also contains `duplicate_of` and 2 more entries. |
| `pqreadiness/reporting.py` / `pqreadiness/cli.py` | No CLI change; `write_outputs` order (`:203-239`) already passes the same `cards` to scan and text renderers. |
| `scripts/check_reports.py` | New extractors `card_ids_markdown`, `card_ids_html_markup`, `card_ids_pdf`, new `card_differences(committed_dir_docs, ...)`; call it from `check_reports()` (`:862-942`) after `identity_differences(committed_json)`. Keep `--write`/`generate` (`:835-844`) behaviour unchanged. |
| `tests/schemas/` (if present for cards) | Add optional `duplicate_of` field. |
| `docs/` (report format / cards description, if one exists) | Mention that every finding has exactly one card and repeated sites are suffixed `-2` with `duplicate_of`. |

## 4. Algorithm

```
def number_records(records):
    ids = [str(r.get("id") or "") for r in records]
    for record, uid in zip(records, identity.unique_ids(ids)):
        if uid != record["id"]:
            record["duplicate_of"] = record["id"]
            record["id"] = uid
    return records
```
`canonical._unique` is the same algorithm on `entry["id"]`; replace both bodies with calls to this helper (single implementation). The order fed to `unique_ids` must be identical in `canonical_scan` and `build_cards`:
1. `reporting.iter_asset_records(result)` -> `[r["id"] for r in ...]`;
2. `dependency_findings` -> `[finding_id_for_dependency(item) for item in ...]`.
`unique_ids` numbers repeats consecutively (`base`, `base-2`, `base-3` ...), so the 3rd identical site gets `-3` in both places.

`card_differences` returns a list of human-readable lines, e.g.:
`report.md: карточек 39, находок в scan.json 41; нет карточек: PQ-...-2, PQ-...-2`
`report.html: карточка PQ-... повторяется 2 раза`
`scan.json: vulnerability_cards содержит PQ-..., которого нет в findings`
`report.pdf: карточек 41, находок в scan.json 41; лишние: ...`
Each format is checked independently so a single dropped card in PDF does not mask Markdown/HTML.

## 5. Tests

- `tests/test_identity.py`:
  - extend `test_identical_sites_carry_one_id_per_finding_in_every_format` (`:82`): in addition to scan/SARIF/VEX IDs, assert `report.md` contains `### {base} — ` and `### {base}-2 — `, `report.html` contains `<h3>{base}-2 — `, committed/fresh `scan.json["vulnerability_cards"]` has both ids, the `-2` entry has `duplicate_of == base`, and both cards' `location` refer to their own site (lines differ). If the test renders PDF, assert the same IDs in PDF text; otherwise add a separate PDF test guarded like the existing font-dependent tests in the suite (CI has fonts).
  - new `test_card_count_equals_finding_count_for_duplicate_sites`: 41 findings -> 41 cards (or the fixture's count: `len(cards) == len(findings)`).
  - new `test_three_identical_sites_get_base_base_minus_2_base_minus_3` in scan and report cards.
  - `test_unique_ids_numbers_repeats_in_order` (`:159`) unchanged.
- `tests/test_report_consistency.py`:
  - extend `test_every_format_reports_the_same_counters` (`:19`) / `test_findings_in_every_format_carry_stable_ids` (`:53`) with card counts matching finding counts in Markdown, HTML and PDF text.
- `tests/test_check_reports.py`:
  - update synthetic fixtures: `_scan_data` (`:130`) to include `vulnerability_cards` with ids equal to findings; `write_reports` (`:336`) to emit `### PQ-... — title` headings in `_markdown_text`, `<article class="vuln-card ..."><h3>PQ-... — title` in `_html_markup`, and heading lines in `_pdf_lines`; `_identity_docs` (`:821`) to cover card ids if it drives format checks.
  - new tests: `test_card_missing_from_markdown_is_reported`, `test_card_missing_from_html_is_reported`, `test_card_missing_from_pdf_is_reported`, `test_extra_or_duplicated_card_is_reported`, `test_card_id_mismatch_against_scan_is_reported`, `test_scan_vulnerability_cards_must_match_findings`, `test_card_check_passes_with_equal_multisets_in_different_order`, `test_card_check_rejects_malformed_id_heading`, `test_markdown_card_extractor_ignores_non_card_headings`.
  - existing `test_up_to_date_reports_pass` (`:393`) and all other check tests stay green with the updated fixture; do not weaken them.
- `tests/test_phase10_reporting.py`, `tests/test_stage6_reporting.py`: verify card counts in existing fixtures; do not change assertions about counters except where a duplicate-site fixture now yields one more card (expected behaviour change).

## 6. Architecture impact

Cards stop being an ID-deduped subset and become a complete projection of findings, numbered by the same `identity.unique_ids` rule through one shared helper. `check_reports.py` closes the enforcement gap: a generator that drops or duplicates a card can no longer pass CI even when committed artifacts were regenerated from that generator.

## 7. Side effects and compatibility

- Report output grows by 2 cards (one for each duplicate site) at `4e6d37f`; PDF may gain pages; `report.md` / `report.html` / `report.pdf` bytes change.
- `scan.json["vulnerability_cards"]` has 2 new entries and a new `duplicate_of` key (empty for non-duplicates); consumers that compare exact card dicts must accept the new key. `findings` entries are unchanged (they already carry `duplicate_of` via `canonical._unique`).
- Committed `pqreadiness-out/` reports generated before this change fail the new check (`существующие отчёты: карточек 39, находок 41`) until regenerated — intended; the regeneration commit must include all eight artifacts.
- `check_reports.py` now parses rendered text for card IDs; tests cover PDF/HTML layout so a future formatting change is caught at test time rather than silently disabling the check.
- No scan detection change, no schema change beyond optional `duplicate_of`.

## 8. CI and acceptance criteria

For the implementation commit (after approval to commit/regenerate):

1. Targeted: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_identity.py tests/test_report_consistency.py tests/test_check_reports.py tests/test_phase10_reporting.py tests/test_stage6_reporting.py` — all pass.
2. Regeneration in a clean checkout of the branch (per CONVENTIONS: origin URL `https://github.com/vladimirkiyan1256-design/pqreadiness`, no untracked `examples/pqreadiness-out/report.html`): `.venv/bin/python scripts/check_reports.py --write && .venv/bin/python scripts/check_reports.py` — exit 0, 8 files committed.
3. Count check on committed artifacts: `scan.json` findings count == vulnerability_cards count == 41; `report.md` `### PQ-` headings count == 41 and include the two `-2` IDs; `report.html` `<h3>PQ-` count == 41; PDF contains both `-2` IDs.
4. Full suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` — no new failures (old committed-report fixture expectations updated only where card count intentionally changed).
5. GitHub Actions `Crypto readiness` on the pushed SHA: "Run the test suite" and "Committed reports match the scanner" green; job `scan` `completed / success`.
6. Acceptance evidence for N1: (a) 41 cards in md/html/pdf and in `scan.json["vulnerability_cards"]`; (b) synthetic missing/duplicate/mismatched card cases each make `check_reports.py` exit non-zero; (c) duplicate-site regression test shows `base` and `base-2` cards with distinct locations.

## 9. Open choices for you

- O1: PDF card-ID extraction strictness — plan requires exact ID multiset from PDF text as from Markdown/HTML; fallback if real PDF wrapping proves unreliable is to compare PDF card count + set after whitespace normalization. Decide before implementation only if the real render test shows a problem.
- O2: Render a visible "duplicate of <base>" line in card Markdown/HTML (plan keeps data in JSON/exports; rendering is optional).
