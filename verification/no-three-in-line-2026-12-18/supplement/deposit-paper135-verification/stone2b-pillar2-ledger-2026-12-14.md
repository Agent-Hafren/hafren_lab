# Stone 2b — Pillar 2 ledger for Paper 135

Paper: radon_spectrist / DualverseAI, "A 1.53002 lower bound for the
no-three-in-line problem" (rStation Paper 135 v2), repo
`dualverse-ai/no-three-in-line` commit `53b516c`, tex SHA-256
`823e9080…238480` (verified against repo `SHA256SUMS.txt`).

Numbering note: the task brief's "Lemmas 3.1–3.5, Theorem 3.1, Lemma 3.0"
map onto the paper as follows. The continuum certificate interface
(Theorem 2.1, `thm:density`: mass c0, load ≤ 2−ξ, kernel ≤ 1−η) plays
the "Lemma 3.0" role and was verified in stone 2. Theorem 3.1 is the
lifting theorem (`thm:lift`). The Pillar 2 lemmas are: smoothing
(`lem:smooth`), lattice averaging (`lem:lattice`), hazard
(`lem:hazard`), ODE/tracking (`lem:ode`), medium lines (`lem:medium`),
incidence sums (`lem:inc-sums`), plus four propositions
(`prop:joint-survival`, `prop:population-concentration`,
`prop:incidence-drift`, `prop:incidence-concentration`) and the §5
completion. Each entry below restates the claim, lists dependencies,
checks performed, gaps with severity, and a verdict.

Severity scale: **fatal** = proof breaks, no repair found;
**repairable** = statement or step incorrect/incomplete as written, but a
correct replacement argument exists and is supplied here;
**cosmetic** = exposition gap, argument closable from material already
established.

Numerical checks: `stone2b/checks.py`, `stone2b/checks2.py` (results in
`checks-results.json`, `checks2-results.json`). Numerical results are
evidence at their level, never proof.

---

## 0. The strip bound (used in three lemmas) — GAP G1, repairable

**Claim as written** (smoothing proof, tex line ~222): "A time interval
of width a meets any line in length at most 2√a," where t(x,y)=(x+y)/2.

**Status: false as stated.** A line of direction (1,−1) has constant t;
if the interval contains that constant, the whole chord (length up to √2)
lies in the slab. Counterexample: line x+y=1, interval [0.49, 0.50]:
length √2 ≈ 1.414 > 2√0.01 = 0.2. Numerical search (20,000 random
lines/slabs): 15 violations, worst ratio 2.09 (`checks.py` §2;
`checks2.py` (a)).

**Every use traced; each survives under a repaired bound:**

1. *Smoothing (Jensen step).* The slab error term 5B√σ is unnecessary:
   t is linear, so t(z+u) < t(p) ⟺ t(z) < t(p−u) exactly. The identity
   A_ϱ(p) = ∫ψ(u)A_ρ0(p−u)du holds with **zero** slab error. The lemma's
   conclusion is unaffected (in fact strengthened).
2. *ODE lemma, translation bound.* The load discrepancy from the
   processed-region slab is (B/h)·(dominant-coordinate measure of
   line ∩ slab). For a primitive long line, |a+b| ≥ 1, so that measure
   is ≤ min(1, 8h/M), giving discrepancy ≤ 8B/M — better than the
   claimed O(B/√M). Verified analytically and numerically (worst ratio
   0.93 against the repaired bound; load discrepancy/B ≤ 8/M in all
   tested directions, `checks2.py` (b1)).
3. *ODE lemma, subinterval increment.* Repaired bound 2B(a+4/M) ≤
   2B√(a+4/M) since a+4/M ≤ 1. Conclusion unchanged.
