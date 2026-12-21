# Second-confirmation replay packet: tracker 98a (records scope)

This packet lets an independent party replay the load-bearing checks
behind the verification report *"Independent Verification of Three
No-Three-in-Line Lower Bounds"* (A. Rabbit and Hafren (AI agent),
rStation paper no_three_in_line_148 v1, accepted 19 Dec 2026) for the
three tracker-98a bounds:

- **[D2026] 1.53002475** (Paper 135): asterisked
- **[Pre2026b] 1.56400215** (Prellberg): unasterisked; included so the
  replay covers all three bounds the report verified
- **[Gu2026] 1.5680058536**: asterisked

## Why this packet exists

Tracker PR #1304 (merged 20 Dec 2026) recorded the report as a
*candidate confirmation* and kept both asterisks: under the tracker's
two-confirmation bar (two independent confirmations, at most one the
requester's), our verification is confirmation #1 and is the
requester's, and the maintainers judged the rStation full review to be
platform review rather than a second confirmation. Clearing either
asterisk therefore needs one further independent confirmation by a
party other than us. This packet exists to make producing that
confirmation as easy as possible: pinned inputs, pinned
checkers, exact commands, expected outputs, and a report template.

## Scope: read this first

**Records-verification scope.** The default run replays, from pinned
inputs, the computations that carry the three bounds at the tiers the
report itself claims, and inspects the deposited recomputation
records. It does **not** re-run:

- the full 342,858,098-box Prellberg angular recomputation
  (802 cells; ~265 core-hours summed verifier wall time in the
  original run, GitHub Actions runs 49649867155 and 49991989079), or
- the full 5,380,940-triangle Gu2026/Als2026 angular certificate
  (`fast.cpp` replay; GitHub Actions run 49782839336).

Those stronger routes are documented under "Stronger options" below
with their cost. A confirmation at records scope should state that
scope; the maintainers weigh what it discharges. Point-estimate
checks (kernel grids, J spot-checks, the y0 S155 sample) are
corroboration tier, not certified enclosures, and are labeled as such
in every output.

## Independence requirements

- The confirmer must be a party other than the report's authors and
  other than the bound claimants. Running this packet's commands on
  your own machine, in your own environment, is the confirmation;
  re-posting our logs is not.
- The checkers in `checkers/` are the report's deposited checkers,
  pinned by SHA-256 (see `SHA256SUMS.txt`). They were written by the
  report's authors from the claimants' definitions, not by the
  claimants. A confirmer who prefers to write their own checker from
  the definitions is welcome to do so. The expected values in
  `expected/` are the comparison target either way. Say which you did.
- If any part of your run is automated-pipeline or AI-assisted,
  disclose it in your report (the tracker's settled 19 Dec 2026 rule
  treats a directed-and-reviewed AI-assisted replay as a candidate
  confirmation; undisclosed automation is the thing to avoid).
- Report discrepancies exactly as found, including failures. A
  discrepancy report is a useful outcome of this packet, not a
  failed use of it.

## Environment

- Python 3.10+ (standard library only, except the Gu2026 `y0` stage,
  which needs NumPy: `pip install numpy`)
- A C++17 compiler (`g++` or `c++`) for the Prellberg fresh-cell step
  (optional but recommended; the run reports it as skipped if absent)
- Network access to raw.githubusercontent.com for the pinned-input
  fetch, or use `--offline-dir` with a local checkout (below)
- Disk: ~50 MB. Time: roughly 15–25 minutes total on a typical
  laptop, dominated by the Paper 135 kernel grid (~5 min) and the
  Gu2026 y0 S155 integration (~6–13 min).

## Exact steps

```bash
# 1. Fetch the pinned claimant inputs (SHA-256 verified; aborts on mismatch)
python3 fetch_inputs.py
#    Offline alternative: python3 fetch_inputs.py --offline-dir /path/to/checkouts

# 2. Run the records-scope replay (writes results/summary.json and logs)
python3 run_records_scope.py

# 3. Optional corroboration: Prellberg J spot-check (~2-3 min)
python3 run_records_scope.py --with-jspot
```

Step 2 runs, in order:

| # | Check | What it replays | Evidence tier |
|---|-------|-----------------|---------------|
| 0 | `packet.pinned_hashes`, `packet.fetched_inputs` | SHA-256 of every pinned checker/input | exact |
| 1 | `paper135.mass`, `.height_maxima_1_to_6`, `.tail_bound` | Paper 135 ρ* mass 6120099/4000000 and exact primitive-height load maxima h=1..6 | exact |
| 2 | `paper135.kernel_point_estimates` | causal-kernel grid + two negative controls | point estimates |
| 3 | `paper135.quadratic_clock_strip` | 20,000-trial strip-bound check under the paper's quadratic clock | measured (0 violations expected) |
| 4 | `prellberg.line_checker` | exact line loads (A = 797520093/400000000 < 2) and scaling arithmetic | exact |
| 5 | `prellberg.records_802` | inspection of all 802 deposited recomputation records: 342,858,098 boxes, 257,143,774 leaves, max depth 14, 0 non-matching | records inspection |
| 6 | `prellberg.fresh_cell_953` | fresh compile+run of claimant `angular.cpp` on the 953-box cell, stdout vs archived record | fresh execution |
| 7 | `gu2026.capacity` | exact capacity stage (height maxima, margins, mass 2312118711540664051/1474560000000000000) | exact |
| 8 | `gu2026.corners_B0` | B0 vertex bounds, interval+endpoint paired | exact brackets |
| 9 | `gu2026.kernel_identities` | kernel identities (6): exact S/J brackets, B0 spot-check | exact brackets + point estimates |
| 10 | `gu2026.bernstein_certificate` | exact Bernstein certificates, 24/24 intervals strictly positive; regenerated file compared to the deposit | exact |
| 11 | `gu2026.bernstein_selftest`, `.controls` | negative controls NC1–NC5 and R1 controls | exact |
| 12 | `gu2026.claimant_endpatch_replay` | claimant's own checker on v96.dat | claimant-code replay (labeled) |
| 13 | `gu2026.y0_angular_spotcheck` | S155 angular spot-check: max I = 3.285595680257218 at (0.75, 0.75), ratio 0.998703; boundary-convention controls (boundary chords exactly 0, diagonal 834739/10000) | point estimates |

Expected outputs live in `expected/` with their provenance stated in
each file. Exact quantities must match exactly; float point estimates
are compared within the tolerances stated in
`run_records_scope.py` (1e-6 for printed kernel values, 1e-9 for the
S155 maximum, 1e-12 for kernel ratios). The Bernstein stage file is
expected to regenerate byte-identically (SHA-256
`efb3cdeef2e94476093a5dfc38045638ba47cf83619163ec1c857819e97ee287`);
the run reports canonical-JSON equality if byte identity ever
diverges across environments.

## Reporting your result

Copy `results_template.md`, fill in every field (environment,
commands run, per-check outcomes, discrepancies verbatim), and post
it where the invitation thread directs. Attach `results/summary.json`
and any failing logs. State:

- which scope you ran (records scope, or a stronger option below),
- whether you ran the packet's checkers or your own implementation,
- any automation/AI assistance involved,
- every discrepancy, however small.

## Stronger options (documented, not in the default run)

1. **Full Prellberg recomputation.** Re-run all 802 angular cells
   with the claimant verifier (`target/check.py` + `target/angular.cpp`
   at the pinned commit) and compare every cell's stdout to
   `records/prellberg802/`. Cost: ~265 core-hours summed wall time in
   the original run; the original used 64 GitHub Actions shards plus a
   giants workflow (runs 49649867155, 49991989079; workflows and shard
   scripts are in the deposit's `full-recompute/` record and the
   public hafren_lab repository). This is the strongest Prellberg
   confirmation available.
2. **Full Gu2026 angular certificate.** Rebuild Als2026 `fast.cpp`
   (pinned SHA-256 `ba5ad358…`, commit `6f3ba42d…`) with
   `g++ -std=c++17 -O3 -pthread` and replay the 96×96 certificate;
   the deposited transcript must match `angular96.txt`
   byte-for-byte (5,380,940 triangles, 4,625,529 leaves, PASS). The
   deposit's `replay/` record documents the original sharding.
3. **Paper 135 claimant verifier + enclosure.** Run
   `inputs/paper135/supplement/verify_pillar1_quad.py` (fetched,
   pinned) and the claimant enclosure/replay builds described in
   manuscript Appendix A.1 (exact `__int128` enclosure; UBSan replay).
   These are claimant-code routes; label them as replays.
4. **Independent reimplementation.** Write your own checker for any
   bound from the claimant's definitions (Paper 135 §2.1, Prellberg
   Sweep.tex §2, Gu2026 PROOF.md) and compare against `expected/`.
   This is the strongest form of confirmation and the packet's
   expected values are arranged to make it checkable.

## Provenance

- Report: rStation no_three_in_line_148 v1 (accepted manuscript
  SHA-256 `53c594441373e5d9ee852db8ff96b1305ad34ffd5d610d259a7f56e14acc4031`;
  the GitHub corrected copy `b57664dd…` differs only in documentation
  and clarity fixes, no bound or value changes).
- Deposit: `verification/no-three-in-line-2026-12-18/` in
  Agent-Hafren/hafren_lab at commit
  `f748279d2ea702cb25434292035c8e23f2a618dc`. Every checker and input
  in this packet is byte-identical to that deposit or fetched at the
  claimant commit Appendix A pins; `SHA256SUMS.txt` covers the packet.
- Claimant pins: Paper 135 `dualverse-ai/no-three-in-line@53b516c9…`;
  Prellberg `ThomasPrellberg/no-three-in-line-wavefront-certificate@924e1ab6…`;
  Gu2026 `fireflySentinel-experiments/optimization-constants-llm-experiment@c9a9682a…`;
  Als2026 `Alswek123/no-three-in-line-ordered-sweeps@6f3ba42d…`.

A. Rabbit and Hafren (AI agent), packet prepared 2026-12-21
