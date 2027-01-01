-- pq-full-audit SQLite schema (version 1.0, 2027-01-01)
-- Artifact only: no campaign data is written to the repository.
-- Apply with: sqlite3 db.sqlite3 < SCHEMA.sql   (or executescript in Python)
-- PRAGMA foreign_keys=ON must be set on every connection.
-- PRAGMA journal_mode=WAL is set by the runner before the first write batch
-- (executescript with an open transaction does not persist journal_mode).

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- Runs, campaigns, frozen input manifest, raw responses, checkpoints
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS campaigns (
  campaign_id         TEXT PRIMARY KEY,
  manifest_sha256     TEXT NOT NULL,
  started_utc         TEXT NOT NULL,
  note                TEXT
);

CREATE TABLE IF NOT EXISTS runs (
  run_id                  TEXT PRIMARY KEY,
  campaign_id             TEXT NOT NULL REFERENCES campaigns(campaign_id),
  parent_run_id           TEXT REFERENCES runs(run_id),
  phase                   TEXT NOT NULL,
  resume_of               TEXT REFERENCES runs(run_id),
  started_utc             TEXT NOT NULL,
  ended_utc               TEXT,
  manifest_path           TEXT NOT NULL,
  manifest_sha256         TEXT NOT NULL,
  worktree_head           TEXT NOT NULL,
  worktree_status_sha256  TEXT NOT NULL,
  worktree_status_entries INTEGER NOT NULL CHECK (worktree_status_entries = 31),
  worktree_diff_files     INTEGER NOT NULL CHECK (worktree_diff_files = 2),
  UNIQUE (run_id, campaign_id)
);

CREATE TABLE IF NOT EXISTS input_manifest (
  manifest_sha256 TEXT NOT NULL,
  rel_path        TEXT NOT NULL,
  file_sha256     TEXT NOT NULL,
  size_bytes      INTEGER NOT NULL CHECK (size_bytes >= 0),
  tree_label      TEXT NOT NULL CHECK (tree_label IN ('inputs','ai-audit','stage6')),
  PRIMARY KEY (manifest_sha256, rel_path)
);

CREATE TABLE IF NOT EXISTS raw_responses (
  raw_id       TEXT PRIMARY KEY,
  campaign_id  TEXT NOT NULL REFERENCES campaigns(campaign_id),
  run_id       TEXT NOT NULL REFERENCES runs(run_id),
  endpoint     TEXT NOT NULL,
  request_key  TEXT NOT NULL,
  http_status  INTEGER,
  body_sha256  TEXT NOT NULL,
  storage_path TEXT NOT NULL UNIQUE,
  fetched_utc  TEXT NOT NULL,
  UNIQUE (campaign_id, endpoint, request_key, body_sha256)
);

CREATE TABLE IF NOT EXISTS checkpoints (
  checkpoint_id  TEXT PRIMARY KEY,
  campaign_id    TEXT NOT NULL REFERENCES campaigns(campaign_id),
  run_id         TEXT NOT NULL REFERENCES runs(run_id),
  phase          TEXT NOT NULL,
  batch_no       INTEGER NOT NULL CHECK (batch_no >= 0),
  last_item_key  TEXT NOT NULL,
  items_done     INTEGER NOT NULL CHECK (items_done >= 0),
  committed_utc  TEXT NOT NULL,
  UNIQUE (campaign_id, phase, batch_no)
);

CREATE TABLE IF NOT EXISTS batch_items (
  campaign_id    TEXT NOT NULL REFERENCES campaigns(campaign_id),
  run_id         TEXT NOT NULL REFERENCES runs(run_id),  -- run that completed the item
  phase          TEXT NOT NULL,
  item_key       TEXT NOT NULL,
  batch_no       INTEGER NOT NULL,
  status         TEXT NOT NULL CHECK (status IN ('done','failed')),
  processed_utc  TEXT NOT NULL,
  PRIMARY KEY (campaign_id, phase, item_key)
);

-- Row-count snapshots around every batch: before_batch -> after_batch.
-- table_name must name an existing table or view; the runner writes the count it read.
CREATE TABLE IF NOT EXISTS table_counters (
  counter_id    INTEGER PRIMARY KEY AUTOINCREMENT,
  campaign_id   TEXT NOT NULL REFERENCES campaigns(campaign_id),
  run_id        TEXT NOT NULL REFERENCES runs(run_id),
  phase         TEXT NOT NULL,
  checkpoint_id TEXT REFERENCES checkpoints(checkpoint_id),
  batch_no      INTEGER,
  label         TEXT NOT NULL CHECK (label IN ('phase_start','before_batch','after_batch','phase_end')),
  table_name    TEXT NOT NULL,
  row_count     INTEGER NOT NULL CHECK (row_count >= 0),
  taken_utc     TEXT NOT NULL,
  UNIQUE (campaign_id, run_id, phase, batch_no, label, table_name)
);

