# Review continuation materials, 2026-12-28

Requested in review of the F1/F2/F5 working-tree changes; base commit
`de18d5104d03459cb3fb23514890123022c5a9c4` (local-only, absent from the
remote).

## Contents

| file | source | purpose |
|---|---|---|
| `test_reach_lite.py` | `tests/test_reach_lite.py` at HEAD | full file (new vs `3a2c13f`; unchanged in `4e6d37f..HEAD`) |
| `test_benchmark_dataset.py` | `tests/test_benchmark_dataset.py` at HEAD | full file (new vs `3a2c13f`; unchanged in `4e6d37f..HEAD`) |
| `git.py` | `pqreadiness/git.py` at HEAD | full file (new vs `3a2c13f`; later fix `a46204e` applied) |
| `PROBE_test_real_bwrap_target_cannot_open_relay_proc_fds.py` | `tests/test_p1c_real_bwrap.py:1198-1310` | verbatim probe + assertions (test file sha256 `be8f081484f1de6661de31fc4c136a5a340e113976a2bf62565fed6992b75b85`) |
| `dump_f5_facts.py` | this folder | standalone re-run helper (loads the test module by path, calls `_run_program`) |
| `F5_PROBE_FACTS_ROOT_2026-12-28.json` | instabox `<instabox-host>`, root run | raw probe payload captured by a pytest plugin wrapping `_expect_payload`; the test itself passed (`1 passed, 24 deselected`) |
| `F5_PROBE_FACTS_UID1000_2026-12-28.json` | instabox `<instabox-host>`, uid 1000 run | same, non-root; `1 passed, 24 deselected` |

## Key facts from the root run

- `listdir` = `ok`; `listdir_entries` = `["0","1","2","3","4","5"]`
  (procfs `task_dump_owner` lets root list fd numbers only).
- Every **listed** fd: `readlink`/`open` = `errno-13` for fds 3, 4, 5
  (live) and `errno-2` for absent fds 6-64; the test asserts every
  returned errno is `errno-13` or `errno-2` for listed fds.
- `mem` and `environ` = `errno-13` under root; under uid 1000
  everything including `listdir` is `errno-13`.
- `Seccomp == 2`, `NoNewPrivs == 1`, `CapEff` bit 19 clear (assertions
  unchanged from the base tree).

## Provenance commands (instabox, 2026-12-28)

```
cd <tmp>/pqr-f1f2f5 && python3 -m pytest -q -p no:cacheprovider -p pqr_dumpplugin \
  tests/test_p1c_real_bwrap.py -k target_cannot_open_relay_proc_fds
# pqr_dumpplugin wraps tests' _expect_payload and dumps every run.result
# as JSON to $F5_FACTS_OUT; root run via sudo -n env, uid1000 run plain.
```

The repository working tree was not modified: the plugin, the dumper and
the JSONs live under `/tmp` on instabox and in this evidence folder only.