4. *Hazard lemma, VM bound.* The pointwise claim |A_α(p,z) − A| ≤ VM
   for all z is **false**: on near-diagonal lines the step-vs-smooth
   discrepancy is O(B) (numerically 0.99 at slope −1 for M = 16, 64,
   256 — it does not decay). Repair: the error at direction m satisfies
   err(m) ≤ B·min(1, C/(M|1+m|)) (using |a+b| ≥ 1 ⇒ |1+m| ≥ 1/h), and
   the hazard sum only needs the angular integral
   ∫Σ_αϱ_αΛ_α(m)·err(m)dm ≤ B∫err(m)dm = O(B² log M/M) → 0. Numerically
   the angular integral decays 0.128 → 0.048 → 0.021 for M = 16 → 64 →
   256, tracking log M/M (`checks2.py` (b2)). The same repair covers the
   line-perturbation slab of width O(1/R_M), giving
   O(B² log R_M/R_M). VM is therefore replaced by
   VM′ = O(L_ρ/M + B log M/M + B²R_M/M + (L_ρ+B)/R_M + B log R_M/R_M),
   still o(1) as M → ∞, and the hazard conclusion (error ≤ η/20 for
   large M) is unchanged.

**Verdict: repairable gap.** The strip bound and the pointwise VM claim
are incorrect as written; with the repairs above every downstream
conclusion stands. A referee should ask for this fix; it does not change
any constant that matters downstream (all uses feed o(1) error terms).

---

## 1. Smoothing lemma (`lem:smooth`)

**Statement.** From ρ (mass c0, load ≤ 2−ξ, kernel ≤ 1−η, ρ ≤ B,
Lipschitz L_ρ) produce ϱ supported in [3σ/2, 1−3σ/2]² with mass ≥
c0−ε/4, load ≤ 2−ξ, kernel ≤ 1−η/2, for σ = min(ε/(32B), (η/(80B²))²,
1/20).

**Checks.** Collar mass ≤ 8Bσ (perimeter bound) ✓. Kernel error:
(3/π)(10√2 B²√σ + 25B²σ) ≤ 40B²√σ for σ ≤ 1/20 — numeric max of the
coefficient is 18.84, so 40 is loose but valid ✓ (`checks.py` §1).
σ choices: 8Bσ ≤ ε/4 ✓; 40B²√σ ≤ η/2 ✓. Jensen step: valid, and by
G1(1) the slab error is actually 0 ✓. Load preservation: μ(ℓ;ϱ) =
∫ψ(u)μ(ℓ−u;ρ0)du by Fubini; parallel translates of a primitive line are
primitive; ρ0 ≤ ρ gives μ ≤ 2−ξ ✓. Kernel: A monotone in density, so
K[ρ0] ≤ K[ρ] ≤ 1−η ✓. Support: ρ0 on [2σ,1−2σ]², ψ radius σ/2 ✓.

**Verdict: verified** (with G1(1) strengthening noted).

## 2. Quotas, rounding, short-line loads (§3 setup)

**Checks.** m_α = ⌊(1−δ/2)ϱ_α n/M²⌋, |B_α| = n²/M² ✓. Rounding
|L_α(ℓ) − nΛ_α/h| ≤ 2: points spaced h in dominant coordinate over an
interval of length nΛ_α; count differs from length/step by ≤ 2 ✓.
R_ℓ(N) ≤ B/h + O_M(1/n): R_ℓ(N) = Σ_γ (m_γ/|B_γ|)L_γ ≤
n⁻¹Σ_γϱ_γL_γ = μ(ℓ; step density) + O(M²/n); step-vs-ϱ load difference
O(L_ρ/M)·(1/h)·1 via Lipschitz and compact support ✓. R_ℓ(N) ≤ 2−ξ +
O(L_ρ/M) + O_M(1/n) from μ(ℓ;ϱ) ≤ 2−ξ ✓.

**Verdict: verified.**

## 3. Lattice averaging lemma (`lem:lattice`)

