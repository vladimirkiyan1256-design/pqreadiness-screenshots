#!/usr/bin/env python3
"""Offline preflight of the fork-campaign SQLite pipeline (P0/P1/P2/P3/P6 subset).

Runs entirely under /tmp/pq-full-audit/. The repository is never opened or modified.

Scenario (synthetic 14-node universe + 1 merged name-only alias):
  run1 (initial): P1 BFS discovery, then P2 crashes at batch 1 after 1 item (exit 137).
  run2 (refresh): P1_refresh (accessibility transitions, rename, new fork), P2 completes,
                  P3 crashes at batch 1 after 1 item (exit 137).
  run3 (resume):  P3 completes, P6 reviews all 17 commits (exit 0).

Checks: WAL durability after each crash, integrity, no duplicate/lost batch items,
batch_log vs v_table_counter_deltas reconciliation, unlogged-but-committed rows of the
crashed batches, raw-response reuse, pinned-upstream reuse, dedup by GitHub id, rename
handling, coverage formulas against hand-derived expectations, and ~30 negative
uniqueness/CHECK/trigger tests.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time

BASE = "/tmp/pq-full-audit"
WORKDIR = os.path.join(BASE, "preflight")
DB = os.path.join(WORKDIR, "preflight.sqlite3")
SCHEMA = os.path.join(BASE, "SCHEMA.sql")
MANIFEST = os.path.join(BASE, "SHA256_INPUTS_2027-01-01.txt")
WORKTREE_MANIFEST = os.path.join(BASE, "SHA256_WORKTREE_2027-01-01.txt")
FIXTURE = os.path.join(WORKDIR, "fixture.json")
BATCH_LOG = os.path.join(WORKDIR, "batch_log.jsonl")
RAW_REUSE_LOG = os.path.join(WORKDIR, "raw_reuse_log.jsonl")
PIN_REUSE_LOG = os.path.join(WORKDIR, "pin_reuse_log.jsonl")
PIN_CHECKED = set()
REPORT_JSON = os.path.join(BASE, "PREFLIGHT_REPORT.json")
REPORT_MD = os.path.join(BASE, "PREFLIGHT_REPORT.md")
HERE = os.path.abspath(__file__)

CAMPAIGN = "preflight-2027-01-01"
REPO_HEAD = "d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9"
BATCH = 2

TABLES = [
    "campaigns", "runs", "input_manifest", "raw_responses", "checkpoints",
    "batch_items", "repos", "repo_names", "repo_merges", "repo_roles",
    "repo_upstream", "upstream_pins", "pins", "observations",
    "repo_accessibility", "fork_listing_entries", "fork_inventory",
    "occurrences", "mechanisms", "mechanism_legacy_ids", "mechanism_variants",
    "change_families", "decisions", "papers", "search_queries", "commits",
    "patches", "patch_groups", "patch_group_members", "conflict_hunks",
    "not_read_reasons", "patch_reviews", "commit_reviews", "file_changes",
    "dependency_changes", "mechanism_instances",
]


def sha_text(*parts):
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def now_utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def append_log(path, payload):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, sort_keys=True) + "\n")


# ---------------------------------------------------------------------------
# Fixture: synthetic GitHub API
# ---------------------------------------------------------------------------

def F(path, kind, cls, size):
    return {"path": path, "change_kind": kind, "file_class": cls,
            "blob_sha": hashlib.sha256(path.encode()).hexdigest(), "size": size}


def mk_commit(sha, parents, files, deps=None, patch_id=None, stable=1,
              hunks=None, review=None):
    return {"sha": sha, "parents": parents, "files": files, "deps": deps or [],
            "patch_id": patch_id, "patch_id_stable": stable, "hunks": hunks or [],
            "review": review or {"status": "reviewed"},
            "subject": "synthetic " + sha[:8]}


def build_fixture():
    a40, b40 = "a" * 40, "b" * 40
    up1 = [
        mk_commit("1" * 40, [], [F("src/a.py", "A", "source", 120)], patch_id="P-SHARED"),
        mk_commit("2" * 40, ["1" * 40, "0a" * 20], [F("src/b.py", "M", "source", 80)],
                  stable=0,
                  hunks=[{"file_path": "src/b.py",
                          "hunk_sha256": hashlib.sha256(b"conflict-hunk-1").hexdigest(),
                          "parents": ["1" * 40, "0a" * 20],
                          "resolution": "kept both branches' guards"}]),
        mk_commit("3" * 40, ["2" * 40], [F("package-lock.json", "M", "lockfile", 4096)],
                  patch_id="P-UP1-3",
                  deps=[{"manifest_path": "package-lock.json", "ecosystem": "npm",
                         "dep_name": "left-pad", "old_version": "1.3.0",
                         "new_version": "1.3.1", "change_kind": "bump",
                         "bump_subclass": "lockfile", "is_crypto": 0, "must_read": 0}],
                  review={"status": "not_read", "reason": "dependency_bump_non_crypto"}),
        mk_commit("4" * 40, ["3" * 40], [F("pyproject.toml", "M", "source", 512)],
                  patch_id="P-UP1-4",
                  deps=[{"manifest_path": "pyproject.toml", "ecosystem": "pip",
                         "dep_name": "cryptography", "old_version": None,
                         "new_version": "42.0.0", "change_kind": "add",
                         "bump_subclass": "manifest", "is_crypto": 1, "must_read": 1,
                         "crypto_evidence": "crypto dependency added to manifest"}]),
    ]
    f1 = [
        mk_commit("5" * 40, [], [F("src/a.py", "A", "source", 120)], patch_id="P-SHARED"),
        mk_commit("6" * 40, ["5" * 40], [F("src/c.py", "A", "source", 90)],
                  patch_id="P-F1-2"),
    ]
    repos = {
        "org/up1": {
            "id": 100, "canonical": "org/up1",
            "meta": {"run1": {"full_name": "org/up1", "head": a40, "forks_count": 7},
                     "run2": {"full_name": "org/up1", "head": b40, "forks_count": 7}},
            "fork_pages": [[{"full_name": "alice/f1", "id": 101},
                            {"full_name": "bob/f2", "id": 102},
                            {"full_name": "carol/f3", "id": 103},
                            {"full_name": "dave/f4", "id": 104}],
                           [{"full_name": "bob/f2", "id": 102},
                            {"full_name": "alice/f1-new", "id": 101},
                            {"full_name": "eve/x1", "id": 108},
                            {"full_name": "judy/f5", "id": 109}],
                           [{"full_name": "ghost/absent", "id": None}],
                           []],
            "commits": up1,
        },
        "org/up2": {
            "id": 200, "canonical": "org/up2",
            "meta": {"run1": {"full_name": "org/up2", "head": "c" * 40, "forks_count": 2},
                     "run2": {"full_name": "org/up2", "head": "c" * 40, "forks_count": 2}},
            "fork_pages": [[{"full_name": "henry/h1", "id": 201},
                            {"full_name": "iris/h2", "id": 202}], []],
            "commits": [mk_commit("aa" * 20, ["0" * 40],
                                  [F("src/i.py", "A", "source", 64)], patch_id="P-UP2")],
        },
        "org/late": {
            "id": 300, "canonical": "org/late",
            "meta": {"run2": {"full_name": "org/late", "head": "d" * 40, "forks_count": 1}},
            "fork_pages": [[{"full_name": "ivan/i1", "id": 301}], []],
            "commits": [mk_commit("bb" * 20, ["0" * 40],
                                  [F("src/j.py", "A", "source", 48)], patch_id="P-LATE")],
        },
        "org/up1-old": {"alias_of": "org/up1"},
        "alice/f1": {
            "id": 101, "canonical": "alice/f1",
            "meta": {"run1": {"full_name": "alice/f1", "head": "e1" * 20, "forks_count": 0},
                     "run2": {"full_name": "alice/f1", "head": "e2" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": f1,
        },
        "alice/f1-new": {"alias_of": "alice/f1"},
        "bob/f2": {
            "id": 102, "canonical": "bob/f2",
            "meta": {"run1": {"full_name": "bob/f2", "head": "f0" * 20, "forks_count": 0},
                     "run2": {"full_name": "bob/f2-renamed", "head": "f0" * 20,
                              "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("7a" * 20, ["0" * 40],
                                  [F("src/d.py", "A", "source", 70)], patch_id="P-F2")],
        },
        "bob/f2-renamed": {"alias_of": "bob/f2"},
        "carol/f3": {
            "id": 103, "canonical": "carol/f3",
            "meta": {"run1": {"full_name": "carol/f3", "head": "ca" * 20, "forks_count": 0},
                     "run2": {"full_name": "carol/f3", "head": "ca" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("8a" * 20, ["0" * 40],
                                  [F("dist/bundle.js", "A", "generated", 2048)],
                                  patch_id="P-F3",
                                  review={"status": "not_read",
                                          "reason": "generated_only"})],
        },
        "dave/f4": {
            "id": 104, "canonical": "dave/f4",
            "meta": {"run1": {"full_name": "dave/f4", "head": "cb" * 20, "forks_count": 0},
                     "run2": {"full_name": "dave/f4", "head": "cb" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("9a" * 20, ["0" * 40],
                                  [F("README.md", "M", "docs", 256)], patch_id="P-F4",
                                  review={"status": "not_read", "reason": "docs_only"})],
        },
        "eve/x1": {"id": 108, "canonical": "eve/x1", "meta": {}, "fork_pages": [],
                   "commits": []},
        "judy/f5": {
            "id": 109, "canonical": "judy/f5",
            "meta": {"run1": {"full_name": "judy/f5", "head": "dc" * 20, "forks_count": 1},
                     "run2": {"full_name": "judy/f5", "head": "dc" * 20, "forks_count": 1}},
            "fork_pages": [[{"full_name": "ken/g5", "id": 110}], []],
            "commits": [mk_commit("5a" * 20, ["0" * 40],
                                  [F("src/e.py", "A", "source", 88)], patch_id="P-F5")],
        },
        "ken/g5": {
            "id": 110, "canonical": "ken/g5",
            "meta": {"run1": {"full_name": "ken/g5", "head": "ed" * 20, "forks_count": 0},
                     "run2": {"full_name": "ken/g5", "head": "ed" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [
                mk_commit("6a" * 20, ["0" * 40], [F("src/f.py", "A", "source", 52)],
                          patch_id="P-G5-1"),
                mk_commit("6b" * 20, ["6a" * 20], [F("src/g.py", "A", "source", 44)],
                          patch_id="P-G5-2",
                          review={"status": "not_read", "reason": "timeout"}),
            ],
        },
        "henry/h1": {
            "id": 201, "canonical": "henry/h1",
            "meta": {"run1": {"full_name": "henry/h1", "head": "ab" * 20, "forks_count": 0},
                     "run2": {"full_name": "henry/h1", "head": "ab" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("b1" * 20, ["0" * 40],
                                  [F("assets/logo.png", "A", "binary", 4096)],
                                  patch_id="P-H1",
                                  review={"status": "not_read", "reason": "binary_only"})],
        },
        "iris/h2": {
            "id": 202, "canonical": "iris/h2",
            "meta": {"run1": {"full_name": "iris/h2", "head": "ac" * 20, "forks_count": 0},
                     "run2": {"full_name": "iris/h2", "head": "ac" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("b2" * 20, ["0" * 40],
                                  [F("src/h.py", "A", "source", 32)], patch_id="P-H2",
                                  review={"status": "pending"})],
        },
        "ivan/i1": {
            "id": 301, "canonical": "ivan/i1",
            "meta": {"run2": {"full_name": "ivan/i1", "head": "ad" * 20, "forks_count": 0}},
            "fork_pages": [[]],
            "commits": [mk_commit("cc" * 20, ["0" * 40],
                                  [F("src/k.py", "A", "source", 56)], patch_id="P-I1")],
        },
        # "ghost/absent" deliberately absent: every API call 404s.
    }
    return {
        "run_utc": {"run1": "2027-01-01T00:00:00Z",
                    "run2": "2027-01-01T01:00:00Z",
                    "run3": "2027-01-01T02:00:00Z"},
        "seeds": [{"full_name": "org/up1", "github_id": 100},
                  {"full_name": "org/up2", "github_id": 200},
                  {"full_name": "org/late", "github_id": 300},
                  {"full_name": "org/up1-old", "github_id": None}],
        "pin": {"repo_key": "gh:100", "sha": a40,
                "captured_utc": "2026-12-31T00:00:00Z",
                "source": "preflight-fixture", "locator": "seed org/up1 pinned head"},
        "repos": repos,
    }


_FIXTURE_CACHE = None


def fixture():
    global _FIXTURE_CACHE
    if _FIXTURE_CACHE is None:
        with open(FIXTURE, encoding="utf-8") as fh:
            _FIXTURE_CACHE = json.load(fh)
    return _FIXTURE_CACHE


def resolve_base(name):
    repos = fixture()["repos"]
    if name not in repos:
        return None
    entry = repos[name]
    if "alias_of" in entry:
        entry = repos[entry["alias_of"]]
    return entry


def meta_for(base, run_label):
    label = "run2" if run_label == "run3" else run_label
    return base["meta"].get(label)


def api_meta(name, run_label):
    base = resolve_base(name)
    if base is None:
        return 404, {"message": "Not Found"}
    m = meta_for(base, run_label)
    if m is None:
        return 404, {"message": "Not Found"}
    return 200, {"id": base["id"], "full_name": m["full_name"],
                 "default_branch": "main", "forks_count": m["forks_count"],
                 "head_sha": m["head"]}


def api_forks(name, page, run_label):
    base = resolve_base(name)
    if base is None or meta_for(base, run_label) is None:
        return 404, {"message": "Not Found"}
    pages = base["fork_pages"]
    entries = pages[page - 1] if page - 1 < len(pages) else []
    return 200, [{"full_name": e["full_name"], "id": e["id"]} for e in entries]


def api_refs(name, run_label):
    base = resolve_base(name)
    if base is None:
        return 404, {"message": "Not Found"}
    m = meta_for(base, run_label)
    if m is None:
        return 404, {"message": "Not Found"}
    return 200, {"refs": [{"name": "refs/heads/main", "sha": m["head"]}]}


def api_commits(name, run_label):
    base = resolve_base(name)
    if base is None:
        return 404, {"message": "Not Found"}
    m = meta_for(base, run_label)
    if m is None:
        return 404, {"message": "Not Found"}
    return 200, {"commits": [c["sha"] for c in base["commits"]]}


def api_commit(name, sha, run_label):
    base = resolve_base(name)
    if base is None:
        return 404, {"message": "Not Found"}
    m = meta_for(base, run_label)
    if m is None:
        return 404, {"message": "Not Found"}
    for c in base["commits"]:
        if c["sha"] == sha:
            return 200, c
    return 404, {"message": "Not Found"}


# ---------------------------------------------------------------------------
# Worker plumbing
# ---------------------------------------------------------------------------

RUN_ID = None
RUN_UTC = None


class BS:
    """Open-batch state: closed lazily at the first item of the next batch or at
    phase end, so after_batch rows + checkpoint are written exactly once and a
    crash mid-batch leaves the batch without after rows/checkpoint."""

    def __init__(self):
        self.open_no = None
        self.items = []
        self.newly = 0
        self.pending_lines = []


def open_db():
    con = sqlite3.connect(DB, isolation_level=None)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    return con


def write_counters(con, run_id, phase, batch_no, label):
    utc = now_utc()
    for t in TABLES:
        n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        con.execute(
            "INSERT INTO table_counters(campaign_id,run_id,phase,checkpoint_id,batch_no,"
            "label,table_name,row_count,taken_utc) VALUES(?,?,?,NULL,?,?,?,?,?)",
            (CAMPAIGN, run_id, phase, batch_no, label, t, n, utc))


def close_batch_in_txn(con, run_id, phase, bs):
    batch_no = bs.open_no
    done = con.execute(
        "SELECT COUNT(*) FROM batch_items WHERE campaign_id=? AND phase=? AND status='done'",
        (CAMPAIGN, phase)).fetchone()[0]
    con.execute(
        "INSERT INTO checkpoints(checkpoint_id,campaign_id,run_id,phase,batch_no,"
        "last_item_key,items_done,committed_utc) VALUES(?,?,?,?,?,?,?,?)",
        (f"{CAMPAIGN}|{phase}|{batch_no}", CAMPAIGN, run_id, phase, batch_no,
         bs.items[-1], done, now_utc()))
    # counters are taken after the checkpoint row, so rows_added owns it
    write_counters(con, run_id, phase, batch_no, "after_batch")
    before = dict(con.execute(
        "SELECT table_name,row_count FROM table_counters WHERE campaign_id=? AND run_id=?"
        " AND phase=? AND batch_no=? AND label='before_batch'",
        (CAMPAIGN, run_id, phase, batch_no)).fetchall())
    after = dict(con.execute(
        "SELECT table_name,row_count FROM table_counters WHERE campaign_id=? AND run_id=?"
        " AND phase=? AND batch_no=? AND label='after_batch'",
        (CAMPAIGN, run_id, phase, batch_no)).fetchall())
    bs.pending_lines.append({"run_id": run_id, "phase": phase, "batch_no": batch_no,
                             "items": list(bs.items),
                             "rows_added": {t: after[t] - before[t] for t in before}})


def fetch_store(con, run_id, endpoint, status, body):
    doc = canon({"http_status": status, "body": body})
    body_sha = hashlib.sha256(doc.encode("utf-8")).hexdigest()
    row = con.execute(
        "SELECT raw_id FROM raw_responses WHERE campaign_id=? AND endpoint=?"
        " AND request_key=? AND body_sha256=?",
        (CAMPAIGN, endpoint, endpoint, body_sha)).fetchone()
    if row:
        append_log(RAW_REUSE_LOG, {"run_id": run_id, "endpoint": endpoint,
                                   "body_sha256": body_sha, "raw_id": row[0]})
        return row[0]
    raw_id = sha_text(CAMPAIGN, endpoint, endpoint, body_sha)[:32]
    rel = f"preflight/raw/{run_id}/{raw_id}.json"
    path = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    con.execute(
        "INSERT INTO raw_responses(raw_id,campaign_id,run_id,endpoint,request_key,"
        "http_status,body_sha256,storage_path,fetched_utc) VALUES(?,?,?,?,?,?,?,?,?)",
        (raw_id, CAMPAIGN, run_id, endpoint, endpoint, status, body_sha, rel,
         RUN_UTC))
    return raw_id


def insert_observation(con, run_id, rk, kind, value, source, raw_id):
    utc = RUN_UTC
    con.execute(
        "INSERT OR IGNORE INTO observations(observation_id,run_id,repo_key,kind,value,"
        "observed_utc,source,raw_id) VALUES(?,?,?,?,?,?,?,?)",
        (sha_text("obs", run_id, rk or "", kind, value, utc), run_id, rk, kind, value,
         utc, source, raw_id))


def insert_accessibility(con, run_id, rk, name_key, status, http, raw_id, detail=None):
    utc = RUN_UTC
    con.execute(
        "INSERT INTO repo_accessibility(access_id,run_id,repo_key,name_key,observed_utc,"
        "status,http_status,detail,raw_id) VALUES(?,?,?,?,?,?,?,?,?)",
        (sha_text("acc", run_id, name_key, utc), run_id, rk, name_key, utc, status,
         http, detail, raw_id))


def upstream_root(con, rk):
    row = con.execute("SELECT upstream_key FROM repo_upstream WHERE repo_key=?",
                      (rk,)).fetchone()
    return row[0] if row else rk


def upsert_inventory(con, rk, declared, listed, pages, status):
    utc = RUN_UTC
    con.execute(
        "INSERT INTO fork_inventory(inventory_id,campaign_id,upstream_key,"
        "declared_forks_count,forks_listed,pages_fetched,listing_status,checked_utc)"
        " VALUES(?,?,?,?,?,?,?,?)"
        " ON CONFLICT(campaign_id,upstream_key) DO UPDATE SET"
        " declared_forks_count=excluded.declared_forks_count,"
        " forks_listed=excluded.forks_listed,"
        " pages_fetched=excluded.pages_fetched,"
        " listing_status=excluded.listing_status,"
        " checked_utc=excluded.checked_utc",
        (f"inv:{rk}", CAMPAIGN, rk, declared, listed, pages, status, utc))


def ensure_repo(con, run_id, phase, full_name, github_id, requested, parent_rk=None,
                authoritative=True):
    """Identity resolution: by github_id when known, else by lower name.
    Handles: new repo, alias spelling, rename (canonical change), and merge of a
    name-only placeholder into a gh:<id> row. Only /repos metadata is
    authoritative for the canonical full_name; a fork-listing spelling (or an
    alias request that redirects) registers an alias and never renames."""
    utc = RUN_UTC
    nk = full_name.lower()
    req_nk = requested.lower()
    created = False
    if github_id is not None:
        row = con.execute(
            "SELECT repo_key, canonical_full_name, name_key FROM repos WHERE github_id=?",
            (github_id,)).fetchone()
        if row:
            rk = row[0]
            if authoritative and row[1] != full_name and not con.execute(
                    "SELECT 1 FROM repos WHERE name_key=? AND repo_key<>?",
                    (nk, rk)).fetchone():
                # rename of this very repo (old spelling not owned by another repo)
                con.execute(
                    "UPDATE repos SET canonical_full_name=?, name_key=? WHERE repo_key=?",
                    (full_name, nk, rk))
                con.execute("UPDATE repo_names SET kind='rename' WHERE name_key=?"
                            " AND repo_key=?", (row[2], rk))
                con.execute(
                    "INSERT OR IGNORE INTO repo_names(name_key,repo_key,kind,source)"
                    " VALUES(?,?,'canonical',?)", (nk, rk, f"{phase}:{run_id}"))
                insert_observation(con, run_id, rk, "fork_meta", json.dumps(
                    {"renamed_from": row[1], "renamed_to": full_name}),
                    f"{phase}:{run_id}", None)
        else:
            rk = f"gh:{github_id}"
            con.execute(
                "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,"
                "seed_class,source_input,created_utc) VALUES(?,?,?,?,'discovered_bfs',?,?)",
                (rk, github_id, full_name, nk, f"{phase}:{run_id}", utc))
            created = True
    else:
        row = con.execute("SELECT repo_key FROM repo_names WHERE name_key=?",
                          (nk,)).fetchone()
        if row:
            rk = row[0]
        else:
            rk = f"name:{nk}"
            con.execute(
                "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,"
                "seed_class,source_input,created_utc) VALUES(?,NULL,?,?,'discovered_bfs',?,?)",
                (rk, full_name, nk, f"{phase}:{run_id}", utc))
            created = True

    # requested-spelling linkage (alias / placeholder merge)
    req_row = con.execute("SELECT repo_key FROM repos WHERE name_key=?",
                          (req_nk,)).fetchone()
    if req_row and req_row[0] != rk and github_id is not None:
        ph = req_row[0]
        con.execute(
            "INSERT INTO repo_merges(merge_id,from_repo_key,into_repo_key,matched_on,"
            "evidence,run_id) VALUES(?,?,?,?,?,?)",
            (sha_text("merge", ph, rk), ph, rk, "github_id",
             f"API /repos/{requested} returned id {github_id} owned by {rk}", run_id))
        con.execute("UPDATE repos SET merged_into=? WHERE repo_key=?", (rk, ph))
        con.execute("UPDATE repo_names SET repo_key=?, kind='alias' WHERE name_key=?",
                    (rk, req_nk))
    canonical_nk = con.execute(
        "SELECT lower(canonical_full_name) FROM repos WHERE repo_key=?",
        (rk,)).fetchone()[0]
    con.execute(
        "INSERT OR IGNORE INTO repo_names(name_key,repo_key,kind,source)"
        " VALUES(?,?,?,?)",
        (req_nk, rk, "canonical" if req_nk == canonical_nk else "alias",
         f"{phase}:{run_id}"))

    if created:
        con.execute("INSERT OR IGNORE INTO repo_roles(repo_key,role) VALUES(?,?)",
                    (rk, "fork"))
    if parent_rk is None:
        con.execute("INSERT OR IGNORE INTO repo_upstream(repo_key,upstream_key)"
                    " VALUES(?,?)", (rk, rk))
    else:
        con.execute("INSERT OR IGNORE INTO repo_upstream(repo_key,upstream_key)"
                    " VALUES(?,?)", (rk, upstream_root(con, parent_rk)))
    return rk, created


def enumerate_forks(con, run_id, phase, upstream_rk, requested, declared, queue,
                    visited, queued):
    page, pages, saw_empty = 1, 0, False
    while True:
        status, body = api_forks(requested, page, run_id if run_id != "run3" else "run2")
        raw_id = fetch_store(con, run_id, f"/repos/{requested}/forks?page={page}",
                             status, body)
        pages += 1
        entries = body if status == 200 else []
        if not entries:
            saw_empty = True
            break
        for pos, e in enumerate(entries):
            ident = (f"gh:{e['id']}" if e["id"] is not None
                     else f"name:{e['full_name'].lower()}")
            nk_name = e["full_name"].lower()
            # A spelling is probed once per campaign: only a full_name not yet in
            # repo_names is queued, so a refresh run does not re-probe aliases.
            known_before = con.execute(
                "SELECT 1 FROM repo_names WHERE name_key=?", (nk_name,)).fetchone()
            frk, _ = ensure_repo(con, run_id, phase, e["full_name"], e["id"],
                                 e["full_name"], parent_rk=upstream_rk,
                                 authoritative=False)
            con.execute(
                "INSERT OR IGNORE INTO fork_listing_entries(campaign_id,upstream_key,"
                "fork_key,fork_full_name,fork_github_id,fork_identity,page,position,"
                "collected_utc,raw_id) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (CAMPAIGN, upstream_rk, frk, e["full_name"], e["id"], ident, page, pos,
                 RUN_UTC, raw_id))
            if known_before is None and nk_name not in queued:
                queued.add(nk_name)
                queue.append(e["full_name"])
        page += 1
        if page > 100:
            break
    listed = con.execute(
        "SELECT COUNT(DISTINCT fork_identity) FROM fork_listing_entries"
        " WHERE campaign_id=? AND upstream_key=?", (CAMPAIGN, upstream_rk)).fetchone()[0]
    if saw_empty and listed == declared:
        status = "complete"
    else:
        status = "truncated"
        insert_observation(con, run_id, upstream_rk, "fork_count", json.dumps(
            {"declared": declared, "listed": listed}), "preflight-p1", None)
    upsert_inventory(con, upstream_rk, declared, listed, pages, status)


def probe_handler(con, phase, requested, queue, visited, queued):
    run_label = RUN_ID if RUN_ID != "run3" else "run2"
    status, body = api_meta(requested, run_label)
    raw_id = fetch_store(con, RUN_ID, f"/repos/{requested}", status, body)
    if status == 200:
        rk, _ = ensure_repo(con, RUN_ID, phase, body["full_name"], body["id"],
                            requested)
        insert_accessibility(con, RUN_ID, rk, requested.lower(), "accessible", 200,
                             raw_id)
        root = upstream_root(con, rk)
        kind = "upstream_head" if root == rk else "fork_head"
        insert_observation(con, RUN_ID, rk, kind, body["head_sha"],
                           f"{phase}:{RUN_ID}", raw_id)
        if kind == "upstream_head" and (RUN_ID, rk) not in PIN_CHECKED:
            pin = con.execute("SELECT sha FROM upstream_pins WHERE repo_key=?",
                              (rk,)).fetchone()
            if pin:
                PIN_CHECKED.add((RUN_ID, rk))
                append_log(PIN_REUSE_LOG, {
                    "run_id": RUN_ID, "repo": body["full_name"],
                    "base_sha": pin[0], "api_head": body["head_sha"],
                    "matches": pin[0] == body["head_sha"]})
        if rk in visited:
            return
        visited.add(rk)
        enumerate_forks(con, RUN_ID, phase, rk, requested, body["forks_count"],
                        queue, visited, queued)
    else:
        row = con.execute("SELECT repo_key FROM repo_names WHERE name_key=?",
                          (requested.lower(),)).fetchone()
        rk = row[0] if row else None
        insert_accessibility(con, RUN_ID, rk, requested.lower(), "not_found", 404,
                             raw_id, "deleted or private (indistinguishable)")
        if rk:
            upsert_inventory(con, rk, None, 0, 0, "inaccessible")


def p2_handler(con, rk):
    name = con.execute("SELECT canonical_full_name FROM repos WHERE repo_key=?",
                       (rk,)).fetchone()[0]
    run_label = RUN_ID if RUN_ID != "run3" else "run2"
    status, body = api_refs(name, run_label)
    fetch_store(con, RUN_ID, f"/repos/{name}/refs", status, body)


def patch_rows_for(commit_key, c):
    """One row per diff unit; merges produce first_parent + against_parent per
    parent + combined, each its own patch_key, never merged by patch-id."""
    parents = c["parents"]
    if len(parents) > 1:
        rows = [("first_parent", None, "merge_first_parent")]
        rows += [("against_parent", p, "merge_against_parent") for p in parents]
        rows.append(("combined", None, "merge_combined"))
        return [(k, p, cls, None, 0) for (k, p, cls) in rows]
    if not parents:
        return [("root", None, "root", c["patch_id"], c["patch_id_stable"])]
    return [("single_parent", parents[0], "normal", c["patch_id"],
             c["patch_id_stable"])]


def p3_handler(con, rk):
    name = con.execute("SELECT canonical_full_name FROM repos WHERE repo_key=?",
                       (rk,)).fetchone()[0]
    run_label = RUN_ID if RUN_ID != "run3" else "run2"
    _, meta = api_meta(name, run_label)
    fetch_store(con, RUN_ID, f"/repos/{name}", *api_meta(name, run_label))
    lst_status, lst = api_commits(name, run_label)
    lst_raw = fetch_store(con, RUN_ID, f"/repos/{name}/commits", lst_status, lst)
    for sha in lst["commits"]:
        cst, c = api_commit(name, sha, run_label)
        craw = fetch_store(con, RUN_ID, f"/repos/{name}/commits/{sha}", cst, c)
        commit_key = f"{rk}@{sha}"
        con.execute(
            "INSERT INTO commits(commit_key,repo_key,sha,parents_count,is_merge,"
            "authored_utc,subject,run_id,raw_id) VALUES(?,?,?,?,?,?,?,?,?)",
            (commit_key, rk, sha, len(c["parents"]), 1 if len(c["parents"]) > 1 else 0,
             RUN_UTC, c["subject"], RUN_ID, craw))
        for diff_kind, parent_sha, patch_class, patch_id, stable in \
                patch_rows_for(commit_key, c):
            patch_key = f"{commit_key}|{diff_kind}|{parent_sha or ''}"
            diff_sha = hashlib.sha256(canon(
                {"commit": commit_key, "kind": diff_kind, "parent": parent_sha,
                 "files": c["files"]}).encode()).hexdigest()
            con.execute(
                "INSERT INTO patches(patch_key,patch_id,patch_class,commit_key,"
                "diff_kind,parent_sha,patch_id_stable,diff_sha256,hunk_count)"
                " VALUES(?,?,?,?,?,?,?,?,?)",
                (patch_key, patch_id, patch_class, commit_key, diff_kind, parent_sha,
                 stable, diff_sha, len(c["files"])))
            if stable and patch_id:
                gid, basis = "pid:" + patch_id, "patch_id_stable"
            else:
                gid, basis = "key:" + patch_key, "diff_only"
            con.execute("INSERT OR IGNORE INTO patch_groups(patch_group_id,basis,"
                        "created_utc) VALUES(?,?,?)", (gid, basis, RUN_UTC))
            con.execute("INSERT INTO patch_group_members(patch_key,patch_group_id)"
                        " VALUES(?,?)", (patch_key, gid))
        for hk in c["hunks"]:
            con.execute(
                "INSERT INTO conflict_hunks(hunk_id,commit_key,file_path,hunk_sha256,"
                "parents,resolution) VALUES(?,?,?,?,?,?)",
                (hashlib.sha256(
                    f"{commit_key}|{hk['file_path']}|{hk['hunk_sha256']}"
                    .encode()).hexdigest(),
                 commit_key, hk["file_path"], hk["hunk_sha256"],
                 json.dumps(hk["parents"]), hk["resolution"]))
        for f in c["files"]:
            con.execute(
                "INSERT INTO file_changes(commit_key,path,old_path,change_kind,"
                "blob_sha,size_bytes,file_class,read_status) VALUES(?,?,?,?,?,?,?,"
                "'pending')",
                (commit_key, f["path"], None, f["change_kind"], f["blob_sha"],
                 f["size"], f["file_class"]))
        for d in c["deps"]:
            con.execute(
                "INSERT INTO dependency_changes(commit_key,manifest_path,ecosystem,"
                "dep_name,old_version,new_version,change_kind,bump_subclass,is_crypto,"
                "must_read,crypto_evidence) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (commit_key, d["manifest_path"], d["ecosystem"], d["dep_name"],
                 d["old_version"], d["new_version"], d["change_kind"],
                 d["bump_subclass"], d["is_crypto"], d["must_read"],
                 d.get("crypto_evidence")))


def p6_handler(con, commit_key):
    rk, sha = commit_key.rsplit("@", 1)
    gid = con.execute("SELECT github_id FROM repos WHERE repo_key=?", (rk,)).fetchone()[0]
    review = None
    for entry in fixture()["repos"].values():
        if entry.get("id") == gid:
            for c in entry.get("commits", []):
                if c["sha"] == sha:
                    review = c["review"]
    if review is None:
        raise RuntimeError(f"no fixture review for {commit_key}")
    patches = [r[0] for r in con.execute(
        "SELECT patch_key FROM patches WHERE commit_key=?", (commit_key,)).fetchall()]
    status = review["status"]
    if status == "reviewed":
        for pk in patches:
            con.execute("INSERT INTO patch_reviews(patch_key,status,reason_code,"
                        "reviewed_run_id,reviewed_utc,reviewer)"
                        " VALUES(?,'reviewed',NULL,?,?,?)",
                        (pk, RUN_ID, RUN_UTC, "preflight-agent"))
        con.execute("UPDATE file_changes SET read_status='read', read_run_id=?"
                    " WHERE commit_key=?", (RUN_ID, commit_key))
        con.execute("INSERT INTO commit_reviews(commit_key,status,reason_code,"
                    "reviewed_run_id,reviewed_utc) VALUES(?,'reviewed',NULL,?,?)",
                    (commit_key, RUN_ID, RUN_UTC))
    elif status == "not_read":
        reason = review["reason"]
        for pk in patches:
            con.execute("INSERT INTO patch_reviews(patch_key,status,reason_code,"
                        "reviewed_run_id,reviewed_utc,reviewer)"
                        " VALUES(?,'not_read',?,?,?,?)",
                        (pk, reason, RUN_ID, RUN_UTC, "preflight-agent"))
        con.execute("UPDATE file_changes SET read_status='not_read', not_read_reason=?,"
                    " read_run_id=? WHERE commit_key=?", (reason, RUN_ID, commit_key))
        con.execute("INSERT INTO commit_reviews(commit_key,status,reason_code,"
                    "reviewed_run_id,reviewed_utc) VALUES(?,'not_read',?,?,?)",
                    (commit_key, reason, RUN_ID, RUN_UTC))
    else:
        con.execute("INSERT INTO commit_reviews(commit_key,status,reason_code,"
                    "reviewed_run_id,reviewed_utc) VALUES(?,'pending',NULL,NULL,NULL)",
                    (commit_key,))


def item_done(con, phase, item_key):
    return con.execute(
        "SELECT 1 FROM batch_items WHERE campaign_id=? AND phase=? AND item_key=?"
        " AND status='done'", (CAMPAIGN, phase, item_key)).fetchone() is not None


def run_phase(con, run_id, phase, item_seq, crash):
    """item_seq yields (item_key, handler). Batches of BATCH items; lazy close;
    optional crash (phase, batch_no, after_n_new_items) simulating os._exit(137)."""
    crash_phase, crash_batch, crash_after = crash or (None, None, None)
    bs = BS()
    con.execute("BEGIN IMMEDIATE")
    write_counters(con, run_id, phase, 0, "phase_start")
    con.execute("COMMIT")
    idx = 0
    for item_key, handler in item_seq:
        if item_done(con, phase, item_key):
            idx += 1
            continue
        batch_no = idx // BATCH
        con.execute("BEGIN IMMEDIATE")
        try:
            if bs.open_no is not None and bs.open_no != batch_no:
                close_batch_in_txn(con, run_id, phase, bs)
                bs.open_no = None
            if bs.open_no is None:
                write_counters(con, run_id, phase, batch_no, "before_batch")
                bs.open_no = batch_no
                bs.items = []
                bs.newly = 0
            handler(con)
            con.execute(
                "INSERT INTO batch_items(campaign_id,run_id,phase,item_key,batch_no,"
                "status,processed_utc) VALUES(?,?,?,?,?,'done',?)",
                (CAMPAIGN, run_id, phase, item_key, batch_no, now_utc()))
            bs.items.append(item_key)
            bs.newly += 1
            con.execute("COMMIT")
        except BaseException:
            con.execute("ROLLBACK")
            raise
        for line in bs.pending_lines:
            append_log(BATCH_LOG, line)
        bs.pending_lines = []
        sys.stderr.write(f"[{run_id}] {phase} batch {batch_no} item {item_key} done\n")
        sys.stderr.flush()
        if (crash_phase == phase and batch_no == crash_batch
                and bs.newly >= crash_after):
            sys.stderr.write(f"[{run_id}] simulated crash in {phase} batch "
                             f"{batch_no} after {bs.newly} item(s)\n")
            sys.stderr.flush()
            append_log(BATCH_LOG, {"run_id": run_id, "phase": phase,
                                   "batch_no": batch_no, "item_key": item_key,
                                   "crashed": True, "new_items": bs.newly})
            os._exit(137)
        idx += 1
    con.execute("BEGIN IMMEDIATE")
    if bs.open_no is not None:
        close_batch_in_txn(con, run_id, phase, bs)
    write_counters(con, run_id, phase, 0, "phase_end")
    con.execute("COMMIT")
    for line in bs.pending_lines:
        append_log(BATCH_LOG, line)


def worker_flow(args):
    global RUN_ID, RUN_UTC
    run_id = args["run_id"]
    RUN_ID = run_id
    RUN_UTC = fixture()["run_utc"][run_id]
    con = open_db()
    phase = args["phase"]

    def p1_initial_seq():
        queue = [s["full_name"] for s in fixture()["seeds"]]
        queued = {s["full_name"].lower() for s in fixture()["seeds"]}
        visited = set()
        while queue:
            name = queue.pop(0)
            yield (f"P1:{name}",
                   lambda con, n=name, q=queue, v=visited, qd=queued:
                   probe_handler(con, "P1", n, q, v, qd))

    def p1_refresh_seq():
        rows = con.execute("SELECT repo_key, canonical_full_name FROM repos"
                           " WHERE merged_into IS NULL ORDER BY repo_key").fetchall()
        queue = [r[1] for r in rows]
        queued = {r[1].lower() for r in rows}
        visited = set()
        while queue:
            name = queue.pop(0)
            yield (f"P1r:{name}",
                   lambda con, n=name, q=queue, v=visited, qd=queued:
                   probe_handler(con, "P1_refresh", n, q, v, qd))

    def accessible_seq(prefix, handler):
        rows = con.execute(
            "SELECT r.repo_key FROM repos r JOIN v_repo_accessibility_latest a"
            " ON a.repo_key = r.repo_key WHERE a.status='accessible'"
            " AND r.merged_into IS NULL ORDER BY r.repo_key").fetchall()
        for (rk,) in rows:
            yield (f"{prefix}:{rk}", lambda con, k=rk, h=handler: h(con, k))

    def commit_seq():
        rows = con.execute("SELECT commit_key FROM commits ORDER BY commit_key"
                           "").fetchall()
        for (ck,) in rows:
            yield (f"P6:{ck}", lambda con, k=ck: p6_handler(con, k))

    crash = None
    if args.get("crash_phase"):
        crash = (args["crash_phase"], int(args["crash_batch"]),
                 int(args["crash_after"]))
    if phase == "initial":
        run_phase(con, run_id, "P1", p1_initial_seq(), None)
        run_phase(con, run_id, "P2", accessible_seq("P2", p2_handler), crash)
    elif phase == "refresh":
        run_phase(con, run_id, "P1_refresh", p1_refresh_seq(), None)
        run_phase(con, run_id, "P2", accessible_seq("P2", p2_handler), None)
        run_phase(con, run_id, "P3", accessible_seq("P3", p3_handler), crash)
    elif phase == "resume":
        run_phase(con, run_id, "P3", accessible_seq("P3", p3_handler), None)
        run_phase(con, run_id, "P6", commit_seq(), None)
    else:
        raise SystemExit(f"unknown phase {phase}")
    con.close()


# ---------------------------------------------------------------------------
# Main driver
# ---------------------------------------------------------------------------

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    return ok


def run_worker(run_id, phase, resume_of, crash):
    args = ["worker", "--run-id", run_id, "--phase", phase]
    if resume_of:
        args += ["--resume-of", resume_of]
    if crash:
        args += ["--crash-phase", crash[0], "--crash-batch", str(crash[1]),
                 "--crash-after", str(crash[2])]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, HERE] + args, capture_output=True,
                          text=True, env=env)
    with open(os.path.join(WORKDIR, f"worker_{run_id}.out"), "w") as fh:
        fh.write(proc.stdout)
        fh.write(proc.stderr)
    return proc.returncode


def verify_manifest():
    mismatches = []
    n = 0
    for line in open(MANIFEST, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        path = os.path.normpath(os.path.join(BASE, rel))
        if not os.path.exists(path) or sha_file(path) != digest:
            mismatches.append(rel)
        n += 1
    return n, mismatches


def phase_counts(con, run_id, phase, label):
    rows = con.execute(
        "SELECT table_name,row_count FROM table_counters WHERE campaign_id=? AND"
        " run_id=? AND phase=? AND label=? AND batch_no=0",
        (CAMPAIGN, run_id, phase, label)).fetchall()
    return dict(rows)


def logged_deltas(con, run_id=None, phase=None):
    acc = {}
    for line in open(BATCH_LOG, encoding="utf-8"):
        ln = json.loads(line)
        if "rows_added" not in ln:
            continue
        if run_id and ln["run_id"] != run_id:
            continue
        if phase and ln["phase"] != phase:
            continue
        for t, d in ln["rows_added"].items():
            acc[t] = acc.get(t, 0) + d
    return acc


def post_crash(run_id, phase, done_expect, unlogged_expect):
    wal = DB + "-wal"
    check(f"wal_exists_after_crash_{run_id}_{phase}",
          os.path.exists(wal) and os.path.getsize(wal) > 0,
          f"wal size {os.path.getsize(wal) if os.path.exists(wal) else 0}")
    con = open_db()
    check(f"integrity_after_crash_{run_id}_{phase}",
          con.execute("PRAGMA integrity_check").fetchone()[0] == "ok")
    check(f"journal_wal_after_crash_{run_id}_{phase}",
          con.execute("PRAGMA journal_mode").fetchone()[0] == "wal")
    done = dict(con.execute(
        "SELECT phase, COUNT(*) FROM batch_items WHERE status='done' GROUP BY phase"
    ).fetchall())
    for ph, expected in done_expect.items():
        check(f"done_items_{run_id}_{ph}", done.get(ph, 0) == expected,
              f"expected {expected}, got {done.get(ph, 0)}")
    crashed_batch = 1
    n_ck = con.execute(
        "SELECT COUNT(*) FROM checkpoints WHERE run_id=? AND phase=? AND batch_no=?",
        (run_id, phase, crashed_batch)).fetchone()[0]
    check(f"no_checkpoint_for_crashed_batch_{run_id}_{phase}", n_ck == 0,
          f"checkpoints for {phase} batch 1 of {run_id}: {n_ck}")
    con.execute("BEGIN IMMEDIATE")
    write_counters(con, run_id, phase, 0, "phase_end")
    con.execute("COMMIT")
    start = phase_counts(con, run_id, phase, "phase_start")
    end = phase_counts(con, run_id, phase, "phase_end")
    logged = logged_deltas(con, run_id, phase)
    unlogged = {t: end.get(t, 0) - start.get(t, 0) - logged.get(t, 0)
                for t in set(end) | set(start) | set(logged)}
    unlogged = {t: v for t, v in unlogged.items() if v}
    check(f"unlogged_crashed_rows_{run_id}_{phase}", unlogged == unlogged_expect,
          f"expected {unlogged_expect}, got {unlogged}")
    con.close()
    return unlogged


EXPECTED_COUNTS = {
    "campaigns": 1, "runs": 3, "input_manifest": 1037, "raw_responses": 80,
    "checkpoints": 36, "batch_items": 70, "repos": 15, "repo_names": 17,
    "repo_merges": 1, "repo_roles": 15, "repo_upstream": 15, "upstream_pins": 1,
    "pins": 0, "observations": 23, "repo_accessibility": 29,
    "fork_listing_entries": 11, "fork_inventory": 14, "occurrences": 0,
    "mechanisms": 0, "mechanism_legacy_ids": 0, "mechanism_variants": 0,
    "change_families": 0, "decisions": 0, "papers": 0, "search_queries": 0,
    "commits": 17, "patches": 20, "patch_groups": 19, "patch_group_members": 20,
    "conflict_hunks": 1, "not_read_reasons": 15, "patch_reviews": 19,
    "commit_reviews": 17, "file_changes": 17, "dependency_changes": 2,
    "mechanism_instances": 0,
}


def build_db(fixture_doc):
    if os.path.exists(DB):
        os.remove(DB)
    for suffix in ("-wal", "-shm"):
        if os.path.exists(DB + suffix):
            os.remove(DB + suffix)
    con = open_db()
    con.executescript(open(SCHEMA, encoding="utf-8").read())
    manifest_sha = sha_file(MANIFEST)
    con.execute("INSERT INTO campaigns(campaign_id,manifest_sha256,started_utc,note)"
                " VALUES(?,?,?,?)",
                (CAMPAIGN, manifest_sha, now_utc(), "offline preflight"))
    con.execute(
        "INSERT INTO runs(run_id,campaign_id,parent_run_id,phase,resume_of,"
        "started_utc,manifest_path,manifest_sha256,worktree_head,"
        "worktree_status_sha256,worktree_status_entries,worktree_diff_files)"
        " VALUES(?,?,NULL,?,NULL,?,?,?,?,?,31,2)",
        ("run1", CAMPAIGN, "initial", now_utc(), "SHA256_INPUTS_2027-01-01.txt",
         manifest_sha, REPO_HEAD, sha_file(WORKTREE_MANIFEST)))
    for s in fixture_doc["seeds"]:
        nk = s["full_name"].lower()
        rk = f"gh:{s['github_id']}" if s["github_id"] else f"name:{nk}"
        con.execute(
            "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,"
            "seed_class,source_input,created_utc) VALUES(?,?,?,?,'seed',"
            "'preflight-fixture:seed',?)",
            (rk, s["github_id"], s["full_name"], nk, "2027-01-01T00:00:00Z"))
        con.execute("INSERT INTO repo_names(name_key,repo_key,kind,source)"
                    " VALUES(?,?,'canonical','preflight-fixture:seed')", (nk, rk))
        con.execute("INSERT INTO repo_upstream(repo_key,upstream_key) VALUES(?,?)",
                    (rk, rk))
        con.execute("INSERT OR IGNORE INTO repo_roles(repo_key,role) VALUES(?,?)",
                    (rk, "upstream" if s["github_id"] else "seed_alias"))
    pin = fixture_doc["pin"]
    con.execute("INSERT INTO upstream_pins(repo_key,sha,captured_utc,source,locator)"
                " VALUES(?,?,?,?,?)",
                (pin["repo_key"], pin["sha"], pin["captured_utc"], pin["source"],
                 pin["locator"]))
    n_manifest = 0
    for line in open(MANIFEST, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        label = ("ai-audit" if rel.startswith("../ai-audit/")
                 else "stage6" if rel.startswith("../stage6/") else "inputs")
        con.execute("INSERT INTO input_manifest(manifest_sha256,rel_path,file_sha256,"
                    "size_bytes,tree_label) VALUES(?,?,?,?,?)",
                    (manifest_sha, rel, digest, os.path.getsize(
                        os.path.normpath(os.path.join(BASE, rel))), label))
        n_manifest += 1
    con.commit()
    con.close()
    return manifest_sha, n_manifest


def insert_run_row(run_id, resume_of, phase):
    con = open_db()
    con.execute(
        "INSERT INTO runs(run_id,campaign_id,parent_run_id,phase,resume_of,"
        "started_utc,manifest_path,manifest_sha256,worktree_head,"
        "worktree_status_sha256,worktree_status_entries,worktree_diff_files)"
        " VALUES(?,?,NULL,?,?,?,?,?,?,?,31,2)",
        (run_id, CAMPAIGN, phase, resume_of, now_utc(),
         "SHA256_INPUTS_2027-01-01.txt", sha_file(MANIFEST), REPO_HEAD,
         sha_file(WORKTREE_MANIFEST)))
    con.close()


def negative_tests(con):
    utc = "2027-01-01T03:00:00Z"

    def neg(name, fn):
        con.execute("BEGIN IMMEDIATE")
        try:
            fn(con)
            con.execute("ROLLBACK")
            check("neg_" + name, False, "no IntegrityError raised")
        except sqlite3.IntegrityError as e:
            try:
                con.execute("ROLLBACK")
            except sqlite3.OperationalError:
                pass
            check("neg_" + name, True, str(e))
        except Exception as e:  # noqa: BLE001
            try:
                con.execute("ROLLBACK")
            except sqlite3.OperationalError:
                pass
            check("neg_" + name, False, f"unexpected {type(e).__name__}: {e}")

    neg("repos_name_key_unique", lambda c: c.execute(
        "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,seed_class,"
        "source_input,created_utc) VALUES('gh:999',999,'Dup','org/up1','seed','neg',?)",
        (utc,)))
    neg("repos_github_id_unique", lambda c: c.execute(
        "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,seed_class,"
        "source_input,created_utc) VALUES('gh:998',100,'Other','other/name','seed',"
        "'neg',?)", (utc,)))
    neg("repos_seed_class_check", lambda c: c.execute(
        "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,seed_class,"
        "source_input,created_utc) VALUES('gh:997',997,'X','x/y','bogus','neg',?)",
        (utc,)))
    neg("repos_merged_into_self_check", lambda c: c.execute(
        "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,seed_class,"
        "source_input,created_utc,merged_into) VALUES('gh:996',996,'X','x/z','seed',"
        "'neg',?,'gh:996')", (utc,)))
    neg("repo_names_pk", lambda c: c.execute(
        "INSERT INTO repo_names(name_key,repo_key,kind,source)"
        " VALUES('org/up1','gh:200','alias','neg')"))
    neg("repo_names_fk", lambda c: c.execute(
        "INSERT INTO repo_names(name_key,repo_key,kind,source)"
        " VALUES('neg/none','gh:424242','alias','neg')"))

    def occ_dup(c):
        vals = ("repo", "gh:100", "negrole", "neg/source", "L1", "0" * 64, "run3")
        c.execute("INSERT INTO occurrences(occurrence_id,subject_kind,subject_key,"
                  "role,source,locator,source_sha256,run_id)"
                  " VALUES('negocc1',?,?,?,?,?,?,?)", vals)
        c.execute("INSERT INTO occurrences(occurrence_id,subject_kind,subject_key,"
                  "role,source,locator,source_sha256,run_id)"
                  " VALUES('negocc2',?,?,?,?,?,?,?)", vals)
    neg("occurrences_unique_tuple", occ_dup)

    def obs_dup(c):
        r = c.execute("SELECT run_id,repo_key,kind,value,observed_utc FROM observations"
                      " LIMIT 1").fetchone()
        c.execute("INSERT INTO observations(observation_id,run_id,repo_key,kind,value,"
                  "observed_utc,source) VALUES('negobs',?,?,?,?,?,'neg')", r)
    neg("observations_unique_tuple", obs_dup)
    neg("observations_no_update", lambda c: c.execute(
        "UPDATE observations SET value='x' WHERE observation_id=(SELECT observation_id"
        " FROM observations LIMIT 1)"))
    neg("observations_no_delete", lambda c: c.execute(
        "DELETE FROM observations WHERE observation_id=(SELECT observation_id FROM"
        " observations LIMIT 1)"))

    def acc_dup(c):
        r = c.execute("SELECT run_id,name_key,observed_utc FROM repo_accessibility"
                      " LIMIT 1").fetchone()
        c.execute("INSERT INTO repo_accessibility(access_id,run_id,repo_key,name_key,"
                  "observed_utc,status,http_status) VALUES('negacc',?,NULL,?,?,"
                  "'accessible',200)", r)
    neg("repo_accessibility_unique_tuple", acc_dup)

    def raw_dup(c):
        r = c.execute("SELECT campaign_id,endpoint,request_key,body_sha256 FROM"
                      " raw_responses LIMIT 1").fetchone()
        c.execute("INSERT INTO raw_responses(raw_id,campaign_id,run_id,endpoint,"
                  "request_key,http_status,body_sha256,storage_path,fetched_utc)"
                  " VALUES('negraw',?,?,?,?,200,?,'neg/unique/path.json',?)",
                  (r[0], "run3", r[1], r[2], r[3], utc))
    neg("raw_responses_unique_tuple", raw_dup)
    neg("raw_responses_no_update", lambda c: c.execute(
        "UPDATE raw_responses SET http_status=1 WHERE raw_id=(SELECT raw_id FROM"
        " raw_responses LIMIT 1)"))

    neg("batch_items_pk", lambda c: c.execute(
        "INSERT INTO batch_items(campaign_id,run_id,phase,item_key,batch_no,status,"
        "processed_utc) SELECT campaign_id,run_id,phase,item_key,batch_no,status,"
        "processed_utc FROM batch_items LIMIT 1"))
    neg("batch_items_status_check", lambda c: c.execute(
        "INSERT INTO batch_items(campaign_id,run_id,phase,item_key,batch_no,status,"
        "processed_utc) VALUES(?,'run3','P2','neg/key',0,'bogus',?)",
        (CAMPAIGN, utc)))
    neg("checkpoints_unique", lambda c: c.execute(
        "INSERT INTO checkpoints(checkpoint_id,campaign_id,run_id,phase,batch_no,"
        "last_item_key,items_done,committed_utc)"
        " VALUES('neg-ck',?, 'run3','P1',0,'neg',0,?)", (CAMPAIGN, utc)))
    neg("runs_worktree_check", lambda c: c.execute(
        "INSERT INTO runs(run_id,campaign_id,parent_run_id,phase,resume_of,"
        "started_utc,manifest_path,manifest_sha256,worktree_head,"
        "worktree_status_sha256,worktree_status_entries,worktree_diff_files)"
        " VALUES('neg-run',?,NULL,'neg',NULL,?,?,?,?,?,30,2)",
        (CAMPAIGN, utc, "m", "0" * 64, REPO_HEAD, "0" * 64)))
    neg("patches_unique", lambda c: c.execute(
        "INSERT INTO patches(patch_key,patch_id,patch_class,commit_key,diff_kind,"
        "parent_sha,patch_id_stable,diff_sha256,hunk_count)"
        " SELECT 'neg-pk',NULL,patch_class,commit_key,diff_kind,parent_sha,0,'0',0"
        " FROM patches WHERE parent_sha IS NOT NULL LIMIT 1"))
    neg("commits_unique", lambda c: c.execute(
        "INSERT INTO commits(commit_key,repo_key,sha,parents_count,is_merge,subject,"
        "run_id) SELECT 'neg-'||commit_key, repo_key, sha, parents_count, is_merge,"
        " 'neg', 'run3' FROM commits LIMIT 1"))
    neg("patch_reviews_pk", lambda c: c.execute(
        "INSERT INTO patch_reviews(patch_key,status,reviewed_run_id,reviewed_utc,"
        "reviewer) SELECT patch_key,'reviewed','run3',?,'neg' FROM patches LIMIT 1",
        (utc,)))
    c1 = "gh:100@" + "1" * 40
    c3 = "gh:100@" + "3" * 40
    neg("file_changes_unique", lambda c: c.execute(
        "INSERT INTO file_changes(commit_key,path,old_path,change_kind,blob_sha,"
        "size_bytes,file_class,read_status) VALUES(?, 'src/a.py', NULL, 'A', '0', 1,"
        " 'source','read')", (c1,)))
    neg("file_changes_not_read_reason_check", lambda c: c.execute(
        "INSERT INTO file_changes(commit_key,path,old_path,change_kind,blob_sha,"
        "size_bytes,file_class,read_status,not_read_reason)"
        " VALUES(?, 'neg/p.py', NULL, 'A', '0', 1, 'source','not_read',NULL)", (c1,)))
    neg("dependency_changes_unique", lambda c: c.execute(
        "INSERT INTO dependency_changes(commit_key,manifest_path,ecosystem,dep_name,"
        "old_version,new_version,change_kind,bump_subclass,is_crypto,must_read)"
        " VALUES(?, 'package-lock.json','npm','left-pad','1.3.0','1.3.1','bump',"
        "'lockfile',0,0)", (c3,)))
    neg("dependency_changes_must_read_check", lambda c: c.execute(
        "INSERT INTO dependency_changes(commit_key,manifest_path,ecosystem,dep_name,"
        "old_version,new_version,change_kind,bump_subclass,is_crypto,must_read)"
        " VALUES(?, 'm','eco','x',NULL,'1','add','manifest',1,0)", (c1,)))
    neg("fork_listing_entries_unique", lambda c: c.execute(
        "INSERT INTO fork_listing_entries(campaign_id,upstream_key,fork_key,"
        "fork_full_name,fork_github_id,fork_identity,page,position,collected_utc)"
        " VALUES(?, 'gh:100','gh:101','alice/f1',101,'gh:101',9,0,?)", (CAMPAIGN, utc)))
    neg("fork_inventory_unique", lambda c: c.execute(
        "INSERT INTO fork_inventory(inventory_id,campaign_id,upstream_key,"
        "declared_forks_count,forks_listed,pages_fetched,listing_status,checked_utc)"
        " VALUES('neg-inv',?,'gh:100',7,7,4,'complete',?)", (CAMPAIGN, utc)))
    neg("fork_inventory_status_check", lambda c: c.execute(
        "INSERT INTO fork_inventory(inventory_id,campaign_id,upstream_key,"
        "declared_forks_count,forks_listed,pages_fetched,listing_status,checked_utc)"
        " VALUES('neg-inv2',?,'gh:100',7,7,4,'bogus',?)", (CAMPAIGN, utc)))
    neg("conflict_hunks_unique", lambda c: c.execute(
        "INSERT INTO conflict_hunks(hunk_id,commit_key,file_path,hunk_sha256,parents,"
        "resolution) SELECT 'neg-hunk',commit_key,file_path,hunk_sha256,parents,"
        "resolution FROM conflict_hunks LIMIT 1"))
    neg("pins_unique", lambda c: (
        c.execute("INSERT INTO pins(pin_id,repo_key,sha,role,source,locator)"
                  " VALUES('neg-pin1','gh:200','" + "c" * 40 + "','neg','neg','0')"),
        c.execute("INSERT INTO pins(pin_id,repo_key,sha,role,source,locator)"
                  " VALUES('neg-pin2','gh:200','" + "c" * 40 + "','neg','neg','0')")))
    neg("mechanisms_title_norm_unique", lambda c: (
        c.execute("INSERT INTO mechanisms(mechanism_key,title,title_norm,origin_set)"
                  " VALUES('mk:neg1','Same Title','same title','core-8')"),
        c.execute("INSERT INTO mechanisms(mechanism_key,title,title_norm,origin_set)"
                  " VALUES('mk:neg2','same title','same title','core-8')")))
    neg("input_manifest_no_update", lambda c: (
        c.execute("INSERT INTO input_manifest(manifest_sha256,rel_path,file_sha256,"
                  "size_bytes,tree_label) VALUES('neg-manifest','inputs/neg.txt',"
                  "'0',1,'inputs')"),
        c.execute("UPDATE input_manifest SET file_sha256='1' WHERE rel_path="
                  "'inputs/neg.txt'")))
    neg("input_manifest_no_delete", lambda c: (
        c.execute("INSERT INTO input_manifest(manifest_sha256,rel_path,file_sha256,"
                  "size_bytes,tree_label) VALUES('neg-manifest2','inputs/neg2.txt',"
                  "'0',1,'inputs')"),
        c.execute("DELETE FROM input_manifest WHERE rel_path='inputs/neg2.txt'")))


def main_flow():
    t0 = time.time()
    shutil.rmtree(WORKDIR, ignore_errors=True)
    os.makedirs(WORKDIR, exist_ok=True)
    fixture_doc = build_fixture()
    with open(FIXTURE, "w", encoding="utf-8") as fh:
        json.dump(fixture_doc, fh, indent=1, sort_keys=True)

    n_files, mismatches = verify_manifest()
    check("input_manifest_files_verified", n_files == 1037 and not mismatches,
          f"{n_files} files, {len(mismatches)} mismatches")
    manifest_sha, n_rows = build_db(fixture_doc)
    check("input_manifest_rows_loaded", n_rows == 1037, f"{n_rows} rows")
    check("manifest_sha_recorded", manifest_sha == sha_file(MANIFEST), manifest_sha)

    rc1 = run_worker("run1", "initial", None, ("P2", 1, 1))
    check("run1_exit_137_crash", rc1 == 137, f"exit={rc1}")
    unlogged1 = post_crash("run1", "P2", {"P1": 15, "P2": 3},
                           {"raw_responses": 1, "batch_items": 1})

    insert_run_row("run2", "run1", "refresh")
    rc2 = run_worker("run2", "refresh", "run1", ("P3", 1, 1))
    check("run2_exit_137_crash", rc2 == 137, f"exit={rc2}")
    unlogged2 = post_crash("run2", "P3",
                           {"P1_refresh": 14, "P2": 12, "P3": 3},
                           {"raw_responses": 3, "batch_items": 1, "commits": 1,
                            "patches": 1, "patch_groups": 1, "patch_group_members": 1,
                            "file_changes": 1})

    insert_run_row("run3", "run2", "resume")
    rc3 = run_worker("run3", "resume", "run2", None)
    check("run3_exit_0", rc3 == 0, f"exit={rc3}")
    if rc3 != 0:
        finish_report(manifest_sha, t0)
        return

    final_checks(manifest_sha, unlogged1, unlogged2)
    finish_report(manifest_sha, t0)


def final_checks(manifest_sha, unlogged1, unlogged2):
    con = open_db()
    check("final_integrity", con.execute("PRAGMA integrity_check").fetchone()[0]
          == "ok")
    check("final_foreign_key_check",
          con.execute("PRAGMA foreign_key_check").fetchall() == [])
    check("final_journal_wal", con.execute("PRAGMA journal_mode").fetchone()[0]
          == "wal")

    actual = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in TABLES}
    bad = {t: (EXPECTED_COUNTS[t], actual[t]) for t in TABLES
           if EXPECTED_COUNTS[t] != actual[t]}
    check("expected_table_counts", not bad, f"mismatches: {bad}" if bad else
          "all 35 tables match the hand-derived model")

    # coverage formulas
    cc = dict(zip([d[0] for d in con.execute("SELECT * FROM v_commit_coverage"
                                            ).description],
                  con.execute("SELECT * FROM v_commit_coverage").fetchone()))
    check("commit_coverage", cc == {
        "eligible_commits": 17, "reviewed_commits": 11, "allowed_not_read_commits": 4,
        "unclassified_or_disallowed_commits": 1, "pending_commits": 1,
        "commit_review_coverage": 0.882353, "commit_review_coverage_strict": 0.647059},
        str(cc))
    pc = dict(zip([d[0] for d in con.execute("SELECT * FROM v_patch_coverage"
                                            ).description],
                  con.execute("SELECT * FROM v_patch_coverage").fetchone()))
    check("patch_group_coverage", pc == {
        "eligible_patch_groups": 19, "reviewed_patch_groups": 13,
        "allowed_not_read_patch_groups": 4,
        "pending_or_disallowed_patch_groups": 2, "patch_review_coverage": 0.894737,
        "patch_review_coverage_strict": 0.684211}, str(pc))
    oc = dict(zip([d[0] for d in con.execute("SELECT * FROM v_patch_occurrence_coverage"
                                            ).description],
                  con.execute("SELECT * FROM v_patch_occurrence_coverage").fetchone()))
    check("patch_occurrence_coverage", oc == {
        "eligible_patch_occurrences": 20, "reviewed_patch_occurrences": 14,
        "allowed_not_read_patch_occurrences": 4,
        "patch_occurrence_review_coverage": 0.9}, str(oc))
    av = dict(zip([d[0] for d in con.execute("SELECT * FROM v_availability"
                                            ).description],
                  con.execute("SELECT * FROM v_availability").fetchone()))
    check("availability_gate", av == {
        "universe_nodes": 14, "accessible_nodes": 12,
        "inaccessible_or_unobserved_nodes": 2, "incomplete_fork_inventories": 2,
        "incomplete_upstreams_unknown_count": 2, "possibly_unenumerated_forks": 0,
        "all_accessible_nodes_complete": 0}, str(av))
    up_rows = con.execute(
        "SELECT upstream_key, accessible_commits, reviewed_commits,"
        " allowed_not_read_commits, commit_review_coverage FROM"
        " v_coverage_by_upstream ORDER BY upstream_key").fetchall()
    check("coverage_by_upstream", up_rows == [
        ("gh:100", 12, 8, 3, 0.916667), ("gh:200", 3, 1, 1, 0.666667),
        ("gh:300", 2, 2, 0, 1.0)], str(up_rows))
    check("upstream_sum_equals_eligible",
          sum(r[1] for r in up_rows) == cc["eligible_commits"])

    # dedup / rename / merge
    check("github_id_dedup_100",
          con.execute("SELECT COUNT(*) FROM repos WHERE github_id=100").fetchone()[0]
          == 1)
    check("rename_canonical", con.execute(
        "SELECT canonical_full_name FROM repos WHERE repo_key='gh:102'"
        ).fetchone()[0] == "bob/f2-renamed")
    check("rename_alias_row", con.execute(
        "SELECT kind, repo_key FROM repo_names WHERE name_key='bob/f2'"
        ).fetchone() == ("rename", "gh:102"))
    check("placeholder_merged", con.execute(
        "SELECT merged_into FROM repos WHERE repo_key='name:org/up1-old'"
        ).fetchone()[0] == "gh:100")
    mg = con.execute("SELECT from_repo_key, into_repo_key, matched_on FROM repo_merges"
                     ).fetchall()
    check("repo_merges_row", mg == [("name:org/up1-old", "gh:100", "github_id")],
          str(mg))
    check("alias_row_f1_new", con.execute(
        "SELECT repo_key, kind FROM repo_names WHERE name_key='alice/f1-new'"
        ).fetchone() == ("gh:101", "alias"))

    # fork inventory / listing
    check("fork_listing_up1", con.execute(
        "SELECT COUNT(*) FROM fork_listing_entries WHERE upstream_key='gh:100'"
        ).fetchone()[0] == 7)
    check("fork_listing_ghost_identity", con.execute(
        "SELECT COUNT(*) FROM fork_listing_entries WHERE fork_identity="
        "'name:ghost/absent'").fetchone()[0] == 1)
    inv = dict(con.execute("SELECT upstream_key, listing_status || ':' ||"
                           " COALESCE(declared_forks_count,'') || ':' ||"
                           " forks_listed FROM fork_inventory").fetchall())
    check("fork_inventory_states", inv.get("gh:100") == "complete:7:7"
          and inv.get("gh:300") == "complete:1:1"
          and inv.get("gh:108") == "inaccessible::0"
          and inv.get("name:ghost/absent") == "inaccessible::0", str(inv))

    # observations / accessibility transitions
    check("fork_head_latest_f1", con.execute(
        "SELECT sha FROM v_fork_head_latest WHERE repo_key='gh:101'"
        ).fetchone()[0] == "e2" * 20)
    check("fork_head_history_f1", con.execute(
        "SELECT COUNT(*) FROM observations WHERE repo_key='gh:101' AND"
        " kind='fork_head'").fetchone()[0] == 2)
    check("upstream_head_pin_run2", con.execute(
        "SELECT COUNT(*) FROM observations WHERE repo_key='gh:100' AND"
        " kind='upstream_head' AND value='" + "b" * 40 + "'").fetchone()[0] == 1)
    check("late_transition", con.execute(
        "SELECT status FROM v_repo_accessibility_latest WHERE repo_key='gh:300'"
        ).fetchone()[0] == "accessible")
    check("x1_still_not_found", con.execute(
        "SELECT status FROM v_repo_accessibility_latest WHERE repo_key='gh:108'"
        ).fetchone()[0] == "not_found")
    check("rename_observation", con.execute(
        "SELECT COUNT(*) FROM observations WHERE repo_key='gh:102' AND"
        " kind='fork_meta'").fetchone()[0] == 1)

    # pinned upstream reuse
    pin_log = [json.loads(l) for l in open(PIN_REUSE_LOG, encoding="utf-8")]
    check("pin_reuse_entries", len(pin_log) == 2, str(pin_log))
    run2_pin = [p for p in pin_log if p["run_id"] == "run2"]
    check("pin_diverged_run2", run2_pin and run2_pin[0]["matches"] is False
          and run2_pin[0]["base_sha"] == "a" * 40
          and run2_pin[0]["api_head"] == "b" * 40, str(run2_pin))
    check("pin_row_frozen", con.execute(
        "SELECT sha FROM upstream_pins WHERE repo_key='gh:100'"
        ).fetchone()[0] == "a" * 40)

    # raw responses
    raw = lambda ep: con.execute(  # noqa: E731
        "SELECT COUNT(*) FROM raw_responses WHERE endpoint=?", (ep,)).fetchone()[0]
    check("raw_up1_meta_two_bodies", raw("/repos/org/up1") == 2)
    # refs are a P2 (once-per-campaign) item; the run2 head change is seen in the
    # P1_refresh metadata probe and compared with the frozen pin there
    check("raw_up1_refs_single_fetch", raw("/repos/org/up1/refs") == 1)
    check("raw_x1_reused_404", raw("/repos/eve/x1") == 1)
    check("raw_late_refs_only_run2", raw("/repos/org/late/refs") == 1)
    check("raw_f2_renamed_endpoint", raw("/repos/bob/f2-renamed") == 1)
    check("raw_alias_endpoint_f1_new", raw("/repos/alice/f1-new") == 1)
    reuse = [json.loads(l) for l in open(RAW_REUSE_LOG, encoding="utf-8")]
    per_run = {}
    for r in reuse:
        per_run[r["run_id"]] = per_run.get(r["run_id"], 0) + 1
    check("raw_reuse_total", len(reuse) == 35, f"{len(reuse)} entries {per_run}")
    check("raw_reuse_per_run", per_run == {"run2": 26, "run3": 9}, str(per_run))

    # batch bookkeeping reconciliation
    lines = [json.loads(l) for l in open(BATCH_LOG, encoding="utf-8")]
    closed = [l for l in lines if "rows_added" in l]
    markers = [l for l in lines if "crashed" in l]
    deltas = {}
    for run_id, phase, batch_no, table, delta in con.execute(
            "SELECT run_id,phase,batch_no,table_name,delta FROM"
            " v_table_counter_deltas"):
        deltas.setdefault((run_id, phase, batch_no), {})[table] = delta
    mismatch = []
    seen = set()
    for ln in closed:
        key = (ln["run_id"], ln["phase"], ln["batch_no"])
        seen.add(key)
        d = deltas.get(key, {})
        for t, v in ln["rows_added"].items():
            if d.get(t) != v:
                mismatch.append((key, t, v, d.get(t)))
    check("batch_log_matches_counter_deltas", not mismatch, str(mismatch[:5]))
    check("every_delta_batch_logged",
          set(deltas) == seen, f"unlogged delta batches: {set(deltas) - seen}")
    check("crash_markers_present",
          sorted((m["run_id"], m["phase"]) for m in markers)
          == [("run1", "P2"), ("run2", "P3")], str(markers))

    # global row reconciliation: first snapshot + logged + unlogged-crashed = final
    first = phase_counts(con, "run1", "P1", "phase_start")
    total_logged = logged_deltas(con)
    unlogged_total = {}
    for u in (unlogged1, unlogged2):
        for t, v in u.items():
            unlogged_total[t] = unlogged_total.get(t, 0) + v
    bad2 = {}
    for t in TABLES:
        if t == "runs":
            continue  # run rows are inserted by the driver between phases
        expect = first.get(t, 0) + total_logged.get(t, 0) + unlogged_total.get(t, 0)
        if expect != actual[t]:
            bad2[t] = (expect, actual[t])
    check("global_row_reconciliation", not bad2, str(bad2))

    # resume semantics
    per_phase = dict(con.execute(
        "SELECT phase, COUNT(*) FROM batch_items GROUP BY phase").fetchall())
    check("batch_items_per_phase", per_phase == {
        "P1": 15, "P1_refresh": 14, "P2": 12, "P3": 12, "P6": 17}, str(per_phase))
    per_run_phase = {f"{r}:{p}": n for r, p, n in con.execute(
        "SELECT run_id, phase, COUNT(*) FROM batch_items GROUP BY run_id, phase"
    ).fetchall()}
    check("batch_items_per_run_phase", per_run_phase == {
        "run1:P1": 15, "run1:P2": 3, "run2:P1_refresh": 14, "run2:P2": 9,
        "run2:P3": 3, "run3:P3": 9, "run3:P6": 17}, str(per_run_phase))
    check("no_duplicate_batch_items", con.execute(
        "SELECT COUNT(*) FROM (SELECT DISTINCT campaign_id, phase, item_key FROM"
        " batch_items)").fetchone()[0] == actual["batch_items"])
    run_rows = con.execute("SELECT run_id, resume_of, phase FROM runs"
                           " ORDER BY run_id").fetchall()
    check("runs_chain", run_rows == [("run1", None, "initial"),
                                     ("run2", "run1", "refresh"),
                                     ("run3", "run2", "resume")], str(run_rows))
    check("checkpoints_distribution", dict(con.execute(
        "SELECT phase, COUNT(*) FROM checkpoints GROUP BY phase").fetchall()) == {
        "P1": 8, "P1_refresh": 7, "P2": 6, "P3": 6, "P6": 9})

    # review ledger states
    check("file_read_status_counts", dict(con.execute(
        "SELECT read_status, COUNT(*) FROM file_changes GROUP BY read_status"
        ).fetchall()) == {"read": 11, "not_read": 5, "pending": 1})
    check("commit_review_statuses", dict(con.execute(
        "SELECT status, COUNT(*) FROM commit_reviews GROUP BY status"
        ).fetchall()) == {"reviewed": 11, "not_read": 5, "pending": 1})
    check("h2_pending_no_patch_reviews", con.execute(
        "SELECT COUNT(*) FROM patch_reviews pr JOIN patches p ON p.patch_key ="
        " pr.patch_key WHERE p.commit_key='gh:202@" + "b2" * 20 + "'"
        ).fetchone()[0] == 0)
    check("merge_patch_units", con.execute(
        "SELECT COUNT(*) FROM patches WHERE commit_key='gh:100@" + "2" * 40 + "'"
        ).fetchone()[0] == 4)
    check("shared_patch_group", con.execute(
        "SELECT COUNT(*) FROM patch_group_members WHERE patch_group_id='pid:P-SHARED'"
        ).fetchone()[0] == 2)

    negative_tests(con)
    con.close()


def finish_report(manifest_sha, t0):
    failed = [c for c in CHECKS if not c["ok"]]
    db_sha = sha_file(DB)
    doc = {
        "finished_utc": now_utc(),
        "duration_seconds": round(time.time() - t0, 1),
        "manifest_sha256": manifest_sha,
        "preflight_db_sha256": db_sha,
        "checks_total": len(CHECKS),
        "checks_failed": len(failed),
        "verdict": "PASS" if not failed else "FAIL",
        "checks": CHECKS,
        "expected_counts": EXPECTED_COUNTS,
    }
    with open(REPORT_JSON, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1)
    with open(REPORT_MD, "w", encoding="utf-8") as fh:
        fh.write("# Preflight report (offline, synthetic fixture)\n\n")
        fh.write(f"Date: {doc['finished_utc']}  |  Verdict: **{doc['verdict']}**  |  "
                 f"Checks: {doc['checks_total']} total, {doc['checks_failed']} failed"
                 f"  |  Duration: {doc['duration_seconds']}s\n\n")
        fh.write(f"Input manifest SHA-256: `{manifest_sha}`  \n")
        fh.write(f"Preflight DB SHA-256: `{db_sha}`\n\n")
        fh.write("Scenario: run1 P1+P2 (crash batch 1 after 1 item, exit 137) -> "
                 "run2 P1_refresh+P2+P3 (crash batch 1 after 1 item, exit 137) -> "
                 "run3 P3+P6 resume (exit 0).\n\n")
        fh.write("## Checks\n\n")
        fh.write("| Check | Result | Detail |\n|---|---|---|\n")
        for c in CHECKS:
            fh.write(f"| {c['name']} | {'PASS' if c['ok'] else 'FAIL'} | "
                     f"{c['detail'][:180]} |\n")
        fh.write("\n## Hand-derived expected table counts\n\n")
        fh.write("```json\n" + json.dumps(EXPECTED_COUNTS, indent=1, sort_keys=True)
                 + "\n```\n")
    print(f"PREFLIGHT {doc['verdict']}: {doc['checks_total']} checks, "
          f"{doc['checks_failed']} failed, db={db_sha[:16]}…, "
          f"report={REPORT_MD}")
    for c in failed:
        print(f"  FAIL {c['name']}: {c['detail'][:200]}")
    sys.exit(0 if not failed else 1)


def parse_args(argv):
    args = {"cmd": argv[0]}
    i = 1
    while i < len(argv):
        key = argv[i].lstrip("-").replace("-", "_")
        if key in ("crash_phase", "crash_batch", "crash_after"):
            args[key] = argv[i + 1] if key == "crash_phase" else int(argv[i + 1])
            i += 2
        elif key in ("run_id", "phase", "resume_of"):
            args[key] = argv[i + 1]
            i += 2
        else:
            i += 1
    return args


if __name__ == "__main__":
    parsed = parse_args(sys.argv[1:])
    if parsed["cmd"] == "main":
        main_flow()
    elif parsed["cmd"] == "worker":
        worker_flow(parsed)
    else:
        raise SystemExit("usage: preflight.py main | worker --run-id ... --phase ...")
