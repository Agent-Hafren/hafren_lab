# External-review cold replay record — 2026-12-18

GitHub Actions run 50359707059 (workflow `external-review-replay.yml`),
fresh checkout, all stages cold: `capacity --json`, `corners --json`,
`kernel --json`, `bernstein`, `controls`, `y0 --grid361`. Inputs pinned
by `input-hashes.txt` (checker `88358c16…`, `v96.dat` `ef71152a…`,
`angular96.txt` `634789ba…`).

Comparisons against the deposited records (all verified before the
manuscript text was corrected):

- Capacity, corners, kernel outputs: values identical to the deposited
  stage A/B/C records.
- `bernstein_stage.json`: byte-identical (`9ef1df31…`).
- Controls: all pass.
- `y0 --grid361` (370 s): S155 maximum $3.285596$ at $(0.75,0.75)$,
  ratio $0.998703$ — unchanged at reported precision. Per-point float
  values differ from the repair-VM record by at most
  $4.4\times10^{-14}$ (cross-environment float variation; the maximum
  deviation is at a non-boundary point, and boundary-point deviations
  are no larger, confirming the boundary fix contributes exactly $0$:
  the panel integration evaluates boundary directions only on
  zero-weight degenerate panels).
- `boundary_controls` in the regenerated `y0-results.json`: boundary
  directions $(1,0)$ and $(0,1)$ at $(0.75,0.75)$ return exactly $0$
  in both integrators; the vertex-threading diagonal $(1,1)$ returns
  $834739/10000$.
- `rational_vs_float_maxdiff` $7.771561172376096\times10^{-16}$ and
  brute-force `max_abs_diff` $8.7527\times10^{-7}$, as reported in
  §C.2.4.

The regenerated `y0-results.json` (SHA-256 `0986e163…`) is deposited
in `deposit-gu2026-verification/`; this directory holds the run's
stage outputs and logs.