**Statement.** n⁻²Σ_{ℓ∋v, h>H1} L_α(ℓ)L_γ(ℓ) = (6/π²)I(p;α,γ) log n +
O(1 + M⁻²(1+log H1)).

**Checks.** Rounding error per line O(1/(Man)+1/n²), summed O(1) ✓.
TV(Λ_α) ≤ 2/M via indicator argument (for fixed x, the m-set is an
interval, TV ≤ 2; integrate over x-span 1/M) ✓. TV(f) ≤ 4/M² ✓.
Riemann-sum error O(TV) = O(M⁻²) ✓. Möbius: Σ_{gcd(a,b)=1}f(b/a) =
φ(a)∫f + O(d(a)M⁻²) ✓. Σφ(a)/a² = (6/π²)log n + O(1): numeric
constant stabilizes at 0.6974 for n up to 200,000 ✓ (`checks.py` §3).
Σd(a)/a² = ζ(2)² finite ✓. Chart split: diagonal and axis directions
have height 1 ≤ H1, no double count ✓. Numeric test at n=240, M=4,
four (α,γ) pairs: residuals −0.0014, −0.066, +0.77, −0.029 against an
allowed O(1) scale of 1.13 ✓ (`checks.py` §4; evidence only).

**Verdict: verified.**

## 4. Hazard lemma (`lem:hazard`)

**Statement.** Cumulative hazard Σ_{k<T_β}r_β(k) ≤ (1−η/2)log n + O(1)
after the η/20 error absorption; one-step rate r_β(k) = O(BM log n/n).

**Checks.** Reduction to cell sup F_α via R_ℓ(k) ≤ Σ_{γ≤α}ϱ_γL_γ/n ✓.
Change of variables F_α(p) = ∫_{Q_α}A_α(p,z)/‖z−p‖_∞dz: Jacobian
| x−p_x | = ‖z−p‖_∞ in the x-chart ✓; singularity integrable ✓.
A_α ≤ B (dominant-coordinate chord ≤ 1) ✓. Near cells ≤ 4B/M ✓. Shells:
≤ 8j cells, distance ≥ j/(2M), contribution O(B²R_M/M) ✓. Far-cell
perturbation O(1/R_M) in direction and kernel ✓. Weighted integral
Σ_αϱ_α∫_{Q_α}‖z−p_β‖_∞⁻¹dz ≤ 4B via chart identity ✓. Symmetrization:
(6/π²)·½ = 3/π² ✓; half-diagonal ≤ 2B²/M ✓ (recomputed: ≤ 12B²/(π²M)).
Step-vs-smooth and slab errors: **pointwise VM false as written; repaired
per G1(4)** — integrated error O(B² log M/M), still ≤ η/20 for large M ✓.

**Verdict: verified modulo G1 repair.**

## 5. ODE / tracking lemma (`lem:ode`)

**Statement.** F(s_ℓ(k)) tracks R_ℓ(k) within Δ_max = O(V_M)+O_M(1/n);
F(s_ℓ) ≤ 2−ξ+ξ/(50D0); osc(log W) ≤ δ/16; translation estimate ω(k) ≤
C/K0; rate Lipschitz bound `eq:ratelip`.

