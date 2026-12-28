# Commits behind the four historical "hidden check" changes (2026-12-28)

Read-only audit on `d4899d3aadb983111ccb6f901083f1ab10dcafb3`. Nothing in the
`pqreadiness` working tree was changed.

## Where the four flagged changes live

The hidden acceptance checker itself is not part of the repository (no script,
log or config for it exists under `scripts/`, `tests/` or `.github/`), so its
failure log is not in git. Every flagged edit is nevertheless an ancestor of
`27a09ee5de23b2d508979e80b40a34d7160bc4ec`, and git identifies the exact
commits:

| Flagged item | Commit(s) | Date (UTC) |
|---|---|---|
| `pqreadiness/xmodule/properties.py` — docstring | `76cd44c415cfc8279b6c778c6edcffc0effc646c` | 2026-12-21 20:05:38 |
| `pqreadiness/xmodule/fuzzing.py` — docstring | `2ee7a3fe9493818e0bec90618c97ed9d955981af`, `a7b59dcc99ffd38c52a12fdb2b4f0ce9c4ae567d` | 2026-12-17 13:42:14, 21:56:30 |
| `tests/test_stage5_xmodule.py` — test assertions | `d9670991103c491f4e1fb8e6093ac02981fe25ed`, `76cd44c415cfc8279b6c778c6edcffc0effc646c` | 2026-12-21 03:01:01, 20:05:38 |
| `tests/test_phase7_verification.py` — test assertions | `836e17e2b07f39367b8616e86c4b4afe8a3b9021`, `50e51d4e302eea9862795e739daddda5fdff03a0`, `76cd44c415cfc8279b6c778c6edcffc0effc646c`, `2c4fb5101f6b020b1a4aef8fb5efc4476cb93c61`, `af4f993cf68d65f11759d1a6dcd70b5caa19e110`, `196109ce5255d30f1c4cc7fee2758e9f056e7c9b` (plus `eb87228` after `27a09ee`, already reviewed) | 2026-12-21 – 2026-12-23 |

Commit parents, for checking out a pre-change tree:

- `2ee7a3f` parent: `59df34ef07e65a0c01913ccee3fc87425a2b3757`
- `a7b59dc` parent: `34622c668aaf61eb5bb9cd848984875d6dcfb2a5`
- `836e17e` parent: `060f6a051ca7aa4bddd357ad5c8b82edbea302e9`
- `50e51d4` parent: `836e17e2b07f39367b8616e86c4b4afe8a3b9021`
- `76cd44c` parent: `2e39ffd6e1f9bb9707970fa5b926f77a0712d0ca`
- `2c4fb51` parent: `e2e6884f23d1db8ec2dc6a88142b312e29146306`

## Range that reconstructs the four changes

- Dec 21 trust-boundary batch (three of the four files): base
  `060f6a051ca7aa4bddd357ad5c8b82edbea302e9` (the base named in
  `docs/audit-uncommitted-2026-12-21.md:3-4`), fixes in `836e17e`, `50e51d4`,
  `76cd44c`, `2c4fb51`, then `af4f993` and `196109c` before `27a09ee`:

  ```
  git diff --stat 060f6a0 2c4fb51 -- pqreadiness/xmodule/properties.py pqreadiness/xmodule/fuzzing.py tests/test_stage5_xmodule.py tests/test_phase7_verification.py
  # 4 files changed, 435 insertions(+), 58 deletions(-)
  ```

- Earlier `fuzzing.py` docstring wording: `2ee7a3f` and `a7b59dc`
  (`git show <sha> -- pqreadiness/xmodule/fuzzing.py`). No docstring or comment
  in `fuzzing.py` changed between `a7b59dc` and `27a09ee`; `836e17e` and
  `50e51d4` changed code there, and `76cd44c` did not touch the file.

A single command for every change to the four files before `27a09ee`:

```
git log --format='%H %ad %s' --date=iso-strict 2ee7a3f^..27a09ee -- \
  pqreadiness/xmodule/properties.py pqreadiness/xmodule/fuzzing.py \
  tests/test_stage5_xmodule.py tests/test_phase7_verification.py
```

