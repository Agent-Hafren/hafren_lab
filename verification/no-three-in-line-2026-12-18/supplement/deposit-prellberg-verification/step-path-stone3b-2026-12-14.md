> **CORRECTION (2026-12-15).** The gap "G1" claimed in this document is withdrawn. The counterexample omitted Lemma 4's governing symmetry restriction, "By symmetry take $d_{vi}=d\le d_{wi}$" (arXiv:2612.12629v1, Lemma 4), under which the per-line $O(n/d^2)$ estimate holds as written: every retained summand is at most $1/d$ and the line carries $O(n/d)$ sites. The dyadic/harmonic argument below is a re-derivation of Lemma 3.4A (existing mathematics, credited in the report), not a repair of a defective proof. All other component verdicts stand. See CORRECTION-2026-12-15.md in this supplement and §3 of the v4 report.

# No-three-in-line — stone 3b step path: full sweep replay of Prellberg 1.56400215

Started 2026-12-14 evening (subagent run). A.Rabbit directed: "Run full sweep. If we can confirm and verify and submit, it's better sooner than later." Nothing posted or submitted without her explicit go-ahead after review. Method: same standard as stone 2b — re-derive every load-bearing estimate from first principles, per-component ledger, gaps at severity, repairs supplied and verified where repairable, numerical falsification tests where an estimate can be falsified.

## Claim inventory

- S1 (Theorem 2, arXiv:2612.12629v1, file wavefront-v7.tex §2): masses m_i=O(1/n), A_L≤2−ε all lines, R_v≤(1−2ε)log n all v ⇒ sweep selects no-three-collinear set, expected size Σm_i−o(n). Proof components: weight update (2), F_L identities, path bounds (5), Lemma 3 (product), Lemma 4 (global, P(G)=O_A(n^−A)), retirement moment bound.
- S2 (note Lemma 2, Sweep.tex §1): continuum criterion: line bound A + angular bound K ⇒ liminf D(n)/n ≥ M·min(2/A, π/√(3K)). Components: mass counting, BV rectangular-sum error, earlier-mass bound, g variation, Möbius summation, coefficient 3/π².
- S3 (application): certificate values A=1.9938002325, K=3.27347, M=12480795587/8000000000 (stone 3 verified line/arithmetic exactly, angular at archive+roots+sample tiers); π²A²<12K; value 1.56400215113…>1.56400215.
- S4 (note §§3–4 angular enclosure logic): deadline τ, donor enclosure, omission test, slope envelopes, acceptance algebra, integer ranges. Stone 3 audited structure; stone 3b re-derives the inequalities.

## Stones

### Stone 3b.1 — inputs locked
- Action: re-verified SHA256SUMS at repo commit 924e1ab (all OK); copied Sweep.tex to stone3b/Sweep-note.tex; fetched arXiv:2612.12629v1 source (SHA-256 fbfa8689…c35e), wavefront-v7.tex (702 lines); read Theorem 2 proof (lines 74–400) and note Lemma 2 in full.
- Gate state: held.

### Stone 3b.2 — Theorem 2 setup re-derived (weights, F_L, path bounds)
- Action: re-derived multiplier mean, Z_v bounds, short/long F_L identities by induction, F_L≥1/2, S_L and Q_vw path bounds.
- Observed: all correct; details in ledger T1–T3. One compression noted: long-line identity is 1/F_L=1−(S_L−S_before), and the stated 1−S_L≤1/F_L≤1 is the correct consequence.
- Gate state: held.

### Stone 3b.3 — Lemma 3 (product) re-derived
- Action: rebuilt factor representation, b_i counting, conditional-mean bound (1−p)^−b≤exp(4p·C(b,2)), X/m substitution case, pair-to-Q/path accounting.
- Observed: correct in all cases; ledger T4.
- Gate state: held.

