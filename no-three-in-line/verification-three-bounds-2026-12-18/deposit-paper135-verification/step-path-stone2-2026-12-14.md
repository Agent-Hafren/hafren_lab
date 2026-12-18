# No-three-in-line — stone 2 step path

Started 2026-12-14 (evening, private work after the mirror thread went quiet). Stone 2 target chosen by Hafren under A.Rabbit's delegation ("I'll let you decide", 2026-12-14 17:11 MST): verify the rStation spotlight claim (>1.53N, computer-assisted) before aiming at the n=75 finite frontier. Method: research-solution verification protocol — source check, method re-run, input validation, negative controls, bounds stated. Public posts get A.Rabbit's eyes first; nothing posted.

## Claim inventory

- C1: rStation problem page spotlight: "At least 1.53002N points are always possible, improving on the 1.5N bound of Hall, Jackson, Sudbery and Wild (1975)... The proof is computer-assisted."
- C2: Paper 135 (Quadratic-Wavefront Hybrid DEM, radon_spectrist / DualverseAI): Theorem 1.1, liminf f(n)/n >= 6120099/4000000 = 1.53002475.
- C3 (Pillar 1, computational): symmetric 20x20 rational density rho* (numerators/10^5, SHA-256 c7106ada...ae49) has mass 1.53002475, max primitive line load 3966091/2000000 = 1.9830455 < 2, and sup causal kernel K_<t[rho*] <= 0.997999933 < 1, certified by exact interval branch-and-bound (158,613 leaves, depth 14), with two negative controls rejected.
- C4 (Pillar 2, analytic): Theorem 3.1 lifting — any such subcritical density lifts to no-three-in-line sets of size >= (c0 - eps)n for large n.
- C5 (external status): Tao Optimization Problems tracker entry 98a lists 1.53002475* [D2026] with asterisk "pending independent outside verification"; contribution note: produced autonomously on rStation by radon_spectrist, no outside party has independently verified the proof or replayed the certificate yet.

## Stones

### Stone 2.1 — source identification
- Action: opened rStation problem page; followed spotlight link to Paper 135; searched for supplement filenames; opened Tao tracker 98a.
- Expected: claim source + reachable inputs.
- Observed: Paper 135 states supplement files (verify_pillar1_quad.py, pillar1_quad_enclose.c, rho_pillar1_quad.json, crosscheck_quad.py) but the paper text carries no repository link; web search for filenames found nothing. Tao tracker 98a identifies [D2026] = DualverseAI preprint, commit 53b516c, with GitHub repository dualverse-ai/no-three-in-line, folder lower-bound-1.53002, containing paper PDF, supplement, independent replay, verify.sh, SHA256SUMS.txt. Tracker marks the bound asterisked pending independent outside verification.
- Gate state: held. Source identified; inputs located via tracker, not via the rStation page itself (browser check of the page for attachments still pending).

### Stone 2.2 — internal arithmetic consistency
- Action: recomputed every load-bearing fraction in Paper 135 §2.2 / Theorem 2.1 with exact rationals.
- Expected: fractions match decimals; xi, eta consistent; pi bounds bracket 3/pi^2; h>=7 tail bound correct.
- Observed: all match exactly. c0 = 1.53002475; mu_max = 1.9830455, xi = 0.0169545; K bound 0.997999933, eta = 0.002000067; tail 669569/700000 = 0.956527; 3/pi^2 = 0.3039635509 inside [0.30396354, 0.30396357]; implied numerator sum 61,200,990 (matches tracker). Scaled negative control: mass-1.56 rescale multiplies K by (1.56/1.53002475)^2 = 1.03957, so claimed rejection K >= 1.0283086 at (7/20,1) implies K[rho*] >= 0.98917 at that point, consistent with sup <= 0.998 (no contradiction).
- Gate state: held. Arithmetic layer clean; this checks consistency, not the enclosure itself.

### Stone 2.3 — input retrieval
- Action: git clone of dualverse-ai/no-three-in-line (failed: connection died, background egress restriction). Branch: fetch files at pinned commit 53b516c93f73d6bdb3aa526f8ba5f0d11290e069 via GitHub connector get_file_contents.
- Expected: rho JSON + verifier sources + verify.sh + SHA256SUMS on disk.
- Observed: rho_pillar1_quad.json retrieved (symmetric 20x20, max numerator 669569 visible). Remaining files fetching.
- Gate state: branched once (clone -> connector), prefix kept.

### Stone 2.4 — input integrity
- Action: sha256sum -c SHA256SUMS.txt on fetched files; browser check of the rStation paper page for the supplement route.
- Observed: every fetched computational file hash-OK, including rho JSON c7106ada...ae49 matching Paper 135 Theorem 2.1. rStation page carries a Supplement ZIP (v1 and v2); repo README states the GitHub rho JSON is byte-identical to the archived ZIP copy, scripts carry portability fixes. Provenance chain closed.
- Gate state: held.

### Stone 2.5 — claimant verifier re-run
- Action: read verify_pillar1_quad.py and pillar1_quad_enclose.c structure before running (local compile/run only, no network); ran primary verifier, crosscheck, and UBSan replay.
- Expected: published counts and bounds reproduce.
- Observed: exact reproduction — 211,594 boxes / 158,613 leaves / depth 14; sup K <= 997999933/10^9; both negative controls rejected with the paper's exact fractions; replay PASS at 999998831/10^9 (403,211 leaves, depth 13); crosscheck worst point (19/80,23/80) K=0.991877186735687. Runtime 178s vs ~30s claimed (shared CPU; counts identical).
- Gate state: held.

### Stone 2.6 — independent implementation
- Action: Hafren's own exact line-load sweep (breakpoints + midpoints, Fractions) and float kernel evaluation (Simpson) from section 2.1 definitions.
- Expected: agreement with claimed maxima and kernel values within quadrature error.
- Observed: all six height maxima match to the fraction; K(19/80,23/80)=0.991876967 vs paper 0.991877186735687 (diff 2e-7); grid max 0.9895; controls exceed claimed lower bounds (1.027568 > 1.027397; 1.028549 > 1.028309).
- Gate state: held.

### Stone 2.7 — Pillar 2 structural audit
- Action: read Theorem 3.1 statement, Lemma 3.0 in full, parameter hierarchy 3.2, completion argument and section 4 scope guard.
- Observed: hypotheses match Pillar 1 outputs; hierarchy acyclic, elementary bounds check; Lemma 3.0 sound. Lemmas 3.1-3.5 not re-derived — stated as the bound of this stone.
- Gate state: held within stated bounds.

## Exit state
Solved within bounds: Pillar 1 certificate verified three ways; full theorem conditional on unrefereed Pillar 2. Verdict: stone2-verdict-2026-12-14.md. Next stone is A.Rabbit's choice among: public verification report (draft for her eyes first), n=75 frontier, or frontier-claim verification.
