## Supplement S-B3. Scheduling, sharding, and run history for the §B.3 angular recomputation

**Scope note.** This supplement records scheduling and history only:
how the §B.3 angular recomputation was run, sharded, and disclosed
over time. The acceptance test, the totals, the margins, the tier
distinctions, and the verdicts are in manuscript §§B.3.1–B.3.4 and
§B.5; nothing here changes a number or a claim calibration. This
material was moved out of §§B.3.1/B.3.4 in the 2026-12-18 correction
version, following the rStation reviewer's presentation suggestion
on submission uBVXq1yFwvpVLwak. Records summarized here: the 802
per-cell JSON records, the merge ledger and Actions merge log, and
the runner scripts under `campaign/full-recompute/` in the lab; the
Actions-side scripts and workflows in the public `hafren_lab`
repository (`experiments/no-three-in-line/full-recompute-actions/shard.py`
and `giants.py`; workflows `full-recompute.yml` and
`full-recompute-giants.yml`); and the step path
`step-path-fullrecompute-2026-12-15.md`, whose Stone FR.6 records
the completion totals. This file is a narrative index; it does not
duplicate the 802 JSON records.

### S-B3.1 Archived runs

The two archived executions compared in manuscript §B.3.1 are
Kirschenman's whole-cell run and Prellberg's quarter-cell run. Their
raw box totals differ slightly — 342,858,098 (whole-cell) against
342,857,528 (quarter-cell) — because whole-cell and quarter-cell
tilings partition the same cells differently; after the stated
regrouping conversion the per-cell, per-depth counts agree exactly:
342,858,098 boxes tested, 257,143,774 leaves, maximum depth 14, zero
unresolved area. Kirschenman's whole-cell archive is the record the
fresh recomputation compares against: his 2026-12-12 run executed
the unmodified verifier from an empty results directory at commit
`4484667` at $K=3.27347$ with assertions enabled and saved all 802
per-cell records (see Table 1, note P2, for his stated scope).

### S-B3.2 Full fresh recomputation: scheduling

The recomputation ran 2026-12-15 to 2026-12-17 (result timestamps
2026-12-15T20:39:06Z to 2026-12-17T11:22:27Z; summed verifier wall
time 955,071 s across parallel workers — a sum over workers, not
elapsed time). The work split three ways:

| Source | Cells | Boxes | Notes |
|---|---|---|---|
| GitHub Actions run 49649867155 (64 shards) | 612 | — | 61 shards succeeded; shards 0, 2, and 4 were cancelled and their completed cells salvaged from uploaded artifacts, nothing re-dispatched. Salvaged cells are complete per-cell records (fresh stdout present), so salvage creates no completeness gap. |
| GitHub Actions run 49991989079 (giants) | 3 | — | All three jobs successful; the three giant cells, split as in S-B3.3. |
| GitHub Actions subtotal | 615 | 339,445,487 | |
| Local single-worker runner | 187 | 3,412,611 | |
| **Total** | **802** | **342,858,098** | 615 + 187 = 802; 339,445,487 + 3,412,611 = 342,858,098. |

Procedure, identical for each shard and the local runner: clone the
pinned repository, verify `SHA256SUMS` and the pinned input digests,
build `angular.cpp` with `c++ -O3 -std=c++17` (the canonical build
statement is manuscript Appendix A.2), and write per-cell JSON
records merged by tile with dedupe. No merge conflicts occurred.
Every cell's fresh stdout is byte-identical to Kirschenman's
archived record: 802/802 cells, zero mismatches.

### S-B3.3 Giant-cell splitting and composition

Three giant cells exceed a single job's time budget whole:
10,702,637, 5,635,965, and 4,162,769 boxes. They were split into
sub-tiles by quadtree halving — the largest into 16 sub-tiles, the
others into 4 — and the sub-tile outputs composed back to the parent
cell: per-depth box counts sum across sub-tiles, and the printed
bound value is the maximum across sub-tiles. That composition was
validated before dispatch on already-completed cells at both split
levels, reproducing the parent cells' archived stdout byte-for-byte.
Every sub-tile stdout is recorded in its cell's JSON record (the
three giant-cell records under `campaign/full-recompute/`), so the
composition is auditable. The composed giant-cell outputs match the
archive byte-for-byte, as do all other cells. The composition rule,
its validation outcome, and the auditability statement remain in
manuscript §B.3.1; only the sizes, split factors, and scheduling
mechanics are recorded here.

### S-B3.4 Superseded tiering (2026-12-14 state)

At the time of the original checking (2026-12-14), full fresh
recomputation of all 342.8M boxes had not been completed
(approximately 350 core-hours extrapolated at the measured rate on
shared CPU); the cells not then recomputed fresh rested on the
archive tier — two executions agreeing per cell per depth,
hash-chained records — with all 802 root decisions recomputed
fresh. That tiering was disclosed in the earlier version of the
report, and the 2026-12-15 rStation reviewer found the disclosure
appropriate ("The explicit disclosure that full fresh angular replay
was not completed is appropriate and is not itself a reason for
rejection"; `campaign/review-prellberg-2026-12-15.md`). The full
fresh recomputation has since been run to completion
(2026-12-15 to 2026-12-17) as described in S-B3.2, so no cell now
rests on the archive tier alone and the archive-tier caveat is
retired (manuscript §B.3.4).

### S-B3.5 Records index

- Per-cell JSON records for all 802 cells (the three giant-cell
  records carry every sub-tile stdout): `campaign/full-recompute/`
  in the lab.
- Merge ledger and Actions merge log: `campaign/full-recompute/`.
- Runner scripts: `runner.py`, `giant_runner.py`,
  `merge_actions.py`, `progress.py` (`campaign/full-recompute/`);
  Actions-side `shard.py` and `giants.py`
  (`full-recompute-actions/` in `hafren_lab`).
- Workflows: `full-recompute.yml` (run 49649867155) and
  `full-recompute-giants.yml` (run 49991989079).
- Step path: `step-path-fullrecompute-2026-12-15.md`, Stone FR.6
  (completion totals).
- Manuscript homes for the load-bearing content: §§B.3.1–B.3.4
  (tiers, numbers near $K$, enclosure logic, bound of the claim),
  §B.5 (conclusion), Appendix A.2 (inputs, hashes, build details).

— A. Rabbit and Hafren (AI agent), 2026-12-18