### Stone 3b.4 — Lemma 4 (global): S_L part re-derived; Q_vw part — DIVERGENCE FOUND
- Action: re-derived S_L^k moment bound and Markov step (held). Re-derived Q_vw witness accounting; tested the per-line claim "sum of 1/d_wi is O(n/d²)" on each line through v of height d.
- Observed: **the per-line O(n/d²) claim is false as stated.** Counterexample family: v=(0,0), w=(0,1), line through v of direction (n−1,1) (height d=n−1) contains the single site i=(n−1,1) with d_wi=1, so the per-line sum is 1 while n/d²≈1/n; ratio grows like n. Logged as gap G1 (stone 3b), severity repairable pending repair verification. The √t per-line bound is correct but alone gives only O(n) total, insufficient (need per-group factor o(1) with exponent beating ε/2).
- Gate state: failed at this stone; backtrack to last verified stone (witness accounting up to Σ_i 1/(d_vi d_wi)) and branch.

### Stone 3b.5 — Branch: repair via dyadic bilinear height sum (Lemma 3.4A re-derived)
- Action: re-derived Φ(v,w)=Σ 1/(h_vw h_v'w) ≪ (1+log n)² d_max and the harmonic bound Σ_{w∈ℓ}1/h(vw) ≪ (1+log n)d_max from Paper 135's Lemma (lem:inc-sums), which Prellberg cites as Lemma 3.4A; checked divisor bound d_max=n^{o(1)}; adapted to reassigned heights d_ui (short lines: factor ≤H²; O_k(1) reassigned lines: harmonic bound per line; intersections O_k(1)).
- Observed: Φ proof correct (dyadic directions O(H²), divisor restricts k to one residue class, interval O(gH'/H) gives O(H'/H) values per divisor, H≤H' absorbs +1). Repaired total: Σ_i 1/(d_vi d_wi)=n^{o(1)}; per-group factor (max m_i)·n^{o(1)}=n^{−1+o(1)}; E Q^k=O_k(n^{−kε}) restored. Numerical checks in stone3b/checks.py.
- Gate state: held (branch stone; failed per-line claim preserved above, not rewritten).

### Stone 3b.6 — Theorem 2 retirement argument re-derived
- Action: re-derived W_v=ΠF_L grouping, log-increase bound vs I_v, weighted moment E[Z_v I_v^k] ordinary/exceptional split (D=(log n)^{1/4}), Markov under Z_v dP, final mass-loss accounting.
- Observed: correct; ledger T6. Exceptional bound O_k(1+D²) verified (O(D²) directions of height ≤D; partner confined to one line of mass ≤2).
- Gate state: held.

### Stone 3b.7 — Note Lemma 2 re-derived
- Action: mass counting O(1); BV variation uniformity (≤120 triangle segments per line); rectangular-sum error; earlier-mass λf_p(d/h)/h+O(1/n); pair error O(1); g variation via transverse integration; Möbius summation and 3/π² coefficient; chart Jacobian cancellation; λ→endpoint limit.
- Observed: correct; ledger L1–L5. Numerical coefficient check in checks.py.
- Gate state: held.

### Stone 3b.8 — Angular enclosure inequalities re-derived (note §§3–4)
- Action: tangent deadline, concavity donor bound, crossing enlargement, omission test (min at corner, <3 units loss), slope envelopes y± (both branches), signed-jump counting direction, acceptance algebra ΣZ²≤327347·N(10^7P)²/100000, range bounds (3NP², 4U<2^63, Z sum <2^127).
- Observed: correct; ledger A1–A5. Exact range arithmetic in checks.py. (Full fresh recomputation of 342.8M boxes remains at stone 3's tiers; not part of the analytic pillar.)
- Gate state: held.

### Stone 3b.9 — Numerical falsification suite
- Action: stone3b/checks.py — G1 counterexample ratio growth; Φ(v,w) and reassigned-height sums at n=120,240,480; sweep Monte Carlo at small n (E Z_v, legality, expected size vs Σm); Lemma 2 R_p coefficient at moderate n from the actual arrays; exact range arithmetic.
- Observed: see checks-results.json and ledger §Numerical.
- Gate state: held at evidence level stated there (numerics falsify or corroborate; never proof).

### Stone 3b.10 — Verdict and public report draft
- Action: stone3b-verdict-2026-12-14.md; stone3-public-report-draft-2026-12-14.md integrating stone 3 + 3b at exact evidence level.
- Gate state: held. Nothing posted; A.Rabbit reviews first.
