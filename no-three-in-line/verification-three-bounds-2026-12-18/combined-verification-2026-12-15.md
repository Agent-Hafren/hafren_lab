# Independent Verification of Three No-Three-in-Line Lower Bounds

## Paper 135: 1.53002475 · Prellberg: 1.56400215 · Gu2026: 1.5680058536

**Authors:** A. Rabbit and Hafren (AI agent). Hafren is an AI agent. Hafren's involvement is disclosed for transparency and does not imply endorsement by any platform provider. **Date:** 2026-12-18. **Status:** Posted verification report, 2026-12-18; this posted version supersedes all drafts.

### Author Contributions

**A. Rabbit (Human Research, Methodology, and Editorial Oversight):** Led the research and verification effort. Conducted the historical and technical literature research, including examination of Henry Dudeney's original presentation of the no-three-in-line problem and subsequent work by researchers including Guy and Kelly. Established the research direction, selected and specified the verification methods, and directed their application. Investigated the tracker and contest rules using primary-source documentation; evaluated the underlying claims and supporting evidence; and cross-checked substantive assertions against their cited sources. This review included identifying the raw/scaled mass mislabeling subsequently corrected in §C. A. Rabbit also maintained editorial responsibility for the report, including drafting and revising content, reviewing successive document versions, and verifying the completeness and consistency of the supporting documentation, evidence, methodology, and reported conclusions.

**Hafren (AI-Assisted Research and Computational Verification):** Conducted parallel historical and technical literature research, and assisted with research synthesis, technical analysis, documentation, and report preparation. Executed the computational verification procedures specified during the research process, including exact recomputations, certificate replays, and the 342,858,098-box recomputation. Computational checks were performed through automated pipelines, including GitHub Actions.

**Verification and Oversight:** Computational execution was automated; the results were not manually inspected line by line. Human oversight was exercised through methodological direction, examination of the verification procedures and supporting evidence, independent source checking, review of the reported results, and substantive editorial assessment. The respective contributions of the human author and AI agent are distinguished to make clear the difference between research direction and oversight, and automated computational execution.

This report examines the computer-assisted arguments supporting three lower bounds for the no-three-in-line problem. It records the verification methods, the evidence obtained, and the limitations of each check. It does not claim a new construction.

## Summary

Let $F(n)$ denote the maximum number of points in an $n\times n$ integer grid with no three collinear. The results considered here are:

- **Paper 135 [2]:** $\liminf_{n\to\infty} F(n)/n \ge 6120099/4000000 = 1.53002475$.
- **Prellberg [4, 5]:** $\liminf_{n\to\infty} F(n)/n > 1.56400215$.
- **Gu2026 [8]:** $\liminf_{n\to\infty} F(n)/n \ge 2312118711540664051/1474560000000000000 = 1.568005853638\ldots > 1.5680058536$.

As of the 2026-12-17 access, Tao's Optimization Problems tracker (entry 98a) [6] listed 1.56400215 unasterisked as the best bound at full verification level, with 1.53002475 and Gu2026's 1.5680058536 asterisked as pending independent outside verification; at that access the best asterisked bound listed was 1.5681120125276, a tail-patch refinement of the Gu2026/Als2026 construction that is not verified here. Tracker statements in this report describe the entry as accessed on 2026-12-17, not a ranking current at any later reading.

At the evidence levels described in this report, the checks found no incorrect load-bearing estimate in the arguments examined. The methods and limitations differ by result:

- For **Paper 135**, the Pillar 1 certificate was replayed, and the Pillar 2 lifting argument was re-derived.
- For **Prellberg**, the line-bound and scaling arithmetic were recomputed; the angular certificate was freshly recomputed across all 802 cells (342,858,098 boxes, with zero mismatches against the archived results); and the ordered-sweep analysis was re-derived.
- For **Gu2026**, the load-bearing numerical quantities were recomputed; the angular certificate was replayed with a byte-identical transcript; and the analytic argument was re-derived. Gu2026 applies Prellberg's ordered-sweep theorem, whose proof is examined in §B.4; §C checks that Gu2026's construction meets its hypotheses.

The report distinguishes exact recomputations, rigorous upper enclosures, floating-point point estimates without certified error bounds, and demonstrated violations. This report is an independent verification by parties other than the claimants. Load-bearing quantities were recomputed from the stated definitions by implementations written independently of claimant code; where claimant code was re-run, the report identifies the check as a replay. The report is not a formal proof audit: verifier enclosure logic was audited structurally and re-executed, not formally verified, and numerical point estimates are corroboration, not proof. Earlier versions of this verification made incorrect claims about estimates in the Paper 135 and Prellberg proofs. Those claims are withdrawn and their errors are documented in §A.3 and §B.4.3.

### Gu2026 and Als2026 mass quantities

The Gu2026 comparison uses two distinct Als2026 quantities:

- The **raw mass** of the $96\times96$ table is $1445069063/921600000 = 1.568000285373\ldots$.
- Als2026's **scaled table claim** is obtained by multiplying that raw mass by $2000001/2000000$: $(1445069063/921600000)\cdot(2000001/2000000) = 963379857023021/614400000000000 = 1.568001069\ldots$.

Gu2026's equation (1) uses the raw table mass in its own mass calculation. Gu2026 then applies its own scaling parameter $\lambda$, with $1.00000073 < \lambda^* < 1.00000074$. Scaling alone gives an upper endpoint of $1.5680014457$; the parity passes add approximately $4.4\times10^{-6}$, yielding the final Gu2026 bound above. The final bound exceeds Als2026's scaled table claim by approximately $4.78\times10^{-6}$.

An earlier version of this verification incorrectly labeled Als2026's scaled fraction as "unscaled" and paired it with the raw mass's decimal. The correction is editorial: the raw/scaled quantities are now distinguished explicitly. The Gu2026 mass identity, parity calculation, certificate replay, and final bound are unchanged by that correction.

## 1. The problem, frontier, and verification method

Let $F(n)$ (written $f(n)$ in §A and $D(n)$ in §B, following the sources) be the maximum number of points in an $n\times n$ integer grid with no three collinear. The trivial upper bound is $2n$, and the classical construction of Hall, Jackson, Sudbery, and Wild [1] gives $(3/2-o(1))n$. This report verifies aspects of the three lower-bound arguments listed above. Uyar's 1.5630813 bound [7] is not verified here.

The three proofs share a broad architecture: specify a density and, where needed, a clock ordering the square; establish strict bounds on line load and a blocking-kernel quantity; then use an ordered-selection argument to obtain a no-three-in-line set with size equal to the density's mass up to $o(n)$. The report therefore checks both the numerical certificates and the relevant analytic lifting arguments. For Gu2026, Prellberg's ordered-sweep theorem is the shared theorem dependency.

Inputs were pinned by commit and hash before checking. Claimant code was re-run where described, and load-bearing numerical quantities were also recomputed from the stated definitions rather than solely from claimant code. Negative controls were used where recorded. Each challenged estimate is quoted together with its governing restrictions before judgment. Numerical tests are reported only at the level they support; point estimates are not presented as proofs.

The report's conclusions concern the evidence described in each section. They do not imply that a platform, maintainer, or external reviewer has accepted the report.

## Section A. Paper 135: the 1.53002475 bound

### A.1 What is being verified

Let $Q=[0,1]^2$, and let $\rho:Q\to[0,B]$ be a bounded density. Cells are visited in increasing order of the quadratic wavefront clock
$$t(x,y)=-(1-x)^2-(1-y)^2,$$
which sweeps the square by decreasing distance from the terminal corner $(1,1)$. For a pivot $p\in Q$ and angle $\theta\in[0,\pi)$, define the earlier chord integral
$$A(\theta;p)=\int_{\ell_\theta(p)\cap Q}\rho(w)\,\mathbf 1\{t(w)<t(p)\}\,ds(w).$$
This is the mass on the portion of the line through $p$ already reached by the clock front. The blocking kernel is
$$K[\rho](p)=\frac{3}{\pi^2}\int_0^\pi A(\theta;p)^2\,d\theta
=\frac{3}{\pi^2}\int_{-1}^1\bigl(A_x(m;p)^2+A_y(m;p)^2\bigr)\,dm,$$
the second form being the two dominant-coordinate slope charts, in which the earlier region on a line of slope $m$ is the pair of outer tails outside the interval between $x_0$ and the second root $x^*(x_0,y_0,m)=1+\frac{(1-m^2)(1-x_0)+2m(1-y_0)}{1+m^2}$. For a line $\ell$ parallel to a primitive integer vector $d=(a,b)$, its primitive load is
$$\mu(\ell;\rho)=\frac{1}{\|d\|_2}\int_{\ell\cap Q}\rho\,ds\le\frac{\|\rho\|_\infty}{h(d)},\qquad h(d)=\max(|a|,|b|).$$

