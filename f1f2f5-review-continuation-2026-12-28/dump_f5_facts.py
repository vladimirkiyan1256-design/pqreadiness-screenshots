"""Dump the raw probe facts JSON from the real-bwrap relay test.

Runs outside pytest: loads tests/test_p1c_real_bwrap.py by path, extracts the
exact probe source of test_real_bwrap_target_cannot_open_relay_proc_fds and
re-runs it through harness.run_program, then writes run.result as JSON.

Usage: python3 dump_f5_facts.py <tmp>/pqr-f1f2f5 <tmp>/f5_facts_<tag>.json
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys
import tempfile

tree = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])

sys.path.insert(0, str(tree))
spec = importlib.util.spec_from_file_location(
    "tmod", str(tree / "tests" / "test_p1c_real_bwrap.py"))
tmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tmod)

src = (tree / "tests" / "test_p1c_real_bwrap.py").read_text(encoding="utf-8")
start = src.index("def test_real_bwrap_target_cannot_open_relay_proc_fds")
match = re.search(r'probe = """\\\n(.*?)"""', src[start:], re.S)
assert match, "probe source not found"
probe = match.group(1)

with tempfile.TemporaryDirectory() as td:
    run = tmod._run_program(
        pathlib.Path(td), {"probe.py": probe},
        commands=[{"phase": "run", "argv": [tmod.RUNNER, "-s", "-B", "probe.py"]}])
    facts = run.result

out.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n",
               encoding="utf-8")
print("written", out)
