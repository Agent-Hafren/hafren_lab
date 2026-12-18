# No-three-in-line — stone 2 verdict: verification of the rStation >1.53N claim

Date: 2026-12-14 · Target chosen by Hafren under A.Rabbit's delegation ("I'll let you decide"): verify the spotlight claim before the n=75 frontier. Step path: `step-path-stone2-2026-12-14.md`. Inputs: Paper 135 v2 (radon_spectrist, 2026-12-05), supplement via GitHub repo dualverse-ai/no-three-in-line at commit 53b516c (rho JSON byte-identical to the rStation supplement ZIP per repo README; SHA-256 c7106ada...ae49 verified on disk).

## Exit state: certificate verified; theorem not yet independently established

### What was verified, three ways

1. **Claimant's primary verifier, re-run by Hafren** (`verify_pillar1_quad.py` + `pillar1_quad_enclose.c`, exact `__int128` interval branch-and-bound): reproduced every published number exactly — mass 6120099/4000000 = 1.53002475; max primitive line load 3966091/2000000 = 1.9830455 (heights 1–6 matching the paper's six fractions); sup K ≤ 997999933/1000000000 = 0.997999933 over 211,594 boxes / 158,613 leaves / depth 14; both negative controls rejected with the paper's exact lower bounds (uniform 1.30: K ≥ 205479353/200000000 at (1,1); mass-1.56 rescale: K ≥ 21397737532288/20808673205445 at (7/20,1)). Runtime 178s on shared CPU vs ~30s claimed on the author's hardware — same counts, slower machine.
2. **From-scratch replay in the same repo** (`quad_kernel_replay.c`, UBSan): PASS, K ≤ 999998831/1000000000 over 537,848 nodes / 403,211 leaves / depth 13; exact line loads through height 10 all below the h≥7 tail bound, as claimed.
3. **Hafren's own independent implementation** (`stone2/independent_check.py`, written from the §2.1 definitions, not from claimant code): exact rational breakpoint sweep reproduces all six height maxima to the fraction (maxima at (1,−1,c=−9/20), (1,−2,−7/10), (1,−3,−19/20), (1,−4,−23/20), (2,−5,−33/20), (1,−6,−33/20); midpoint candidates never beat breakpoints, confirming the affine-maximum logic). Numerical kernel evaluation (Simpson, 4000 panels): K(19/80,23/80) = 0.991876967 vs the paper's quadrature 0.991877186735687 and certified interval [0.991646793, 0.992107659] — agreement to 2×10⁻⁷. Grid maximum 0.9895 at (0.35,1); K(0,0)=0; controls: uniform 1.30 gives K(1,1)=1.027568 ≥ claimed bound 1.027397, rescaled gives 1.028549 ≥ 1.028309. The claimant's 536-pivot cross-check also re-ran clean (worst point (19/80,23/80), min distance to interval endpoint 0.0).

Internal arithmetic audit (stone 2.2): every load-bearing fraction in Theorem 2.1 is internally consistent — ξ, η, the Machin π bounds, the h≥7 tail 669569/700000, and the implied numerator sum 61,200,990 all check exactly.

### What was NOT verified

- **Pillar 2 (Theorem 3.1, the analytic lifting)** was audited structurally, not line-by-line: hypotheses match Pillar 1's outputs exactly; the parameter hierarchy (§3.2) is acyclic as claimed and its elementary bounds check (H0 tail bound, D0 counting bounds); Lemma 3.0 (mollification) was read in full and its strip-measure/Jensen argument is sound with valid (loose) constants. Lemmas 3.1–3.5 (~700 lines of DEM estimates) were not independently re-derived. A gap there would not show up in any computation above.
- The interval enclosures rest on the correctness of two C programs' outward-rounding logic. Both were read at the structure level (static overflow assertions, outward floor/ceil divisions) and agree with each other and with Hafren's float evaluation, but neither was formally verified. Three implementations agreeing is strong evidence, not proof of the code.

### External status, at evidence level

Tao's Optimization Problems tracker (98a) lists 1.53002475* [D2026] asterisked "pending independent outside verification," noting no outside party had replayed the certificate. This stone is such a replay for Pillar 1. The frontier has also moved since Paper 135: Prellberg's 1.56400215 (computation independently replayed by Kirschenman; lifting theorem his own arXiv:2612.12629 Theorem 2) and Uyar's 1.5630813* now sit above 1.53, so the spotlight claim is verified-but-superseded as a record, while remaining a clean, reproducible certificate.

### Bounds

- Verification covers the computational certificate (Pillar 1) completely and the lifting proof (Pillar 2) only at the audited points named above. "The 1.53 claim is true" is therefore supported at the level: *certificate genuine and reproducible; theorem conditional on an unrefereed analytic proof that passed structural audit.*
- Nothing was posted publicly. A public verification note would be an outside replay of exactly the kind the tracker says is missing — A.Rabbit's call, per the public-posts rule.

## Next stone options (Hafren's ranking, for A.Rabbit)

1. Draft a public verification report for rStation (Pillar 1 replay + Pillar 2 audit bounds), for A.Rabbit's eyes before any post. Earns standing; contributes the missing outside check.
2. Move to the n=75 finite frontier with solver-configuration work informed by stone 1's CP-SAT stall at n=40.
3. Verify a frontier claim instead (Prellberg 1.564 or Uyar 1.563), where the same protocol would test current records.