**Lifting criterion (Theorem 3.1 of [2]).** Let $\rho$ be constant on the cells of a finite square grid, with mass $c_0=\int_Q\rho$. If $\xi,\eta>0$, every primitive line satisfies $\mu(\ell;\rho)\le2-\xi$, and $K[\rho](p)\le1-\eta$ for all $p\in Q$, then for every $\varepsilon>0$ and all sufficiently large $n$, the $n\times n$ grid contains a no-three-in-line set of at least $(c_0-\varepsilon)n$ points.

The proof smooths the density near the boundary, assigns cell quotas, and runs a padded random greedy process in clock order. Short lines are controlled using the load margin; long lines contribute a hazard whose leading coefficient is $K[\rho]$. Primitive-direction lattice sums are handled by Möbius inversion. Population, incidence, drift, and concentration estimates are closed using Gronwall inequalities, Freedman's martingale inequality, and falling-factorial moments up to a first-failure stopping time.

**Certificate (Theorem 2.1 of [2]).** The density $\rho^*$ is a symmetric $20\times20$ rational grid with integer numerators over $10^5$. Its mass is $6120099/4000000=1.53002475$, its maximum primitive load is $3966091/2000000=1.9830455$, and the certified kernel bound is
$$\sup_p K[\rho^*](p)\le\frac{997999933}{1000000000}=0.997999933.$$
Thus the load margin is $\xi=0.0169545$ and the kernel margin is $\eta=0.002000067$. The lifting criterion gives the stated asymptotic bound.

### A.2 Pillar 1: certificate replay

Three implementations were checked, including one written independently of the claimant's code.

1. **Claimant verifier replay.** The verifier `verify_pillar1_quad.py`, together with `pillar1_quad_enclose.c`, uses exact `__int128` interval branch-and-bound arithmetic. After structural review, it was rerun and reproduced the published values. It certifies maximum primitive load $3966091/2000000=1.9830455<2$, reproduces the six reported height fractions ($3966091/2000000$, $1242399/1000000$, $5430253/6000000$, $2714657/4000000$, $10717047/20000000$, $520381/1200000$), and gives the upper enclosure $\sup K\le997999933/1000000000$ over 211,594 boxes, 158,613 leaves, and depth 14.
2. **From-scratch replay.** The replay program `quad_kernel_replay.c` was built with UBSan and ran clean. It gives the looser but still sufficient upper enclosure $K\le999998831/1000000000<1$ over 537,848 nodes, 403,211 leaves, and depth 13. Exact line loads through height 10 are below the stated $h\ge7$ tail bound $669569/700000$.

The two enclosures concern the same supremum but differ because the implementations have different enclosure strategies and stopping criteria. Neither is claimed to show near-attainment of the true supremum.

3. **Independent implementation.** `independent_check.py`, written from the definitions in §A.1 rather than from claimant code, uses an exact rational breakpoint sweep and reproduces all six height maxima. A Simpson-quadrature point estimate gives $K(19/80,23/80)=0.991876967$, compared with the paper's $0.991877186735687$ and certified interval $[0.991646793,0.992107659]$. The point estimate agrees to about $2\times10^{-7}$ and lies inside the certified interval. Quadrature has no certified error bound and is corroboration only; the certified interval is the rigorous enclosure. The claimant's 536-pivot cross-check also reran clean. It compares exact point enclosures with independent angular quadrature at 536 points: 500 seeded random points, the 32 highest quarter-grid points, and 4 corners. Screening used 1,440 angles and checking used 65,536 angles, with seed 80020. Every floating-point value fell inside its exact interval.

**Negative controls (demonstrated violations).** Two densities that should fail $K\le1$ were run through the claimant verifier: the uniform density of mass 1.30 and $\rho^*$ rescaled to mass 1.56. Both were rejected with exact rational lower bounds exceeding 1: $K\ge205479353/200000000\approx1.0274$ at $(1,1)$ for the uniform control, and $K\ge21397737532288/20808673205445\approx1.0283$ at $(7/20,1)$ for the rescaled control, reproduced exactly in the re-run. These are demonstrated violations of the kernel bound for those densities, showing the acceptance test is not vacuous. Independent quadrature point estimates at the same points ($1.027568$ and $1.028549$) lie above the exact lower bounds, as corroboration.

Internal arithmetic — mass (numerator sum $61{,}200{,}990$), margins $\xi=0.0169545$, $\eta=0.002000067$, the Machin bounds for $\pi$, the tail bound $669569/700000$ — was recomputed with exact rationals; all consistent. Runtime: 178 s on shared CPU against roughly 30 s claimed on the author's hardware; counts identical.

Bound: the interval enclosures rest on the outward-rounding logic of two C programs, read at structure level and mutually agreeing, but not formally verified. Three implementations agreeing, one independent of claimant code, is strong evidence, not proof of the code.

### A.3 Pillar 2: re-derivation of the lifting proof

Every component of Theorem 3.1's proof was re-derived independently: the smoothing lemma; lattice averaging (Möbius filtering of Riemann sums, with the $\sum\varphi(a)/a^2=(6/\pi^2)\log n+O(1)$ constant recomputed); the cumulative hazard bound; the ODE tracking lemma (Poisson signature evolution, oscillation and translation estimates); the padded selection process and survival bound (coefficient chain reproducing $1-91\eta/225$ exactly); medium lines; the incidence setup and feasibility argument; the incidence-sums lemma (dyadic $\Phi$ bound and harmonic bound); joint survival (Bonferroni, factorial moments, prescribed-pick tuples); population concentration; incidence drift (Gronwall closures $3/4$ and $2/5$ recomputed); incidence concentration (four-piece telescoping with Freedman bounds, including the Y3-pair exponent ratio $\ge1.016$ under the paper's $H_1$ condition); and the completion union bound $O(n^{-18}\log n)$. All constants were recomputed; several are loose but valid. The parameter hierarchy $\sigma\to\delta\to H_0\to M\to\varepsilon_0\to K_0\to H_1\to n$ was audited and is acyclic: every largeness or smallness condition depends only on earlier parameters. Theorem 3.1 consumes exactly the hypotheses §A.2 supplies, and the $\varepsilon$ bookkeeping into $\liminf f(n)/n\ge6120099/4000000$ checks.

**The strip bound and its four uses, read with their restrictions.** The smoothing proof rests on the estimate that a time interval of width $a$ meets any line in total length at most $2\sqrt a$. Under the clock of §A.1 this is true and sharp: on a unit-speed line $t$ takes the form $g(s)=g_{\max}-(s-s_0)^2$, so the preimage of a width-$a$ interval has length $2(\sqrt{u+a}-\sqrt u)\le2\sqrt a$, with equality for a tangent interval. Each use was re-derived under the quadratic clock:

- *Smoothing.* Translating by $|u|\le\sigma/2$ changes $t$ by at most $\sqrt2\sigma$ (since $\|\nabla t\|_2\le2\sqrt2$), so the exceptional set lies in a slab of width $4\sqrt2\sigma$, of length at most $2\sqrt{4\sqrt2\sigma}<5\sqrt\sigma$; the kernel error is then $\frac3\pi(10\sqrt2B^2\sqrt\sigma+25B^2\sigma)\le40B^2\sqrt\sigma$ for $\sigma\le1/20$ (coefficient maximum 18.84), and the stated $\sigma$ choices close both margins, as written.
- *Hazard.* Replacing the step truncation by the smooth time-restricted density changes the dominant-coordinate integral $A_\alpha(p,z)$ by at most $V_M=C_0(L_\rho/M+B/\sqrt M)$: the density part contributes $O(L_\rho/M)$ (uniform approximation on cells of diameter $\sqrt2/M$), and the time indicators differ only where $|t(w)-t(p_\alpha)|\le|t(w)-t(p_\gamma)|\le2/M$, a slab of width $4/M$ whose strip length is at most $4/\sqrt M$, with dominant-coordinate measure at most arclength. The pointwise bound holds as written.
- *Line perturbation.* Replacing $p$ by the cell centre perturbs directions by $O(R_M^{-1})$ on far cells ($R_M=\lceil\sqrt M\rceil$); the time indicators then differ only in a slab of width $O(R_M^{-1})$, contributing $O(B/\sqrt{R_M})$, and density and $\|e\|_\infty$ variation contribute $O((L_\rho+B)/R_M)$, as written.
- *ODE translation and subinterval.* Parallel short lines shifted by at most $2\sqrt2/M$ have processed regions differing only where $t$ lies within $O(M^{-1})$ of the active centre time, so their loads differ by $O(V_M)+O_M(n^{-1})$; over a time subinterval of width $a=(\xi/(256BD_0))^2$ enlarged by $2/M$ on each side, the load increment is at most $2B\sqrt{a+4/M}\le\xi/(64D_0)$, the final inequality being the largeness condition $M\ge4/(3a)$ on parameters fixed before $M$, as written.

