# Second-confirmation report: tracker 98a (template)

*Copy this file, fill in every field, and post the completed copy in
the invitation thread. Attach `results/summary.json` and any failing
logs. Report discrepancies verbatim, including failures.*

## Confirmer

- Name / handle:
- Affiliation (if any):
- Relationship to the report authors and to the bound claimants
  (must be independent of both; state any connection):
- Date of run (UTC):

## Scope run

- [ ] Records scope (default `run_records_scope.py`)
- [ ] Records scope + J spot-check (`--with-jspot`)
- [ ] Stronger option: full Prellberg 802-cell recomputation
- [ ] Stronger option: full Gu2026 `fast.cpp` angular replay
- [ ] Stronger option: Paper 135 claimant verifier / enclosure
- [ ] Independent reimplementation (describe below)
- Steps skipped, and why:

## Method

- Checkers used: [ ] packet's pinned checkers  [ ] my own implementation
  (source/definitions used, repository or attachment):
- Automation / AI assistance involved (tools, what they did, what I
  reviewed myself):

## Environment

- OS / platform:
- Python version:
- NumPy version (for the y0 stage):
- C++ compiler and version (for the fresh-cell step):
- Packet source (repository + commit, or archive hash):
- `fetch_inputs.py` result (all pinned inputs hash-verified?):

## Results

Paste the final summary lines from `run_records_scope.py` here, and
attach `results/summary.json`.

| Check | Result (pass/fail/skip) | Notes |
|-------|--------------------------|-------|
| packet.pinned_hashes | | |
| packet.fetched_inputs | | |
| paper135.mass | | |
| paper135.height_maxima_1_to_6 | | |
| paper135.tail_bound | | |
| paper135.kernel_point_estimates | | |
| paper135.quadratic_clock_strip | | |
| prellberg.line_checker | | |
| prellberg.records_802 | | |
| prellberg.fresh_cell_953 | | |
| prellberg.j_spotcheck (optional) | | |
| gu2026.capacity | | |
| gu2026.corners_B0 | | |
| gu2026.kernel_identities | | |
| gu2026.bernstein_certificate | | |
| gu2026.bernstein_selftest | | |
| gu2026.controls | | |
| gu2026.claimant_endpatch_replay | | |
| gu2026.y0_angular_spotcheck | | |

## Discrepancies

*Every difference between my outputs and `expected/`, however small,
with the exact values on both sides. Write "none" only if there were
none.*

## Conclusion

*In my own words: what my run establishes, at what scope, and what it
does not establish. If my run confirms the bounds at the scope I
ran, say so; if it does not, say that instead.*