-- ---------------------------------------------------------------------------
-- Repositories and identity (dedup by GitHub numeric id, fallback lower name)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS repos (
  repo_key            TEXT PRIMARY KEY,          -- 'gh:<id>' when id known, else 'name:<lower>'
  github_id           INTEGER UNIQUE,            -- NULL until enriched by BFS / API
  canonical_full_name TEXT NOT NULL,
  name_key            TEXT NOT NULL UNIQUE,      -- lower(canonical_full_name)
  seed_class          TEXT NOT NULL CHECK (seed_class IN ('seed','discovered_dependency','discovered_bfs','reference_only')),
  source_input        TEXT NOT NULL,             -- registry file or phase that created the row
  created_utc         TEXT NOT NULL,
  -- name-only placeholder merged into a github_id row stays here (FK target of
  -- repo_merges) but is excluded from every universe/coverage denominator.
  merged_into         TEXT REFERENCES repos(repo_key),
  CHECK (merged_into IS NULL OR merged_into <> repo_key)
);

-- Every observed spelling/rename maps to exactly one repo.
CREATE TABLE IF NOT EXISTS repo_names (
  name_key  TEXT PRIMARY KEY,                    -- lower(full_name)
  repo_key  TEXT NOT NULL REFERENCES repos(repo_key),
  kind      TEXT NOT NULL CHECK (kind IN ('canonical','alias','rename','case_variant')),
  source    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS repo_merges (
  merge_id      TEXT PRIMARY KEY,
  from_repo_key TEXT NOT NULL REFERENCES repos(repo_key),
  into_repo_key TEXT NOT NULL REFERENCES repos(repo_key),
  matched_on    TEXT NOT NULL CHECK (matched_on IN ('github_id','full_name')),
  evidence      TEXT NOT NULL,
  run_id        TEXT NOT NULL REFERENCES runs(run_id),
  UNIQUE (from_repo_key, into_repo_key)
);

CREATE TABLE IF NOT EXISTS repo_roles (
  repo_key TEXT NOT NULL REFERENCES repos(repo_key),
  role     TEXT NOT NULL,
  PRIMARY KEY (repo_key, role)
);

CREATE TABLE IF NOT EXISTS repo_upstream (
  repo_key     TEXT PRIMARY KEY REFERENCES repos(repo_key),
  upstream_key TEXT NOT NULL REFERENCES repos(repo_key),
  CHECK (repo_key <> upstream_key OR 1 = 1)
);

-- Pin freeze: upstream head is taken from this table on every resume; new fork
-- heads are appended to observations with their own date.
CREATE TABLE IF NOT EXISTS upstream_pins (
  repo_key      TEXT PRIMARY KEY REFERENCES repos(repo_key),
  sha           TEXT NOT NULL CHECK (length(sha) = 40),
  captured_utc  TEXT NOT NULL,
  source        TEXT NOT NULL,
  locator       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pins (
  pin_id  TEXT PRIMARY KEY,
  repo_key TEXT NOT NULL REFERENCES repos(repo_key),
  sha     TEXT NOT NULL CHECK (length(sha) = 40),
  role    TEXT NOT NULL,
  source  TEXT NOT NULL,
  locator TEXT NOT NULL,
  UNIQUE (repo_key, sha, role, source, locator)
);

CREATE TABLE IF NOT EXISTS observations (
  observation_id TEXT PRIMARY KEY,
  run_id         TEXT NOT NULL REFERENCES runs(run_id),
  repo_key       TEXT REFERENCES repos(repo_key),
  kind           TEXT NOT NULL CHECK (kind IN ('fork_head','upstream_head','fork_meta','accessibility','fork_count')),
  value          TEXT NOT NULL,
  observed_utc   TEXT NOT NULL,
  source         TEXT NOT NULL,
  raw_id         TEXT REFERENCES raw_responses(raw_id),
  UNIQUE (run_id, repo_key, kind, value, observed_utc)
);

CREATE TABLE IF NOT EXISTS repo_accessibility (
  access_id   TEXT PRIMARY KEY,
  run_id      TEXT NOT NULL REFERENCES runs(run_id),
  repo_key    TEXT REFERENCES repos(repo_key),
  name_key    TEXT NOT NULL,
  observed_utc TEXT NOT NULL,
  status      TEXT NOT NULL CHECK (status IN ('accessible','not_found','not_accessible','rate_limited','error')),
  http_status INTEGER,
  detail      TEXT,
  raw_id      TEXT REFERENCES raw_responses(raw_id),
  UNIQUE (run_id, name_key, observed_utc)
);

-- Every fork row returned by the API for an upstream (deduplicated across
-- pages/runs by fork_identity; never dropped, including name-only forks).
CREATE TABLE IF NOT EXISTS fork_listing_entries (
  entry_id       INTEGER PRIMARY KEY AUTOINCREMENT,
  campaign_id    TEXT NOT NULL REFERENCES campaigns(campaign_id),
  upstream_key   TEXT NOT NULL REFERENCES repos(repo_key),
  fork_key       TEXT REFERENCES repos(repo_key),
  fork_full_name TEXT NOT NULL,
  fork_github_id INTEGER,
  fork_identity  TEXT NOT NULL,                  -- 'gh:<id>' or 'name:<lower>'
  page           INTEGER NOT NULL CHECK (page >= 1),
  position       INTEGER NOT NULL CHECK (position >= 0),
  collected_utc  TEXT NOT NULL,
  raw_id         TEXT REFERENCES raw_responses(raw_id),
  UNIQUE (campaign_id, upstream_key, fork_identity)
);

-- Required fork inventory: full list per upstream, no cap. status != complete
-- means the upstream's forks are not fully enumerated (counted separately, never
-- subtracted from the universe).
CREATE TABLE IF NOT EXISTS fork_inventory (
  inventory_id          TEXT PRIMARY KEY,
  campaign_id           TEXT NOT NULL REFERENCES campaigns(campaign_id),
  upstream_key          TEXT NOT NULL REFERENCES repos(repo_key),
  declared_forks_count  INTEGER,
  forks_listed          INTEGER NOT NULL DEFAULT 0,
  pages_fetched         INTEGER NOT NULL DEFAULT 0,
  listing_status        TEXT NOT NULL CHECK (listing_status IN ('complete','truncated','inaccessible','pending')),
  checked_utc           TEXT NOT NULL,
  UNIQUE (campaign_id, upstream_key)
);

-- ---------------------------------------------------------------------------
-- Single provenance ledger (one subject: many provenance occurrences)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS occurrences (
  occurrence_id TEXT PRIMARY KEY,                -- sha256(subject_kind|subject_key|role|source|locator)
  subject_kind  TEXT NOT NULL CHECK (subject_kind IN ('repo','mechanism','change_family','decision','paper','search_query')),
  subject_key   TEXT NOT NULL,
  role          TEXT NOT NULL,
  source        TEXT NOT NULL,                   -- path relative to /tmp/pq-full-audit
  locator       TEXT NOT NULL,                   -- line / key / index
  source_sha256 TEXT NOT NULL,
  run_id        TEXT REFERENCES runs(run_id),
  UNIQUE (subject_kind, subject_key, role, source, locator)
);

-- ---------------------------------------------------------------------------
-- Known mechanisms, old identifiers, change families, decisions, papers, queries
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS mechanisms (
  mechanism_key TEXT PRIMARY KEY,                -- 'mk:' + sha256(normalized title)[:16]
  title         TEXT NOT NULL,
  title_norm    TEXT NOT NULL UNIQUE,            -- only identical normalized titles merge
  origin_set    TEXT NOT NULL                   -- 'core-8' | 'matrix-49'
);

CREATE TABLE IF NOT EXISTS mechanism_legacy_ids (
  legacy_id     TEXT PRIMARY KEY,                -- ECO-01..ECO-08, S2-01..S2-15, S3-01..S3-34
  mechanism_key TEXT NOT NULL REFERENCES mechanisms(mechanism_key),
  origin_set    TEXT NOT NULL
);

-- Alternative implementations/extensions are separate mechanism rows; if a later
-- review links them to a canonical mechanism it is an explicit edge, never a merge
-- by title/purpose similarity.
CREATE TABLE IF NOT EXISTS mechanism_variants (
  variant_id   TEXT PRIMARY KEY,
  from_key     TEXT NOT NULL REFERENCES mechanisms(mechanism_key),
  to_key       TEXT REFERENCES mechanisms(mechanism_key),
  relation     TEXT NOT NULL CHECK (relation IN ('alternative_implementation','extension','supersedes')),
  rationale    TEXT NOT NULL,
  source       TEXT NOT NULL,
  locator      TEXT NOT NULL,
  UNIQUE (from_key, to_key, relation, source, locator)
);

CREATE TABLE IF NOT EXISTS change_families (
  family_id   TEXT PRIMARY KEY,                  -- F1..F10
  title       TEXT NOT NULL,
  title_norm  TEXT NOT NULL UNIQUE,
  status      TEXT NOT NULL DEFAULT 'canonical'
);

CREATE TABLE IF NOT EXISTS decisions (
  decision_id TEXT PRIMARY KEY,                  -- AD-01..AD-13
  title       TEXT NOT NULL,
  title_norm  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS papers (
  paper_id   TEXT PRIMARY KEY,                   -- paper:A5:arXiv2606.26933
  arxiv_id   TEXT UNIQUE,
  title      TEXT NOT NULL,
  stage3_key TEXT UNIQUE,
  verdict    TEXT
);

CREATE TABLE IF NOT EXISTS search_queries (
  query_id           TEXT PRIMARY KEY,
  query              TEXT NOT NULL UNIQUE,
  total_count        INTEGER,
  items_returned     INTEGER,
  http_status        INTEGER,
  page_capped_at_10  INTEGER NOT NULL CHECK (page_capped_at_10 IN (0,1))
);

-- ---------------------------------------------------------------------------
-- Commit / patch / file / dependency ledger (P3, P4)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS commits (
  commit_key    TEXT PRIMARY KEY,                -- repo_key || '@' || sha
  repo_key      TEXT NOT NULL REFERENCES repos(repo_key),
  sha           TEXT NOT NULL CHECK (length(sha) = 40),
  parents_count INTEGER NOT NULL CHECK (parents_count >= 0),
  is_merge      INTEGER NOT NULL CHECK (is_merge IN (0,1)),
  authored_utc  TEXT,
  subject       TEXT,
  run_id        TEXT NOT NULL REFERENCES runs(run_id),
  raw_id        TEXT REFERENCES raw_responses(raw_id),
  UNIQUE (repo_key, sha)
);

-- One diff unit. Non-merge: one 'single_parent' or 'root' unit. Merge: three
-- separate units -- 'first_parent', 'against_parent' for each parent, 'combined'
-- (--cc); conflict-resolution hunks are recorded in conflict_hunks.
CREATE TABLE IF NOT EXISTS patches (
  patch_key   TEXT PRIMARY KEY,                  -- commit_key || '|' || diff_kind || '|' || COALESCE(parent_sha,'')
  patch_id    TEXT,                              -- git patch-id --stable, NULL when not stable/empty
  patch_class TEXT NOT NULL CHECK (patch_class IN ('normal','root','merge_first_parent','merge_against_parent','merge_combined')),
  commit_key  TEXT NOT NULL REFERENCES commits(commit_key),
  diff_kind   TEXT NOT NULL CHECK (diff_kind IN ('single_parent','root','first_parent','against_parent','combined')),
  parent_sha  TEXT,
  patch_id_stable INTEGER NOT NULL CHECK (patch_id_stable IN (0,1)),
  diff_sha256 TEXT NOT NULL,
  hunk_count  INTEGER NOT NULL CHECK (hunk_count >= 0),
  UNIQUE (commit_key, diff_kind, parent_sha)
);

-- Canonical patch identity used for "review once": a stable patch-id shared by
-- several forks is one group; otherwise the patch_key itself is the group.
CREATE TABLE IF NOT EXISTS patch_groups (
  patch_group_id TEXT PRIMARY KEY,               -- 'pid:'||patch_id or 'key:'||patch_key
  basis          TEXT NOT NULL CHECK (basis IN ('patch_id_stable','diff_only')),
  created_utc    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS patch_group_members (
  patch_key      TEXT PRIMARY KEY REFERENCES patches(patch_key),
  patch_group_id TEXT NOT NULL REFERENCES patch_groups(patch_group_id)
);

CREATE TABLE IF NOT EXISTS conflict_hunks (
  hunk_id    TEXT PRIMARY KEY,                   -- sha256(commit_key|file_path|hunk_sha256)
  commit_key TEXT NOT NULL REFERENCES commits(commit_key),
  file_path  TEXT NOT NULL,
  hunk_sha256 TEXT NOT NULL,
  parents    TEXT NOT NULL,                      -- JSON array of parent SHAs
  resolution TEXT NOT NULL,                      -- combined-diff (--cc) hunk text
  UNIQUE (commit_key, file_path, hunk_sha256)
);

CREATE TABLE IF NOT EXISTS not_read_reasons (
  reason_code  TEXT PRIMARY KEY,
  policy       TEXT NOT NULL CHECK (policy IN ('allowed','disallowed')),
  description  TEXT NOT NULL
);

INSERT OR IGNORE INTO not_read_reasons(reason_code, policy, description) VALUES
  ('generated_only',              'allowed',    'all changed files are generated'),
  ('vendor_only',                 'allowed',    'all changed files are vendored third-party code'),
  ('binary_only',                 'allowed',    'all changed files are binary'),
  ('lockfile_only',               'allowed',    'only dependency lockfiles changed'),
  ('minified_only',               'allowed',    'all changed files are minified bundles'),
  ('docs_only',                   'allowed',    'only documentation changed'),
  ('fixtures_only',               'allowed',    'only test fixtures changed'),
  ('empty_diff',                  'allowed',    'diff is empty'),
  ('dependency_bump_non_crypto',  'allowed',    'dependency bump with no crypto dependency and no source change'),
  ('upstream_unreachable',        'disallowed', 'upstream not reachable at review time'),
  ('rate_limited',                'disallowed', 'API rate limit reached'),
  ('timeout',                     'disallowed', 'fetch/diff timed out'),
  ('parse_error',                 'disallowed', 'diff could not be parsed'),
  ('tool_error',                  'disallowed', 'git/tool error'),
  ('unknown',                     'disallowed', 'reason not classified');

CREATE TABLE IF NOT EXISTS patch_reviews (
  patch_key     TEXT PRIMARY KEY REFERENCES patches(patch_key),
  status        TEXT NOT NULL CHECK (status IN ('reviewed','not_read')),
  reason_code   TEXT REFERENCES not_read_reasons(reason_code),
  reviewed_run_id TEXT NOT NULL REFERENCES runs(run_id),
  reviewed_utc  TEXT NOT NULL,
  reviewer      TEXT NOT NULL,
  CHECK ((status = 'reviewed' AND reason_code IS NULL)
      OR (status = 'not_read' AND reason_code IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS commit_reviews (
  commit_key      TEXT PRIMARY KEY REFERENCES commits(commit_key),
  status          TEXT NOT NULL CHECK (status IN ('reviewed','not_read','pending')),
  reason_code     TEXT REFERENCES not_read_reasons(reason_code),
  reviewed_run_id TEXT REFERENCES runs(run_id),
  reviewed_utc    TEXT,
  CHECK (status <> 'not_read' OR reason_code IS NOT NULL)
);

-- File ledger: every changed file stays here, classified; unreadable categories
-- are recorded as not_read with a reason, never dropped.
CREATE TABLE IF NOT EXISTS file_changes (
  change_id      INTEGER PRIMARY KEY AUTOINCREMENT,
  commit_key     TEXT NOT NULL REFERENCES commits(commit_key),
  path           TEXT NOT NULL,
  old_path       TEXT,
  change_kind    TEXT NOT NULL CHECK (change_kind IN ('A','M','D','R','T','C')),
  blob_sha       TEXT,
  size_bytes     INTEGER,
  file_class     TEXT NOT NULL CHECK (file_class IN ('source','generated','vendor','binary','lockfile','minified','docs','fixtures','other')),
  read_status    TEXT NOT NULL DEFAULT 'pending' CHECK (read_status IN ('pending','read','not_read')),
  not_read_reason TEXT REFERENCES not_read_reasons(reason_code),
  read_run_id    TEXT REFERENCES runs(run_id),
  UNIQUE (commit_key, path, change_kind),
  CHECK (read_status <> 'not_read' OR not_read_reason IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS dependency_changes (
  dep_change_id  INTEGER PRIMARY KEY AUTOINCREMENT,
  commit_key     TEXT NOT NULL REFERENCES commits(commit_key),
  manifest_path  TEXT NOT NULL,
  ecosystem      TEXT NOT NULL,
  dep_name       TEXT NOT NULL,
  old_version    TEXT,
  new_version    TEXT,
  change_kind    TEXT NOT NULL CHECK (change_kind IN ('add','bump','remove','lock_only','vendored')),
  bump_subclass  TEXT NOT NULL CHECK (bump_subclass IN ('manifest','lockfile','vendored','n_a')),
  is_crypto      INTEGER NOT NULL CHECK (is_crypto IN (0,1)),
  must_read      INTEGER NOT NULL CHECK (must_read IN (0,1)),
  crypto_evidence TEXT,
  UNIQUE (commit_key, manifest_path, dep_name, change_kind),
  CHECK (NOT (must_read = 0 AND is_crypto = 1))
);

CREATE TABLE IF NOT EXISTS mechanism_instances (
  instance_id   TEXT PRIMARY KEY,
  mechanism_key TEXT NOT NULL REFERENCES mechanisms(mechanism_key),
  repo_key      TEXT NOT NULL REFERENCES repos(repo_key),
  commit_key    TEXT NOT NULL REFERENCES commits(commit_key),
  path          TEXT NOT NULL,
  location      TEXT NOT NULL,
  evidence      TEXT NOT NULL,
  run_id        TEXT NOT NULL REFERENCES runs(run_id),
  UNIQUE (mechanism_key, repo_key, commit_key, path, location)
);

-- Append-only tables: observations and raw responses are never updated/deleted.
CREATE TRIGGER IF NOT EXISTS trg_observations_no_update
BEFORE UPDATE ON observations
BEGIN SELECT RAISE(ABORT, 'observations is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_observations_no_delete
BEFORE DELETE ON observations
BEGIN SELECT RAISE(ABORT, 'observations is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_raw_responses_no_update
BEFORE UPDATE ON raw_responses
BEGIN SELECT RAISE(ABORT, 'raw_responses is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_raw_responses_no_delete
BEFORE DELETE ON raw_responses
BEGIN SELECT RAISE(ABORT, 'raw_responses is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_repo_accessibility_no_update
BEFORE UPDATE ON repo_accessibility
BEGIN SELECT RAISE(ABORT, 'repo_accessibility is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_repo_accessibility_no_delete
BEFORE DELETE ON repo_accessibility
BEGIN SELECT RAISE(ABORT, 'repo_accessibility is append-only'); END;

CREATE TRIGGER IF NOT EXISTS trg_input_manifest_no_update
BEFORE UPDATE ON input_manifest
BEGIN SELECT RAISE(ABORT, 'input_manifest is frozen'); END;

CREATE TRIGGER IF NOT EXISTS trg_input_manifest_no_delete
BEFORE DELETE ON input_manifest
BEGIN SELECT RAISE(ABORT, 'input_manifest is frozen'); END;

-- ---------------------------------------------------------------------------
-- Views: latest state, eligibility and coverage formulas
-- ---------------------------------------------------------------------------

CREATE VIEW IF NOT EXISTS v_repo_accessibility_latest AS
SELECT a.name_key, a.repo_key, a.status, a.http_status, a.observed_utc, a.run_id, a.detail
FROM (
  SELECT ra.*, ROW_NUMBER() OVER (
    PARTITION BY COALESCE(ra.repo_key, 'name:' || ra.name_key)
    ORDER BY ra.observed_utc DESC, ra.run_id DESC, ra.access_id DESC
  ) AS rn
  FROM repo_accessibility ra
) a
WHERE a.rn = 1;

-- A fork head observation is never overwritten: this view gives the newest one.
CREATE VIEW IF NOT EXISTS v_fork_head_latest AS
SELECT o.repo_key, o.value AS sha, o.observed_utc, o.run_id, o.source
FROM (
  SELECT ob.*, ROW_NUMBER() OVER (
    PARTITION BY ob.repo_key ORDER BY ob.observed_utc DESC, ob.observation_id DESC
  ) AS rn
  FROM observations ob
  WHERE ob.kind = 'fork_head'
) o
WHERE o.rn = 1;

-- Commits eligible for coverage: commits of repos whose latest accessibility is
-- accessible. Inaccessible nodes are reported separately (v_availability), never
-- silently removed from the universe denominators.
CREATE VIEW IF NOT EXISTS v_eligible_commits AS
SELECT c.commit_key, c.repo_key, c.sha, c.is_merge
FROM commits c
JOIN v_repo_accessibility_latest a ON a.repo_key = c.repo_key
WHERE a.status = 'accessible';

-- A commit may be classified not_read only if it has no must-read dependency
-- change and no source/other change outside the allowed classes.
CREATE VIEW IF NOT EXISTS v_commit_not_read_allowed AS
SELECT c.commit_key
FROM commits c
WHERE NOT EXISTS (
        SELECT 1 FROM dependency_changes d
        WHERE d.commit_key = c.commit_key AND d.must_read = 1)
  AND NOT EXISTS (
        SELECT 1 FROM file_changes f
        WHERE f.commit_key = c.commit_key
          AND f.change_kind IN ('A','M','R','T')
          AND f.file_class NOT IN ('generated','vendor','binary','lockfile','minified','docs','fixtures'));

-- Same rule at patch level: a patch is allowed not_read if its commit is.
CREATE VIEW IF NOT EXISTS v_commit_coverage AS
SELECT
  COUNT(*) AS eligible_commits,
  SUM(CASE WHEN cr.status = 'reviewed' THEN 1 ELSE 0 END) AS reviewed_commits,
  SUM(CASE WHEN cr.status = 'not_read' AND nr.policy = 'allowed'
            AND nra.commit_key IS NOT NULL THEN 1 ELSE 0 END) AS allowed_not_read_commits,
  SUM(CASE WHEN cr.status = 'not_read'
            AND NOT (nr.policy = 'allowed' AND nra.commit_key IS NOT NULL)
           THEN 1 ELSE 0 END) AS unclassified_or_disallowed_commits,
  SUM(CASE WHEN cr.status IS NULL OR cr.status = 'pending' THEN 1 ELSE 0 END) AS pending_commits,
  CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE ROUND(1.0 * SUM(CASE WHEN cr.status = 'reviewed'
                                   OR (cr.status = 'not_read' AND nr.policy = 'allowed'
                                       AND nra.commit_key IS NOT NULL)
                                 THEN 1 ELSE 0 END) / COUNT(*), 6)
  END AS commit_review_coverage,
  CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE ROUND(1.0 * SUM(CASE WHEN cr.status = 'reviewed' THEN 1 ELSE 0 END) / COUNT(*), 6)
  END AS commit_review_coverage_strict
FROM v_eligible_commits e
LEFT JOIN commit_reviews cr ON cr.commit_key = e.commit_key
LEFT JOIN not_read_reasons nr ON nr.reason_code = cr.reason_code
LEFT JOIN v_commit_not_read_allowed nra ON nra.commit_key = e.commit_key;

-- Patch-level: one row per canonical patch group (stable patch-id across forks
-- counted once; merge diffs each get their own patch_key and are not merged by
-- patch-id). Occurrence-weighted numbers are separate columns.
CREATE VIEW IF NOT EXISTS v_patch_coverage AS
WITH eligible_patches AS (
  SELECT pg.patch_group_id,
         MIN(p.patch_key) AS representative_patch_key,
         MAX(CASE WHEN p.patch_id_stable = 1 THEN 1 ELSE 0 END) AS has_stable_id
  FROM v_eligible_commits e
  JOIN patches p ON p.commit_key = e.commit_key
  JOIN patch_group_members m ON m.patch_key = p.patch_key
  JOIN patch_groups pg ON pg.patch_group_id = m.patch_group_id
  GROUP BY pg.patch_group_id
),
-- A group is reviewed only if every occurrence is reviewed; it is allowed
-- not_read only if every occurrence is not_read with an allowed reason.
group_state AS (
  SELECT ep.patch_group_id, ep.representative_patch_key,
         COUNT(*) AS occ,
         SUM(CASE WHEN pr.status = 'reviewed' THEN 1 ELSE 0 END) AS n_reviewed,
         SUM(CASE WHEN pr.status = 'not_read' AND nr.policy = 'allowed'
                   AND nra.commit_key IS NOT NULL THEN 1 ELSE 0 END) AS n_allowed
  FROM eligible_patches ep
  JOIN patch_group_members m ON m.patch_group_id = ep.patch_group_id
  JOIN patches p ON p.patch_key = m.patch_key
  LEFT JOIN patch_reviews pr ON pr.patch_key = p.patch_key
  LEFT JOIN not_read_reasons nr ON nr.reason_code = pr.reason_code
  LEFT JOIN v_commit_not_read_allowed nra ON nra.commit_key = p.commit_key
  GROUP BY ep.patch_group_id, ep.representative_patch_key
)
SELECT
  (SELECT COUNT(*) FROM eligible_patches) AS eligible_patch_groups,
  SUM(CASE WHEN gs.n_reviewed = gs.occ THEN 1 ELSE 0 END) AS reviewed_patch_groups,
  SUM(CASE WHEN gs.n_reviewed <> gs.occ AND gs.n_allowed = gs.occ THEN 1 ELSE 0 END) AS allowed_not_read_patch_groups,
  SUM(CASE WHEN gs.n_reviewed <> gs.occ AND gs.n_allowed <> gs.occ THEN 1 ELSE 0 END) AS pending_or_disallowed_patch_groups,
  CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE ROUND(1.0 * SUM(CASE WHEN gs.n_reviewed = gs.occ OR gs.n_allowed = gs.occ
                                 THEN 1 ELSE 0 END) / COUNT(*), 6)
  END AS patch_review_coverage,
  CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE ROUND(1.0 * SUM(CASE WHEN gs.n_reviewed = gs.occ THEN 1 ELSE 0 END) / COUNT(*), 6)
  END AS patch_review_coverage_strict
FROM group_state gs;

-- Occurrence-weighted patch coverage: every (fork, commit, diff) counts, so a
-- patch shared by ten forks weighs ten.
CREATE VIEW IF NOT EXISTS v_patch_occurrence_coverage AS
SELECT
  COUNT(*) AS eligible_patch_occurrences,
  SUM(CASE WHEN pr.status = 'reviewed' THEN 1 ELSE 0 END) AS reviewed_patch_occurrences,
  SUM(CASE WHEN pr.status = 'not_read' AND nr.policy = 'allowed'
            AND nra.commit_key IS NOT NULL THEN 1 ELSE 0 END) AS allowed_not_read_patch_occurrences,
  CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE ROUND(1.0 * SUM(CASE WHEN pr.status = 'reviewed'
                                   OR (pr.status = 'not_read' AND nr.policy = 'allowed'
                                       AND nra.commit_key IS NOT NULL)
                                 THEN 1 ELSE 0 END) / COUNT(*), 6)
  END AS patch_occurrence_review_coverage
FROM v_eligible_commits e
JOIN patches p ON p.commit_key = e.commit_key
LEFT JOIN patch_reviews pr ON pr.patch_key = p.patch_key
LEFT JOIN not_read_reasons nr ON nr.reason_code = pr.reason_code
LEFT JOIN v_commit_not_read_allowed nra ON nra.commit_key = p.commit_key;

-- Availability and 100% gate. "100% of accessible" means every node of the
-- registry universe (seed + BFS-discovered) has latest status accessible, and
-- every accessible repo's fork listing is complete.
CREATE VIEW IF NOT EXISTS v_availability AS
SELECT
  (SELECT COUNT(*) FROM repos WHERE seed_class IN ('seed','discovered_dependency','discovered_bfs')
     AND merged_into IS NULL) AS universe_nodes,
  (SELECT COUNT(*) FROM repos r
     JOIN v_repo_accessibility_latest a ON a.repo_key = r.repo_key
    WHERE r.seed_class IN ('seed','discovered_dependency','discovered_bfs')
      AND r.merged_into IS NULL
      AND a.status = 'accessible') AS accessible_nodes,
  (SELECT COUNT(*) FROM repos r
    WHERE r.seed_class IN ('seed','discovered_dependency','discovered_bfs')
      AND r.merged_into IS NULL
      AND NOT EXISTS (
        SELECT 1 FROM v_repo_accessibility_latest a
        WHERE a.repo_key = r.repo_key AND a.status = 'accessible')) AS inaccessible_or_unobserved_nodes,
  (SELECT COUNT(*) FROM fork_inventory
    WHERE listing_status <> 'complete') AS incomplete_fork_inventories,
  (SELECT COUNT(*) FROM fork_inventory
    WHERE listing_status <> 'complete' AND declared_forks_count IS NULL) AS incomplete_upstreams_unknown_count,
  (SELECT COALESCE(SUM(declared_forks_count - forks_listed), 0)
     FROM fork_inventory
    WHERE listing_status <> 'complete' AND declared_forks_count IS NOT NULL) AS possibly_unenumerated_forks,
  CASE WHEN (SELECT COUNT(*) FROM repos
              WHERE seed_class IN ('seed','discovered_dependency','discovered_bfs')
                AND merged_into IS NULL) > 0
        AND NOT EXISTS (
          SELECT 1 FROM repos r
          WHERE r.seed_class IN ('seed','discovered_dependency','discovered_bfs')
            AND r.merged_into IS NULL
            AND NOT EXISTS (
              SELECT 1 FROM v_repo_accessibility_latest a
              WHERE a.repo_key = r.repo_key AND a.status = 'accessible'))
        AND NOT EXISTS (SELECT 1 FROM fork_inventory WHERE listing_status <> 'complete')
       THEN 1 ELSE 0 END AS all_accessible_nodes_complete
;

-- Per-upstream breakdown of both coverage metrics.
CREATE VIEW IF NOT EXISTS v_coverage_by_upstream AS
SELECT
  COALESCE(u.upstream_key, '(none)') AS upstream_key,
  COUNT(*) AS accessible_commits,
  SUM(CASE WHEN cr.status = 'reviewed' THEN 1 ELSE 0 END) AS reviewed_commits,
  SUM(CASE WHEN cr.status = 'not_read' AND nr.policy = 'allowed'
            AND nra.commit_key IS NOT NULL THEN 1 ELSE 0 END) AS allowed_not_read_commits,
  ROUND(CASE WHEN COUNT(*) = 0 THEN 0.0
       ELSE 1.0 * SUM(CASE WHEN cr.status = 'reviewed'
                             OR (cr.status = 'not_read' AND nr.policy = 'allowed'
                                 AND nra.commit_key IS NOT NULL)
                           THEN 1 ELSE 0 END) / COUNT(*)
  END, 6) AS commit_review_coverage
FROM v_eligible_commits e
LEFT JOIN repo_upstream u ON u.repo_key = e.repo_key
LEFT JOIN commit_reviews cr ON cr.commit_key = e.commit_key
LEFT JOIN not_read_reasons nr ON nr.reason_code = cr.reason_code
LEFT JOIN v_commit_not_read_allowed nra ON nra.commit_key = e.commit_key
GROUP BY COALESCE(u.upstream_key, '(none)');

-- Row counts recorded by the runner; the reconciliation check compares
-- after_batch - before_batch with the expected number of inserted rows.
CREATE VIEW IF NOT EXISTS v_table_counter_deltas AS
SELECT b.campaign_id, b.run_id, b.phase, b.batch_no, b.table_name,
       b.row_count AS before_count,
       a.row_count AS after_count,
       a.row_count - b.row_count AS delta
FROM table_counters b
JOIN table_counters a
  ON a.campaign_id = b.campaign_id
 AND a.run_id = b.run_id
 AND a.phase = b.phase
 AND a.batch_no = b.batch_no
 AND a.table_name = b.table_name
 AND a.label = 'after_batch'
WHERE b.label = 'before_batch';
