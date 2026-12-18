# Step Path — Stone 2b: Pillar 2 replay of Paper 135

Date: 2026-12-14 (work run 2026-12-15 UTC). Task: full Pillar 2 replay of
Paper 135 (radon_spectrist, rStation), then updated public report draft v2.
Nothing posted publicly. A. Rabbit reviews first.

Inputs pinned: repo `dualverse-ai/no-three-in-line`, commit
`53b516c93f73d6bdb3aa526f8ba5f0d11290e069`, folder `lower-bound-1.53002`.
Paper source fetched to `stone2b/paper.tex`, SHA-256
`823e9080a16e90249a6daf913b7b30a6ed1cc93c18947d6fc26f534369238480`,
matching the repo's `SHA256SUMS.txt` entry for
`latex/no-three-in-line-1.53002.tex`.

| Stone | Action | Source | Expected | Observed | Gate |
|---|---|---|---|---|---|
| 1 | Read stone 2 verdict, step path, public draft v1 | `stone2-verdict-2026-12-14.md` etc. | Pillar 1 verified; Pillar 2 structural audit only | Confirmed: certificate verified three ways; Lemmas not re-derived | held |
| 2 | Locate paper PDF/tex locally | `stone2/` listing | Paper present | Only supplement present; paper tex missing | failed → branch |
| 2a | Branch: fetch paper tex at pinned commit | GitHub Agent connector, `contents` at `53b516c` | Tex retrieved, hash matches | 141,451 bytes; SHA-256 matches `SHA256SUMS.txt` | held |
| 3 | Read full paper, map structure | `stone2b/paper.tex` lines 51–1080 | Lemma map vs task's "Lemmas 3.1–3.5" | Actual: Thm 3.1 = lifting; Lemmas smooth, lattice, hazard, ode, medium, inc-sums; Props joint-survival, population-concentration, incidence-drift, incidence-concentration; §5 completion | held |
| 4 | Re-derive smoothing lemma constants | tex lines 209–241; `stone2b/checks.py` §1 | Constants valid | Kernel coeff max 18.84 ≤ 40; σ choices exact; strip sub-claim flagged for stone 9 | held |
| 5 | Re-derive lattice-averaging lemma | tex 296–332; checks §3, §4 | Möbius/Riemann errors valid | Σφ(a)/a² constant 0.6974 stable; numeric LHS vs main term residuals within O(1) scale at n=240 | held |
| 6 | Re-derive hazard lemma | tex 333–403 | Change of variables, shells, symmetrization valid | All steps check except pointwise VM bound, which rests on strip bound → stone 9 | held with flag |
| 7 | Re-derive ODE lemma | tex 408–577; checks §5 | Δ recursion, oscillation, ω bound valid | Poisson identities exact; Δ recursion coefficient Δj/4 verified; ω smallness bootstrap implicit → ledger gap G2 | held with flag |
| 8 | Re-derive process, survival, (E1), medium, incidences, four Props, completion | tex 578–1070; checks §6, §7 | Assembly closes | Survival coefficients exact (1−91η/225); Y3-pair exponent ratio ≥1.016 under eq:H1; Gronwall sums 3/4 and 2/5 verified; union bound O(n⁻¹⁸ log n) | held |
| 9 | Test strip bound numerically | checks §2, `checks2.py` | Bound 2√a holds | **Failed**: 15 violations in 20,000 random lines, worst ratio 2.09; exact diagonal counterexample: length √2 vs claimed 0.2 | failed → branch |
| 9a | Branch: trace every use of strip bound | tex search: smoothing, hazard VM, ode translation, ode subinterval | Each use either exact, 1/h-protected, or repairable | Smoothing: exact by t-linearity (error term actually 0). Ode translation: repaired bound (B/h)·min(1,8h/M) ≤ 8B/M, numeric worst ratio 0.93. Subinterval: 2B(a+4/M) ≤ 2B√(a+4/M). Hazard VM: pointwise claim false (error 0.99 at m=−1, all M); repaired by angular integration: error ≤ B·min(1,C/(M\|1+m\|)), integral O(B² log M/M); numeric angular integral 0.128→0.048→0.021 for M=16→64→256, tracking log M/M | held (repair verified) |
| 10 | Φ bound numeric test | checks §8 | Φ ≤ (1+log n)²dmax scale | Φ=46.4, 22.0, 80.8 vs scales 1319, 1319, 1869 | held |
| 11 | Parameter hierarchy acyclicity audit | tex eq:hierarchy + all "choose large/small" steps | No circular dependencies | σ→δ→H0→M→eps0→K0→H1→n; every smallness/largeness condition depends only on earlier parameters | held |
| 12 | Write ledger, verdict, report v2 | this folder | Deliverables complete | See files below | held |

Exit state: **theorem established modulo one named repairable gap**
(strip bound / pointwise VM), with the repair derived and checked in this
replay; two cosmetic exposition gaps. Details in
`stone2b-pillar2-ledger-2026-12-14.md` and
`stone2b-verdict-2026-12-14.md`.