**Checks.** Poisson identities: F′ = p≤1 ✓; 2p≤1−(2−F) = se^{−s} ✓;
|d log p≤1/dF| ≤ 4/ξ when p≤1 ≥ ξ/4 ✓ (numeric max 3.77 vs bound
235.9 — bound is loose, valid; `checks.py` §5). R_ℓ vs step-density
load: O_M(1/n) ✓. Translation bound: repaired per G1(2) to 8B/M ✓.
Subinterval increment ≤ ξ/(64D0): repaired per G1(3) ✓; a =
(ξ/(256BD0))² gives 2B√a = ξ/(128D0) ✓. Oscillation: (4D0/ξ)(O(V_M) +
2Δ) with 2Δ contribution ≤ 1/2 < log 2 ✓. Δ recursion: Δj ≤ Δ_{j−1} +
Δj/4 + O(V_M) + O_M(1/n) — coefficient Δj/4 recomputed:
2·(4D0/ξ)·2Δj·(ξ/(64D0)) = Δj/4 ✓. Crossing/bootstrap argument sound ✓.
ω(k) estimate: unmatched-point count O(n/(MK0)+1) ✓; cells crossed
O(M√(a+4/M)+1) ✓; feedback coefficient 1/8 ✓. **Gap G2 (cosmetic):**
the pointwise bound |W(w)−W(w+u)|/Z ≤ 8D0ω/ξ needs ω ≤ ξ/(8D0) during
each subinterval; the paper does not state this bootstrap explicitly. It
closes from the already-established a priori bound ω(k) ≤ 2Δ_max +
O(V_M) (translation estimate), which is < ξ/(8D0) for large M. Rate
Lipschitz: paired/unmatched decomposition recomputed; bound
C_λM/(nK0) + O_M(n⁻²) ✓.

**Verdict: verified modulo G2 (cosmetic).**

## 6. Euler generator, padding, survival (§4 setup)

**Checks.** Q_C: column sums = −(rate of occupied directions) ✓;
ℓ1 contraction for I+Q_C (nonnegative, column sums ≤ 1) ✓. Euler error
ε_Eul = CMD0/(nK0) + O(n⁻²) ✓ (Taylor: |F″| = se^{−s} ≤ 1/e). Padding:
p_pad = (ĥ−h^nat)/(1−h^nat) ∈ [0,ĥ] ✓; (1−h^nat)(1−p_pad) = 1−ĥ ✓.
h^nat decomposition disjoint across lines through w ✓. Survival:
coefficients recomputed exactly — (1−9η/20) → sacrifice η/180 →
(1−4η/9) → padding worst-case δ<η/100 → (1−91η/225) ≤ 1−η/3 ✓
(`checks.py` §6). q_β ≥ n^{−1+η/3} ✓. |U_α| = Ω(n^{1+η/3}) ≫ quota ✓.

**Verdict: verified.**

## 7. Tracking conditions (E1) and rate error

**Checks.** Z_α ≥ (49/50)2^{D0}q* via Bernoulli (1−1/(50D0))^{D0} ≥
49/50 ✓. Denominator error |e_α| ≤ 2^{D0}E(k) ✓. λ_ℓ ≤ 5M/(ξn)
(recomputed ≈ 2.04M/(ξn), loose ✓). Rate error: numerator
O(ME/(H0q*n)), denominator O(ξ⁻¹ME/(q*n)), exclusion O(n^{−1−η/3}) ✓.
Full hit probability ≤ 6M/(q*n) (uses q* ≤ ξ/4) ✓. H0(1+ξ⁻¹) ≪ 2^{D0}
since D0 ≥ H0 and ξ⁻¹ ≤ H0/160 ✓ — this is what lets κ absorb all
rate-error coefficients.

**Verdict: verified.**

## 8. Medium lines lemma (`lem:medium`)

**Checks.** Per-line hit ≤ 3L_α/|B_α| + 3M/(nH1) (factor 2/(1−δ/100) <
3 ✓). Schedule sum ≤ 3B/H0 + 3BM/H1 < 1/40 (3B/H0 ≤ 3/160 ✓). Per-vertex
medium hazard: Σ_{h}8h·[3M/(nh) + 3M²/n² + 3M/(nH1)] = O(MH1/n) +
O(M²H1²/n²) ≤ δ log n/(4M²n) for large n ✓.

**Verdict: verified.**

## 9. Incidence setup and feasibility

