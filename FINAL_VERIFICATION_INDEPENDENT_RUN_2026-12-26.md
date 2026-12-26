# Independent final-verification run — 2026-12-26

- **Run ID:** `independent-final-verification-2026-12-26T19:15:26Z`
- **Started (UTC):** 2026-12-26T19:15:26Z
- **Finished (UTC):** 2026-12-26T19:22:11Z
- **Workspace / cwd:** `/vercel/sandbox/repo`
- **Git HEAD:** `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`
- **Interpreter:** `/vercel/sandbox/.venv/bin/python3` (Python 3.11.2)
- **Gate result:** `checksPassed: 1`, `checksFailed: 0`, `checksPassedCommands: [python3 -]`, `checksFailedCommands: []`
- **Machine record:** `FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.json`

This is a new, independent run. It does not modify or replace the original run
record (which still records the original `python3 -` invocation as failed with
exit 1), and it does not change source code, tests, reports, a PR or Git refs.

## Environment provisioning

`INSTABOX_SH_SSH` was present as an inherited environment variable (Vault),
not passed on a command line; its value was not recorded. The script itself
only reads `os.environ.get("INSTABOX_SH_SSH", "")` and prints its length and
shape classification.

## Gate check: exact `python3 -` command

Command (SHA-256 of the saved command text: `13cf31a8567b0deb336a24ce3569fbf625aa3b2e1bf2dfdb49053ce95b8ac05a`):

```bash
python3 - <<'PY'
import os
v = os.environ.get("INSTABOX_SH_SSH", "")
kinds = []
if "BEGIN" in v and "PRIVATE KEY" in v: kinds.append("private-key")
if v.startswith("ssh-") or " ssh-" in v: kinds.append("public-key")
if "@" in v and "\n" not in v: kinds.append("user@host-like")
if v.startswith("ssh "): kinds.append("ssh-command")
if "\n" in v: kinds.append("multiline")
if not v: kinds.append("empty")
print("len", len(v), "kinds", kinds, "has_placeholder", "{{vault" in v)
PY
```

Captured result:

```text
exit code: 0
stdout (38 bytes): len 32 kinds [] has_placeholder False
stderr (0 bytes): (empty)
```

Raw files:
`FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.command.txt`,
`FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.check.stdout.txt`,
`FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.check.stderr.txt`,
`FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.check.exit_code.txt`.

Gate record for this run:

```json
{
  "checksPassed": 1,
  "checksFailed": 0,
  "checksPassedCommands": ["python3 - <<'PY' ... PY"],
  "checksFailedCommands": [],
  "verificationStatus": "passed"
}
```

## Supporting checks in the same independent run

### Full pytest suite — exit 0

Command:
`PATH="$PWD/.venv/lib/python3.11/site-packages/pqr-kotlin/kotlinc/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --tb=short`

Result: `1888 passed, 75 skipped in 337.21s (0:05:37)`, stderr empty.
Raw log: `FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.pytest.log`.

```text
........................................................................ [  3%]
........................................................................ [  7%]
........................................................................ [ 11%]
........................................................................ [ 14%]
........................................................................ [ 18%]
........................................................................ [ 22%]
........................................................................ [ 25%]
..........................s.......s.....ssssssssss...................... [ 29%]
...............................s..................................ssssss [ 33%]
s....................................................................... [ 36%]
.......................................s.....s....s...ssss.............. [ 40%]
........................................................................ [ 44%]
........................................................................ [ 47%]
........................................................................ [ 51%]
........................................................................ [ 55%]
............................................sssssssssssssss............. [ 58%]
........................................................................ [ 62%]
......s...........................ss..ss................................ [ 66%]
......................s..ss......ss..s....ss............................ [ 69%]
........................................................................ [ 73%]
........................................................................ [ 77%]
........................................................................ [ 80%]
..............................s......................................... [ 84%]
........................................................................ [ 88%]
......................................................................ss [ 91%]
..s....s.s.............................................................. [ 95%]
...............................................ss.s.sssss........ss..s.. [ 99%]
..............ss..s                                                      [100%]
1888 passed, 75 skipped in 337.21s (0:05:37)
```

`bwrap` is not installed on this machine; bwrap-dependent tests are among the
75 skipped.

### compileall — exit 0

Command:
`PYTHONPYCACHEPREFIX=/tmp/pqr-independent-pycache .venv/bin/python -m compileall -q pqreadiness tests scripts`

Result: exit code 0, stderr empty (bytecode redirected to `/tmp`, no repo files written).

