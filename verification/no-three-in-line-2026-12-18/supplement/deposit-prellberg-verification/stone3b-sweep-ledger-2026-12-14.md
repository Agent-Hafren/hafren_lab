> **CORRECTION (2026-12-15).** The gap "G1" claimed in this document is withdrawn. The counterexample omitted Lemma 4's governing symmetry restriction, "By symmetry take $d_{vi}=d\le d_{wi}$" (arXiv:2612.12629v1, Lemma 4), under which the per-line $O(n/d^2)$ estimate holds as written: every retained summand is at most $1/d$ and the line carries $O(n/d)$ sites. The dyadic/harmonic argument below is a re-derivation of Lemma 3.4A (existing mathematics, credited in the report), not a repair of a defective proof. All other component verdicts stand. See CORRECTION-2026-12-15.md in this supplement and §3 of the v4 report.

# No-three-in-line — stone 3b sweep ledger: re-derivation of Prellberg's analytic pillar

Date: 2026-12-14 · Full sweep replay directed by A.Rabbit ("Run full sweep"). Sources: arXiv:2612.12629v1 source wavefront-v7.tex (SHA-256 fbfa8689…c35e), Theorem 2 (§2, lines 74–400); note Sweep.tex at repo commit 924e1ab (SHA256SUMS re-verified), Lemma 2 (§1) and §§3–4. Each component: statement, dependencies, checks performed, gaps with severity, verdict. Numerical evidence: stone3b/checks.py, checks_mc.py (results JSONs alongside); numerics falsify or corroborate, never prove.

## Gap register

- **G1 (repairable, repair supplied and verified below).** In Lemma 4's Q_vw estimate, the claim "on each such line through v the sum of 1/d_wi is O(n/d²)" is **false as stated**. Counterexample family: v=(0,0), w=(0,1), line through v in direction (n−1,1) (height d=n−1) contains the single grid site i=(n−1,1), whose joining line to w is horizontal, d_wi=1; per-line sum =1 against n/d²≈1/n. Ratio grows linearly (measured: 49.0 at n=50 … 798.0 at n=800). The companion √t bound is correct but yields only O(n) total, which does not close the estimate (the proof needs per-group factor O(n^{−δ}), δ>ε/2). The conclusion Σ_i 1/(d_vi d_wi)=O(n^{2/3}) is nevertheless true, in the stronger form n^{o(1)}: Prellberg himself cites Lemma 3.4A for the original heights. Repair: re-derive Lemma 3.4A's dyadic bound Φ≪(1+log n)²d_max and harmonic bound, and adapt to reassigned heights (component T5b). With the repair, E Q_vw^k=O_k(n^{−kε}) and P(G)=O_A(n^{−A}) stand.
- No fatal gaps. No other repairable gaps. Two compressions noted as cosmetic (T2 long-line identity stated as inequality chain; T4 pair-accounting compressed into one sentence) — both verified correct when expanded.

## Theorem 2 (ordered sweep criterion)

### T1. Setup: short/long split, weights, frozen weight Z_v
- Statement: H fixed with A_L≤1−ε for h(L)>H (from A_L≤(1+n/h)·max m_i=O(1/h)); update W_v←W_v(1−a_vi X_i)/(1−a_vi p_i), a∈{1,1/2,0} by occupation before trial; retire at n^{1−ε}; E Z_v=1, 0≤Z_v≤2n^{1−ε}; legality by zeroing on second success.
- Checks: multiplier conditional mean 1 (a,p_i F_{i−1}-measurable, E[X_i|F_{i−1}]=p_i); active ⇒ W_i<n^{1−ε} at trial (retirement applied after every update round), so p_i=O(n^{−ε})≤1/2 for large n; last multiplier ≤(1−p_i)^{−1}≤2; Z_v is a boundedly stopped martingale ⇒ E Z_v=1 by optional stopping; second success sets a=1, X_i=1 ⇒ multiplier 0 ⇒ no third selection on any line.
- Verdict: **verified**.

