# P1-C hidden-check changes — separate table (2026-12-25)

Scope: the four changes called out after failed hidden acceptance checks. This is an audit of
existing history and the current working tree only; **no file listed here was edited, restored
or reverted in this pass**. HEAD is `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`.

Sync note (2026-12-26): row 3 and §3 previously said the filter comment and
`PRLIMIT_WRITE_RESOURCES = (0, 6)` at `harness.py:108` matched HEAD policy. That was wrong:
HEAD `_install_child_filter()` (`harness.py:822-842`) allows a limit write only for
`RLIMIT_CPU` (0), and revision 8 of `P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md` (§B.6.0) sets
`PRLIMIT_WRITE_RESOURCES = (0,)`. Those two places are corrected below; the docstring changes
in row 3 remain independent and are kept.

Sync note (2026-12-26, revision 10 review): row 4 and the diff excerpt below previously said
the `tests/test_languages.py` working-tree diff was 450 insertions. The accurate count against
HEAD `4e6d37f` is **451 insertions, 0 deletions** (`git diff --numstat HEAD -- tests/test_languages.py`
→ `451 0`; working-tree blob `79b3745682d3772c1ffad598d8962eb9cea395b4`, HEAD blob
`f99376c92050`), which matches `P1C_SECOND_EXECVE_ANALYSIS_2026-12-25.md` §Revision 8. Both
places are corrected below.

Method: `git show <commit> -- <file>` for the historical change, `git diff` for working-tree
changes, then compare the changed text with the actual code and contracts in
`pqreadiness/verification/evidence.py`, `pqreadiness/xmodule/integration.py`,
`pqreadiness/xmodule/languages.py`, `pqreadiness/harness.py` and the tests. "Independent" below
means: the change is justified by the repository contract and code, not by the hidden check's
expected value. If a change only fitted an expected test value it would be listed for restore;
none of the four is.

