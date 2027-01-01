# Seed registry summary (fork campaign)

Generated 2027-01-01 from the frozen snapshot `inputs/`, `/tmp/ai-audit` and `/tmp/stage6` only; no network, no repository reads.

- Registry: `seed_registry.jsonl` — 69749 records, SHA-256 `f0558fb8b9b35fff955629a474132855d514214cd9929bdc59a217a3cc6a0c04`
- Inputs manifest: `SHA256_INPUTS_2027-01-01.txt` — SHA-256 `d191abe24435c3e8aad2959d28f3eaa3f147a9aba815371e9785473481091cda`
- Identity: 69662 unified repo records; GitHub numeric id known for 724; 1 records have aliases/renames; 828 records carry >1 provenance entry.

## Counts by role (unified repo records)

| role | repos |
|---|---:|
| `ahead_live` | 138 |
| `capped_live` | 9 |
| `catalog_live` | 26 |
| `catalog_project` | 26 |
| `compared` | 744 |
| `direct_fork` | 69008 |
| `discovered_dependency` | 1 |
| `err404_live` | 37 |
| `excluded_candidate` | 1 |
| `fork_network_upstream` | 25 |
| `fork_triage_upstream` | 25 |
| `head_commits_snapshot` | 12 |
| `out_of_saved_selection` | 5 |
| `owner_repo` | 477 |
| `pinned_family` | 9 |
| `pinned_s2` | 15 |
| `pinned_s3` | 15 |
| `pqc_adjacent` | 2 |
| `pqc_candidate` | 12 |
| `referenced_in_evidence` | 111 |
| `residual_candidate` | 16 |
| `residual_upstream` | 4 |
| `search_hit` | 42 |
| `source_review_diffed` | 9 |
| `source_review_screened` | 18 |
| `stage1_reserve` | 10 |
| `stage1_selected` | 15 |
| `stage3_wave_a` | 7 |
| `stage3_wave_b` | 8 |
| `tier3_shortlist` | 138 |

## Record types

| record_type | count |
|---|---:|
| `change_family` | 10 |
| `decision` | 13 |
| `mechanism` | 57 |
| `paper` | 1 |
| `repo` | 69662 |
| `search_query` | 6 |

## Source facts

| fact | value |
|---|---:|
| `catalog_json_entries` | 26 |
| `catalog_live_keys` | 26 |
| `catalog_live_autumn27_owner_repos` | 20 |
| `fork_networks` | 25 |
| `fork_jsonl_lines` | 69009 |
| `compare_files` | 25 |
| `compare_records` | 744 |
| `stage6_search_unique_repos` | 42 |
| `stage6_search_total_count_sum` | 513 |
| `stage6_owners` | 17 |
| `stage6_owner_unique_repos` | 477 |
| `stage6_ahead_rows` | 138 |
| `stage6_capped_forks` | 9 |
| `stage6_err404_rows` | 37 |
| `stage6_residual_rows` | 80 |
| `stage6_residual_unique_forks` | 16 |
| `stage6_residual_unique_upstreams` | 4 |
| `stage6_pinned_s2` | 15 |
| `stage6_pinned_s3` | 15 |
| `stage6_family_rows` | 14 |
| `stage6_family_unique_tags` | 10 |

## Notes

- Old `/tmp/ai-audit` fork records have no `repo.id`; they are keyed by `lower(full_name)` during migration. Numeric ids come only from repo objects saved in `ai-audit/cache.json` and `stage6/live_cache.json` (no new API calls).
- Mechanism records cover all three legacy sets with their old IDs preserved: 8 core mechanisms (`ECO-01…ECO-08`), 49 matrix mechanisms (`S2-01…S2-15`, `S3-01…S3-34`), 10 change families (`F1…F10`), 13 decisions (`AD-01…AD-13`). `mechanism_key` = SHA-256 of the normalized title (no duplicate keys among the 57 mechanism titles).
- `seed_class`: `seed` = part of the campaign seed list; `discovered_dependency` = referenced dependency discovered in the documents; `reference_only` = repository names found only in evidence references (dependencies of studied forks), kept for provenance without being audit targets.
- Full per-record provenance is in each JSONL record's `provenance` list (source path + line/key/index locator).
