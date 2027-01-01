#!/usr/bin/env python3
"""Load seed_registry.jsonl and the input manifest into the SQLite schema.

Creates /tmp/pq-full-audit/seed_registry.sqlite3 from SCHEMA.sql.
Reads only files under /tmp/pq-full-audit/. Never touches the repository.
"""
import hashlib
import json
import os
import re
import sqlite3
import sys

BASE = "/tmp/pq-full-audit"
DB = os.path.join(BASE, "seed_registry.sqlite3")
SCHEMA = os.path.join(BASE, "SCHEMA.sql")
REGISTRY = os.path.join(BASE, "seed_registry.jsonl")
MANIFEST = os.path.join(BASE, "SHA256_INPUTS_2027-01-01.txt")

MANIFEST_SHA = hashlib.sha256(open(MANIFEST, "rb").read()).hexdigest()
NOW = "2027-01-01T00:00:00Z"


def sha_text(*parts):
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[`*_]", "", t.lower())).strip()


def manifest_rel(path):
    if path.startswith("../"):
        return path
    if path.startswith("ai-audit/"):
        return "../" + path
    if path.startswith("stage6/"):
        return "../" + path
    return path


def main():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(open(SCHEMA, encoding="utf-8").read())
    cur = con.cursor()

    # ---- manifest ---------------------------------------------------------
    manifest_map = {}
    for line in open(MANIFEST, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        label = (
            "ai-audit" if rel.startswith("../ai-audit/")
            else "stage6" if rel.startswith("../stage6/")
            else "inputs"
        )
        size = os.path.getsize(os.path.join(BASE, rel))
        manifest_map[rel] = digest
        cur.execute(
            "INSERT INTO input_manifest(manifest_sha256,rel_path,file_sha256,size_bytes,tree_label)"
            " VALUES(?,?,?,?,?)",
            (MANIFEST_SHA, rel, digest, size, label),
        )

    cur.execute(
        "INSERT INTO campaigns(campaign_id,manifest_sha256,started_utc,note) VALUES(?,?,?,?)",
        ("baseline-2027-01-01", MANIFEST_SHA, NOW, "registry load, no collection"),
    )
    cur.execute(
        "INSERT INTO runs(run_id,campaign_id,phase,started_utc,manifest_path,manifest_sha256,"
        "worktree_head,worktree_status_sha256,worktree_status_entries,worktree_diff_files)"
        " VALUES(?,?,?,?,?,?,?,?,?,?)",
        (
            "load-2027-01-01", "baseline-2027-01-01", "P0", NOW,
            "SHA256_INPUTS_2027-01-01.txt", MANIFEST_SHA,
            "d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9",
            hashlib.sha256(
                open(os.path.join(BASE, "SHA256_WORKTREE_2027-01-01.txt"), "rb").read()
            ).hexdigest(),
            31, 2,
        ),
    )

    # ---- registry ---------------------------------------------------------
    records = []
    with open(REGISTRY, encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            if line.strip():
                records.append((ln, json.loads(line)))

    names_to_repo = {}
    direct_up = {}
    for ln, r in records:
        if r["record_type"] != "repo":
            continue
        rk = r["identity_key"]
        nk = r["full_name"].lower()
        cur.execute(
            "INSERT INTO repos(repo_key,github_id,canonical_full_name,name_key,seed_class,source_input,created_utc)"
            " VALUES(?,?,?,?,?,?,?)",
            (rk, r.get("github_id"), r["full_name"], nk, r["seed_class"], "seed_registry.jsonl", NOW),
        )
        names_to_repo[nk] = rk
        for a in r.get("aliases", []):
            cur.execute(
                "INSERT OR IGNORE INTO repo_names(name_key,repo_key,kind,source) VALUES(?,?,?,?)",
                (a.lower(), rk, "alias", "seed_registry.jsonl"),
            )
            names_to_repo.setdefault(a.lower(), rk)
    con.commit()

    # second pass: names, roles, pins, upstream
    for ln, r in records:
        if r["record_type"] != "repo":
            continue
        rk = r["identity_key"]
        nk = r["full_name"].lower()
        cur.execute(
            "INSERT OR IGNORE INTO repo_names(name_key,repo_key,kind,source) VALUES(?,?,?,?)",
            (nk, rk, "canonical", "seed_registry.jsonl"),
        )
        for role in r["roles"]:
            cur.execute("INSERT OR IGNORE INTO repo_roles(repo_key,role) VALUES(?,?)", (rk, role))
        for p in r.get("pins", []):
            cur.execute(
                "INSERT OR IGNORE INTO pins(pin_id,repo_key,sha,role,source,locator)"
                " VALUES(?,?,?,?,?,?)",
                (sha_text(rk, p["sha"], p.get("tag", ""), p["source"], str(p.get("index", ""))),
                 rk, p["sha"], p.get("tag", ""), p["source"], str(p.get("index", ""))),
            )
        up = None
        for candidate in r.get("fork_of", []):
            if candidate.lower() in names_to_repo:
                up = names_to_repo[candidate.lower()]
                break
        direct_up[rk] = up

        sk = r.get("seed_class")
        if sk in ("seed", "discovered_dependency", "reference_only", "discovered_bfs"):
            subject_kind, subject_key = "repo", rk
            for prov in r.get("provenance", []):
                src = prov["source"]
                rel = manifest_rel(src)
                if rel not in manifest_map:
                    print(f"UNKNOWN SOURCE at registry line {ln}: {src}", file=sys.stderr)
                    sys.exit(2)
                cur.execute(
                    "INSERT OR IGNORE INTO occurrences(occurrence_id,subject_kind,subject_key,role,"
                    "source,locator,source_sha256,run_id) VALUES(?,?,?,?,?,?,?,?)",
                    (sha_text(subject_kind, subject_key, r["record_type"], src, prov["locator"]),
                     subject_kind, subject_key, r["record_type"], src, prov["locator"],
                     manifest_map[rel], "load-2027-01-01"),
                )
        continue

    # non-repo records
    for ln, r in records:
        t = r["record_type"]
        if t == "repo":
            continue
        provs = r.get("provenance", [])
        for prov in provs:
            rel = manifest_rel(prov["source"])
            if rel not in manifest_map:
                print(f"UNKNOWN SOURCE at registry line {ln}: {prov['source']}", file=sys.stderr)
                sys.exit(2)
        if t == "mechanism":
            origin = "core-8" if "core 8" in r["origin_set"] else "matrix-49"
            cur.execute(
                "INSERT INTO mechanisms(mechanism_key,title,title_norm,origin_set) VALUES(?,?,?,?)",
                (r["mechanism_key"], r["title"], norm_title(r["title"]), origin),
            )
            cur.execute(
                "INSERT INTO mechanism_legacy_ids(legacy_id,mechanism_key,origin_set) VALUES(?,?,?)",
                (r["legacy_id"], r["mechanism_key"], origin),
            )
            sk, skey = "mechanism", r["mechanism_key"]
        elif t == "change_family":
            cur.execute(
                "INSERT INTO change_families(family_id,title,title_norm) VALUES(?,?,?)",
                (r["legacy_id"], r["title"], norm_title(r["title"])),
            )
            sk, skey = "change_family", r["legacy_id"]
        elif t == "decision":
            cur.execute(
                "INSERT INTO decisions(decision_id,title,title_norm) VALUES(?,?,?)",
                (r["legacy_id"], r["title"], norm_title(r["title"])),
            )
            sk, skey = "decision", r["legacy_id"]
        elif t == "paper":
            cur.execute(
                "INSERT INTO papers(paper_id,arxiv_id,title,stage3_key,verdict) VALUES(?,?,?,?,?)",
                (r["record_id"], r.get("arxiv"), r["title"], r.get("stage3_key"), r.get("verdict")),
            )
            sk, skey = "paper", r["record_id"]
        elif t == "search_query":
            cur.execute(
                "INSERT INTO search_queries(query_id,query,total_count,items_returned,http_status,page_capped_at_10)"
                " VALUES(?,?,?,?,?,?)",
                (r["record_id"], r["query"], r.get("total_count"), r.get("items_returned"),
                 r.get("http"), 1 if r.get("page_capped_at_10") else 0),
            )
            sk, skey = "search_query", r["record_id"]
        else:
            print("UNKNOWN record_type", t, file=sys.stderr)
            sys.exit(2)
        for prov in provs:
            rel = manifest_rel(prov["source"])
            cur.execute(
                "INSERT OR IGNORE INTO occurrences(occurrence_id,subject_kind,subject_key,role,"
                "source,locator,source_sha256,run_id) VALUES(?,?,?,?,?,?,?,?)",
                (sha_text(sk, skey, t, prov["source"], prov["locator"]),
                 sk, skey, t, prov["source"], prov["locator"],
                 manifest_map[rel], "load-2027-01-01"),
            )

    # root upstream of the fork network (walk direct parent until a root)
    for rk in direct_up:
        cur_key = rk
        seen = set()
        while direct_up.get(cur_key) and direct_up[cur_key] not in seen and direct_up[cur_key] != cur_key:
            seen.add(cur_key)
            cur_key = direct_up[cur_key]
        cur.execute("INSERT INTO repo_upstream(repo_key,upstream_key) VALUES(?,?)", (rk, cur_key))
    con.commit()

    # ---- checks -----------------------------------------------------------
    print("journal_mode:", cur.execute("PRAGMA journal_mode").fetchone()[0])
    print("integrity:", cur.execute("PRAGMA integrity_check").fetchone()[0])
    counts = {}
    for table in (
        "input_manifest", "repos", "repo_names", "repo_roles", "pins", "repo_upstream",
        "occurrences", "mechanisms", "mechanism_legacy_ids", "change_families",
        "decisions", "papers", "search_queries",
    ):
        counts[table] = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(json.dumps(counts, indent=1))
    print("repo seed_class:", cur.execute(
        "SELECT seed_class, COUNT(*) FROM repos GROUP BY seed_class ORDER BY 2 DESC").fetchall())
    print("occurrence subject_kind:", cur.execute(
        "SELECT subject_kind, COUNT(*) FROM occurrences GROUP BY subject_kind ORDER BY 2 DESC").fetchall())
    fk = cur.execute("PRAGMA foreign_key_check").fetchall()
    print("foreign_key_check:", len(fk))
    for view in ("v_availability", "v_commit_coverage", "v_patch_coverage",
                 "v_patch_occurrence_coverage", "v_coverage_by_upstream"):
        rows = cur.execute(f"SELECT * FROM {view}").fetchall()
        cols = [d[0] for d in cur.description]
        print(view, dict(zip(cols, rows[0])) if rows else None)
    con.close()
    print("db_sha256:", hashlib.sha256(open(DB, "rb").read()).hexdigest())
    print("manifest_sha256:", MANIFEST_SHA)


if __name__ == "__main__":
    main()