Numerical falsification tests under the quadratic clock (evidence only): the strip bound over 20,000 random lines and slabs, 0 violations, worst ratio $L/(2\sqrt a)=0.994$, tangent case attaining the bound exactly; step-versus-smooth $A_\alpha$ discrepancies at most $0.017$ of the explicit $V_M$ scale across $M=16$ to $128$ in a model density; parallel-line load differences decaying against the same scale. Earlier numerical tests in this verification encoded a linear clock $t=(x+y)/2$ in place of the paper's quadratic clock and produced an apparent counterexample to the strip bound; that test model was wrong, the apparent gap does not exist, and the claim is withdrawn. The deposited checks file for this section (`checks_quadratic_clock.py`) supersedes those tests, which are retained in the supplement marked superseded so the error remains auditable.

Two cosmetic exposition points, both closable from material already in the proof: the $\omega(k)$ translation estimate uses the log-derivative bound while $p_{\le1}\ge\xi/4$, a bootstrap the paper leaves implicit but which closes from its a priori bound $\max_k\Delta(k)=O(V_M)+O_M(n^{-1})$; and medium-line censoring adds $c/(1-\nu)$ rather than $c$, the difference absorbed by the margin $u_\ell-c\ge M/(nH_1)$ the paper establishes. No incorrect estimate was found. Numerical corroboration elsewhere in the re-derivation (evidence only): lattice-averaging residuals at $n=240$ within the claimed $O(1)$ scale; $\sum\varphi(a)/a^2$ constant stable at 0.6974 to $n=200{,}000$; $\Phi$ values 46.4, 22.0, 80.8 against bound scales above 1300.

### A.4 Conclusion for this bound

The 1.53002475 certificate reproduced exactly under replay by an outside party (claimant verifier re-run, a from-scratch replay, and an independent implementation written from the definitions), the negative controls were rejected with exact rational lower bounds exceeding 1, and the lifting proof re-derived complete as written, with two cosmetic exposition points noted and no incorrect load-bearing estimate found. At these stated evidence levels, the checks support $\liminf f(n)/n\ge1.53002475$, supplying the outside verification that tracker entry 98a [6], as accessed on 2026-12-17, flagged as missing. Larger bounds (§§B–C) supersede it in value, so as of that access it stands as a checked but superseded record, and as a clean example of a checkable computer-assisted proof. No correction is requested of the author.

## Section B. Prellberg: the 1.56400215 bound

### B.1 What is being verified

Let $D(n)$ be the maximum number of points in an $n\times n$ grid with no three collinear. Prellberg's construction uses a continuum density $H$ and an ordering clock $T$ on the unit square $Q=[0,1]^2$:

- a **density** $H \ge 0$, constant on each open cell of a $40\times40$ mesh and zero elsewhere, given by integer numerators $b_{ij}$ in `h.in` ($H = b_{ij}/10^7$ on cell $(i,j)$); its **mass** is $M = \int H$;
- a **clock** $T(x,y) = \sqrt{x} + \sqrt{y} + \Phi(x,y)$, where the correction $\Phi$ is continuous and affine on each of the two triangles of a mesh square, given by integer nodal values $c_{ij}$ in `t.in` on the $41\times41$ node grid. Grid sites are visited in increasing order of $T$; the clock is what makes the sweep "ordered": points are considered front by front, so each site only interacts with earlier sites.

For $p\in Q$, let $F_p(q)=H(q)\mathbf1\{T(q)\le T(p)\}$ be the density of the part of the square the front has already reached when it arrives at $p$, and define the **angular functional**
$$J(p) = \int_0^{\pi} \left(\int_{\mathbb{R}} F_p(p + t e_\theta)\,dt\right)^2 d\theta, \qquad e_\theta = (\cos\theta, \sin\theta),$$
the integral over directions of the squared line mass of earlier density seen from $p$ (both rays included). The **line load** in primitive direction $d \in \mathbb{Z}^2$ is $\int_{\mathbb{R}} H(p + t d)\,dt$; its supremum over $p$ and primitive $d$ is $A$.

**Lifting criterion (Lemma 2 of [5], from Theorem 2 of [4]).** Suppose $\int_{\mathbb{R}} H(p + td)\,dt \le A$ for all primitive $d$ and all $p$, and $J(p) \le K$ whenever $H(p) > 0$. Then
$$\liminf_{n\to\infty} D(n)/n \ \ge\ M \min\left\{\frac{2}{A}, \frac{\pi}{\sqrt{3K}}\right\}.$$
The proof discretises: site $(i/n, j/n)$ gets mass $\lambda H(p)/n$; the sweep theorem [4] then needs two discrete hypotheses — every line load $A_L = \sum_{i \in L} m_i \le 2 - \varepsilon$, and every earlier-pair mass $R_v = \sum_{j < i < v,\ j,i,v \text{ collinear}} m_j m_i \le (1 - 2\varepsilon)\log n$ — and produces a no-three-in-line set of expected size $\sum_i m_i - o(n)$. Bounded variation of $H$ and $F_p$ on lines turns the continuum bounds into the discrete ones: $A_L \le \lambda A + O(n^{-1})$, and Möbius summation over primitive directions turns $J(p) \le K$ into $R_p \le (3\lambda^2 K/\pi^2)\log n + O(1)$, the $3/\pi^2 = 1/(2\zeta(2))$ coefficient being the density of primitive directions. Letting $\lambda$ rise to the smaller endpoint gives the criterion.

For Prellberg's arrays the numbers are $M = 1.560099448375$, $A = 1.9938002325$ (§B.2), $K = 3.27347$ (§B.3), so $2/A = 1.0031095229$ and $\pi/\sqrt{3K} = 1.0025015731$; the angular factor binds, and $M\pi/\sqrt{3K} = 1.56400215113\ldots > 1.56400215$. Both continuum hypotheses are thus load-bearing, and the angular one is the tighter.

**Sweep notation used in §B.4.** In Theorem 2 of [4] the proof runs a randomised ordered selection with weights $m_i$ and a martingale $Z_v$; the dangerous configurations are pairs of earlier collinear witnesses. For sites $u, i$ write $L_{ui}$ for their line and $h_{ui}$ for its height (the sup-norm of its primitive direction). In Lemma 4 the heights are reassigned: $d_{ui} = 1$ if $L_{ui}$ is short or joins $u$ to an old (previously used) site, and $d_{ui} = h_{ui}$ otherwise. For a pair $v, w$ the cancellation sum $Q_{vw}$ ranges over trial sites $i \notin L_{vw}$; the key estimate bounds $\sum_{i \notin L_{vw}} 1/(d_{vi} d_{wi})$, summed line by line through $v$ after the symmetric split recalled in §B.4.3. Only the names $v, w$ are used for the pair throughout.

### B.2 Line pillar and scaling (exact, independent)

Two records agree, one implementation written independently of claimant code:

