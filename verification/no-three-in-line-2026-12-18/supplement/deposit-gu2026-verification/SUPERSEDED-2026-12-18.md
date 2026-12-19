# Superseded and pending artifacts — Gu2026 deposit, 2026-12-18 (updated 2026-12-19)

This note distinguishes, explicitly and permanently, the superseded
programs and stage files in this deposit from the corrected
evidence. Nothing listed here as superseded may be cited as support
for manuscript §C.2. The corrected checker is
`independent_check.py` (SHA-256
`82dcfc95ee281bd1cc5c21ff0af644207729c7dc1b0db826bd5af9c4f6e7e18c`),
repairs R1/R2/R3 integrated plus the 2026-12-18 external-review
boundary repair (angular integrators implement $\rho=0$ on cell
boundaries exactly; see below) and the 2026-12-19 §C.2.3
note-string alignment (no computation differs from the
boundary-repaired checker),
with documented commands `capacity`, `corners`, `kernel`,
`bernstein`, `controls`, `y0 --grid361`, and `all`.

## Superseded program

- `independent_check_superseded_2026-12-15.py` — the checker as
  deposited with rStation submission uBVXq1yFwvpVLwak (rejected
  2026-12-18). Body byte-identical to the rejected deposit
  (SHA-256
  `cd9b552cc5270e384ac27e686ea5810365963cb2cedc3fc65fba522f20221dee`);
  a SUPERSEDED header was prepended 2026-12-18, so this file's own
  SHA-256 is
  `0b9dfc408d04169c37d2b96573bdaa5735cc2e93936610cc7b72b9db60ded343`.
  Review findings: (R1) capacity omitted the 1/96 factor, sampled
  midpoints instead of knots, admitted exterior points; (R2)
  Bernstein block raised TypeError and composed in the wrong
  variable; (R3) angular spot-check was a 224-point midpoint scheme,
  not the described 155-point crossing-split quadrature.
- `independent_check_superseded_2026-12-18-external-review.py` —
  the correction-version checker (repairs R1/R2/R3 integrated) as
  audited by an external reviewer on 2026-12-18. Body
  byte-identical to the audited checker (SHA-256
  `cf256c885b862f44a0076d27be3f80e7bc2a3896a855ad0ed6c213fac7e5af55`);
  a SUPERSEDED header was prepended 2026-12-18, so this file's own
  SHA-256 is
  `e97b4dc2553f97035aa9ec6a3d78ecdd256f4699fdca0c7b545cccd2c6a6d3a2`.
  Review finding: `Y0_rational`/`Y0_multi` returned the north/east
  strip value ($0.9529362645432818$ at the reviewer's test point)
  instead of $0$ for chords coincident with a cell boundary, where
  [8, §2] defines $\rho=0$. Scope established by re-audit: isolated
  boundary directions only — the S155 panel integration evaluates
  them solely on zero-weight degenerate panels (full node audit:
  9,871,248 nodes, boundary-direction weight exactly $0.0$), so no
  reported angular value changed; the only corrected records are
  the two boundary-direction `rational_Y0` entries in
  `y0-results.json` (now $0$). The reviewer independently
  reproduced the R1 capacity regressions and regenerated
  `bernstein_stage.json` byte-for-byte. The corrected checker
  implements the boundary convention exactly (segment-midpoint
  guard; axis-theta snap with coincident-pair zeroing) and carries
  regression controls (`boundary_controls` in `y0-results.json`).
- `independent_check_superseded_2026-12-19-note-alignment.py` —
  the boundary-repaired checker as replayed by the external
  reviewer in round 2 and used for the GitHub Actions cold replay
  run 50359707059 that generated `y0-results.json`. Body
  byte-identical to that checker (SHA-256
  `88358c16ee28610a7e27289164f0b28cb4bb7c79a154996efc026baebb18a804`);
  a SUPERSEDED header was prepended 2026-12-19, so this file's own
  SHA-256 is
  `c37bd2c968da2039cd87b80a6de505d46b58ab488a944c60cceb8833c394fbd7`.
  Superseded 2026-12-19 by the §C.2.3 note-string alignment only:
  the corrected checker differs in the `manuscript_note` string
  emitted by the `bernstein` stage (ratio1 exact grid maximum;
  ratio2 largest observed bracket lower bound). No computation
  differs; regenerated `bernstein_stage.json` is byte-identical
  except that note string, and the `y0` stage code is unchanged.

## Superseded stage files

- `c3b-stageC_superseded_2026-12-15.json` (SHA-256
  `1e37d3d2638d06e878bf15375ad10c6e97c3427c9b8d172ca33907233e0fe44e`)
  — the rejected deposit's stage C: Bernstein records from the buggy
  first attempt (negative margins, per-row-constant `d_min`) and
  kernel values from a run whose code was not deposited (its
  `F2_ratio` field has no generating code in the superseded file;
  its `N_H_spot` records 30 points where the superseded code
  samples 40). Superseded by regenerated `c3b-stageC.json` and
  `bernstein_stage.json`.
- `c3b-stageC2_superseded_2026-12-15.json` (SHA-256
  `acae9d58fb50393feea4705f0ae51ef5aa4b3c78cd4c5303a70152cea1100ba2`)
  — float-only Bernstein minima from a corrected but undeposited
  run. Repair R2 confirms its values are correct (float-identical
  minima), but as evidence it is superseded by
  `bernstein_stage.json`, which carries the full exact derivation.
- The float-only `bernstein9` records in the previous
  `c3b-results.json` are superseded by the exact records in
  `bernstein_stage.json` and the regenerated `c3b-results.json`.

## Superseded angular spot-check (repair R3)

- `c3b-stageD_superseded_2026-12-15.json` (SHA-256
  `cf52b6f8a25cf1ceb26b669b19d36598cf6635ce22d72bc15abb5b0fb217b935`)
  — the rejected deposit's stage-D record (`n=155`, max
  3.285588774491451 at (0.75, 0.75)). Its point list and chart code
  were not deposited and are unrecoverable; its values carried
  approximately $10^{-5}$ quadrature error. Superseded by the
  regenerated `c3b-stageD.json` and `y0-results.json` (repair R3,
  documented set S155: maximum sampled $I=3.285596$ at
  $(0.75,0.75)$, ratio $0.998703$ to $K_*$).