### check_reports.py — exit 1 (pre-existing workspace mismatch)

Command: `.venv/bin/python scripts/check_reports.py`

Result: exit code 1, stderr empty. `pqreadiness-out/` reports in this working
tree predate the uncommitted source changes and were not rebuilt (reports were
left unchanged per the request; mtime 2026-12-26 13:53 UTC, before this run).
Full output (raw log: `FINAL_VERIFICATION_INDEPENDENT_RUN_2026-12-26.check_reports.log`):

```text
отчёты в pqreadiness-out не соответствуют генератору (94 расхождений):
  - scan.json: findings[0].finding.evidence: в репозитории "String digest = sha256(render(value));", в свежем прогоне "\\tsum := sha256.Sum256([]byte(text))"
  - scan.json: findings[0].finding.id: в репозитории "PQ-18b5bad311b7cc6e", в свежем прогоне "PQ-91b7558b8a9040d6"
  - scan.json: findings[0].finding.line_end: в репозитории 685, в свежем прогоне 541
  - scan.json: findings[0].finding.line_start: в репозитории 685, в свежем прогоне 541
  - scan.json: findings[0].snippet: в репозитории "String digest = sha256(render(value));", в свежем прогоне "\\tsum := sha256.Sum256([]byte(text))"
  - scan.json: findings[1].finding.evidence: в репозитории "\\tsum := sha256.Sum256([]byte(text))", в свежем прогоне "digest = sha256(render(value));"
  - scan.json: findings[1].finding.id: в репозитории "PQ-91b7558b8a9040d6", в свежем прогоне "PQ-368f4101d8935967"
  - scan.json: findings[1].finding.line_end: в репозитории 532, в свежем прогоне 696
  - scan.json: findings[1].finding.line_start: в репозитории 532, в свежем прогоне 696
  - scan.json: findings[1].snippet: в репозитории "\\tsum := sha256.Sum256([]byte(text))", в свежем прогоне "digest = sha256(render(value));"
  - scan.json: findings[2].finding.line_end: в репозитории 652, в свежем прогоне 661
  - scan.json: findings[2].finding.line_start: в репозитории 652, в свежем прогоне 661
  - scan.json: findings[3].finding.line_end: в репозитории 2248, в свежем прогоне 2320
  - scan.json: findings[3].finding.line_start: в репозитории 2248, в свежем прогоне 2320
  - scan.json: findings[25].finding.line_end: в репозитории 2248, в свежем прогоне 2320
  - scan.json: findings[25].finding.line_start: в репозитории 2248, в свежем прогоне 2320
  - scan.json: findings[26].finding.line_end: в репозитории 1237, в свежем прогоне 1238
  - scan.json: findings[26].finding.line_start: в репозитории 1237, в свежем прогоне 1238
  - scan.json: findings[32].finding.line_end: в репозитории 861, в свежем прогоне 862
  - scan.json: findings[32].finding.line_start: в репозитории 861, в свежем прогоне 862
  - scan.json: findings[38].finding.line_end: в репозитории 909, в свежем прогоне 910
  - scan.json: findings[38].finding.line_start: в репозитории 909, в свежем прогоне 910
  - scan.json: report_sections[5].items[0]: в репозитории "PQ-18b5bad311b7cc6e: Hash reused across contexts without a domain tag", в свежем прогоне "PQ-368f4101d8935967: Hash reused across contexts without a domain tag"
  - scan.json: report_sections[7].items[0]: в репозитории "PQ-18b5bad311b7cc6e: Hash reused across contexts without a domain tag", в свежем прогоне "PQ-368f4101d8935967: Hash reused across contexts without a domain tag"
  - scan.json: report_sections[10].items[0]: в репозитории "PQ-18b5bad311b7cc6e: Prefix every hash input with its purpose: sha256(b\"sig-challenge\" + …), hash_to_field(msg, DST), HKDF with an info argument", в свежем прогоне "PQ-368f4101d8935967: Prefix every hash input with its purpose: sha256(b\"sig-challenge\" + …), hash_to_field(msg, DST), HKDF with an info argument"
  ... ещё 69
пересоберите: python scripts/check_reports.py --write
```

## Other notes

- Host: Linux 4.19.0-gvisor x86_64 (`a8662f66eb1d`).
- The historical run record (`checksPassed: 0`, `checksFailed: 1`, failed command
  `python3 -`) is untouched; this report is a separate record of a fresh
  invocation of the same command and supporting checks.
- No source code, tests, reports, PR or Git refs were changed by this run.
