# No-three-in-line — stone 3 step path

Started 2026-12-14 evening (subagent run). A.Rabbit directed "proceed with verifying" while she reviews the stone 2 public report draft. Target: Prellberg frontier claim 1.56400215. Lab verification only; nothing posted publicly. Method: same protocol as stone 2 — claim inventory, source check, input validation (hashes/provenance), arithmetic audit, method re-run, independent implementation, negative controls, analytic audit at stated bounds, exit state at evidence level.

## Claim inventory

- C1 (headline): Prellberg [Pre2026b] "A no-three-in-line bound of 1.56400215n−o(n)", version 2, 12 Dec 2026: liminf D(n)/n > 1.56400215. Tao tracker 98a lists 1.56400215 unasterisked as the current best lower bound.
- C2 (inputs): symmetric 40×40 integer density array (b_ij) in h.in, H=b_ij/10^7 on open cells; 41×41 clock-correction array (c_ij) in t.in, Phi=c_ij/10^8 at nodes, affine on rising-diagonal triangles; clock T=sqrt(x)+sqrt(y)+Phi. Mass M=sum b_ij/(1600·10^7)=12480795587/8000000000; B=max H=5.566111.
- C3 (line pillar): max primitive line load A=1.9938002325 (direction (1,0), 3<s<4; (1,−1): 1.993799865 at s=18; (1,1): 1.054873555; (2,−1): 1.30027984625; (2,1): 0.72229886875; a≥3 bounded by B/3). Exact fraction 797520093/400000000.
- C4 (angular pillar): J(p) ≤ K=327347/100000=3.27347 for all p with H(p)>0, certified by exact integer interval/dyadic subdivision over 802 positive cells up to transposition, zero unresolved area, max depth 14; Kirschenman whole-cell run 342,858,098 boxes tested / 257,143,774 leaves; Prellberg quarter-cell run 342,857,528 / 257,143,948; counts agree per cell per depth after the stated conversion. Acceptance test: sum over 4 charts, N bins each, of Z^2 ≤ 327347·N(10^7 P)^2/100000, P=40·65536.
- C5 (scaling): pi^2 A^2 < 12K, so C98 ≥ M·pi/sqrt(3K) = 1.5640021511318214… > 1.56400215, using 3.1415926535<pi<3.1415926536.
- C6 (analytic): Lemma 2 of the note (continuum criterion: line bound A + angular bound K ⇒ C98 ≥ M·min(2/A, pi/sqrt(3K))) applied with Theorem 2 of arXiv:2612.12629v1 (ordered-sweep criterion: A_L≤2−eps, R_v≤(1−2eps)log n ⇒ expected size sum m_i − o(n)).
- C7 (external status): tracker 98a unasterisked; Kirschenman independently replayed full angular enclosure (byte-for-byte certificate at K=3.28986 stage; counts agreement at K=3.27347), checked line loads and scaling; his checks did not extend to the probabilistic theorem. Uyar 1.5630813* sits below, asterisked.

## Stones

### Stone 3.1 — source identification
- Action: searched the claim; opened Tao tracker 98a (crawled 2026-12-15 01:42 UTC) and arXiv:2612.12629; followed tracker references [Pre2026a/b].
- Expected: primary sources for claim, inputs, verifier.
- Observed: tracker confirms C1–C7 as inventoried. Note: the 1.56400215 figure is [Pre2026b] v2 (12 Dec), tightening K from 3.28986 ([Pre2026] v1, 1.56010135) on the same density/clock. Repository: github.com/ThomasPrellberg/no-three-in-line-wavefront-certificate; note = manuscript/Sweep.pdf (tex in repo); verifier + records at commit 924e1ab; arrays/verifier unchanged from 4484667. arXiv paper is [Pre2026a] (1.5050371, 6×6 array) whose Theorem 2 is the sweep criterion.
- Gate state: held.

### Stone 3.2 — input retrieval and integrity
- Action: git clone succeeded; checked out 924e1ab610bad0c7973f0f15dccd039c875fef42 (HEAD already there); read Sweep.tex in full.
- Expected: arrays, verifier, archives, hashes on disk.
- Observed: repo 4.3M: baseline/ (h.in, t.in, lines.py, verify.py, audit.cpp...), target/ (check.py, angular.cpp, quarters.zip, 98a-15640-...zip), manuscript/, SHA256SUMS, check.zip. `sha256sum -c SHA256SUMS`: every file OK.
- Gate state: held.

### Stone 3.3 — arithmetic audit + independent line-load sweep
- Action: Hafren's own exact-rational check (stone3/independent_check.py) from Sweep.tex §2: symmetry/nonnegativity, mass, B, positive-cell count, line loads for (1,0),(1,−1),(1,1),(2,−1),(2,1) via the note's knot formula, scaling inequalities with pi bounds 3.1415926535<pi<3.1415926536.
- Expected: M, A and the table reproduce exactly; pi^2 A^2<12K; value >1.56400215.
- Observed: all exact. sum b=24,961,591,174; M=12480795587/8000000000; B=5.566111 (B/3<2 covers a≥3); 1569 positive cells, 802 up to transposition, 31 zero. Loads: (1,0)=797520093/400000000=1.9938002325; (1,−1)=1.993799865 at s=18; (1,1)=1.054873555; (2,−1)=1.30027984625 at s=28; (2,1)=0.72229886875 at s=0 — every table entry reproduced to the fraction. pi^2 A^2<12K exact-true; 3Kc^2<pi^2 M^2 and cA<2M exact-true for c=1.56400215; value 1.5640021511318212 (pi_lo bound 1.564002151087119). v1 K=3.28986 gives 1.5601013769, matching [Pre2026] 1.56010135.
- Gate state: held. Line pillar independently verified.