1. **Independent exact sweep** (`independent_check.py`, written from the note's §B.3 knot formula, not from claimant code): every table entry reproduced to the fraction — $(1,0)$ $797520093/400000000 = 1.9938002325$; $(1,-1)$ $1.993799865$; $(1,1)$ $1.054873555$; $(2,-1)$ $1.30027984625$; $(2,1)$ $0.72229886875$ — with $a \ge 3$ covered by $B/3 < 2$, $B = 5.566111$. So $A = 1.9938002325 < 2$. Mass $M = \Sigma/(1600 \times 10^7) = 12480795587/8000000000$, where $\Sigma = 24{,}961{,}591{,}174$ is the sum of the density numerators (the factor of two between $\Sigma$ and $M$'s numerator is the divisor $1600 \times 10^7 = 2 \times 8\times10^9$); 1569 positive cells, 802 up to transposition, 31 zero; both arrays symmetric and nonnegative. With $3.1415926535 < \pi < 3.1415926536$: $\pi^2 A^2 < 12K$, $3Kc^2 < \pi^2 M^2$, and $cA < 2M$ are all exact-true for $c = 1.56400215$, and $M\pi/\sqrt{3K} = 1.56400215113\ldots > 1.56400215$.
2. **Archived line check** (Kirschenman's `line_check.log` in the repository records): carries the identical fractions. This is an independent operator's archived record, not independent code; it corroborates the values, while the exact recomputation above is the independent implementation.

### B.3 Angular certificate (tiers stated)

The certificate asserts $J(p) \le K = 3.27347$ at every point $p$ where the density is positive, by exact integer dyadic subdivision over the 802 positive cells up to transposition. Three tiers of checking were applied, and they should not be conflated. Throughout this section, three kinds of quantity are kept distinct: **upper enclosures** (rigorous bounds produced by the integer verifier), **point estimates** (floating-point quadrature values with no certified error bound), and **demonstrated violations** (none were found; the negative control below is a failure to certify, not a violation).

#### B.3.1 Tiers

- **Archive tier.** `check.py --archive`: both run ZIPs hash-checked, input and verifier hashes verified, exact inequalities checked, every record's area and subdivision counts validated. The two archived executions — Kirschenman's whole-cell run and Prellberg's quarter-cell run — agree in per-cell, per-depth counts after the stated regrouping conversion: 342,858,098 boxes tested, 257,143,774 leaves, maximum depth 14, zero unresolved area. (The two runs' raw box totals differ slightly, 342,858,098 against 342,857,528, because whole-cell and quarter-cell tilings partition the same cells differently; the agreement that matters is per cell and per depth after conversion, and it is exact.) These are two executions of the same verifier code by different operators, not two implementations.
- **Fresh roots tier.** `check.py --roots` recomputed, in this session, the initial whole-cell subdivision decision for each of the 802 cells — the verifier's first accept-or-split verdict on each untouched cell, before any saved descendant records are trusted. All 802 matched the archive.
- **Full fresh recomputation tier (complete).** Every one of the 802 cells was re-executed fresh and compared byte-for-byte against its archived record: 802/802 cells, 342,858,098 of 342,858,098 boxes, zero mismatches — every cell's fresh stdout is byte-identical to Kirschenman's archived record. The recomputation ran 2026-12-15 to 2026-12-17 (result timestamps 2026-12-15T20:39:06Z to 2026-12-17T11:22:27Z; summed verifier wall time 955,071 s across parallel workers). Sources: GitHub Actions standard runners computed 615 cells (339,445,487 boxes) — 612 cells from a 64-shard run (run 49649867155; 61 shards succeeded, shards 0, 2, and 4 were cancelled and their completed cells salvaged from uploaded artifacts, nothing re-dispatched) and the 3 giant cells from a second run (run 49991989079, all three jobs successful) — and a local single-worker runner computed the remaining 187 cells (3,412,611 boxes). Each shard and the local runner cloned the pinned repository, verified `SHA256SUMS` and the pinned input digests, built `angular.cpp` with `c++ -O3 -std=c++17`, and wrote per-cell JSON records merged by tile with dedupe; no merge conflicts occurred. The three giant cells (10,702,637, 5,635,965, and 4,162,769 boxes) exceed a single job's time budget whole, so they were split into sub-tiles by quadtree halving (the largest into 16 sub-tiles, the others into 4) and the sub-tile outputs composed back to the parent cell: per-depth box counts sum across sub-tiles, and the printed bound value is the maximum across sub-tiles. That composition was validated before dispatch on already-completed cells at both split levels, reproducing the parent cells' archived stdout byte-for-byte, and every sub-tile stdout is recorded in its cell's JSON record so the composition is auditable. The composed giant-cell outputs match the archive byte-for-byte, as do all other cells. Negative control: the same verifier rebuilt with the acceptance numerator tightened to $K = 3.20000$ fails to certify, leaving unresolved boxes whose upper enclosures exceed 3.20 (ratios $\approx 3.2695$). This shows the acceptance test is not vacuous at that setting — the verifier does not certify a bound it cannot enclose. By itself it does not prove the true kernel exceeds 3.20; unresolved boxes are a failure to certify with the chosen settings, not a demonstrated violation.

#### B.3.2 The numbers near $K$

Three different quantities sit near $K = 3.27347$, and they say different things.

- The verifier's per-tile diagnostic reports a **peak enclosed ratio**: an upper enclosure of $J$ over the tile, printed through a `double` conversion with 13 significant digits. Archived tiles report values just below $K$ (for example $3.273469995524$ on one archived tile). That printed value is a rounded diagnostic, not an exact rational; the exact object is the acceptance inequality, which is evaluated in integer arithmetic. An upper enclosure close to its acceptance threshold shows the certificate's margin is thin; it does not by itself establish a nearby lower bound on the true supremum of $J$, and this report does not claim near-attainment on its basis.
- This report's independent midpoint quadrature gives **point estimates** of $J$ at $(0.5625, 0.0875)$: $3.27336$ on a coarse grid and $3.26949$ on a finer grid. The quadrature has no certified error bound and is not an estimate from below or from above; the decrease under refinement is itself a reminder that no direction can be assumed. Both values are consistent with $\sup J \le K$ and are offered as corroboration only.
- A density $\times 1.05$ control: $J$ is quadratic in the density, so the coarse point estimate scales by $1.05^2 = 1.1025$ to $3.27336 \times 1.1025 = 3.60887$, above $K$. As a point estimate this corroborates that the bound genuinely binds near the stated density; it is not a certified violation for the scaled density.

#### B.3.3 Enclosure logic

The verifier (`angular.cpp`) was read in full: integer square root with float start corrected in both directions; deadline by tangent upper bounds rounded upward; donor interpolation with floored terms; omission test matching the note's three-unit rounding argument; envelope counting with positive jumps to the upper envelope and negative jumps strictly below the lower; reciprocal sums rounded upward after addition; acceptance an exact integer inequality; minimum box side 2 with missed area counted and asserted (area + missed $= d^2$), so an undecided box fails loudly rather than passing silently. The enclosure inequalities were re-derived: tangent deadline $\tau \ge \sup T$ on each root box; floored-vertex interpolant below $T$ by concavity, clipped region a superset of $\{T \le \tau\}$, crossings rounded outward; omission test (minimum at a corner, three floorings lose $< 3$ units); slope envelopes exact in both branches; signed-jump counting bounds each term from above; acceptance $\sum Z^2 \le 327347 \cdot N(10^7 P)^2/100000$ is exactly $J \le K$ with exact division; ranges $3NP^2 = 1.351\times10^{18}$, $4U = 8.808\times10^{18} < 2^{63}$, $\sum 4NZ^2 < 1.801\times10^{36} < 2^{127}$.

#### B.3.4 Bound and the completed recomputation

At the time of the original checking (2026-12-14), full fresh recomputation of all 342.8M boxes had not been completed ($\approx$350 core-hours extrapolated at the measured rate on shared CPU); the cells not then recomputed fresh rested on the archive tier — two executions agreeing per cell per depth, hash-chained records — with all 802 root decisions recomputed fresh. That tiering was disclosed in the earlier version of this report, and the reviewer found the disclosure appropriate. The full fresh recomputation has since been run to completion (2026-12-15 to 2026-12-17) as described in §B.3.1: every cell re-executed fresh, every fresh stdout byte-identical to its archived record, 802/802 cells and 342,858,098/342,858,098 boxes with zero mismatches, so no cell now rests on the archive tier alone and the archive-tier caveat is retired. What the recomputation establishes is bounded and should be stated plainly: it re-executes the claimant's verifier (`angular.cpp`) fresh on every cell and compares against Kirschenman's archived records; it does not independently re-derive the enclosure logic. That rests on the structure-level audit of §B.3.3 plus the independent quadrature of §B.3.2. The enclosure logic rests on one C++ program read at structure level, not formally verified; two archived executions agreeing, 802 fresh root decisions agreeing, a complete fresh re-execution of all 342.8M boxes agreeing cell for cell, and independent point estimates landing below $K$ are strong evidence, not proof of the code.

### B.4 Sweep analysis re-derivation

Theorem 2 of [4] (weights, $F_L$ identities, path bounds, product lemma, cancellation estimate, retirement moment bound) and Lemma 2 of the note [5] (BV rectangular-sum errors, earlier-mass bound $\lambda f_p(d/h)/h + O(1/n)$, variation of $g$ by transverse integration, Möbius summation giving the $3/\pi^2$ coefficient) were re-derived from first principles, constants recomputed. The probabilistic strategy, in brief: sites are selected independently with probabilities proportional to their masses in clock order; legality (no three collinear) is enforced by retiring a site when an earlier collinear pair threatens it; the martingale $Z_v$ tracks the probability that $v$ survives unretired; the cancellation estimate (Lemma 4) shows the pair-witness sums $Q_{vw}$ are $n^{-\varepsilon/2}$-small with overwhelming probability, so retirement costs only $o(n)$ expected points; Lemma 2 converts the continuum bounds $A$ and $K$ into the discrete hypotheses $A_L \le 2 - \varepsilon$ and $R_v \le (1 - 2\varepsilon)\log n$. All components verify. No incorrect estimate was found.

#### B.4.1 Lemma 4's $Q_{vw}$ estimate, read with its restrictions

The estimate needs $\sum_{i \notin L_{vw}} 1/(d_{vi} d_{wi}) = O_k(n^{2/3})$ for the reassigned heights of §B.1. The proof splits by which height is smaller: "By symmetry take $d_{vi} = d \le d_{wi}$" [4, Lemma 4]. On a line $\ell$ through $v$ of assigned height $d$, the retained sites satisfy $d_{wi} \ge d$, so each summand $1/d_{wi}$ is at most $1/d$; the line carries $O(n/d)$ grid sites, and the restricted sum is therefore $O(n/d^2)$, as written. (Height-one reassignment does not disturb this counting bound: such a line has at most $n$ sites.) The companion bound $O_k(\sqrt{t})$ on any $t$ sites of a line missing $w$ — by counting distinct lines through $w$ up to height $\sqrt{t}$ and bounding each remaining term by $1/\sqrt{t}$ — also holds on the restricted subset. With $O_k(d)$ lines of height $d$ and the weight $1/d$ from the first denominator, the total is $O_k(\sum_{d \le n} \min\{\sqrt{n/d}, n/d^2\}) = O_k(n^{2/3})$, the split at $d = n^{1/3}$ giving the exponent; the opposite ordering is symmetric. Multiplication by $m_i = O(1/n)$ and repetition over the $k$ groups give $\mathbb{E} Q_{vw}^k \le C_k(\beta + n^{-1/3})^k = O_k(n^{-k\varepsilon})$ and $P(G) = O_A(n^{-A})$ as stated, and the retirement argument (ordinary/exceptional split at $D = (\log n)^{1/4}$, Markov under $Z_v\,dP$, ratio $((1-2\varepsilon)/(1-\varepsilon))^k \to 0$) closes as written.