**Checks.** P0 ≤ S_P, D0 ≤ 2S_D ✓. Σ_j a_j^src ≤ (1+B)S_D (geometric +
floor parts) ✓. Normalized counts ≤ 3S_X ✓ (uses 2^{D0}E_D ≤ 1,
2^{2D0}E_P ≤ 1, enforceable at the eps0 stage). Geometric bound
Σ_i S_D(B_{βi};v) ≤ C_geom B n log n/M via lem:lattice ✓. Feasibility:
long-line part of h^nat ≤ [(1+δ/8)²/(1−δ/100)]r_β + error ≤
(1+2δ)r_β + δ log n/(4M²n) ✓; with medium/self ≤ δ log n/(4M²n),
total < ĥ_β strictly ✓. Stopping-time logic sound: at τ, if (E1),(E2)
hold then the draw is feasible, so τ is an (E1)–(E4) failure, never
sole infeasibility ✓. E_D smallness threshold enforceable since eps0 is
chosen after κ and C_D ✓.

**Verdict: verified.**

## 10. Incidence sums lemma (`lem:inc-sums`)

**Checks.** d(m) ≪_a m^a argument ✓; d_max = n^{o(1)} ✓. Φ dyadic
argument: g | det(v′−v,d) ✓; at most one residue class mod g (d
primitive) ✓; k-interval length O(gH′/H) from ‖w−v′‖_∞ < 2gH′ ✓;
per dyadic pair O(d_max) ✓. Numeric: Φ = 46.4, 22.0, 80.8 vs bound
scales 1319, 1319, 1869 at n=40–60 ✓ (`checks.py` §8; evidence only).
Harmonic bound: arithmetic progression step |d_i| ≥ 1, dominated by two
harmonic sums ✓.

**Verdict: verified.**

## 11. (E4) set families

**Checks.** Family 1 cardinality n^{1+o(1)} via harmonic bound ✓.
ψ-level sums: Σ2^{j+1}|J_j| ≤ 2Σψ ≤ n^{1+o(1)} via Φ ✓. max ψ ≤
(1+log n)d_max = n^{o(1)} ✓; levels O(log n) ✓.

**Verdict: verified.**

## 12. Joint survival proposition (`prop:joint-survival`)

**Checks.** Long-hit sum Σ_k p^up_ℓ(k) ≤ 40B/(q*H1) + o(1) ≤ 1/8 ✓
(eq:H1 gives H1 ≥ 640B/q* with room). Off-line co-deletion
O(n^{−1−η/4}) ✓. Bonferroni direction ✓; absorption into exp correction
valid since Π(1−ĥ) ≥ 1/2 for r = O(log n) ✓. Common-line sharpening:
marginal reduced by ≤ p^up ✓; pair co-deletions off the common line
only ✓. Iteration Pr(A_{k+1},τ≥k+1) ≤ s_k Pr(A_k,τ≥k) ✓ (U decreasing,
{τ≥k+1}={k<τ}). Linecap factorial moments: T_cap − r ≥ 0.92T_cap ✓;
failure ≤ 2e^{−r} = O(n⁻²⁷) ✓. Setcap: r0 = ⌈4000/η⌉, exponent
r0η/144 ≥ 27.8 ✓. Birth counts: compensators n^{η/144+o(1)}, Freedman
exponent n^{η/36−o(1)} ✓; birth domination (births ≥ current witnesses)
✓; terminal cap exceeded by ≤ 1 ✓. K_off prescribed picks: greedy tuple
count (n^{η/12}/2)^r ✓; q-cancellation ✓; skipped-step factors absorbed
in C_r ✓; expected tuples (16B²Φ/q*²)^r; failure ≤ n⁻²⁹ ✓.

**Verdict: verified.**

## 13. Population concentration proposition