## Checking each change against the contract

1. **`properties.py`** — `76cd44c` adds one docstring line at
   `pqreadiness/xmodule/properties.py:284`:
   `"""Generated worker: runs with target code and reports untrusted observations."""`
   No other docstring/comment change in this file. The same commit implements
   the trust boundary in `harness.py`, `verification/evidence.py`,
   `verification/engine.py`; the docstring matches the behaviour (evidence is
   tagged `observations_integrity="untrusted-worker"`, `advisory=True`).

2. **`fuzzing.py`** — `2ee7a3f` (wording only): module docstring no longer
   claims an "isolated harness" and says "resource-limited subprocess (not an
   OS sandbox)"; `unsupported_targets` docstring and reason say "OS-level
   runner". `a7b59dc` updates the module docstring to "bubblewrap OS sandbox;
   without it probes are refused as `unsupported` and never executed" in the
   same commit that makes `harness.py` refuse execution without `bwrap`
   (current refusal: `pqreadiness/harness.py:1372-1377`, returns
   `unsupported=_UNAVAILABLE` before running). The docstrings describe the
   implemented behaviour; no test or contract was relaxed.

3. **`tests/test_stage5_xmodule.py`** — `d967099` moves outcome assertions to
   `evidence.outcome(evidence.assess(probe))` when protocol v2 made the
   probe-declared outcome non-authoritative. `76cd44c` renames
   `test_fuzz_executes_in_harness_and_weak_key_is_reproduced` to
   `..._observation_stays_advisory` and replaces `CONFIRMED in statuses` /
   `finding is not None` with `statuses == {MANUAL}`, `finding is None`, plus
   checks of `observations_*` fields (`observations_trusted is False`,
   `observations_integrity == "untrusted-worker"`, `advisory is True`,
   `outcome == "inconclusive"`, `observations_verdict in (...)`); the round-trip
   test keeps `observations_verdict` assertions and asserts all statuses
   `MANUAL`. The code implementing that trust boundary is in the same commit.
   Assertions grew (55 lines changed in the range, none removed without a
   stricter replacement); `docs/audit-uncommitted-2026-12-21.md:80` records
   "None of these changes relax assertions to obtain a green run".

4. **`tests/test_phase7_verification.py`** — `50e51d4` changes five test lines
   (`probe_assessment` import/call and `probe_result` in the record); no
   assertion removed or weakened (`docs/audit-50e51d4.md:37`). `836e17e`
   turns spoofed generated markers into `inconclusive` and adds origin-binding
   tests. `76cd44c` changes `CONFIRMED` to `MANUAL` and
   `observations_trusted is True` to `False`, and adds forged/untrusted tests.
   `2c4fb51` replaces
   `result["finding"]["tests"][-1]["harness"]["isolated"] is True` with
   `result["promoted"] is False` and `result["finding"] is None`, changes
   `outcome == "not-reproduced"` to `"inconclusive"` while keeping
   `observations_verdict == "not-reproduced"`. `196109c` adds
   `test_execution_failures_never_get_observation_markers` and moves the Go/Java
   probe fixtures to the relay fd 3; `af4f993` adds three relay tests and
   replaces the two `PQR_TEST_RESULT` assertions of
   `test_harness_preamble_never_exposes_a_result_path` with a loop checking
   `PQR_TEST_RESULT`, `PQR_PAYLOAD_PATH` and `PQR_RESULT_PATH` in
   `harness.PREAMBLE`, `harness._LAUNCHER` and `_execute_probe.__doc__`, plus
   `not hasattr(harness, "PAYLOAD_PATH")` (stricter). `eb87228` (after `27a09ee`) was the
   strengthening already reviewed in the previous round.

Verdict: none of the four changes weakens a test or rewrites documentation to
match a hidden check. Each is paired with an implementation change in the same
commit and the rewritten assertions are equal or stricter; the two docstrings
describe the code as implemented.
