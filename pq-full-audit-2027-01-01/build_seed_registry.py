#!/usr/bin/env python3
"""Build the fork-campaign seed registry from the frozen input snapshot.

Reads ONLY:
  /tmp/pq-full-audit/inputs/      (snapshot of docs/evidence/diffs)
  /tmp/ai-audit/                  (old collection, 2026-12-30/31)
  /tmp/stage6/                    (stage-6 live collection, 2027-01-01)

Never touches the repository, never calls the network.

Identity policy (dedupe):
  * every occurrence is first keyed by name_key = lower(full_name);
  * if the saved raw API caches contain a numeric GitHub repo id for that
    full_name (repo object with id + node_id), the occurrence carries
    github_id; all occurrences sharing github_id are merged even when
    full_name differs (rename);
  * each unified repo record gets identity_key = "gh:<id>" when id is
    known, otherwise "name:<lower(full_name)>. Aliases are kept.
  * old /tmp/ai-audit data has no id fields, so it is keyed by
    lower(full_name) and enriched from the saved caches only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = "/tmp/pq-full-audit"
SNAP = os.path.join(ROOT, "inputs", "docs-snapshot")
OLD = "/tmp/ai-audit"
S6 = "/tmp/stage6"
OUT_JSONL = os.path.join(ROOT, "seed_registry.jsonl")
OUT_SUMMARY_JSON = os.path.join(ROOT, "seed_registry_summary.json")
OUT_SUMMARY_MD = os.path.join(ROOT, "SEED_REGISTRY_SUMMARY.md")
MANIFEST = os.path.join(ROOT, "SHA256_INPUTS_2027-01-01.txt")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jload(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------
# GitHub id map from saved raw responses (offline)
# --------------------------------------------------------------------------
def extract_repo_ids(cache_path: str):
    """Return {name_key: (id, canonical_full_name, locator)} from saved cache."""
    d = jload(cache_path)
    found = {}

    def walk_obj(o, locator):
        if isinstance(o, dict):
            fn, rid = o.get("full_name"), o.get("id")
            if (
                isinstance(fn, str)
                and isinstance(rid, int)
                and ("node_id" in o or "/repos/" in str(o.get("url", "")))
            ):
                found.setdefault(
                    fn.lower(),
                    (rid, fn, locator),
                )
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    walk_obj(v, locator)
        elif isinstance(o, list):
            for v in o:
                walk_obj(v, locator)

    if isinstance(d, dict):
        for key, val in d.items():
            loc = f'key "{key}"'
            if isinstance(val, dict) and isinstance(val.get("body"), str):
                try:
                    walk_obj(json.loads(val["body"]), loc)
                except Exception:
                    pass
            else:
                walk_obj(val, loc)
    else:
        walk_obj(d, "root")
    return found


IDMAP = {}


def load_id_maps():
    conflicts = []
    for path, label in [
        (os.path.join(OLD, "cache.json"), "ai-audit/cache.json"),
        (os.path.join(S6, "live_cache.json"), "stage6/live_cache.json"),
    ]:
        m = extract_repo_ids(path)
        for k, (rid, fn, loc) in m.items():
            if k in IDMAP and IDMAP[k]["id"] != rid:
                conflicts.append((k, IDMAP[k]["id"], rid))
                continue
            IDMAP[k] = {
                "id": rid,
                "full_name": fn,
                "source": label,
                "locator": loc,
            }
    return conflicts


# --------------------------------------------------------------------------
# Registry accumulator with union-find over name keys and GitHub ids
# --------------------------------------------------------------------------
class DSU:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


DSU_ = DSU()
OCCURRENCES = []  # each: dict(name, name_key, node_key, roles, sources, details)
ALIAS_NAMES = defaultdict(set)  # node root placeholder resolved later


def add_occurrence(
    full_name: str,
    role: str,
    source: str,
    locator: str,
    details: dict | None = None,
    alias_names: list[str] | None = None,
):
    """Register one occurrence of a repo in a source.

    github_id is attached from IDMAP when available; node key is gh:<id>
    or name:<lower>.
    """
    nk = full_name.lower()
    idinfo = IDMAP.get(nk)
    if idinfo:
        node = f"gh:{idinfo['id']}"
        DSU_.find(node)
        DSU_.union(node, f"name:{nk}")
    else:
        node = f"name:{nk}"
        DSU_.find(node)
    for al in alias_names or []:
        if al and al.lower() != nk:
            DSU_.union(node, f"name:{al.lower()}")
            ALIAS_NAMES[f"name:{nk}"].add(al)
    OCCURRENCES.append(
        {
            "name": full_name,
            "name_key": nk,
            "node": node,
            "role": role,
            "source": source,
            "locator": locator,
            "details": details or {},
        }
    )


def build_repos():
    """Resolve occurrences into unified repo records."""
    groups = defaultdict(list)
    for occ in OCCURRENCES:
        groups[DSU_.find(occ["node"])].append(occ)

    # map every node to its final root for aliases
    all_names = defaultdict(set)
    for occ in OCCURRENCES:
        all_names[DSU_.find(occ["node"])].add(occ["name"])

    records = []
    for root, occs in groups.items():
        ids = set()
        for occ in occs:
            info = IDMAP.get(occ["name_key"])
            if info:
                ids.add(info["id"])
        if len(ids) > 1:
            raise SystemExit(f"conflicting github ids in one cluster: {sorted(ids)}")
        gid = next(iter(ids), None)
        # Canonical display name: prefer live full_name from stage6/live_cache,
        # then catalog, then most frequent spelling.
        names = Counter(o["name"] for o in occs)
        gid_info = None
        for occ in occs:
            if IDMAP.get(occ["name_key"]):
                gid_info = IDMAP[occ["name_key"]]
                break
        if gid_info and gid_info["full_name"] in names:
            canonical = gid_info["full_name"]
        else:
            pref_roles = {"catalog_project", "catalog_live", "search_hit", "owner_repo"}
            pref = Counter(
                o["name"] for o in occs if o["role"] in pref_roles
            ) or names
            canonical = sorted(pref.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        nk = canonical.lower()
        idinfo = IDMAP.get(nk)
        gid = idinfo["id"] if idinfo else gid
        identity_key = f"gh:{gid}" if gid is not None else f"name:{nk}"
        record_id = f"repo:{identity_key}"
        roles = sorted({o["role"] for o in occs})
        # details merge
        fork_of = set()
        queries = set()
        pins = []
        stage3 = {}
        pqc = set()
        catalog_group = None
        sources = []
        seen_src = set()
        for o in occs:
            d = o["details"]
            if "upstream" in d:
                fork_of.add(d["upstream"])
            if "query" in d:
                queries.add(d["query"])
            if "pin" in d:
                pins.append(d["pin"])
            if "stage3_key" in d:
                stage3[d["stage3_key"]] = d
            if "pqc_class" in d:
                pqc.add(d["pqc_class"])
            if "catalog_group" in d:
                catalog_group = d["catalog_group"]
            k = (o["source"], o["locator"])
            if k not in seen_src:
                seen_src.add(k)
                sources.append({"source": o["source"], "locator": o["locator"]})
        rec = {
            "record_id": record_id,
            "record_type": "repo",
            "seed_class": (
                "reference_only"
                if roles == ["referenced_in_evidence"]
                else (
                    "discovered_dependency"
                    if "discovered_dependency" in roles
                    else "seed"
                )
            ),
            "identity_key": identity_key,
            "github_id": gid,
            "github_id_source": (
                f"{idinfo['source']} {idinfo['locator']}" if idinfo else None
            ),
            "full_name": canonical,
            "name_key": nk,
            "aliases": sorted(n for n in all_names[root] if n != canonical),
            "roles": roles,
            "fork_of": sorted(fork_of),
            "search_queries": sorted(queries),
            "catalog_group": catalog_group,
            "stage3": {k: v.get("verdict") for k, v in sorted(stage3.items())},
            "pqc_class": sorted(pqc),
            "pins": pins[:200],
            "source_count": len(sources),
            "provenance": sources[:200],
        }
        if len(sources) > 200:
            rec["provenance_truncated"] = True
        records.append(rec)
    records.sort(key=lambda r: (r["seed_class"], r["full_name"].lower()))
    return records


def add_doc_mechanisms():
    out = []
    # 1) ecosystem core 8
    lines = open(
        os.path.join(SNAP, "AI_AUDIT_ECOSYSTEM_REVIEW.md"), encoding="utf-8"
    ).read().splitlines()
    start = next(
        i for i, l in enumerate(lines) if l.startswith("### 4.8")
    )
    rows = []
    for i in range(start + 2, len(lines)):
        l = lines[i]
        if not l.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if cells[0].startswith("---"):
            continue
        rows.append((i + 1, cells))
    # skip header row
    if rows and rows[0][1][0].lower().startswith("механизм"):
        rows = rows[1:]
    projects = ["ARTEX", "OpenHack", "Decepticon", "Claude-Red", "HexBrain"]
    for n, (ln, cells) in enumerate(rows, 1):
        title = cells[0]
        cells_map = {
            p: (cells[j + 1] if j + 1 < len(cells) else "")
            for j, p in enumerate(projects)
        }
        rec = {
            "record_id": f"mechanism:ECO-{n:02d}",
            "record_type": "mechanism",
            "legacy_id": f"ECO-{n:02d}",
            "origin_set": "AI_AUDIT_ECOSYSTEM_REVIEW §4.8 core 8",
            "title": title,
            "matrix_cells": cells_map,
            "provenance": [
                {
                    "source": "inputs/docs-snapshot/AI_AUDIT_ECOSYSTEM_REVIEW.md",
                    "locator": f"line {ln}",
                }
            ],
        }
        norm = re.sub(r"\s+", " ", re.sub(r"[`*_]", "", title.lower())).strip()
        rec["mechanism_key"] = "mk:" + hashlib.sha256(norm.encode()).hexdigest()[:16]
        out.append(rec)

    # 2) matrix S2-01..S2-15 + S3-01..S3-34
    mlines = open(
        os.path.join(
            SNAP,
            "fork-research-2027-01",
            "UNIFIED_ARCHITECTURE_MATRIX.md",
        ),
        encoding="utf-8",
    ).read().splitlines()
    for ln, l in enumerate(mlines, 1):
        m = re.match(r"^\|\s*((?:S2|S3)-\d\d)\s*\|", l)
        if not m:
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        mid = cells[0]
        title = cells[1]
        origin = cells[2] if len(cells) > 2 else ""
        norm = re.sub(
            r"\s+", " ", re.sub(r"[`*_]", "", title.lower())
        ).strip()
        out.append(
            {
                "record_id": f"mechanism:{mid}",
                "record_type": "mechanism",
                "legacy_id": mid,
                "origin_set": "UNIFIED_ARCHITECTURE_MATRIX Stage 4",
                "title": title,
                "origin_cell": origin,
                "evidence_cell": cells[3] if len(cells) > 3 else "",
                "class_cell": cells[4] if len(cells) > 4 else "",
                "mechanism_key": "mk:"
                + hashlib.sha256(norm.encode()).hexdigest()[:16],
                "provenance": [
                    {
                        "source": "inputs/docs-snapshot/fork-research-2027-01/UNIFIED_ARCHITECTURE_MATRIX.md",
                        "locator": f"line {ln}",
                    }
                ],
            }
        )
    # check mechanism keys unique
    keys = Counter(r["mechanism_key"] for r in out)
    dups = [k for k, c in keys.items() if c > 1]
    if dups:
        raise SystemExit(f"duplicate mechanism keys: {dups}")
    return out


def add_doc_other():
    out = []
    # F1..F10
    p = os.path.join(SNAP, "SOURCE_REVIEW_CHANGE_FAMILIES.md")
    for ln, l in enumerate(open(p, encoding="utf-8"), 1):
        m = re.match(r"^\|\s*(F\d+)\s*\|([^|]*)\|", l)
        if m:
            out.append(
                {
                    "record_id": f"family:{m.group(1)}",
                    "record_type": "change_family",
                    "legacy_id": m.group(1),
                    "title": m.group(2).strip(),
                    "provenance": [
                        {
                            "source": "inputs/docs-snapshot/SOURCE_REVIEW_CHANGE_FAMILIES.md",
                            "locator": f"line {ln}",
                        }
                    ],
                }
            )
    # AD-01..AD-13
    p = os.path.join(SNAP, "AI_AUDIT_ARCHITECTURE_DECISIONS.md")
    for ln, l in enumerate(open(p, encoding="utf-8"), 1):
        m = re.match(r"^###\s+(AD-\d+)[.\s]+(.*)$", l)
        if m:
            out.append(
                {
                    "record_id": f"decision:{m.group(1)}",
                    "record_type": "decision",
                    "legacy_id": m.group(1),
                    "title": m.group(2).strip(),
                    "provenance": [
                        {
                            "source": "inputs/docs-snapshot/AI_AUDIT_ARCHITECTURE_DECISIONS.md",
                            "locator": f"line {ln}",
                        }
                    ],
                }
            )
    return out


def add_evidences_and_queries():
    recs = []
    # search queries
    sd = jload(os.path.join(S6, "search_live.json"))
    for q, v in sd.items():
        items = v.get("items", [])
        recs.append(
            {
                "record_id": "query:" + hashlib.sha256(q.encode()).hexdigest()[:12],
                "record_type": "search_query",
                "query": q,
                "http": v.get("http"),
                "total_count": v.get("total_count"),
                "items_returned": len(items),
                "page_capped_at_10": len(items) == 10,
                "provenance": [
                    {
                        "source": "stage6/search_live.json",
                        "locator": f'key "{q}"',
                    }
                ],
            }
        )
    return recs


def main():
    conflicts = load_id_maps()
    repo_provenance_docs = {}

    # ---------------- catalog.json (26) ----------------
    cat = jload(os.path.join(OLD, "catalog.json"))
    for idx, e in enumerate(cat):
        slug = e["slug"]
        det = {"catalog_group": e.get("group")}
        if "error" in e:
            det["catalog_live_error"] = True
        add_occurrence(
            slug,
            "catalog_project",
            "ai-audit/catalog.json",
            f"entry[{idx}] slug={slug}",
            det,
        )

    # ---------------- catalog_live.json ----------------
    cl = jload(os.path.join(S6, "catalog_live.json"))
    for k, v in cl.items():
        if k.startswith("_") and isinstance(v, dict) and isinstance(v.get("names"), list):
            owner = k[1:].rsplit("_repos", 1)[0]
            for i, nm in enumerate(v["names"]):
                add_occurrence(
                    nm,
                    "owner_repo",
                    "stage6/catalog_live.json",
                    f'key "{k}".names[{i}]',
                )
            continue
        add_occurrence(
            k,
            "catalog_live",
            "stage6/catalog_live.json",
            f'key "{k}" http={v.get("http")}',
        )
        fn = v.get("full_name")
        if fn and fn.lower() != k.lower() and "/" in fn:
            add_occurrence(
                fn,
                "catalog_live",
                "stage6/catalog_live.json",
                f'key "{k}".full_name',
                alias_names=[k],
            )

    # ---------------- forks/*.jsonl (25 networks) ----------------
    fork_files = sorted(
        f for f in os.listdir(os.path.join(OLD, "forks")) if f.endswith(".jsonl")
    )
    fork_lines = 0
    fork_upstreams = {}
    for f in fork_files:
        upstream = f[:-6].replace("__", "/")
        fork_upstreams[f] = upstream
        path = os.path.join(OLD, "forks", f)
        with open(path, encoding="utf-8") as fh:
            for ln, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                fork_lines += 1
                r = json.loads(line)
                add_occurrence(
                    r["full_name"],
                    "direct_fork",
                    f"ai-audit/forks/{f}",
                    f"line {ln}",
                    {"upstream": upstream},
                )
        add_occurrence(
            upstream, "fork_network_upstream", "ai-audit/forks/" + f, "filename"
        )

    # ---------------- compare/*.json (744) ----------------
    comp_files = sorted(
        f for f in os.listdir(os.path.join(OLD, "compare")) if f.endswith(".json")
    )
    for f in comp_files:
        upstream = f[:-5].replace("__", "/")
        d = jload(os.path.join(OLD, "compare", f))
        for fork_name, val in d.items():
            add_occurrence(
                fork_name,
                "compared",
                f"ai-audit/compare/{f}",
                f'key "{fork_name}" status={val.get("status")}',
                {"upstream": upstream},
            )

    # ---------------- fork_triage.json ----------------
    ft = jload(os.path.join(OLD, "fork_triage.json"))
    # top level = {"per_repo": {upstream: {counter: n}}, "total": {counter: n}}.
    # This file holds triage statistics only — no fork names — so only the 25
    # upstream names are registered; the counter objects stay in the hashed
    # source file (ai-audit/fork_triage.json).
    for upstream in ft["per_repo"]:
        add_occurrence(
            upstream,
            "fork_triage_upstream",
            "ai-audit/fork_triage.json",
            f'key "per_repo"."{upstream}"',
        )

    # ---------------- head_commits.json ----------------
    hc = jload(os.path.join(OLD, "head_commits.json"))
    for up in hc:
        add_occurrence(
            up, "head_commits_snapshot", "ai-audit/head_commits.json", f'key "{up}"'
        )

    # ---------------- tier3_shortlist.json (138) ----------------
    tl = jload(os.path.join(OLD, "tier3_shortlist.json"))
    for idx, e in enumerate(tl):
        add_occurrence(
            e["fork"],
            "tier3_shortlist",
            "ai-audit/tier3_shortlist.json",
            f"entry[{idx}]",
            {"upstream": e.get("repo")},
        )

    # ---------------- source-review-screening.json (40) ----------------
    sr = jload(os.path.join(OLD, "source-review-screening.json"))
    for idx, row in enumerate(sr):
        fork = row[1]
        add_occurrence(
            fork,
            "source_review_screened",
            "ai-audit/source-review-screening.json",
            f"entry[{idx}]",
        )
    # ---------------- source-review-diffs.json (14) ----------------
    sd = jload(os.path.join(OLD, "source-review-diffs.json"))
    for key in sd:
        repo = key.split("@", 1)[0]
        add_occurrence(
            repo,
            "source_review_diffed",
            "ai-audit/source-review-diffs.json",
            f'key "{key}"',
        )

    # ---------------- Stage 3 Wave A/B 16 projects ----------------
    st3_path = os.path.join(
        SNAP,
        "fork-research-2027-01",
        "SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md",
    )
    papers = []
    st3 = []
    for ln, l in enumerate(open(st3_path, encoding="utf-8"), 1):
        m = re.match(r"^\|\s*([AB]\d)\s*\|", l)
        if not m:
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        key, proj, sha = cells[0], cells[1], cells[2]
        st3.append((key, proj))
        mrepo = re.search(r"`([^`]+/[^`]+)`", proj)
        if mrepo:
            add_occurrence(
                mrepo.group(1),
                "stage3_wave_a" if key.startswith("A") else "stage3_wave_b",
                "inputs/docs-snapshot/fork-research-2027-01/SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md",
                f"line {ln}",
                {
                    "stage3_key": key,
                    "verdict": cells[-1],
                    "pin": {
                        "tag": key,
                        "sha": sha.strip("`"),
                        "source": "SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md",
                        "line": ln,
                    },
                },
            )
        else:
            marxiv = re.search(r"arXiv:(\d+\.\d+)", proj)
            papers.append(
                {
                    "record_id": f"paper:{key}:arXiv{marxiv.group(1) if marxiv else 'unknown'}",
                    "record_type": "paper",
                    "stage3_key": key,
                    "title": proj,
                    "arxiv": marxiv.group(1) if marxiv else None,
                    "verdict": cells[-1],
                    "provenance": [
                        {
                            "source": "inputs/docs-snapshot/fork-research-2027-01/SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md",
                            "locator": f"line {ln}",
                        }
                    ],
                }
            )

    # ---------------- PQC selection 12+2 + exclusions ----------------
    mn_path = os.path.join(SNAP, "evidence", "METHODS_NOTE.md")
    mn = open(mn_path, encoding="utf-8").read().splitlines()
    pqc = []
    mode = None
    for ln, l in enumerate(mn, 1):
        if "12 кандидатов" in l:
            mode = "candidate"
            continue
        if "2 смежных проекта" in l:
            mode = "adjacent"
            continue
        if "Исключено / не подтверждено" in l:
            mode = "excluded"
            continue
        if "Флаги AD-13" in l or ln > 170:
            mode = None
        if mode is None:
            continue
        m = re.match(r"^\s*(?:\d+\.|-)\s+`([^`]+/[^`]+)`", l)
        if not m:
            continue
        name = m.group(1)
        if mode == "excluded" and name == "joemiller/pqaudit":
            add_occurrence(
                name,
                "excluded_candidate",
                "inputs/docs-snapshot/evidence/METHODS_NOTE.md",
                f"line {ln}",
                {"pqc_class": "excluded_not_confirmed"},
            )
            pqc.append((name, "excluded"))
        elif mode == "excluded":
            add_occurrence(
                name,
                "out_of_saved_selection",
                "inputs/docs-snapshot/evidence/METHODS_NOTE.md",
                f"line {ln}",
                {"pqc_class": "out_of_saved_selection"},
            )
            pqc.append((name, "out_of_saved_selection"))
        else:
            role = "pqc_candidate" if mode == "candidate" else "pqc_adjacent"
            add_occurrence(
                name,
                role,
                "inputs/docs-snapshot/evidence/METHODS_NOTE.md",
                f"line {ln}",
                {"pqc_class": mode},
            )
            pqc.append((name, mode))
    for nm in ("vinuvarsithR/PQAudit", "DSKPutra/qey", "SarveshMS7/pqc-readiness-scanner", "cpeoples/shorsighted"):
        add_occurrence(
            nm,
            "out_of_saved_selection",
            "inputs/docs-snapshot/evidence/METHODS_NOTE.md",
            "line 164-165",
            {"pqc_class": "out_of_saved_selection"},
        )
        pqc.append((nm, "out_of_saved_selection"))

    # ---------------- Stage 1 Selection 15 + Reserve 10 ----------------
    fr_path = os.path.join(
        SNAP, "fork-research-2027-01", "FORK_RANKING_AND_SELECTION.md"
    )
    for ln, l in enumerate(open(fr_path, encoding="utf-8"), 1):
        m = re.match(r"^\|\s*\d+\s*\|\s*`([^`]+)`\s*\|", l)
        if not m:
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) < 5 or cells[4] not in ("Selected", "Reserve"):
            continue
        role = "stage1_selected" if cells[4] == "Selected" else "stage1_reserve"
        add_occurrence(
            m.group(1),
            role,
            "inputs/docs-snapshot/fork-research-2027-01/FORK_RANKING_AND_SELECTION.md",
            f"line {ln}",
            {"stage1_rank": cells[0], "stage1_score": cells[3]},
        )

    # ---------------- stage6: search_live (42) ----------------
    sl = jload(os.path.join(S6, "search_live.json"))
    search_names = set()
    for q, v in sl.items():
        for i, it in enumerate(v.get("items", [])):
            nm = it["full_name"]
            search_names.add(nm.lower())
            add_occurrence(
                nm,
                "search_hit",
                "stage6/search_live.json",
                f'query "{q}" items[{i}]',
                {"query": q},
            )

    # ---------------- stage6: owners_live (17 owners, 477) ----------------
    ol = jload(os.path.join(S6, "owners_live.json"))
    owner_names = set()
    for owner, v in ol.items():
        items = v.get("items", []) if isinstance(v, dict) else []
        for i, it in enumerate(items):
            nm = it["full_name"]
            owner_names.add(nm.lower())
            add_occurrence(
                nm,
                "owner_repo",
                "stage6/owners_live.json",
                f'owner "{owner}" items[{i}]',
            )

    # ---------------- stage6: ahead_live (138) ----------------
    al = jload(os.path.join(S6, "ahead_live.json"))
    capped_names = set()
    for i, e in enumerate(al):
        add_occurrence(
            e["fork"],
            "ahead_live",
            "stage6/ahead_live.json",
            f"row[{i}] repo_http={e.get('repo_http')}",
            {"upstream": e.get("upstream")},
            alias_names=[e["full_name_now"]] if e.get("full_name_now") else None,
        )

    # ---------------- stage6: capped_live (9) ----------------
    cl2 = jload(os.path.join(S6, "capped_live.json"))
    for i, e in enumerate(cl2):
        capped_names.add(e["fork"].lower())
        add_occurrence(
            e["fork"],
            "capped_live",
            "stage6/capped_live.json",
            f"row[{i}] key={e.get('key')} stored_rows={e.get('stored_rows')}",
            {"upstream": e.get("upstream")},
            alias_names=[e["full_name_now"]] if e.get("full_name_now") else None,
        )

    # ---------------- stage6: err404_live (37) ----------------
    e4 = jload(os.path.join(S6, "err404_live.json"))
    for i, e in enumerate(e4):
        add_occurrence(
            e["fork"],
            "err404_live",
            "stage6/err404_live.json",
            f"row[{i}] cause={e.get('cause')}",
            {"upstream": e.get("upstream")},
            alias_names=[e["full_name_now"]] if e.get("full_name_now") else None,
        )

    # ---------------- stage6: residual_candidates (80 rows) ----------------
    rc = jload(os.path.join(S6, "residual_candidates.json"))
    res_forks, res_ups = set(), set()
    for i, e in enumerate(rc):
        res_forks.add(e["fork"].lower())
        res_ups.add(e["up"].lower())
        add_occurrence(
            e["fork"],
            "residual_candidate",
            "stage6/residual_candidates.json",
            f"row[{i}] sha={e.get('sha')}",
            {"upstream": e.get("up")},
        )
        add_occurrence(
            e["up"],
            "residual_upstream",
            "stage6/residual_candidates.json",
            f"row[{i}] up",
        )

    # ---------------- stage6: pinned_live (S2/S3 + family) ----------------
    pl = jload(os.path.join(S6, "pinned_live.json"))
    for i, e in enumerate(pl.get("pinned", [])):
        role = "pinned_s2" if e["tag"].startswith("S2-") else "pinned_s3"
        add_occurrence(
            e["repo"] if "/" in str(e.get("repo", "")) else e.get("repo_full_name"),
            role,
            "stage6/pinned_live.json",
            f'pinned[{i}] tag="{e["tag"]}"',
            {
                "pin": {
                    "tag": e["tag"],
                    "sha": e.get("sha"),
                    "repo_http": e.get("repo_http"),
                    "sha_match": e.get("sha_match"),
                    "source": "stage6/pinned_live.json",
                    "index": i,
                }
            },
        )
    for i, e in enumerate(pl.get("family", [])):
        add_occurrence(
            e["repo"] if "/" in str(e.get("repo", "")) else e.get("repo_full_name"),
            "pinned_family",
            "stage6/pinned_live.json",
            f'family[{i}] tag="{e["tag"]}"',
            {"pin": {"tag": e["tag"], "sha": e.get("sha"), "source": "stage6/pinned_live.json", "index": i}},
        )

    # ---------------- evidence github references + dependency refs ----------------
    ref_hits = defaultdict(list)  # name -> [(source, locator)]
    pat_gh = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
    pat_tick = re.compile(r"`([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)`")
    skip_owners = {
        "github.com", "api.github.com", "docs.github.com", "gist.github.com",
        "raw.githubusercontent.com", "objects.githubusercontent.com",
        "repos", "users", "orgs", "settings", "topics", "marketplace",
        "sponsors", "apps", "features", "security", "enterprise", "collections",
        "trending", "explore", "notifications", "login", "join", "about",
        "pricing", "readme", "contact", "search", "new", "organizations",
        "codespaces", "copilot", "resources", "solutions", "education",
        "mobile", "account", "dashboard", "site", "blog", "events",
    }
    known_keys = set(IDMAP) | {o["name_key"] for o in OCCURRENCES}
    for dp, dn, fn in os.walk(SNAP):
        for f in fn:
            if not f.endswith((".md", ".json", ".txt")):
                continue
            p = os.path.join(dp, f)
            rel = "inputs/docs-snapshot/" + os.path.relpath(p, SNAP)
            try:
                fh = open(p, encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for ln, line in enumerate(fh, 1):
                for m in pat_gh.finditer(line):
                    owner, repo = m.group(1).rstrip("."), m.group(2)
                    repo = re.sub(r"\.git$", "", repo).rstrip(".,;:)`")
                    if owner.lower() in skip_owners:
                        continue
                    nm = f"{owner}/{repo}"
                    if re.search(r"\.(py|md|json|go|rs|js|ts|yaml|yml|toml|sh|txt|csv|html|pdf)$", repo):
                        continue
                    if nm.lower() in known_keys:
                        continue
                    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9-]*$", owner):
                        continue
                    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", repo):
                        continue
                    ref_hits[nm].append((rel, f"line {ln}"))
    # de-dupe locators per reference, cap stored list to first 5 distinct
    dep_names = {"baaRai/norma".lower()}
    for nm, hits in sorted(ref_hits.items()):
        # filter obvious noise: owner/repo where owner looks IP-like
        if re.match(r"^\d+\.\d+\.\d+\.\d+$", nm.split("/")[0]):
            continue
        uniq = []
        for s, loc in hits:
            if (s, loc) not in uniq:
                uniq.append((s, loc))
            if len(uniq) >= 5:
                break
        role = "discovered_dependency" if nm.lower() in dep_names else "referenced_in_evidence"
        add_occurrence(nm, role, uniq[0][0], uniq[0][1])
        for s, loc in uniq[1:]:
            add_occurrence(nm, role, s, loc)

    # ---------------- resolve repos ----------------
    repos = build_repos()
    mechs = add_doc_mechanisms()
    other = add_doc_other()
    queries = add_evidences_and_queries()
    records = repos + mechs + other + papers + queries

    # write JSONL
    tmp = OUT_JSONL + ".tmp"
    with open(tmp, "w", encoding="utf-8") as out:
        for r in records:
            out.write(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    os.replace(tmp, OUT_JSONL)
    reg_sha = sha256_file(OUT_JSONL)

    # ---------------- summary ----------------
    role_counts = Counter()
    for r in repos:
        for role in r["roles"]:
            role_counts[role] += 1
    id_repos = sum(1 for r in repos if r["github_id"] is not None)
    seed_repos = [r for r in repos if r["seed_class"] == "seed"]
    ref_repos = [r for r in repos if r["seed_class"] == "reference_only"]
    dep_repos = [r for r in repos if r["seed_class"] == "discovered_dependency"]
    multi_name = [r for r in repos if r["aliases"]]
    by_name_merged = sum(1 for r in repos if r["source_count"] > 1)

    summary = {
        "registry_version": "1.0",
        "generated_utc": "2027-01-01",
        "inputs_manifest": "SHA256_INPUTS_2027-01-01.txt",
        "inputs_manifest_sha256": sha256_file(MANIFEST),
        "registry_sha256": reg_sha,
    }
    summary.update(
        {
            "identity_policy": {
                "name_key": "lower(full_name)",
                "github_id_sources": [
                    "ai-audit/cache.json",
                    "stage6/live_cache.json",
                ],
                "identity_key": "gh:<github_id> when available from saved raw responses, else name:<lower(full_name)>",
                "id_known_repos": id_repos,
                "id_conflicts": conflicts,
                "aliases_merged_into_one_record": len(multi_name),
                "records_with_multiple_provenance_entries": by_name_merged,
            },
            "counts": {
                "occurrences_processed": len(OCCURRENCES),
                "unified_repo_records": len(repos),
                "seed_repo_records": len(seed_repos),
                "reference_only_repo_records": len(ref_repos),
                "discovered_dependency_repo_records": len(dep_repos),
                "mechanism_records": len(mechs),
                "change_family_records": len([x for x in other if x["record_type"] == "change_family"]),
                "decision_records": len([x for x in other if x["record_type"] == "decision"]),
                "paper_records": len(papers),
                "search_query_records": len(queries),
                "total_records": len(records),
                "role_counts": dict(sorted(role_counts.items())),
            },
            "source_facts": {
                "catalog_json_entries": len(cat),
                "catalog_live_keys": len([k for k in cl if not k.startswith("_")]),
                "catalog_live_autumn27_owner_repos": len(cl.get("_Autumn-27_repos", {}).get("names", [])),
                "fork_networks": len(fork_files),
                "fork_jsonl_lines": fork_lines,
                "compare_files": len(comp_files),
                "compare_records": sum(len(jload(os.path.join(OLD, "compare", f))) for f in comp_files),
                "stage6_search_unique_repos": len(search_names),
                "stage6_search_total_count_sum": sum(v.get("total_count", 0) for v in sl.values()),
                "stage6_owners": len(ol),
                "stage6_owner_unique_repos": len(owner_names),
                "stage6_ahead_rows": len(al),
                "stage6_capped_forks": len(capped_names),
                "stage6_err404_rows": len(e4),
                "stage6_residual_rows": len(rc),
                "stage6_residual_unique_forks": len(res_forks),
                "stage6_residual_unique_upstreams": len(res_ups),
                "stage6_pinned_s2": sum(1 for e in pl.get("pinned", []) if e["tag"].startswith("S2-")),
                "stage6_pinned_s3": sum(1 for e in pl.get("pinned", []) if not e["tag"].startswith("S2-")),
                "stage6_family_rows": len(pl.get("family", [])),
                "stage6_family_unique_tags": len({e["tag"] for e in pl.get("family", [])}),
            },
        }
    )
    with open(OUT_SUMMARY_JSON, "w", encoding="utf-8") as out:
        json.dump(summary, out, ensure_ascii=False, indent=2)
        out.write("\n")

    # Markdown summary
    md = []
    md.append("# Seed registry summary (fork campaign)\n")
    md.append(
        "Generated 2027-01-01 from the frozen snapshot `inputs/`, `/tmp/ai-audit` and `/tmp/stage6` only; no network, no repository reads.\n"
    )
    md.append(f"- Registry: `seed_registry.jsonl` — {len(records)} records, SHA-256 `{reg_sha}`")
    md.append(f"- Inputs manifest: `SHA256_INPUTS_2027-01-01.txt` — SHA-256 `{summary['inputs_manifest_sha256']}`")
    md.append(
        f"- Identity: {len(repos)} unified repo records; GitHub numeric id known for {id_repos}; "
        f"{len(multi_name)} records have aliases/renames; {by_name_merged} records carry >1 provenance entry.\n"
    )
    md.append("## Counts by role (unified repo records)\n")
    md.append("| role | repos |\n|---|---:|")
    for role, c in sorted(role_counts.items()):
        md.append(f"| `{role}` | {c} |")
    md.append("\n## Record types\n")
    md.append("| record_type | count |\n|---|---:|")
    for t, c in sorted(Counter(r["record_type"] for r in records).items()):
        md.append(f"| `{t}` | {c} |")
    md.append("\n## Source facts\n")
    md.append("| fact | value |\n|---|---:|")
    for k, v in summary["source_facts"].items():
        md.append(f"| `{k}` | {v} |")
    md.append("\n## Notes\n")
    md.append("- Old `/tmp/ai-audit` fork records have no `repo.id`; they are keyed by `lower(full_name)` during migration. Numeric ids come only from repo objects saved in `ai-audit/cache.json` and `stage6/live_cache.json` (no new API calls).")
    md.append("- Mechanism records cover all three legacy sets with their old IDs preserved: 8 core mechanisms (`ECO-01…ECO-08`), 49 matrix mechanisms (`S2-01…S2-15`, `S3-01…S3-34`), 10 change families (`F1…F10`), 13 decisions (`AD-01…AD-13`). `mechanism_key` = SHA-256 of the normalized title (no duplicate keys among the 57 mechanism titles).")
    md.append("- `seed_class`: `seed` = part of the campaign seed list; `discovered_dependency` = referenced dependency discovered in the documents; `reference_only` = repository names found only in evidence references (dependencies of studied forks), kept for provenance without being audit targets.")
    md.append("- Full per-record provenance is in each JSONL record's `provenance` list (source path + line/key/index locator).")
    with open(OUT_SUMMARY_MD, "w", encoding="utf-8") as out:
        out.write("\n".join(md) + "\n")

    print(json.dumps({"total_records": len(records), "repos": len(repos), "id_known": id_repos, "registry_sha256": reg_sha}, ensure_ascii=False))
    print(json.dumps(summary["counts"], ensure_ascii=False, indent=1))
    print(json.dumps(summary["source_facts"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
