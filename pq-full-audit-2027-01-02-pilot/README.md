# pq-full-audit 2027-01-02 — pilot-v2 handover (archives)

- `p0-v2-PASS-2792dbd.tar.gz` — P0 prototype frozen at PASS. Contents: `migrate.py`, `p0v2/*.py` (12), `schema/` (3), `tests/` (9) = 26 files.
  Tree hash (sorted `sha256sum` of the 26 files): `2792dbd5428f0bcca7e120edaf4dee66d09cc237f30fefbc26d1b7250e089f73`.
  Per-file hashes: `P0_V2_SHA256SUMS.txt`. Excludes `work/` (scratch DB copies) and `__pycache__`.
- `campaign-sources-v1.tar.gz` — campaign v1 sources: `campaign.py` (live runner as of 2027-01-01 20:57 UTC),
  `SCHEMA.sql` (schema v1), `preflight.py` + `preflight/fixture.json` (validated test harness, PASS 103/103),
  registry builder/loader scripts, plans/reports (PLAN, ARCHITECTURE_SPEC_V3, P0_REMEDIATION_PLAN, CONTRACT_RISKS,
  REMAINING_LIMITATIONS, PREFLIGHT_REPORT), `inputs/contract/` (W-1..W-4 diffs and worktree snapshot).
  Excludes: DB files, `raw/`, logs, seed registry data, GitHub tokens and other secrets (scanned: 0 hits).
- `SHA256SUMS.txt` — SHA-256 of both archives.