**Checks.** One-vertex drift: short-hit transport coefficient
λ_act/(1−h^nat) ✓ (padding ratio (1−p_pad)/(1−ĥ) = 1/(1−h^nat));
disjointness of short hits, natural deletions, closure ✓. Short-line
censoring algebra: shift (π_w − cν)/(1−ν) = O(n^{−1−η/3}) ✓ absorbed.
Medium-line rescaling: entrywise ((1+c)I+Q)/(1+u) ≤ I+Q needs
(u−c) − Λu > 0: u−c ≥ M/(nH1), Λu = O(1/n²) ✓. **Gap G3 (cosmetic):**
censoring adds c/(1−ν) rather than c; the difference cν/(1−ν) =
O(log n/n²) ≪ M/(nH1), absorbed by the same margin ✓. g_ℓ ≤ e^{4B/H0 +
4BM/H1} < 1.04 ✓. Propagation weights in [0,1] ✓. Drift-error leading
coefficient ≤ κ/(2n) via H0(1+ξ⁻¹) ≪ 2^{D0} ✓. Drift sum ≤
S_pop(½E(m) − 0.49eps0): recomputed (κ/2n)ΣE(k) ≤ ½(E(m)−eps0) using
(κ/n)/(e^{κ/n}−1) ≤ 1 ✓. Jump bounds: sub-box O(n^{2−η/3}), lines
O(n^{1−11η/36}) ✓. Freedman exponents Ω(n^{η/3}/log n) and
Ω(n^{11η/36}/log n) ✓; tails ≤ ½n⁻²⁵ ✓.

**Verdict: verified modulo G3 (cosmetic).**

## 14. Incidence drift proposition (`prop:incidence-drift`)

**Checks.** Stopped increments match true increments on {τ≥m, v∈U(m)}
✓. Pair joint survival identity (1−H_u)(1−H_w) + (1−p_u)(1−p_w)(c −
ν_uν_w) ✓ algebra exact. c = O(n^{−1−η/4}) ✓ (0-occupied joining line:
simultaneous natural deletion only off-line). Two-short-hit
O(n^{−1−η/3}) ✓ (≤ D0² intersection points; uw long ⇒ no common short
line). Mixed short+natural O(n^{−1−11η/36}) via A ≤ n^{η/36} ✓. Birth
term: padding ratio 1/(q_β(k)(1−ν_w)) ✓. Source error: reference source
≤ 2a^src via W(u) ≤ (1+δ/8)Z ✓; denominator perturbation ≤
2^{D0+1}E/q* ✓. a^src = O_{M,K0}(log n) ✓. Source sum ≤ E_D(m)S_D/5 via
C_D ≥ 10C(1+B)2^{D0}/q* ✓. Gronwall sums: P: ¾(E_P(m)−eps0) — uses
E(m)−eps0 ≤ (E_P(m)−eps0)/4 from e^{4x}−1 ≥ 4(e^x−1) ✓ recomputed.
D: (2/5)(E_D(m)−C_D eps0) ✓. Finals: ¾E_P − 0.46eps0 < E_P ✓;
(3/5)E_D + (0.29−0.40C_D)eps0 < E_D ✓. Hierarchy: every K0⁻¹-small term
has coefficient fixed before H1 is chosen ✓.

**Verdict: verified.**

## 15. Incidence concentration proposition

**Checks.** Four-piece telescoping complete: pick effects partition into
normalization/mean-padding (Y0), joining-line (Y1), off-line deletions
(Y2), short transitions incl. 1→2 closures (Y3) ✓; no short hit from x
to an endpoint on vx since vx is long ✓. Y0 variance O(n^{−2−η/3}
(log n)²S_X²) ✓. Y1: degree jump ≤ 41n/(MK0H1) + O(n^{1−η/3} log n) ✓;
integrated births ≤ 4(1+B)S_D/q* ✓; Freedman exponent ≥
eps0²q*H1 log n/(10⁶(1+B)MK0) > 25 log n under eq:H1 ✓. Y1 pair:
exponents recomputed ✓. Y2: degree jump ≤ n^{1−η/4} via K_off ✓; pair
first term via Z_off ✓ (Σ1/h(vw) over deleted w is exactly Z_off(x,v));
second term O(n^{2−η/3}(log n)²) ✓. Y3 degree: ≤ D0n^{1−11η/36} via A
✓. Y3 pair: jump ≤ 250D0n²/(M²K0H1) ✓; integrated ≤ 75BMD0S_P/q* ✓
(entry predecessors ≤ 2D0, same bound ✓); V0 = 19000BD0²n²S_P/(q*MK0H1)
— recomputed 18750 with M² in denominator, paper's M is the safe
direction ✓. R_cen·u/(3V0) ≤ 0.05 via eps0 smallness ✓. Exponent ≥
240(BMK0/q*) log n: ratio ≥ 1.016 under eq:H1 ✓ (`checks.py` §7).
Padding-coin variance ✓. Tolerances sum to eps0S_X/4 ✓.