| # | File | Change (old → new) | History | Contract checked | Independent? | Recommendation |
|---|---|---|---|---|---|---|
| 1 | `pqreadiness/xmodule/languages.py` | Top docstring: old said "Java, Kotlin and C/C++ emit the literal `unhashable` when hashing or allocation fails"; current says Java/Kotlin emit `unhashable` when a catchable digest operation fails, C/C++ also when hashing/buffer allocation fails; adds per-call `seenNames`, duplicate-observation and `unhashable` contract text | `e470f59` (2026-12-24) changed the Java/Kotlin/C/C++ wording; working tree (HEAD vs worktree) adds the duplicate/`unhashable` paragraph | Java/Kotlin/C code at `languages.py:643-759`, `:1078-1192`, `:1682-1811`: `seenNames` is populated before render/hash, duplicates become `duplicate-observation`, catchable digest failures return `unhashable`; `evidence.assess` treats mandatory observation errors as `insufficient` (`evidence.py:309-376`) | Yes: matches the implementation and documented protocol; no assertion weakened; wording clarified, not fitted | Keep; no restore needed |
| 2 | `tests/test_xmodule_integration.py` | Three existing tests changed `record["outcome"]` from `"reproduced"` / `"not-reproduced"` to `"inconclusive"`, status to `"needs-manual-review"`, and added/preserved advisory fields (`observations_verdict`, `advisory is True`) | Commit `2c4fb51` (2026-12-21, "preserve observation verdicts and pin trust boundary"), after `76cd44c` introduced untrusted-worker evidence | `pqreadiness/verification/evidence.py:371-376`: `outcome()` returns `"inconclusive"` unless `observations_trusted is True`; `integration.py:425-443` sets `observations_trusted: False`, `advisory: True`; `harness.py:72` `OBSERVATIONS_INTEGRITY = "untrusted-worker"` | Yes: this is the existing trust boundary, not a fit to a hidden test. The advisory observation verdict is kept (`observations_verdict == "reproduced"` / `"not-reproduced"`), so no signal was lost; one check became stricter (`status == "needs-manual-review"` instead of `!= "confirmed"`) | Keep; no restore needed |
| 3 | `pqreadiness/harness.py` | Docstrings/contract comments: `finish_evidence` changed from "Write structured probe evidence (pqreadiness-probe/2). The outcome is derived by the verification engine from the observations, never here." to "Report raw probe observations on stdout as untrusted worker testimony."; `_parse_payload` and `_execute_probe` wording updated to "untrusted testimony/data"; later filter comments (`RLIMIT_CPU`/`RLIMIT_NPROC`, arch/x32, prlimit64) updated in `8d5dd00` and working tree; `2c4fb51` changed one payload error message | `76cd44c` (2026-12-21), `2c4fb51` (2026-12-21), `8d5dd00` (2026-12-24), `e470f59` (2026-12-24), plus working tree | `harness.py:72` `OBSERVATIONS_INTEGRITY = "untrusted-worker"`; `_parse_payload` strict single-frame parser; `_execute_probe` treats worker stdout as untrusted; `evidence.py:371-376` derives outcome from trusted assessment; filter comments match `_build_process_filter` (`harness.py:95-175`, `192-231`) | Yes for the docstrings: they describe the trust boundary already implemented in the same code; no behaviour change and no test expectation fitted. **Correction (2026-12-26):** the filter constant/comment at `harness.py:108` (`PRLIMIT_WRITE_RESOURCES = (0, 6)`, "lowering only") does **not** match HEAD `_install_child_filter()` (`harness.py:822-842`, write only for `RLIMIT_CPU` 0, no lowering check) and contradicts revision 8 (§B.6.0, `(0,)`). This is an unstaged working-tree divergence from HEAD policy, not a docstring fitted to a hidden check | Docstring changes: keep. `PRLIMIT_WRITE_RESOURCES = (0, 6)` and the "lowering only" comment: fix in the unstaged working tree to `(0,)` (no lowering comment) before P1-C is implemented or committed |
| 4 | `tests/test_languages.py` | Two existing tests changed: `test_generated_probe_runs_inside_real_sandbox` `outcome == "reproduced"` → `"inconclusive"` plus `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `advisory is True`, `probe_result["protocol"] == "pqreadiness-probe/2"`, `assess(...).verdict == "violation"`; `test_changing_value_is_not_reproduced_inside_real_sandbox` `outcome == "not-reproduced"` / `status != "confirmed"` → `inconclusive` / `needs-manual-review` / `advisory is True` / `verdict == "holds"`; helper `_probe_outcome` now returns advisory outcome from `assess` instead of `evidence.outcome()` | Commit `76cd44c` (2026-12-21, "collect probe results over framed stdout and keep worker observations advisory (AUD-01)") | `evidence.py:371-376` (untrusted observations are always `inconclusive` at record level, advisory verdict preserved); `integration.py:425-443`; `harness.py:72`; `languages.py` duplicate/observation path | Yes: same trust boundary as #2, plus assertions added that preserve the probe's own verdict (`violation` / `holds`). Working-tree diff for `tests/test_languages.py` is **additions only** (451 inserted lines, 0 deleted vs HEAD; `git diff --numstat HEAD -- tests/test_languages.py` → `451 0`); no existing assertion was changed in the working tree | Keep; no restore needed |

## Exact diffs and evidence

### 1. `pqreadiness/xmodule/languages.py`

Commit `e470f59` changed the top docstring wording; the working tree extends it (not committed):

```diff
- digest operation fails; C/C++ also when hashing or buffer allocation fails.  Property
+ recorded in the call's ``observation_errors`` map as ``duplicate-observation``.
+ A render failure or changed value cannot hide the duplicate or cause a later
+ value to be accepted as the observation.
```

Current contract text says `unhashable` is an observation failure, not an observed value, and
that mandatory observation errors make `evidence.assess` return `insufficient`
(`languages.py:17-24`). The Java/Kotlin/C implementations use `seenNames` before rendering or
hashing (`languages.py:643-693`, `:1078-1127`), emit `:"duplicate-observation"` /
`:"unhashable"` in the serialized maps (`:742-759`, `:1174-1192`, `:1795-1811`), and C/C++
return `"unhashable"` only on failed hashing/allocation (`:1682-1705`). The docstring therefore
describes code that is actually present; it was not shaped around a hidden expected string.

### 2. `tests/test_xmodule_integration.py`

Commit `2c4fb51` (`git show 2c4fb51 -- tests/test_xmodule_integration.py`) changed existing
assertions:

```diff
 def test_a_static_iv_is_reproduced_by_running_the_function(...):
-    assert record["outcome"] == "reproduced"
-    assert record["status"] == "confirmed"
+    assert record["outcome"] == "inconclusive"
+    assert record["status"] == "needs-manual-review"
+    assert record["observations_verdict"] == "reproduced"
+    assert record["advisory"] is True

 def test_a_fresh_iv_is_refuted_and_the_value_never_reaches_the_record(...):
-    assert record["outcome"] == "not-reproduced"
-    assert record["status"] == "rejected"
+    assert record["outcome"] == "inconclusive"
+    assert record["status"] == "needs-manual-review"
+    assert record["observations_verdict"] == "not-reproduced"
+    assert record["advisory"] is True

 def test_a_static_nonce_is_confirmed_end_to_end(...):
-    assert records[0]["outcome"] == "reproduced"
-    assert records[0]["status"] == "confirmed"
+    assert records[0]["outcome"] == "inconclusive"
+    assert records[0]["status"] == "needs-manual-review"
+    assert records[0]["observations_verdict"] == "reproduced"
+    assert records[0]["advisory"] is True
```

The contract in `evidence.py:371-376` is explicit: `outcome()` returns `"inconclusive"` when
`observations_trusted is not True`; `integration.evaluate` sets
`"observations_trusted": False` and `"advisory": True` (`integration.py:425-443`). The tests
still check the underlying verdict through `observations_verdict`. This is a deliberate
trust-boundary pin, not an assertion weakened to pass a hidden check. Current working tree has
no modifications in this file.

### 3. `pqreadiness/harness.py`

Commit `76cd44c` (`git show 76cd44c -- pqreadiness/harness.py`) changed contract docstrings:

```diff
 def finish_evidence(property_id, calls, variable="", target="", detail=""):
