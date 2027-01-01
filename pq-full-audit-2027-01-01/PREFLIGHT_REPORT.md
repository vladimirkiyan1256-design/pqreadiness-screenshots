# Preflight report (offline, synthetic fixture)

Date: 2027-01-01T13:13:49Z  |  Verdict: **PASS**  |  Checks: 103 total, 0 failed  |  Duration: 1.1s

Input manifest SHA-256: `d191abe24435c3e8aad2959d28f3eaa3f147a9aba815371e9785473481091cda`  
Preflight DB SHA-256: `6f3241e16648c1afc42aa0a4307a3ee1de3e7f509f4f6f996a80bd69e0d5213e`

Scenario: run1 P1+P2 (crash batch 1 after 1 item, exit 137) -> run2 P1_refresh+P2+P3 (crash batch 1 after 1 item, exit 137) -> run3 P3+P6 resume (exit 0).

## Checks

| Check | Result | Detail |
|---|---|---|
| input_manifest_files_verified | PASS | 1037 files, 0 mismatches |
| input_manifest_rows_loaded | PASS | 1037 rows |
| manifest_sha_recorded | PASS | d191abe24435c3e8aad2959d28f3eaa3f147a9aba815371e9785473481091cda |
| run1_exit_137_crash | PASS | exit=137 |
| wal_exists_after_crash_run1_P2 | PASS | wal size 1763392 |
| integrity_after_crash_run1_P2 | PASS |  |
| journal_wal_after_crash_run1_P2 | PASS |  |
| done_items_run1_P1 | PASS | expected 15, got 15 |
| done_items_run1_P2 | PASS | expected 3, got 3 |
| no_checkpoint_for_crashed_batch_run1_P2 | PASS | checkpoints for P2 batch 1 of run1: 0 |
| unlogged_crashed_rows_run1_P2 | PASS | expected {'raw_responses': 1, 'batch_items': 1}, got {'raw_responses': 1, 'batch_items': 1} |
| run2_exit_137_crash | PASS | exit=137 |
| wal_exists_after_crash_run2_P3 | PASS | wal size 2187752 |
| integrity_after_crash_run2_P3 | PASS |  |
| journal_wal_after_crash_run2_P3 | PASS |  |
| done_items_run2_P1_refresh | PASS | expected 14, got 14 |
| done_items_run2_P2 | PASS | expected 12, got 12 |
| done_items_run2_P3 | PASS | expected 3, got 3 |
| no_checkpoint_for_crashed_batch_run2_P3 | PASS | checkpoints for P3 batch 1 of run2: 0 |
| unlogged_crashed_rows_run2_P3 | PASS | expected {'raw_responses': 3, 'batch_items': 1, 'commits': 1, 'patches': 1, 'patch_groups': 1, 'patch_group_members': 1, 'file_changes': 1}, got {'patches': 1, 'raw_responses': 3,  |
| run3_exit_0 | PASS | exit=0 |
| final_integrity | PASS |  |
| final_foreign_key_check | PASS |  |
| final_journal_wal | PASS |  |
| expected_table_counts | PASS | all 35 tables match the hand-derived model |
| commit_coverage | PASS | {'eligible_commits': 17, 'reviewed_commits': 11, 'allowed_not_read_commits': 4, 'unclassified_or_disallowed_commits': 1, 'pending_commits': 1, 'commit_review_coverage': 0.882353, ' |
| patch_group_coverage | PASS | {'eligible_patch_groups': 19, 'reviewed_patch_groups': 13, 'allowed_not_read_patch_groups': 4, 'pending_or_disallowed_patch_groups': 2, 'patch_review_coverage': 0.894737, 'patch_re |
| patch_occurrence_coverage | PASS | {'eligible_patch_occurrences': 20, 'reviewed_patch_occurrences': 14, 'allowed_not_read_patch_occurrences': 4, 'patch_occurrence_review_coverage': 0.9} |
| availability_gate | PASS | {'universe_nodes': 14, 'accessible_nodes': 12, 'inaccessible_or_unobserved_nodes': 2, 'incomplete_fork_inventories': 2, 'incomplete_upstreams_unknown_count': 2, 'possibly_unenumera |
| coverage_by_upstream | PASS | [('gh:100', 12, 8, 3, 0.916667), ('gh:200', 3, 1, 1, 0.666667), ('gh:300', 2, 2, 0, 1.0)] |
| upstream_sum_equals_eligible | PASS |  |
| github_id_dedup_100 | PASS |  |
| rename_canonical | PASS |  |
| rename_alias_row | PASS |  |
| placeholder_merged | PASS |  |
| repo_merges_row | PASS | [('name:org/up1-old', 'gh:100', 'github_id')] |
| alias_row_f1_new | PASS |  |
| fork_listing_up1 | PASS |  |
| fork_listing_ghost_identity | PASS |  |
| fork_inventory_states | PASS | {'gh:100': 'complete:7:7', 'gh:200': 'complete:2:2', 'gh:300': 'complete:1:1', 'gh:101': 'complete:0:0', 'gh:102': 'complete:0:0', 'gh:103': 'complete:0:0', 'gh:104': 'complete:0:0 |
| fork_head_latest_f1 | PASS |  |
| fork_head_history_f1 | PASS |  |
| upstream_head_pin_run2 | PASS |  |
| late_transition | PASS |  |
| x1_still_not_found | PASS |  |
| rename_observation | PASS |  |
| pin_reuse_entries | PASS | [{'api_head': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'base_sha': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'matches': True, 'repo': 'org/up1', 'run_id': 'run1'}, {'api_head' |
| pin_diverged_run2 | PASS | [{'api_head': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'base_sha': 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'matches': False, 'repo': 'org/up1', 'run_id': 'run2'}] |
| pin_row_frozen | PASS |  |
| raw_up1_meta_two_bodies | PASS |  |
| raw_up1_refs_single_fetch | PASS |  |
| raw_x1_reused_404 | PASS |  |
| raw_late_refs_only_run2 | PASS |  |
| raw_f2_renamed_endpoint | PASS |  |
| raw_alias_endpoint_f1_new | PASS |  |
| raw_reuse_total | PASS | 35 entries {'run2': 26, 'run3': 9} |
| raw_reuse_per_run | PASS | {'run2': 26, 'run3': 9} |
| batch_log_matches_counter_deltas | PASS | [] |
| every_delta_batch_logged | PASS | unlogged delta batches: set() |
| crash_markers_present | PASS | [{'batch_no': 1, 'crashed': True, 'item_key': 'P2:gh:102', 'new_items': 1, 'phase': 'P2', 'run_id': 'run1'}, {'batch_no': 1, 'crashed': True, 'item_key': 'P3:gh:102', 'new_items':  |
| global_row_reconciliation | PASS | {} |
| batch_items_per_phase | PASS | {'P1': 15, 'P1_refresh': 14, 'P2': 12, 'P3': 12, 'P6': 17} |
| batch_items_per_run_phase | PASS | {'run1:P1': 15, 'run1:P2': 3, 'run2:P1_refresh': 14, 'run2:P2': 9, 'run2:P3': 3, 'run3:P3': 9, 'run3:P6': 17} |
| no_duplicate_batch_items | PASS |  |
| runs_chain | PASS | [('run1', None, 'initial'), ('run2', 'run1', 'refresh'), ('run3', 'run2', 'resume')] |
| checkpoints_distribution | PASS |  |
| file_read_status_counts | PASS |  |
| commit_review_statuses | PASS |  |
| h2_pending_no_patch_reviews | PASS |  |
| merge_patch_units | PASS |  |
| shared_patch_group | PASS |  |
| neg_repos_name_key_unique | PASS | UNIQUE constraint failed: repos.name_key |
| neg_repos_github_id_unique | PASS | UNIQUE constraint failed: repos.github_id |
| neg_repos_seed_class_check | PASS | CHECK constraint failed: seed_class IN ('seed','discovered_dependency','discovered_bfs','reference_only') |
| neg_repos_merged_into_self_check | PASS | CHECK constraint failed: merged_into IS NULL OR merged_into <> repo_key |
| neg_repo_names_pk | PASS | UNIQUE constraint failed: repo_names.name_key |
| neg_repo_names_fk | PASS | FOREIGN KEY constraint failed |
| neg_occurrences_unique_tuple | PASS | UNIQUE constraint failed: occurrences.subject_kind, occurrences.subject_key, occurrences.role, occurrences.source, occurrences.locator |
| neg_observations_unique_tuple | PASS | UNIQUE constraint failed: observations.run_id, observations.repo_key, observations.kind, observations.value, observations.observed_utc |
| neg_observations_no_update | PASS | observations is append-only |
| neg_observations_no_delete | PASS | observations is append-only |
| neg_repo_accessibility_unique_tuple | PASS | UNIQUE constraint failed: repo_accessibility.run_id, repo_accessibility.name_key, repo_accessibility.observed_utc |
| neg_raw_responses_unique_tuple | PASS | UNIQUE constraint failed: raw_responses.campaign_id, raw_responses.endpoint, raw_responses.request_key, raw_responses.body_sha256 |
| neg_raw_responses_no_update | PASS | raw_responses is append-only |
| neg_batch_items_pk | PASS | UNIQUE constraint failed: batch_items.campaign_id, batch_items.phase, batch_items.item_key |
| neg_batch_items_status_check | PASS | CHECK constraint failed: status IN ('done','failed') |
| neg_checkpoints_unique | PASS | UNIQUE constraint failed: checkpoints.campaign_id, checkpoints.phase, checkpoints.batch_no |
| neg_runs_worktree_check | PASS | CHECK constraint failed: worktree_status_entries = 31 |
| neg_patches_unique | PASS | UNIQUE constraint failed: patches.commit_key, patches.diff_kind, patches.parent_sha |
| neg_commits_unique | PASS | UNIQUE constraint failed: commits.repo_key, commits.sha |
| neg_patch_reviews_pk | PASS | UNIQUE constraint failed: patch_reviews.patch_key |
| neg_file_changes_unique | PASS | UNIQUE constraint failed: file_changes.commit_key, file_changes.path, file_changes.change_kind |
| neg_file_changes_not_read_reason_check | PASS | CHECK constraint failed: read_status <> 'not_read' OR not_read_reason IS NOT NULL |
| neg_dependency_changes_unique | PASS | UNIQUE constraint failed: dependency_changes.commit_key, dependency_changes.manifest_path, dependency_changes.dep_name, dependency_changes.change_kind |
| neg_dependency_changes_must_read_check | PASS | CHECK constraint failed: NOT (must_read = 0 AND is_crypto = 1) |
| neg_fork_listing_entries_unique | PASS | UNIQUE constraint failed: fork_listing_entries.campaign_id, fork_listing_entries.upstream_key, fork_listing_entries.fork_identity |
| neg_fork_inventory_unique | PASS | UNIQUE constraint failed: fork_inventory.campaign_id, fork_inventory.upstream_key |
| neg_fork_inventory_status_check | PASS | CHECK constraint failed: listing_status IN ('complete','truncated','inaccessible','pending') |
| neg_conflict_hunks_unique | PASS | UNIQUE constraint failed: conflict_hunks.commit_key, conflict_hunks.file_path, conflict_hunks.hunk_sha256 |
| neg_pins_unique | PASS | UNIQUE constraint failed: pins.repo_key, pins.sha, pins.role, pins.source, pins.locator |
| neg_mechanisms_title_norm_unique | PASS | UNIQUE constraint failed: mechanisms.title_norm |
| neg_input_manifest_no_update | PASS | input_manifest is frozen |
| neg_input_manifest_no_delete | PASS | input_manifest is frozen |

## Hand-derived expected table counts

```json
{
 "batch_items": 70,
 "campaigns": 1,
 "change_families": 0,
 "checkpoints": 36,
 "commit_reviews": 17,
 "commits": 17,
 "conflict_hunks": 1,
 "decisions": 0,
 "dependency_changes": 2,
 "file_changes": 17,
 "fork_inventory": 14,
 "fork_listing_entries": 11,
 "input_manifest": 1037,
 "mechanism_instances": 0,
 "mechanism_legacy_ids": 0,
 "mechanism_variants": 0,
 "mechanisms": 0,
 "not_read_reasons": 15,
 "observations": 23,
 "occurrences": 0,
 "papers": 0,
 "patch_group_members": 20,
 "patch_groups": 19,
 "patch_reviews": 19,
 "patches": 20,
 "pins": 0,
 "raw_responses": 80,
 "repo_accessibility": 29,
 "repo_merges": 1,
 "repo_names": 17,
 "repo_roles": 15,
 "repo_upstream": 15,
 "repos": 15,
 "runs": 3,
 "search_queries": 0,
 "upstream_pins": 1
}
```