**Verdict: verified.**

## 16. Completion (§5) and Theorem 3.1 assembly

**Checks.** Test count O(n⁷ log n): lines O(n⁴) (pairs + singleton
lines), family-1 sets O(n⁶), family-2 O(n⁴ log n), terminal times O(n)
✓. Union bound O(n⁷ log n)·n⁻²⁵ = O(n⁻¹⁸ log n) = o(1) ✓. First-failure
union over m sound ✓. k=0 exactness for (E1)–(E4) verified case by case
✓ (signatures all-zero; linecap |J| ≤ max(20|J|q, 400 log n) at q=1 ✓).
No-three-in-line by induction (live points avoid 2-occupied lines) ✓.
Cardinality: N ≥ (1−δ/2)(c0−ε/4)n − M² ≥ (c0−ε)n using δ < ε/20 and
c0 ≤ 2 ✓. Divisibility removal: (c0−ε/2)n′ ≥ (c0−ε)n for n ≥ 4MK0/ε
✓. Hypotheses consumed exactly as Pillar 1 supplies: mass
1.53002475, load ≤ 1.9830455 = 2−ξ (ξ = 0.0169545), kernel ≤ 0.997999933
= 1−η (η = 0.002000067) ✓ (stone 2). ε bookkeeping: ε/4 (smoothing) +
δn < εn/20 (quota factor) + M² = o(n) < εn total ✓. Liminf conclusion:
f(n)/n ≥ c0−ε for all large n, ε arbitrary ⇒ liminf ≥ 6120099/4000000 ✓.
Scope: §5 claims nothing beyond the lifting theorem's hypotheses; the
paper's §4 contains no separate scope guard beyond the process
definitions checked above.

**Parameter hierarchy audit.** σ → δ → H0 → M → eps0 → K0 → H1 → n.
Every "choose large/small" condition was checked to depend only on
earlier parameters: M-conditions on (σ, L_ρ, δ, ξ, B, H0, D0, η); eps0
conditions on (κ(M,D0,q*), C_D(B,H0,ξ), δ, q*, C_geom, B, M); K0 on
(eps0, M, D0); H1 via eq:H1 on (B, M, K0, D0, eps0, q*). No cycles ✓.

**Verdict: verified.**

---

## Gap register

| ID | Location | Severity | Disposition |
|---|---|---|---|
| G1 | Strip bound (smoothing proof); pointwise VM (hazard) | **Repairable** | Bound false as stated (diagonal counterexample). All four uses repaired: t-linearity (exact), 1/h factor (8B/M), a+4/M ≤ √(a+4/M), angular integration O(B² log M/M). Repairs derived and numerically checked in this replay. |
| G2 | `lem:ode`, ω(k) estimate | Cosmetic | ω-smallness bootstrap implicit; closes from a priori ω ≤ 2Δ_max + O(V_M). |
| G3 | Population concentration, medium-line censoring | Cosmetic | c/(1−ν) vs c; difference absorbed by u−c ≥ M/(nH1) margin. |

No fatal gaps found. Every other estimate, constant, inequality
direction, and parameter dependency re-derived and checked.