-    """Write structured probe evidence (pqreadiness-probe/2).  The outcome is
-    derived by the verification engine from the observations, never here."""
+    """Report raw probe observations on stdout as untrusted worker testimony."""

 def _execute_probe(...):
-    """Launch one probe in the OS sandbox and return the unsealed record."""
+    """Launch one worker in the OS sandbox; its stdout is untrusted testimony."""
+def _parse_payload(raw: bytes) -> tuple[dict | None, str]:
+    """Strict single-frame payload parser; worker output is untrusted data."""
```

The trust-boundary constant `OBSERVATIONS_INTEGRITY = "untrusted-worker"` is at
`harness.py:72`. `2c4fb51` changed one payload error message; `8d5dd00` and working-tree edits
updated process-filter comments (arch table, x32 check, `prlimit64` resource handling). The
docstring and trust-boundary comment changes are descriptive for behavior already implemented;
no assertion is involved.

Correction (2026-12-26): the working-tree filter policy is **not** in sync with the contract.
`harness.py:108` has `PRLIMIT_WRITE_RESOURCES = (0, 6)  # RLIMIT_CPU, RLIMIT_NPROC
(lowering only)`. HEAD `_install_child_filter()` (`harness.py:822-842`) allows a
`prlimit64` write only for resource 0 (`RLIMIT_CPU`) and denies resource 6 (`RLIMIT_NPROC`)
writes (`harness.py:835-842`); it has no lowering check (the BPF filter cannot read the
`struct rlimit`). Revision 8 §B.6.0 fixes the design constant to `(0,)` and
`tests/test_p1c_process_isolation.py` item 12 pins `(0,)`. The unstaged working-tree
`(0, 6)` is a behavior divergence that predates this docstring audit and must be changed to
`(0,)` (removing the false "lowering only" comment) before P1-C is committed. Nothing in this
pass edits `pqreadiness/harness.py`.

### 4. `tests/test_languages.py`

Commit `76cd44c` (`git show 76cd44c -- tests/test_languages.py`) changed existing assertions in
`test_generated_probe_runs_inside_real_sandbox` and
`test_changing_value_is_not_reproduced_inside_real_sandbox`, and changed `_probe_outcome`:

```diff
 def _probe_outcome(result) -> str:
+    # Worker-reported observations are untrusted testimony: evidence.outcome()
+    # always says "inconclusive".  These tests verify the generated probe itself,
+    # so they read the advisory verdict the engine derives from the observations.
     if result.get("protocol") == "pqreadiness-probe/2":
-        return evidence.outcome(evidence.assess(result))
+        assessed = evidence.assess(result)
+        return evidence.VERDICT_OUTCOME.get(str(assessed.get("verdict")), "inconclusive")

 def test_generated_probe_runs_inside_real_sandbox(...):
-    assert record["outcome"] == "reproduced"
+    assert record["outcome"] == "inconclusive"
+    assert record["observations_trusted"] is False
+    assert record["observations_integrity"] == "untrusted-worker"
+    assert record["advisory"] is True
+    assert record["probe_result"]["protocol"] == "pqreadiness-probe/2"
+    assert evidence.assess(record["probe_result"])["verdict"] == "violation"

 def test_changing_value_is_not_reproduced_inside_real_sandbox(...):
-    assert record["outcome"] == "not-reproduced"
-    assert record["status"] != "confirmed"
+    assert record["outcome"] == "inconclusive"
+    assert record["status"] == "needs-manual-review"
+    assert record["advisory"] is True
+    assert evidence.assess(record["probe_result"])["verdict"] == "holds"
```

Working-tree `git diff -- tests/test_languages.py` is additions only (451 lines inserted,
0 deleted vs HEAD); new tests cover duplicate ordering and observation errors. The existing assertions
were not touched in the working tree.

## Conclusion

None of the four changes needs restoring: #2 and #4 replace a trust-boundary-violating
`confirmed` expectation with the documented `inconclusive`/`needs-manual-review` result while
retaining the engine-derived observation verdict; #1 and #3 update docstrings/comments to state
the actual `seenNames`/`unhashable` and untrusted-worker contracts. If a later review disagrees
with the untrusted-worker boundary itself, that is a contract decision in
`evidence.py`/`integration.py`, not a reason to restore these tests. No hidden-check file was
modified in this pass.

Sync note (2026-12-26): #1, #2 and #4 are unchanged. For #3 only the docstring changes are
kept; the working-tree `PRLIMIT_WRITE_RESOURCES = (0, 6)` and its "lowering only" comment are
not a hidden-check change and are corrected as described in row 3 and §3.