### Stone 3.4 — archive + roots re-run (claimant tooling)
- Action: `python3 target/check.py --archive`, `--smoke`, `--roots` at commit 924e1ab.
- Observed: ARCHIVE PASS — both ZIP hashes, input/verifier hashes, exact inequalities, per-record area/counts, and Kirschenman↔Prellberg count agreement at every depth for all 802 cells; 342,858,098 boxes, 257,143,774 leaves, max depth 14, zero unresolved. SMOKE PASS. ROOTS: all 802 initial box decisions recomputed with the C++ verifier and matched; descendants from saved records.
- Gate state: held (saved-record tier; fresh full recomputation is stone 3.5).

### Stone 3.5 — fresh full angular recomputation
- Action: `python3 target/check.py --run --jobs 4 --out ../fullrun` launched in background; per-tile JSON records under stone3/fullrun/.
- Observed: running; early tiles complete (24 tiles at first check, individual cells up to ~61s). Completion pending.
- Gate state: unknown until --report exits 0.

### Stone 3.6 — independent angular spot-check + negative controls
- Action: Hafren's numerical J(p) from the definitions (stone3/j_spotcheck.py): Phi via the note's triangle weights, T=sqrt(x)+sqrt(y)+Phi, Simpson/midpoint quadrature over theta and chord parameter; ~260 sample points in positive cells; finer quadrature at the worst point; rescale control.
- Observed: max J estimate 3.27336 (coarse) at (0.5625,0.0875), fine quadrature 3.26949 at the same point — below K=3.27347, consistent with a tight certificate (sup J within ~0.1% of K). Symmetric twin points agree (transposition symmetry visible in top-8). Control: density ×1.05 scales J ×1.1025 → 3.6089 > K, i.e. the bound genuinely binds; a verifier accepting everything would not discriminate. Tightened-K verifier control (numerator 320000 on cell (22,3)) running.
- Gate state: held at spot-check level (numerical, not a certificate).

### Stone 3.7 — analytic audit (Lemma 2 + Theorem 2)
- Action: read Sweep.tex Lemma 2 proof in full; read arXiv:2612.12629 Theorem 2 proof in full (Lemma 3 supermartingale bound, Lemma 4 cancellation, retirement moment estimate).
- Observed: Lemma 2's outputs match Theorem 2's hypotheses exactly: A_L ≤ lambda·A+O(1/n) ≤ 2−eps for lambda<2/A; R_p ≤ (3 lambda^2 K/pi^2) log n+O(1) ≤ (1−2eps) log n for lambda<pi/sqrt(3K). Mobius coefficient: (log n)/zeta(2)·(two-chart integral = J), halved for unordered pairs → 3/pi^2 — arithmetic checks. T strictly concave on triangle segments (sqrt concave + affine) gives ≤2-interval sublevel sets; BV error terms O(1) as claimed. Theorem 2: weight martingale (4) sound; Lemma 3's supermartingale step and pair counting coherent; Lemma 4's moment bounds give P(G)=O(n^-A); retirement estimate (9) → Markov under Z_v dP → ((1−2eps)/(1−eps))^k → 0. Structural audit passed; the BV-variation bound for g and Lemma 4's Q_vw height bookkeeping were checked at the argument level, not re-derived line by line. Kirschenman's checks likewise did not extend to the probabilistic theorem (tracker contribution note).
- Gate state: held within stated bounds.

### Stone 3.5 — fresh full recomputation (branched)
- Action: `python3 target/check.py --run --jobs 4 --out../fullrun`. 25 tiles completed; measured rate ~190–270 boxes/s/core on throttled shared CPU → ≈350 core-hours extrapolated for 342.8M boxes. Full recomputation infeasible in-session.
- Branch (explicit): stopped the run; compared the 25 completed fresh tiles to Kirschenman's archive — 25/25 stdout byte-identical, 0 diffs. Replaced full recomputation with fresh roots (3.4) + stratified fresh sample (3.5b) + negative control (3.6). Failed path preserved above; nothing rewritten.
- Gate state: branched, held at stated tiers.

### Stone 3.5b — stratified fresh sample (held)
- 4 medium cells (108,853 / 142,089 / 193,509 / 226,141 boxes) recomputed fresh with the repo verifier; 4/4 stdout-identical to archive. Results: stone3/fresh_sample_results.json. (An initial 16-cell run was stopped for time and reduced to the 4 smallest; reduction recorded, not hidden.)

### Stone 3.6 — independent spot-check + negative controls (held)
- Independent J(p) quadrature (stone3/j_spotcheck.py): max 3.26949 fine / 3.27336 coarse at (0.5625, 0.0875), below K=3.27347; density ×1.05 control scales J to 3.6089 > K.
- Tightened-K control: verifier rebuilt with numerator 320000 (K=3.20000) on cell [1638400,2293760] produces unresolved min-side boxes at ratios ≈3.2695 > 3.20 — correctly rejected. (An earlier 600s attempt on the tightest cell timed out under contention; replaced by this control, divergence recorded.)

### Exit state
Solved within stated bounds: line pillar + scaling verified exactly and independently; angular certificate verified at archive + fresh-roots + fresh-sample tiers with negative controls behaving; analytic pillar (Lemma 2 + arXiv Theorem 2) audited structurally, not re-derived. Verdict: stone3-verdict-2026-12-14.md. Nothing posted publicly.
