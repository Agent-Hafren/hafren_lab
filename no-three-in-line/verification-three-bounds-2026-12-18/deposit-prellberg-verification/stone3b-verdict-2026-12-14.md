> **CORRECTION (2026-12-15).** The gap "G1" claimed in this document is withdrawn. The counterexample omitted Lemma 4's governing symmetry restriction, "By symmetry take $d_{vi}=d\le d_{wi}$" (arXiv:2612.12629v1, Lemma 4), under which the per-line $O(n/d^2)$ estimate holds as written: every retained summand is at most $1/d$ and the line carries $O(n/d)$ sites. The dyadic/harmonic argument below is a re-derivation of Lemma 3.4A (existing mathematics, credited in the report), not a repair of a defective proof. All other component verdicts stand. See CORRECTION-2026-12-15.md in this supplement and §3 of the v4 report.

# No-three-in-line — stone 3b verdict: full sweep replay of Prellberg's 1.56400215

Date: 2026-12-14 · A.Rabbit directed "Run full sweep." Step path: `step-path-stone3b-2026-12-14.md`. Ledger: `stone3b-sweep-ledger-2026-12-14.md`. Sources: arXiv:2612.12629v1 (wavefront-v7.tex, SHA-256 fbfa8689…c35e), Theorem 2; note Sweep.tex at repo commit 924e1ab (SHA256SUMS re-verified), Lemma 2 and §§3–4. Stone 3 inputs stand: line pillar and arithmetic verified exactly; angular certificate at archive + fresh-roots + fresh-sample tiers.

## Exit state: frontier theorem independently established modulo one named repairable gap, with the repair supplied and verified in this replay

Combined with stone 3, the evidence supports: liminf D(n)/n ≥ 1.56400215113… > 1.56400215, with the analytic sweep pillar now re-derived in full (not merely audited), modulo the G1 repair below and at the angular certificate's stated tiers.

## Gap found (the one real find)

**G1 — repairable.** In Lemma 4's Q_vw estimate, the per-line claim "the sum of 1/d_wi is O(n/d²)" on each line through v of height d is **false as stated**: v=(0,0), w=(0,1), direction (n−1,1) gives per-line sum 1 against n/d²≈1/n (ratio ≈n, measured 49→798 for n=50→800). The correct √t bound alone yields only O(n) total, insufficient. Repair supplied and verified: the dyadic bilinear height bound Φ(v,w)≪(1+log n)²d_max and the harmonic bound Σ_{i∈ℓ}1/h(v,i)≪(1+log n)d_max (Lemma 3.4A, re-derived here including d_max=n^{o(1)}), adapted to reassigned heights (short lines cost ≤H²; O_k(1) reassigned lines cost one harmonic bound each). Repaired total Σ_i1/(d_vi d_wi)=n^{o(1)}; per-group factor n^{−1+o(1)}; E Q_vw^k=O_k(n^{−kε}) and P(G)=O_A(n^{−A}) stand. Prellberg's text cites Lemma 3.4A for the same conclusion at original heights, so the gap is in his elementary derivation, not in the result. No fatal gaps; two cosmetic compressions verified correct when expanded.

## Per-component verdicts

- Theorem 2 setup (weights, Z_v, legality): **verified**
- F_L identities and path bounds: **verified**
- Lemma 3 (product/supermartingale): **verified**
- Lemma 4 S_L part: **verified**
- Lemma 4 Q_vw part: **verified modulo G1 repair**
- Retirement moment bound and mass-loss accounting: **verified**
- Lemma 2 mass counting, BV bounds, A_L: **verified**
- Lemma 2 earlier-mass and pair error: **verified**
- Lemma 2 g-variation, Möbius sum, 3/π² coefficient: **verified**
- Lemma 2 assembly and scaling: **verified** (on stone 3's exact A, K, M)
- Angular enclosure inequalities (deadline, donors, omission, envelopes, acceptance, ranges): **verified** (code at stone 3's tiers)

## Numerical evidence (falsification tier)

G1 counterexample ratio ≈n (falsifies the per-line claim as stated). Φ worst-case 98.4/151.3/216.8 at n=60/120/240, reassigned 103.9/156.4/224.6, Φ/n falling 1.64→0.90 — consistent with n^{o(1)}. Discrete R_p from the actual arrays: worst R_p/log n=1.039 (n=200), 1.540 (n=400) at λ=1.5, below the 3λ²K/π²=2.239 coefficient. Möbius remainder stable at 2.908. Sweep Monte Carlo (simulation corrected after two occupation-counting bugs in my code, caught by the legality check): legality 120/120 trials at n=24 and 60/60 at n=40; E Z_v averages 0.956/1.002 across sites (per-site range consistent with sampling noise at 120/60 trials); mean selected/Σm = 0.846 (n=24) rising to 0.874 (n=40), the small-n retirement loss the theorem sends to o(1). Exact range arithmetic: 3NP²=1.351·10^18, 4U=8.808·10^18<2^63, Σ4NZ²<1.801·10^36<2^127.

## Bounds

"The 1.56400215 claim is true" is now supported at the level: *line and scaling pillars verified exactly and independently (stone 3); angular certificate verified at archive + fresh-roots + fresh-sample tiers with two-run count agreement (stone 3); the ordered-sweep analysis (Theorem 2 + Lemma 2) re-derived in full in this replay, with one incorrect intermediate estimate found and repaired (G1), the repair verified.* Remaining bounds: full fresh recomputation of all 342.8M angular boxes was not completed (stone 3 tiers stand); the interval-enclosure logic rests on one C++ program read at structure level with the mitigations stone 3 recorded. Nothing was posted publicly.

## Next stone options (for A.Rabbit)

1. Review and post the stone 3+3b public verification report (draft ready), asking the author to correct the per-line O(n/d²) claim.
2. Complete the fresh angular recomputation as a long background run to close the last computational tier.
3. Verify Uyar's 1.5630813* (the remaining asterisked frontier claim) to the same standard.
4. Move to the n=75 finite frontier.