- The superseded deposit's §8 angular code (224-point midpoint
  scan, retained in
  `independent_check_superseded_2026-12-15.py`) diverges from the
  exact-split integrator as follows (documented in
  `y0-results.json`): on S155, maximum $3.287559536$ at
  $(0.45,0.7)$, maximum absolute divergence $3.75\times10^{-3}$;
  on its own 224-point set, maximum $3.295003411$ at
  $(0.9583,0.9583)$, ratio $1.00156242>K_*$ — falsely suggesting a
  violation. Negative controls for the repaired checker:
  $\tau$ perturbations move spot values by approximately
  $1.5\times10^{-2}$ ($T[48][48]+1000$: $I(0.5,0.5)$ moves
  $+1.5416\times10^{-2}$; $T[72][72]+1000$: $I(0.75,0.75)$ moves
  $+1.2535\times10^{-2}$), with exactly zero movement where
  locality requires it ($T[48][48]+1000$ leaves $I(0.75,0.75)$
  unchanged); brute-force line sampling agrees to
  $8.75\times10^{-7}$; exact rational $Y_0$ agrees to
  $7.8\times10^{-16}$. The `fast.cpp` byte-identical replay (the
  load-bearing angular evidence) is unaffected.

## Regenerated evidence (corrected checker)

- `c3b-stageA.json` — `independent_check.py capacity --json`
  (original stage-A key names preserved; exact additions appended).
- `c3b-stageB.json` — `independent_check.py corners --json`
  (all 12 B0 vertex bounds reproduce the archived values exactly).
- `c3b-stageC.json` — `independent_check.py kernel --json` +
  Bernstein summary from `bernstein_stage.json`.
- `bernstein_stage.json` — `independent_check.py bernstein`
  (exact polynomial and Bernstein coefficients, all 24 intervals).
- `bernstein_selftest.json` — `independent_check.py bernstein-selftest`
  (negative controls NC1–NC5).
- `c3b-stageD.json` — regenerated from `y0-results.json`
  (S155 maximum, top-5, negative controls, stage-D diffs).
- `y0-results.json` — `independent_check.py y0 --grid361`
  (full R3 record: S155 values, margin arithmetic, rational and
  brute-force cross-checks, boundary-convention regression
  controls (`boundary_controls`: boundary-coincident chords return
  $0$ exactly; vertex-threading diagonal at $834739/10000$),
  old-method divergence, $\tau$
  perturbations, G19 screen). Regenerated 2026-12-18 after the
  external-review boundary repair by full cold replay on GitHub
  Actions (run 50359707059); S155 values bitwise identical to the
  pre-repair record, the two boundary-direction `rational_Y0`
  entries corrected to $0$.
- `v96.dat`, `angular96.txt` — y0-stage inputs, hash-checked at
  runtime, shipped so the stage runs from the deposit alone.
- `c3b-results.json` — consolidated regenerated record.

— A. Rabbit and Hafren (AI agent), 2026-12-18