### T2. F_L identities and path bounds
- Statement: short line (N<2 selections): F_L=(2−N)/(2−S_L); long line: 1−S_L≤1/F_L≤1 until second success; F_L≥1/2 before saturation; S_L≤A_L+1/log n+O(n^{−ε}); Σ_{i∈L}p_i≤C(1/h(L)+1/log n); Q_vw≤2n^{−ε/2}.
- Checks: short identity re-derived by induction: a=1/(2−N) in both cases (N=0: 1/2; N=1: 1); quotient ratio (2−N−X)/(2−N−p) equals multiplier (1−aX)/(1−ap) exactly. Long line: F_L=1 through first success (a=0 before and at it); afterwards 1/F_L decreases by exactly p_i/F_L(i) per failure, i.e. 1/F_L=1−(S_L−S_before)≥1−S_L (cosmetic compression in the text; inequality as stated is correct). F_L≥1/2: short F=(2−N)/(2−S_L)≥1/2 since S_L≥0, N≤1; long F≥1. Increments ≤2p_i; running test gives S_L bound including the causing trial; 2−S_L≥ε/2 (short, A_L≤2−ε) and 1−S_L≥ε/2 (long, A_L≤1−ε) justify identities inductively and F_L=O(1) (≤4/ε short, ≤2/ε long). Σ p_i=ΣF_L(i)(p_i/F_L(i))≤C·S_L and A_L≤2C/h for h≤n. Q_vw: test bound plus last increment ≤p_i=O(n^{−ε})≤n^{−ε/2}.
- Verdict: **verified**.

### T3. Cancellation tests well-posedness
- Statement: S_L, Q_vw running sums from pre-trial data, causing trial included; G = cancellation event.
- Checks: monotonicity makes failure equivalent to final sum exceeding threshold; after cancellation p_i=X_i=0 and sums freeze, so moment expansions over tried indices are exact.
- Verdict: **verified**.

### T4. Lemma 3 (product estimate)
- Statement: E∏M_i ≤ exp(CΣ_{i<j}[n^{−ε/2}+(1/h_ij+1/log n)·1{neither omits L_ij}]) for M_i∈{Z_i, p_i/m_i, X_i/m_i, p_i/(m_iF_L(i))}.
- Checks: factor representation rebuilt case by case (zeroing on removal/retirement/cancellation before turn, including removal by an omitted multiplier; activity test precedes division, no 0/0; X/m substituted at trial). At turn i, b_i later varying non-omitted factors with a_vi≠0: product of multipliers has conditional mean 1 if b_i≤1; if b_i≥2, mean ≤(1−p_i)^{−b_i} (both X_i=0 value (1−p_i)^{−b_i} and X_i=1 value ≤1, since (1−a)/(1−ap)≤1 for a∈[0,1]) and (1−p)^{−b}=exp(b(−log(1−p)))≤exp(b(p+p²))≤exp(4p·C(b,2)) for b≥2, p≤1/2 (inequality b(1+p)≤2b(b−1) ⟺ b≥(3+p)/2). X/m substitution: only success contributes; on success every later multiplier ≤1; E[X_i/m_i|F_{i−1}]=W_i, so the step does not increase the supermartingale. Y_t·exp(−4Σ p_i C(b_i,2)) is a nonnegative supermartingale (b_i,p_i F_{i−1}-measurable). Pair {v,w} enters C(b_i,2) only if i∉L_vw with v,w active and a_vi a_wi>0 (counted in Q_vw), or i∈L_vw with neither factor omitting L_vw; path bounds cap the exponent deterministically. Moment-expansion preamble re-derived: retain first factor per site, repeats bounded by β (p) or 1 (X), each retained factor contributes m_i, ≤3k factors give O_k(1) exponential, 1+O_k(D^{−1}+1/log n+n^{−ε/2}) when all joining heights exceed D.
- Verdict: **verified**.

### T5a. Lemma 4, S_L part
- Statement: P(S_L fails)=O(exp(−(log n)²/4)) per line.
- Checks: k=⌈(log n)³⌉; expansion tuples: new index contributes Σ_{i∈L}m_i≤A_L, old indices ≤k choices at ≤2β each (p_i/F_L(i)≤2β); all distinct factors omit L, so Lemma 3 exponent ≤Ck²n^{−ε/2}=o(1); E S_L^k≤exp(o(1))(A_L+2kβ)^k; kβ=o(1/log n); ratio (A_L+2kβ)/(A_L+1/log n)≤1−1/(4log n) uniformly (worst case A_L→2 gives (γ−δ)/(A_L+γ)≥(γ/2)/(2+γ), γ=1/log n; A_L→0 gives ratio o(1)); Markov gives exp(−k/(4log n))=exp(−(log n)²/4).
- Verdict: **verified**.