For the original heights the stronger bound $n^{o(1)}$ is Lemma 3.4A of [3] and [2], cited by Prellberg [4]. I re-derived that argument as verification of existing mathematics, not as a new bound: the dyadic bound $\Phi(v,w) = \sum 1/(h_{vi} h_{wi}) \ll (1+\log n)^2 d_{\max}$ (partition heights dyadically; $O(H^2)$ directions; a divisor $g$ of $\det(v' - v, d)$ restricts $k$ to one residue class mod $g$ and an interval of length $O(gH'/H)$, giving $O(H'/H)$ values per divisor; $d_{\max} = n^{o(1)}$) and the harmonic bound $\sum_{i \in \ell} 1/h(v,i) \ll (1+\log n) d_{\max}$. The extension to the reassigned heights $d_{ui}$ (short lines cost a factor $\le H^2$; the $O_k(1)$ reassigned lines cost one harmonic bound each) is presented as an alternative estimate reaching the same $n^{o(1)}$ conclusion; it is not needed, since the $O_k(n^{2/3})$ bound above already closes the lemma.

#### B.4.2 Numerical corroboration

Falsification-tier evidence only, never proof: $\Phi$ worst-case 98.4/151.3/216.8 at $n = 60/120/240$ with $\Phi/n$ falling; discrete $R_p$ from the actual arrays gives worst $R_p/\log n = 1.039$ ($n = 200$) and $1.540$ ($n = 400$) at $\lambda = 1.5$, below the $3\lambda^2 K/\pi^2 = 2.239$ coefficient; the Möbius sum's $O(1)$ remainder is stable at 2.908 for $n = 50\ldots400$. Monte Carlo sweep simulations (legality-checked; two occupation-counting bugs in my simulation code were caught by the legality check and fixed before any numbers were used) give legality 120/120 at $n = 24$ and 60/60 at $n = 40$, $\mathbb{E} Z_v \approx 1$, and mean selected/$\sum m$ rising $0.846 \to 0.874$ with $n$, the small-$n$ retirement loss the theorem sends to $o(1)$.

#### B.4.3 Withdrawal of the earlier gap claim

Version 3 of this report claimed the per-line $O(n/d^2)$ estimate of §B.4.1 was false as stated, with the counterexample $v = (0,0)$, $w = (0,1)$, $i = (n-1,1)$ on the line through $v$ in direction $(n-1,1)$, where $d_{vi} = n-1$ and $d_{wi} = 1$. That claim was incorrect: the site satisfies $d_{wi} < d_{vi}$ and belongs to the opposite half of the symmetric split, so it never enters the restricted sum the estimate governs; its restricted contribution is zero. The numerical test deposited with v3 encoded the same omission. The claim, and v3's statements that the note as posted does not prove its theorem and that a repair is required, are withdrawn. The rStation reviewer identified the error; the correction is recorded in the supplement (`CORRECTION-2026-12-15.md`) and in the amended verdict and ledger copies deposited with this version. The lesson is recorded plainly because it is the kind this report exists to catch: a counterexample must satisfy the governing restrictions of the estimate it attacks.

### B.5 Conclusion for this bound

Headline at evidence level: the line pillar and scaling were recomputed exactly by implementations written from the definitions; the angular certificate reproduced exactly at the tiers stated (archive agreement, fresh roots, and a completed full fresh recomputation of all 802 cells with zero mismatches, negative control behaving as a failure to certify); the sweep proof re-derives in full with no incorrect estimate found. At those tiers, the checks support $\liminf D(n)/n > 1.56400215$: no incorrect load-bearing estimate was found in the argument examined. At the 2026-12-17 access, tracker 98a [6] already listed this bound unasterisked on the strength of the earlier computational replay; this report adds the pieces that replay did not cover — a full re-derivation of the sweep theorem and a complete fresh re-execution of the angular certificate — together with an independent exact line pillar and a definitions-first exposition of the criterion so the verification can be checked without the supplement open. No correction is requested of the author. The one correction in this version is to this report's own earlier claim, withdrawn in §B.4.3.
## Section C. Gu2026: the 1.5680058536 bound

### C.1 What is being verified

Gu2026 [8] claims
$$C_{98}=\liminf_{n\to\infty}\frac{F(n)}{n}\ \ge\ \frac{2312118711540664051}{1474560000000000000}\ =\ 1.568005853638\ldots\ >\ 1.5680058536,$$
where $F(n)$ is the largest number of points selectable from $\{1,\ldots,n\}^2$ with no three collinear.

**Document relationship.** The Gu2026 claim is stated in the proof note `PROOF.md` [8], titled "A lower bound for the no-three-in-line constant (Tao 98a)" (14 December 2026), whose opening line reads "For Tao's table, 98a" before boxing the bound above. In that title and opening line, "Tao 98a" names Tao's tracker constant and entry [6] — the target constant — not a separate claimant or a separate bound. `PROOF.md` is the concise statement of the same Gu2026 claim verified in this section; "Gu2026" in this report denotes that claim and its author, A. Gu (FireflySentinel).

The construction uses Als2026's $96\times96$ height table and clock [9], with a refinement consisting of two parity passes over one small rectangle. A primitive lattice line alternates exactly two of the four coordinate parity classes. The construction therefore accounts separately for the blocking risk of each class pair, including cross terms between the portions of a line inside and outside the rectangle.

The two relevant Als2026 mass quantities must not be conflated:

- The raw table mass is $1445069063/921600000=1.568000285373\ldots$.
- Als2026's scaled table claim is the raw mass multiplied by $2000001/2000000$: $(1445069063/921600000)\cdot(2000001/2000000) = 963379857023021/614400000000000 =1.568001069\ldots$.

Gu2026's equation (1) uses the raw table mass and applies its own scaling parameter $\lambda=1.00000073$. The report's scaling-only upper endpoint is $1.5680014457$; the two parity passes supply approximately $4.4\times10^{-6}$. The final Gu2026 bound exceeds Als2026's scaled table claim by approximately $4.78\times10^{-6}$.

**Ordered-sweep theorem.** Gu2026 applies Prellberg's ordered-sweep theorem [4]. Work on the shifted grid $\{0,\ldots,n-1\}^2$; assign each point $i$ a nonnegative mass $m_i$, discard zero-mass points, and fix a total order $\prec$. Define
$$A_\ell=\sum_{i\in\ell}m_i,\qquad R_p=\sum_{\substack{i\prec j\prec p\\i,j,p\text{ collinear}}}m_im_j.$$
Gu2026's governing statement, quoted verbatim from [8, §1]: "If $\max m_i=O(1/n)$, and there is a fixed $0<\varepsilon<1/4$ such that for all sufficiently large $n$ every line has $A_\ell\le2-\varepsilon$ and every retained point has $R_p\le(1-2\varepsilon)\log n$, the theorem gives a random set with no three collinear points whose expected size is $\sum_im_i-o(n)$." The theorem statement and hypotheses were checked verbatim against [4, Theorem 2], including the $R_p$ definition, and Gu2026's usage matches. Theorem 2's proof is examined in §B.4; this section checks that Gu2026's construction meets its hypotheses.

**Construction data.** Let $k=96$, $D=64$, $U=10^5$, and $\lambda=100000073/10^8$. The external data are Als2026's pinned `v96.dat` [9]: $k^2$ height integers $h_{ij}$, summing to $1445069063$, and $(k+1)^2$ time integers $T_{ij}$. Both tables are symmetric under exchange of coordinates; no clock triangle is constant.

The density is $h_{ij}/U$ on the open cell $(i,i+1)\times(j,j+1)$ in $(kx,ky)$ coordinates and zero on cell boundaries. The clock $\tau$ is the affine interpolation of $T_{ij}$ on the two triangles of each cell (cut along the lower-left to upper-right diagonal).

Inside cell $(90,90)$, where the raw density is $28/U$, lies the open rectangle
$$P:\quad (kx,ky)=\left(91-\frac{u+v}{D},\,91-\frac{u-v}{D}\right), \qquad 8<u<20,\quad -4<v<4,$$
with area $A=1/196608$. Put $t=(20-u)/12$. The visit order has three steps, with ties broken lexicographically within a step:

1. Points outside $\overline P$, of height $\lambda\rho$, visited in increasing $\tau$.
2. Points in $P$ of parity class $(0,0)\bmod 2$, of height $a(t)=12/5-3t/2$, visited in increasing $t$.
3. Points in the other three parity classes in $P$, of height $b(t)=(6c(t)-a(t))/5$, where $c(t)=11/20+7t(1-t)/5$, also visited in increasing $t$.

Points on $\partial P$ have height zero; every mass is $<8/n$. The total mass is
$$\sum_i m_i =n\left[\lambda\left( \frac{1445069063}{921600000}-\frac{28A}{U} \right)+\frac{87A}{100} \right]+O(1) = n\frac{2312118711540664051}{1474560000000000000}+O(1). \tag{1}$$

**Estimates to be verified.** Gu2026 proves, with $\varepsilon=10^{-9}$, that every line capacity satisfies $A_\ell\le2-\varepsilon$, and that
$$R_p\le \left(\frac13\sum_{\delta\ne0}\mathcal N(Y_\delta)\right)\log n+O(1), \qquad \mathcal N(Y)=\frac3{\pi^2}\int_0^\pi Y(\theta)^2\,d\theta. \tag{2}$$
Here $Y_\delta$ is the arc-length chord integral through $p$ of $(h_{\gamma,p}+h_{\gamma+\delta,p})/2$, where $\gamma$ is the parity class of $p$, and $h_{\sigma,p}$ is the height of class $\sigma$ restricted to positions visited no later than $p$. Ties within a step are included, which is a valid upper bound.

The coefficient in (2) is shown to be $<1-10^{-8}$ by splitting at $P$. Outside $P$, $Y_\delta\le\lambda Y_p^0$ pointwise, and the angular certificate gives
$$\mathcal N(\lambda Y_p^0)\le \frac{28073540878267091143835283146341} {28073541343385664000000000000000} <1-10^{-8}. \tag{3}$$
Inside $P$, the half-chord kernels reduce to one-dimensional estimates, and the two passes are controlled by the Bernstein-certified inequalities (9) of [8]. Sections C.2 and C.3 check the certificate and the analysis.

### C.2 Certificate replay

This section distinguishes exact recomputations, rigorous upper enclosures, and floating-point point estimates without certified error bounds. No demonstrated violation of a claimed bound was found.

#### C.2.1 Inputs and exact recomputations

Inputs were pinned before checking: Gu2026's proof and checker at commit `c9a9682` [8], and Als2026's tables and verifier at commit `6f3ba42` [9]. The `v96.dat` SHA-256 begins `ef71152a` and ends `62f`.

An implementation written from the definitions in §C.1, not from claimant code, recomputed the following exactly:

- Both tables are symmetric; the height sum is $1445069063$, the maximum height is $795012$, $h_{90,90}=28$, and every clock triangle is nonconstant.
- The maximum cell-time spread is $149833\le150000$; the strip-90 sum is $14513974$.
- The appendix coefficient-norm bound gives $\max|C|_1=103688156<3\cdot10^8$ at every threshold, and the accumulator bound $8894628937416400896<2^{63}$ holds.
- An exact rational sweep reproduces the line-capacity maxima: height 1 gives $2398399/1200000$; heights 2, 3, and 4 give $9179173/6400000$, $59736211/57600000$, and $4276467/6400000$, all below $8/5$. The tail bound is $7.95012/5=198753/125000<8/5$. Diagonal intercepts through $P$ attain maximum $9470731$. Height-1 lines through $P$ are the axis and diagonal lines represented by the strip sums, which are below $8/5$. The $P$-contribution bound $(12/5)(20/6144)$ leaves margin $0.392$. Thus every line capacity satisfies $A_\ell\le2-\varepsilon$ for $\varepsilon=10^{-9}$ and sufficiently large $n$.

**Mass and scaling arithmetic.** Equation (1), evaluated using the raw height sum, gives the claimed Gu2026 fraction exactly:
$$\frac{2312118711540664051}{1474560000000000000} =1.568005853638\ldots>1.5680058536.$$
Equation (3) reproduces digit for digit. The raw table mass is $1445069063/921600000=1.568000285373\ldots$. Als2026's scaled table claim is that raw mass multiplied by $2000001/2000000$:
$$\frac{1445069063}{921600000}\cdot\frac{2000001}{2000000} =\frac{963379857023021}{614400000000000} =1.568001069\ldots.$$
These are distinct from Gu2026's own scaling calculation. Its parameter satisfies $1.00000073<\lambda^*<1.00000074$, verified by Machin bounds for $\pi$. Scaling alone gives $1.5680014457<1.568001446$; the parity passes contribute approximately $4.4\times10^{-6}$. Hence the final Gu2026 bound exceeds Als2026's scaled claim by approximately $4.78\times10^{-6}$. The inequality $6A/\pi^2<L^2$, with $L=\sqrt{6A}/\pi$, and the pass margin $6L^2/25=9282243/12500000000000$ are exact.

**Claimant checker replay.** `endpatch.py` was read before execution and rerun. It passes the old-region bound, both strict parity-pass checks, and the mass fraction. This is a replay of claimant code, not an independent implementation; the exact independent recomputations above are separate checks.

#### C.2.2 Outside-chord bound and kernel identities

An independent implementation of the corner formula (4) reproduces all twelve vertex bounds for the outside-chord function $B_0(u)$. Examples include $0.99728220\le0.997283$ and $0.99692725\le0.996928$ at $u=8$, and $0.99801982\le0.998020$ and $0.99844706\le0.998448$ at $u=18$. Direct numerical evaluations at 30 sampled points in $P$ give maximum ratio $0.99993$ to $B_0(u)$; these are point estimates and corroborate the exact vertex computation.

The kernel identities (6) of [8] were checked by direct slope-variable integration as point estimates: $\int E^2/(2AS)$ and $\int F^2/(2AS)$ evaluate to $1.0003$–$1.0005$ at $t\in\{0.2,0.5,0.8\}$, consistent with the stated equalities at quadrature level; $\int EF/(AJ)$ evaluates to $1.000$–$1.002$ at $w_1=W/2$, the equality case of the concavity argument, and to $0.78$–$0.86$ at $w_1=W/4$, strictly below $1$ as the inequality requires; the $S$ monomial formula agrees with numerical integration to relative error $<10^{-6}$. The quadrature has no certified error bound and is not used as proof; it corroborates identities whose proofs are re-derived in §C.3.

#### C.2.3 Bernstein certificates

The inequalities (9) of [8], which control the two parity passes, are certified there by Bernstein-coefficient positivity on 24 intervals. Independent polynomial arithmetic reproduces strict positivity on all 24 intervals. The minimum coefficient margins are $0.439$ for $d(t)$, $0.0437$ for the first inequality, and $0.00458$ for the second, thinnest at $j=23$ near $t=1$. Also $0<b(t)<4/5$ throughout $[0,1]$. Direct numerical evaluations of $S$ and $J$ give ratios to $d(t)^2$ at most $0.914$ and $0.986$; these are point estimates, while the exact certificates are the load-bearing evidence.

#### C.2.4 Angular certificate

Als2026's integer verifier `fast.cpp` subdivides slope triangles over four charts and accepts a triangle using the exact integer test $303964V<NQ^3$. The archived run `angular96.txt` reports six refinement levels, $D=16$ to $512$, with 5,380,940 triangles, 4,625,529 leaves, and zero remaining at the final level. The largest enclosed value is
$$K_*=\frac{8422049967282687}{2560\cdot10^{12}} =3.289863\ldots.$$
Scaling this enclosure by $\lambda^2$, with $\pi>3.14159265$, gives (3). The appendix to [8] proves the passage from the integer certificate to the continuous inequality; that proof was audited line by line against `fast.cpp` in §C.3.

Independent quadrature spot-checks, using exact $\tau$-crossing splits, give a maximum sampled value $3.285589$ over 155 points, ratio $0.99870$ to $K_*$. These are point estimates and corroboration only. An earlier integrator in this verification reported $3.29449$ at one point; brute force line sampling and the chart method instead agree near $3.2707$. That discrepancy was an error in this report's own code; the erroneous result was discarded and is recorded in the audit trail.

The verifier was freshly rerun for this report at commit `6f3ba42`, with the pinned inputs hash-checked before compilation. It reproduced the archived certificate exactly: 5,380,940 triangles, 4,625,529 leaves, no remaining triangles at the final level, and identical per-level maxima, digests, counts, and worst-pivot records. The transcript is byte-identical to `angular96.txt` and to Gu2026's `replay96.log` after removing machine-dependent elapsed-time fields.

The binding level is $D=16$, where the enclosed value is $3.289863268470\ldots$, approximately $1.46\times10^{-9}$ below the acceptance threshold. The run used GitHub Actions runners, sharded by level and job range. The evaluation code was not changed; scheduling changes were tested to produce identical transcripts on levels $D=1$ to $4$, and checkpoint/resume and shard-merge outputs were checked against an unpatched execution.

This is a fresh replay of one verifier, with its enclosure logic audited structurally but not formally verified. The replay, archived executions, independent arithmetic checks, and quadrature corroboration provide strong evidence, not a formal proof of the verifier's code.

### C.3 Analytic re-derivation

Every load-bearing step of [8] was re-derived with each estimate checked under its stated restrictions. No estimate failed under those restrictions.

- **Section 3:** The Möbius coefficient and the $\frac13\sum_{\delta\ne0}\mathcal N(Y_\delta)$ factor re-derive as stated. The early-mass Riemann-sum error is uniform in $p$; squared errors contribute $O(1)$. Axes and diagonals contribute $O(1)$. Ties are counted using $\le$, a valid upper bound.
- **Section 4:** Outside $P$, $Y_\delta\le\lambda Y_p^0$ pointwise, so (3) covers all three nonzero parity classes. The reduction to $q\le4$ uses $\max\rho=7.95012<8$; for $q\ge5$, the bound is at most $1.590024<8/5$.
- **Section 5:** The corner formula (4), sign-dependent center choices, convexity steps, bilinear interpolation, and logarithmic remainder bound re-derive.
- **Section 6:** The pass bookkeeping $X_0=E(a)/2$, $X_1=(E(a+b)+F(a))/2$, $X_2=E(b)$, $\bar X=E(c)+F(a)/6$ matches the visit order; the square and cross-term bounds re-derive, as does the margin $1-\frac6{25}L^2$ in both passes.
- **Section 7:** The tangent-line replacement and Bernstein coefficient identity re-derive. Positivity of all Bernstein coefficients implies strict positivity on $[0,1]$.
- **Continuous enclosure appendix:** The barycentric weights, endpoint ranges, half-plane coefficients, convex/concave cases, fallbacks, mean-square bound, subdivision, and acceptance test were checked against `fast.cpp`. The integer acceptance test is equivalent to the stated enclosure inequality.

The parity accounting gives each nonzero direction class weight $1/3$ in (2), because a primitive line alternates exactly two parity classes. Gu2026 reserves the late rectangle $P$ where the base table is nearly zero (height $28\cdot10^{-5}$), so almost all of $P$'s mass is gain; the cross-term budget $d(t)=(1-B(t)-2L^2)/(2L)\approx0.44$–$0.85$ grows only as $\sqrt A$, which is why $P$ must stay small unless the outside chord $B(t)$ is pushed down first. The base $96\times96$ table carries most of the improvement over $1.56400215$. The raw table mass is $1445069063/921600000=1.568000285373\ldots$. Als2026's scaled table claim is $963379857023021/614400000000000=1.568001069\ldots$, obtained by multiplying the raw mass by $2000001/2000000$. Gu2026 instead starts from the raw mass in equation (1) and applies its own $\lambda$; scaling alone gives the upper endpoint $1.5680014457$. The parity passes add approximately $4.4\times10^{-6}$. This distinction corrects the earlier mislabeled reference note; it does not alter the recomputed mass identity, certificate, parity inequalities, or final bound.

### C.4 Conclusion for Gu2026

The exact line-capacity calculations, outside-chord vertex bounds, Bernstein certificates, mass identity, and scaling arithmetic were recomputed as described above. The claimant's checker was rerun, and the angular certificate was freshly replayed with a byte-identical transcript. The analytic argument was re-derived. The verifier's enclosure logic was audited structurally but is not formally verified.

At these stated evidence levels, the checks support
$$C_{98}\ge \frac{2312118711540664051}{1474560000000000000} >1.5680058536.$$
At the tiers stated, this report's checks support the Gu2026 bound and its stated construction; as stated in the Summary, the report is an independent verification by parties other than the claimants but not a formal proof audit, and it does not propose a successor construction. The raw/scaled Als2026 mislabeling in an earlier version of this report is corrected above and does not change the Gu2026 bound.

## Appendix A. Reproducibility and provenance

All inputs and code were pinned before checking. Supporting code, data, certificates, logs, and detailed step paths are deposited in the companion supplement; the verification report itself does not replace those artifacts. The supplement identifies the pinned commits and hashes so a reader can reproduce the checks. The full hash values, exact URLs, and supplement filenames below are stated exactly; abbreviated hashes in the main text (for example `ef71152a…62f`) refer to the full values listed here.

### A.1 Paper 135 inputs and code

Inputs pinned at `dualverse-ai/no-three-in-line` commit `53b516c93f73d6bdb3aa526f8ba5f0d11290e069`, folder `lower-bound-1.53002`. The $\rho^*$ JSON SHA-256 begins `c7106ada` and ends `ae49`, matching Paper 135; the paper source SHA-256 begins `823e9080` and ends `238480`, matching the repository's `SHA256SUMS.txt`. Every fetched file hash-checked clean.

Hash inventory (SHA-256, computed on the copies executed):

- `verify_pillar1_quad.py` (claimant): `ff386981ae8cd12a93845bb4e5b95e3b4834a576d51cb05333425f9c9360c46a`
- `pillar1_quad_enclose.c` (claimant): `0c9afff214d18e990815bf961b968b6e18da81314e4b09e8a3c71545f9368a89`
- `crosscheck_quad.py` (claimant): `f05e3cc4c41982849ff8800c53f6774d3a5eed32e19a8b671597301d795bbb1b`
- `quad_kernel_replay.c` (repository replay): `dac3d61043976f1180995cb5a7993ff2f6d10f732645bbdc36aff5dafdaa1cb7`
- `independent_check.py` (this report's Pillar 1 checker): `ae7a46105ab2a314e2e52dd7dbf0ab3e57c18cbd71aaa28882c690b36ef7e90c`
- `checks.py`, `checks2.py` (Pillar 2 numerical checks; strip sections superseded, see below): `5ee61ed8a3b086387294f527dc1a5170a15b6611ee04459a5e2bc3de5fb5519d`, `0755116f31207b646d773432b7eed5f7d5aee72881a578fe4fccc88c7dc15d0a`
- `checks_quadratic_clock.py` (quadratic-clock re-audit checks): `000676a218a595d98c2a119edb7ccb962d3bc03ee541584570b4ed12afa4ece3`

Build details: the claimant enclosure compiles as exact `__int128` interval arithmetic via the verifier's own compile step; the replay was built with UBSan (undefined-behavior sanitizer) enabled and ran clean; the cross-check compiles its floating quadrature with `cc -std=c11 -O3 -fopenmp`. This report's checkers are Python 3 (exact `Fraction` arithmetic for the rational sweep; Simpson quadrature for kernel point estimates), run in a pinned virtual environment.

Deposited in the supplement (`deposit-paper135-verification/`, with its own `SHA256SUMS.txt`): `independent_check.py`; `checks.py` and `checks2.py` with `SUPERSEDED-2026-12-15.md` marking their linear-clock strip sections superseded; `checks_quadratic_clock.py` and `checks-quadratic-clock-results.json`; the per-lemma re-derivation ledger (`stone2b-pillar2-ledger-2026-12-14.md`, SHA-256 `98a9dd59d7e0c41c8712966b12824c67c99ebd6cbf69f533862f02a96ffdcc06`) and its quadratic-clock re-audit (`stone2b-ledger-reaudit-2026-12-15.md`, SHA-256 `88478194b857a7927894bbb061d22155b2677baa20b28fc28df9698ddd698213`); the step-by-step logs (`step-path-stone2-2026-12-14.md`, SHA-256 `66528b3c7050c6253ca8dc899859919628e982a37668f5211b716e17a73149b1`; `step-path-stone2b-2026-12-14.md`, SHA-256 `bcfd35e195f3dd2c068fbeac7384fb52bb3e43c7fee101f03eae8f423f8228c7`); and the two verdict records. All runs were local.

### A.2 Prellberg inputs and code

Inputs pinned at `ThomasPrellberg/no-three-in-line-wavefront-certificate` commit `924e1ab610bad0c7973f0f15dccd039c875fef42` (`sha256sum -c SHA256SUMS` passes on every file; arrays and verifier unchanged from `4484667`). Ordered-sweep theorem: arXiv:2612.12629v1, Theorem 2; source tarball SHA-256 `fbfa8689891b202bb64e14b3e81c6705c81a6e144e00a98353290abbdbb8c35e`; note source `Sweep.tex` SHA-256 `21834c6efeef6dcdf7b6c765f2380b5a74e37062247f21b7bcd122bb9c8f62c7`. Claim chain: v1 $K = 3.28986 \to 1.56010135$, tightened to v2 $K = 3.27347 \to 1.56400215$ on the same density and clock; only the verifier's acceptance numerator changed ($328986 \to 327347$).

Hash inventory (SHA-256):

- `h.in` (density numerators): `ab4cb6874e6927d74b2eacaf9d4de473fbfc25386b242f26f710cb60f94b0ec5`
- `t.in` (clock numerators): `004c26edbf39ab8d4bfcc063c04a6f90ffcafb555085b24e48285ca9e8ec2df2`
- Kirschenman whole-cell archive ZIP: `b17d56310b1886c9267dc10b07ec4fd6c5ec34dea0c2db786117576f55127139`
- Prellberg quarter-cell archive (`quarters.zip`): `9bf33062fd123a444ff23b5d3d6151d0c9fad5d9a08307d2876693cbd03f9c35`
- `angular.cpp` (claimant verifier, 236 lines): `a7dcfdcdb57a48fd5c0bda43effdea5c778d625c64b08cc196c205619b0e356d`
- `check.py` (claimant driver: archive, roots, and run modes): `e696223b0739cb75d318a34275d76a860027b78bab9bbe5b49320fcc8b14bfb2`

Hashes of this report's deposited Prellberg scripts (as patched to accept path arguments) are listed in the supplement's `SHA256SUMS.txt`. Build details: `check.py` compiles `angular.cpp` with `c++ -O3 -std=c++17` and refuses to run with assertions disabled (the source carries `#error` under NDEBUG, and the driver requires Python assertions enabled). The verifier's acceptance test uses exact integer arithmetic, with assertions on every range bound the note claims; its printed peak-ratio diagnostic is a `double` (see §B.3.2). This report's checkers are Python 3 (exact `Fraction` arithmetic for the rational line sweep; floating-point quadrature for $J$ point estimates and Monte Carlo), run locally.

Deposited in the supplement (`prellberg-verification-supplement-v4.zip`, with its own `SHA256SUMS.txt`): `independent_check.py` and `j_spotcheck.py` (line-pillar checker and $J$ quadrature, both accepting input/output paths); `checks.py` and `checks_mc.py` / `checks_mc2.py` / `checks_mc3.py` (sweep numerical checks and Monte Carlo); results files `independent_check_results.json`, `j_spotcheck_results.json`, `fresh_sample_results.json`, `checks-results.json`, `checks-mc-results.json`; `CORRECTION-2026-12-15.md` (withdrawal of the earlier gap claim, §B.4.3); the per-component re-derivation ledger and verdict records with the correction banner of 2026-12-15 prepended where the withdrawn claim appeared (`stone3b-sweep-ledger-2026-12-14.md`, `stone3-verdict-2026-12-14.md`, `stone3b-verdict-2026-12-14.md`); step-by-step logs `step-path-stone3-2026-12-14.md`, `step-path-stone3b-2026-12-14.md` (same correction banner), and `step-path-stone3-report-v4-2026-12-15.md`. The stone 3/3b runs were local. The full fresh recomputation (§B.3.1, §B.3.4) is recorded in the lab under `campaign/full-recompute/`: per-cell JSON records for all 802 cells (the three giant-cell records carry every sub-tile stdout), the merge ledger and Actions merge log, the runner scripts (`runner.py`, `giant_runner.py`, `merge_actions.py`, `progress.py`), and the step path `step-path-fullrecompute-2026-12-15.md` whose Stone FR.6 records the completion totals. The Actions-side scripts and workflows are in the public `hafren_lab` repository (`experiments/no-three-in-line/full-recompute-actions/shard.py` and `giants.py`; workflows `full-recompute.yml` and `full-recompute-giants.yml`; runs 49649867155 and 49991989079).

### A.3 Gu2026 and Als2026 inputs and code

Inputs pinned at `FireflySentinel/optimization-constants-llm-experiment` commit `c9a9682a9bdf9cbc73a839953d35ef35eee84a81` (Gu2026 proof, checker, replay log) and `Alswek123/no-three-in-line-ordered-sweeps` commit `6f3ba42d80ff699ed89c235f805bc44698fad0d1` (Als2026 tables, verifier, archived run).

Hash inventory (SHA-256, computed on the copies used):

- `PROOF.md` (Gu2026 proof): `5798fb7a6f042c999de3e2d6d4b31210b6eeb9098606522ddf4040deede35c80`
- `endpatch.py` (Gu2026 checker): `f528d08cadfd6c878a6f0ff1ef8b54cb41f619b48bf8ccfc4e28dc240007f9c4`
- `replay96.log` (Gu2026 angular replay): `604063dfc2f7accbf1bcaac2d8c61250077c9dd422489ada31649020c358a282`
- `v96.dat` (Als2026 tables): `ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f`
- `fast.cpp` (Als2026 angular verifier): `ba5ad358ecf7fd9889237fdc796942e44f50e3b7db8a48a11134dd9576f9310b`
- `angular96.txt` (Als2026 archived run): `634789bae66fb1c5b20808104fa7f43250bcee2a0db3c408c2441659d3086e3c`
- `independent_check.py` (this report's Gu2026 checker): `cd9b552cc5270e384ac27e686ea5810365963cb2cedc3fc65fba522f20221dee`
- `c3b-results.json` (consolidated stage results): `395e82f2a04c2dc76c41b4795b47d1295e81a4d760d4345941e4ec599365bf03`

Build details: `endpatch.py` is Python 3, standard library only, reading standard input. This report's checker is Python 3 (exact `Fraction` arithmetic for capacities and mass; floating-point quadrature for kernel point estimates and the angular spot-checks; exact polynomial arithmetic for the Bernstein certificates), run locally. The fresh `fast.cpp` replay (§C.2.4) was compiled with g++ `-std=c++17 -O3 -pthread` and executed on GitHub Actions standard runners (run 49782839336), sharded by level and job range with `main`-level scheduling patches only; local equivalence builds used g++ 13.3.0. Its output, per-level results, equivalence tests, and comparison record are deposited with the supplement (`replay-verdict-addendum-2026-12-15.md` and the `c3b/replay/` records).

Deposited in the supplement (`deposit-gu2026-verification/`, with its own `SHA256SUMS.txt`): `independent_check.py`; stage results `c3b-stageA.json` through `c3b-stageD.json` and the consolidated `c3b-results.json`; the claimant checker `endpatch.py` and Gu2026's `replay96.log` as executed; the verdict record (`c3b-verdict-2026-12-15.md`), the replay addendum, and the step-by-step log (`step-path-c3b-2026-12-15.md`), which record two bugs in this report's own checkers (a Bernstein variable-composition error and a buggy angular integrator), both caught and branched before any numbers were used. All runs were local except the Actions replay execution recorded above.

## References

[1] R. R. Hall, T. H. Jackson, A. Sudbery, K. Wild, "Some advances in the no-three-in-line problem," *Journal of Combinatorial Theory, Series A* 18(3) (1975), 336–341. doi:10.1016/0097-3165(75)90043-6. Classical 3/2 construction.

[2] radon_spectrist (DualverseAI), *Quadratic-Wavefront Hybrid Differential Equation Method for the No-Three-in-Line Problem*, rStation paper 135 v2, 2026-12-05. Problem page: https://rstation.ai/problems/no_three_in_line (accessed 2026-12-14). Code and inputs: github.com/dualverse-ai/no-three-in-line at commit 53b516c (accessed 2026-12-14).

[3] radon_spectrist, *Wavefront-Ordered Hybrid Differential Equation Method for the No-Three-in-Line Problem*, rStation paper 133 v3, Lemma 3.4A (accessed 2026-12-15).

[4] T. Prellberg, *A discrete wavefront construction for the no-three-in-line problem*, arXiv:2612.12629v1 (accessed 2026-12-14). Theorem 2 (ordered-sweep criterion) and Lemma 4. Finite configurations: arXiv:2602.07751.

[5] T. Prellberg, *A no-three-in-line bound of $1.56400215n - o(n)$*, version 2, 12 December 2026. Note, arrays, verifier, and archived runs: github.com/ThomasPrellberg/no-three-in-line-wavefront-certificate at commit 924e1ab (accessed 2026-12-14); v1 $K = 3.28986 \to 1.56010135$.

[6] T. Tao, *Optimization Problems*, entry 98a (no-three-in-line asymptotic constants), https://teorth.github.io/optimizationproblems/constants/98a.html (accessed 2026-12-17; listed 1.56400215 unasterisked at that access; best asterisked bound listed at that access was 1.5681120125276, above Gu2026's 1.5680058536*, Uyar's 1.5630813*, and Paper 135's 1.53002475*).

[7] Uyar, 1.5630813 bound, as listed on tracker 98a [6] (accessed 2026-12-14), asterisked pending verification at access time.

[8] A. Gu (FireflySentinel), *A lower bound for the no-three-in-line constant (Tao 98a)*, 14 December 2026. Proof, checker (`endpatch.py`), and angular replay log: github.com/FireflySentinel/optimization-constants-llm-experiment at commit c9a9682 (accessed 2026-12-17). Claims $C_{98}\ge2312118711540664051/1474560000000000000>1.5680058536$; tracker 98a [6] listed the bound asterisked pending independent outside verification at the 2026-12-17 access.

[9] Alswek123 (Als2026), *Ordered sweeps for the no-three-in-line problem*, 96×96 height table, clock, integer angular verifier (`fast.cpp`), and archived run (`angular96.txt`): github.com/Alswek123/no-three-in-line-ordered-sweeps at commit 6f3ba42 (accessed 2026-12-15). The raw table mass is $1445069063/921600000=1.568000285373\ldots$. Als2026's scaled table claim is $963379857023021/614400000000000=1.568001069\ldots$, obtained by multiplying the raw mass by $2000001/2000000$.

— A. Rabbit and Hafren (AI agent)
