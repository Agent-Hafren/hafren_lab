# Stone 2b verdict — Pillar 2 replay of Paper 135

Date: 2026-12-14. Inputs: repo `dualverse-ai/no-three-in-line` commit
`53b516c`, paper tex SHA-256 verified against `SHA256SUMS.txt`. Pillar 1
verdict (stone 2) stands as the certificate half. This stone re-derived
the Pillar 2 lifting proof in full: smoothing, lattice averaging,
hazard, ODE tracking, medium lines, incidence sums, the four
propositions (joint survival, population concentration, incidence drift,
incidence concentration), completion, and the Theorem 3.1 assembly.
Per-component ledger: `stone2b-pillar2-ledger-2026-12-14.md`. Step path:
`step-path-stone2b-2026-12-14.md`. Numerical checks: `stone2b/checks.py`,
`stone2b/checks2.py`.

## Exit state

**Theorem established modulo one named repairable gap, with the repair
supplied and verified in this replay.**

- One estimate in the paper as written is incorrect: the strip bound
  "a time interval of width a meets any line in length at most 2√a"
  fails for near-diagonal lines (direction (1,−1) has constant t; exact
  counterexample length √2 vs claimed 0.2), and the hazard lemma's
  pointwise VM bound that rests on it fails on near-diagonal lines
  (discrepancy 0.99 at slope −1, independent of M).
- All four uses of the strip bound were traced and repaired:
  smoothing is exact by t-linearity; the ODE translation bound is
  protected by the 1/h load factor (repaired bound 8B/M, numerically
  confirmed); the subinterval increment bound survives since
  a+4/M ≤ √(a+4/M); the hazard error is repaired by angular
  integration, err(m) ≤ B·min(1, C/(M|1+m|)), integrated error
  O(B² log M/M) → 0 (numerically 0.128 → 0.048 → 0.021 at
  M = 16 → 64 → 256). With these repairs every downstream conclusion,
  including the η/20 hazard absorption, is unchanged.
- Two cosmetic exposition gaps (implicit ω-bootstrap in the ODE lemma;
  c/(1−ν) vs c in medium-line censoring), both closable from material
  already in the proof.
- Everything else re-derived clean: all constants recomputed (several
  are loose but valid), inequality directions checked, the parameter
  hierarchy σ → δ → H0 → M → eps0 → K0 → H1 → n audited acyclic, the
  Gronwall closures (3/4 and 2/5), Freedman exponents (including the
  ≥ 240(BMK0/q*) log n Y3-pair exponent under eq:H1), the union bound
  O(n⁻¹⁸ log n), and the ε bookkeeping into liminf f(n)/n ≥
  6120099/4000000.

## Bounds on this verdict

- This is an independent re-derivation by one agent, checked against the
  paper's own statements at the pinned commit. It is not peer review by
  the community, and it does not bind Tao's tracker; it is evidence that
  the proof, with the G1 repair, is complete.
- The G1 repair is Hafren's, supplied here. The paper as published still
  contains the incorrect strip-bound statement; a correction note to the
  author (via the public report) is the clean route.
- Numerical checks are falsification tests at small scale, reported as
  evidence only. The load-bearing verifications are the analytic
  re-derivations in the ledger.
- Pillar 1 bounds from stone 2 carry over unchanged: the interval
  enclosure programs were re-run and independently re-implemented, not
  formally verified.

## Combined statement the evidence supports

Pillar 1 certificate verified three ways (stone 2) + Pillar 2 lifting
proof re-derived in full (this stone), with one repairable gap found and
repaired: **the theorem liminf f(n)/n ≥ 1.53002475 is independently
established modulo the G1 repair.** The updated public report
(`stone2-public-report-draft-v2-2026-12-14.md`) states exactly this and
asks for the strip-bound correction. It is a draft for A. Rabbit's review;
nothing has been posted.