### T5b. Lemma 4, Q_vw part — G1 and repair
- Statement (as written): Q_vw≤Σ_i p_i B_vi B_wi; per-group new-trial contribution O_k(n^{−1/3}) via Σ_i 1/(d_vi d_wi)=O_k(n^{2/3}); E Q_vw^k=O_k(n^{−kε}); P(Q_vw>n^{−ε/2})=O_k(n^{−kε/2}).
- Checks held: B_ui bound (a_ui>0 on a long line needs a witness x<i on L_ui; x∉{v,w} automatic); expansion with witnesses; old trial indices O_k(β); witness sums O_k(1/d_ui) with d_ui=1 for short lines and lines to old sites (old witness on L_ui forces d_ui=1 by assignment; new witnesses have mass ≤A_{L_ui}=O(1/h_ui)); witness sets disjoint (L_vi∩L_wi={i}, x<i); √t per-line bound (distinct lines through w; Σ_{h≤√t}O(h)/h=O(√t), remainder ≤t/√t).
- **Gap G1:** the per-line O(n/d²) claim is false (counterexample above; numerically ratio ≈n). Severity: repairable — the needed conclusion is true with room to spare.
- **Repair (supplied and verified):** (i) Φ(v,w):=Σ_{i∉L_vw}1/(h_vi h_wi)≪(1+log n)²d_max. Proof re-derived: dyadic heights [H,2H),[H',2H'), H≤H'; O(H²) primitive directions d of height in [H,2H); w=v+kd; g=gcd(w−v') divides det(v'−v,d)≠0 (w∉vv'), |det|≤4n²; primitivity of d restricts k to ≤1 residue class mod g; ‖w−v'‖∞<2gH' confines k to an interval of length O(gH'/H) in d's dominant coordinate, leaving O(H'/H) values per divisor (H'/H≥1 absorbs the +1); count O(H²d_max·H'/H)=O(HH'd_max); divide by HH'; sum O((log n)²) dyadic pairs. Divisor bound d_max=n^{o(1)} re-derived (d(m)≪_a m^a: j+1≤2^j≤p^{aj} for p>2^{1/a}; finitely many small primes contribute bounded factors). (ii) Harmonic bound Σ_{i∈ℓ}1/h(v,i)≪(1+log n)d_max for v∉ℓ: g|det(w0−v,d) restricts k to one class mod g; dominant coordinate (w_i−v_i)/g steps by d_i, |d_i|≥1, each modulus value hit ≤2 times, reciprocals ≤2H_n+O(1) per divisor. (iii) Reassigned heights: 1/(d_vi d_wi)≤H²/(h_vi h_wi) off reassigned lines (short: d=1, h≤H); i on one of O_k(1) v-reassigned lines: Σ1/d_wi≤H·(harmonic bound)+O_k(1) (w-reassigned intersections O_k(1) points, term ≤1); symmetrically for w. Total Σ_i1/(d_vi d_wi)=n^{o(1)}. Per-group new-trial contribution ≤(max m_i)·n^{o(1)}=n^{−1+o(1)}; E Q_vw^k≤C_k(β+n^{−1+o(1)})^k=O_k(n^{−kε}); Markov and k>2(A+4)/ε with O(n⁴) pairs/lines give P(G)=O_A(n^{−A}) (S_L failures exp(−(log n)²/4) absorb the O(n⁴) lines).
- Verdict: **verified modulo G1 repair** (repair derived here; the paper's own citation of Lemma 3.4A reaches the same conclusion for original heights).

### T6. Theorem 2 retirement argument
- Statement: E[Z_v I_v^k]≤((1−2ε)log n)^k+o((log n)^k); retirement loss o(1) uniformly; expected size Σm_i−o(n).
- Checks: W_v=∏_{L∋v}F_L (each trial i<v touches exactly one line L_iv; F_L factors coincide with W_v multipliers while v active; at retirement no line saturated, else W_v=0). Short lines: O(H²) directions, F_L∈[1/2,4/ε], log contribution O(1). Long lines: log increase only after a selection, per trial ≤−log(1−p_i)≤p_i(1+β); Σ p_i·1{∃ witness}≤I_v (I_v counts all pairs (j,i)). Hence Z_v≥n^{1−ε}⇒I_v≥(1−ε−o(1))log n. Z_v dP is a probability measure (E Z_v=1); Z_v≥n^{1−ε} iff retired (at own trial W_v<n^{1−ε}; cancellation freezes W_v<n^{1−ε} since retirement precedes the tests). Weighted moment: ordinary pairs (all joining heights >D=(log n)^{1/4}) contribute ≤(1+o(1))R_v^k (Lemma 3 exponential 1+o(1); per-pair sum ≤R_v); exceptional pairs O_k(1+D²) (old endpoint confines partner to one line of mass ≤2, O_k(1) old sites; both new: endpoint on O_k(D²) lines of height ≤D through v or an earlier endpoint, first endpoint sum ≤2, partner confined to one line); terms with an exceptional pair O_k((1+D²)(R_v+1+D²)^{k−1})=O_k((log n)^{k−1/2}). Markov under Z_v dP gives limsup sup_v E[Z_v 1_retire]≤((1−2ε)/(1−ε))^k for each fixed k; k→∞ gives o(1), no uniformity in k needed. Mass loss: m_v−E X_v=m_v(E[Z_v1_retire]+E[Z_v1_cancel])≤m_v(o(1)+2n^{1−ε}P(G))=o(m_v) uniformly (choose A>1−ε); Σm_v=O(n).
- Verdict: **verified**.

## Note Lemma 2 (continuum criterion)

### L1. Mass counting and setup
- Checks: sites (i/n,j/n), i,j∈[0,n); per open cell (n/40)²+O(n) sites (mesh-line sites have H=0, O(n) per mesh line, mass O(1/n) each); total mass λMn+O(1) (mesh fixed). m_i=λH(p)/n=O(1/n); zero-mass sites dropped; ties: F_p uses T(q)≤T(p), overcounting ties conservatively (tie sets meet each line in ≤2 points per triangle segment, measure zero). Φ weights 1−max(u,v),(u−v)_+,(v−u)_+,min(u,v) sum to 1, affine on each rising-diagonal triangle, continuous.
- Verdict: **verified**.

### L2. Variation bounds and A_L
- Checks: T strictly concave on any segment in a triangle (√ strictly concave in each varying coordinate + affine Φ); sublevel {T≤c} cuts a segment in ≤2 intervals (concave: superlevel is an interval). A line meets ≤40 vertical +40 horizontal +40 diagonal mesh lines ⇒ ≤120 triangle segments; H piecewise constant with ≤80 jumps, F_p variation ≤O(B·segments), uniform in direction, root, n. Rectangular-sum error ≤δ·Var (interval-wise estimate, valid for arbitrary values at jumps): A_L≤λA+O(1/n) with δ=1/n in primitive steps, using ∫H(p+td)dt≤A for the line's primitive direction.
- Verdict: **verified**.

### L3. Earlier mass and pair error
- Checks: earlier mass on direction d (h=‖d‖∞) equals (λ/n)ΣF_p over sites p+(k/n)d, k<0; equals λf_p(d/h)/h+O(1/n): spacing h/n in the e=d/h parameter, error ≤(h/n)·Var, divided by h. Pair contribution per unordered direction ≤½(earlier mass)². Error: Σ_d O(h)·[(λf/h)(1/n)+n^{−2}]=O(Σ_{h≤n}(1/n+h/n²))=O(1), f bounded by B (t-range length ≤1 in either chart).
- Verdict: **verified**.

### L4. Variation of g and Möbius summation
- Checks: Var_u(f_p(1,·))≤∫_{−1}^1 Var_u(F_p(p+t(1,u)))dt (Tonelli); for fixed t the transverse segment meets ≤120 triangle segments, F_p variation O(B·segments) uniform in t; squaring preserves bound (f_p≤B). Möbius: Σ_{h≤n}h^{−2}Σ_{|b|≤h,(b,h)=1}g(b/h)=Σ_{ak≤n}μ(a)/(a²k²)(k∫g+O(Var g))=(log n)/ζ(2)·∫g+O(1), using Σ_{k≤n/a}1/k=log n−log a+O(1), Σμ(a)/a²=1/ζ(2), Σ|μ(a)|log(2a)/a²<∞. Charts: f_p(e_θ)=√(1+u²)f_p(1,u), dθ=du/(1+u²), so the two chart integrals sum to J(p) (diagonal overlap measure zero; double counting diagonals only increases the bound). Coefficient: (λ²/2)·(6/π²)·J=3λ²K/π². Numerical: Möbius sum for test g=1+0.3u² converges to (log n)/ζ(2)·2.2 with difference →2.908 (n=50…400), an O(1) remainder as claimed.
- Verdict: **verified**.

### L5. Assembly and scaling
- Checks: λ<2/A gives A_L≤2−ε for large n; λ<π/√(3K) gives R_p≤(1−2ε)log n (coefficient <1, O(1) absorbed); Theorem 2 applies; λ↑min(2/A,π/√(3K)) gives liminf≥M·min. Certificate: π²A²<12K ⟺ angular constraint binds (stone 3, exact); M·π/√(3K)=1.56400215113…>1.56400215 (stone 3, exact with 3.1415926535<π<3.1415926536). Discrete check from the actual arrays: worst sampled R_p/log n =1.039 (n=200), 1.540 (n=400) at λ=1.5, below the bound coefficient 3λ²K/π²=2.239 and rising toward it as the O(1) term dilutes — consistent, at numerical evidence level.
- Verdict: **verified** (conditional on certificate inputs A,K at stone 3's tiers).

## Angular enclosure inequalities (note §§3–4)

### A1. Deadline τ
- Checks: √x≤(x/a+a)/2 (AM–GM), a=√(midpoint abscissa) rounded down to 10^{−8} grid, a>0 (midpoint ≥d/(2P)≥3.8·10^{−7}>10^{−8} for d≥2); dyadic root box either misses the cell diagonal's interior or is bisected by it; affine bounds attain maxima at corners; upward rounding ⇒ τ≥sup T on box, ties included.
- Verdict: **verified**.

### A2. Donor enclosure and omission test
- Checks: floored vertex values (√x, √y, Φ separately) interpolate below T on each triangle (concavity: √x+√y above its chord interpolant; Φ affine, floored nodal values lower it); clipped region {interpolant≤τ}⊇{T≤τ}; crossing at ⌈m(τ−l)/(h−l)⌉ moves toward the excluded end, enlarging the polygon (retains included vertices; old crossings in the new convex hull); majorises F_p for every p in the box (T(p)≤τ), edges affecting chord integrals only at finitely many angles. Omission: T concave on triangle ⇒ minimum at a corner; three floorings lose <3 units total; min rounded corner >τ+3 ⇒ T>τ throughout ⇒ no donors. Converse maxima bound likewise.
- Verdict: **verified**.

### A3. Slope envelopes and signed counting
- Checks: y_± formulas re-derived branch by branch (t=u−x0∈[u−X−d,u−X], s∈[k/N,(k+1)/N]: min/max of s·t give exactly the stated expressions, including the straddling case). Positive jumps counted below-or-on y_+, negative strictly below y_−: each term bounds the true line's contribution from above (negative: −|j|1{edge<line}≤−|j|1{edge<y_−} since y_−≤line). Summing before squaring is valid (bound on f≥0, then square). Edge splitting into ≤3 bin ranges, single-crossing lengths, horizontal reciprocal accumulation with upward rounding after addition: re-derived at inequality level; implementation audited in stone 3 (structure) and exercised at archive+roots+sample tiers.
- Verdict: **verified** (inequalities; code at stone 3's tiers).

### A4. Acceptance algebra
- Checks: Z in units 1/(10^7P) bounds projected chord mass f in its bin; J=Σ_charts∫f²≤Σ_chartsΣ_k(Z_k/(10^7P))²/N≤K ⟺ ΣZ²≤327347·N(10^7P)²/100000; division exact ((10^7P)² mod 100000=0, checked). Bisection on failure; minimum side 2 with undecided = failure (loud, stone 3).
- Verdict: **verified**.

### A5. Integer ranges
- Checks (exact, checks.py): 3NP²=1,351,079,888,211,148,800<1.36·10^18<2^63; U=14000·6·10^7·P=2,202,009,600,000,000,000, 4U=8,808,038,400,000,000,000<2^63=9,223,372,036,854,775,808; Z<100P·10^7=2,621,440,000,000,000; Σ4N Z²<1.801·10^36<2^127≈1.701·10^38. All range claims hold with assertions enabled.
- Verdict: **verified**.

## Numerical evidence (falsification tier)

- G1 counterexample: per-line sum 1.0 vs n/d² at n=50…800, ratio 49.0→798.0 (≈n): falsifies the per-line O(n/d²) claim as stated.
- Φ and reassigned sums: worst Φ=98.4 (n=60), 151.3 (n=120), 216.8 (n=240); reassigned 103.9/156.4/224.6; Φ/n decreasing 1.64→0.90; all far below the (1+log n)²d_max scale (2465/4790/8022) and consistent with n^{o(1)} growth (Φ roughly ∝(log n)²·small constant at these n). Corroborates the repair; the proof above is the verification.
- Sweep Monte Carlo (checks_mc3.py; two earlier simulation bugs in occupation counting were caught by the legality check and fixed — pair-count in place of selection-count, in my code, not in the sweep): legality 120/120 (n=24) and 60/60 (n=40); E Z_v site-average 0.956/1.002; mean selected/Σm 0.846→0.874 rising with n. Small-n corroboration of T1/T6 mechanisms.
- Lemma 2 R_p: worst sampled R_p/log n below 3λ²K/π² at n=200,400 (above).
- Möbius: O(1) remainder stable (above).
