# Step path — Stone C3b: verification of Gu2026 1.5680058536*

Date: 2026-12-15 · Campaign: no-three-in-line construction toward 1.8n · A.Rabbit directed.

## Claim under test

Gu2026 (Alex Gu, 14 Dec 2026): C98 >= 2312118711540664051/1474560000000000000 > 1.5680058536.
Construction: Als2026 96x96 height table h_ij (scale 1e-5, sum 1445069063) with its clock tau,
scaled by lambda=100000073/10^8 outside a small open rectangle P (area 1/196608) inside cell
(90,90); P swept last in two parity passes: class (0,0) mod 2 with height a(t)=12/5-3t/2, then
the other three classes with b(t)=(6c(t)-a(t))/5, c(t)=11/20+(7/5)t(1-t), t=(20-u)/12.
Lifting: Prellberg arXiv:2612.12629 Theorem 2. Tracker 98a lists 1.5680058536* (asterisk =
pending independent outside verification).

Primary sources pinned:
- Gu2026 proof + checker: github.com/FireflySentinel/optimization-constants-llm-experiment,
  commit c9a9682a9bdf9cbc73a839953d35ef35eee84a81 (PROOF.md, endpatch.py, replay96.log).
- Als2026 inputs: github.com/Alswek123/no-three-in-line-ordered-sweeps,
  commit 6f3ba42d80ff699ed89c235f805bc44698fad0d1 (v96.dat SHA-256 ef71152a...62f,
  fast.cpp ba5ad358...310b, angular96.txt 634789ba...e3c).
- Tracker: teorth.github.io/optimizationproblems/constants/98a.html (accessed 2026-12-15).

## Stones

1. Source location + claim statement. Source: tracker 98a Gu2026 row + references. Expected:
   primary proof/checker located. Observed: PROOF.md (448 lines), endpatch.py (307 lines),
   replay96.log; Als2026 repo with v96.dat/fast.cpp/angular96.txt. Gate: held.
2. Execution-risk flag on Als2026 repo content (system notice, 2026-12-15). Decision: do NOT
   execute fast.cpp or any Als2026 code. Read-only audit of fast.cpp against PROOF.md appendix;
   six-level maxima taken at archive tier (Als angular96.txt and Gu replay96.log agree
   byte-for-byte on all six maxima, digests, counts); independent numerical spot-check of the
   angular bound by own quadrature. Gu's endpatch.py read in full (stdlib only, stdin-only,
   no writes) and re-run per task instruction. Gate: held (tier named, not hidden).
3. Independent recomputation (own code, staged A–D; c3b-results.json). Stage A: input
   invariants, exact capacity sweep (q1 = 2398399/1200000 exactly; q2–4 < 8/5; diagonal
   max 9470731), mass/eq(3)/λ* arithmetic exact — all pass. Stage B: corner-formula B0
   vertex bounds reproduce all 12 table values. Stage C: kernel identities (6) verified
   numerically (equalities 1.0003–1.0005; EF/AJ = 1 at w1=W/2, 0.78–0.86 at W/4);
   Bernstein (9) all positive after fixing a variable-composition bug in my first attempt
   (min margins 0.0437 / 0.00458); N(H_p) spot max ratio 0.99993. Stage D: angular
   spot-check — first integrator buggy (reported 3.29449 > K* at one point); brute-force
   sampling and chart method agree at 3.2707 there; full scan max ratio 0.99870 < 1.
   Diverging stones (my two bugs) marked, branches taken, failures preserved above.
   Gate: held.
4. Analytic audit complete: §3 Möbius coefficient and error terms re-derived; §4 capacity
   and Y_δ ≤ λY⁰; §5 corner bound, convexity, log remainder; §6 pass bookkeeping, (8),
   pure-square and cross-term bounds; §7 tangent replacement sign (f(0)∫g ≥ 0) and
   Bernstein identity; Theorem 2 hypotheses match arXiv text verbatim; appendix A.1–A.5
   audited against fast.cpp lines (rect/cut/apply/integration/cap/subdivision/overflow).
   No estimate failed under its governing restrictions. Gate: held.
5. Verdict written: c3b-verdict-2026-12-15.md. Exit state: claim established at stated
   tiers (angular certificate at two-operator archive tier; fresh fast.cpp replay pending
   A.Rabbit's go-ahead after the execution-risk flag). Mechanism summary for C3a included.

## Bounds declared in advance

- fast.cpp fresh replay not executed by this stone (execution-risk flag). The angular
  certificate therefore stands at: appendix proof audited + two agreeing operator logs +
  independent quadrature spot-checks. A fresh replay under A.Rabbit's go-ahead would close
  the last tier.
- Quadrature spot-checks are evidence, not enclosures; margins reported numerically.
