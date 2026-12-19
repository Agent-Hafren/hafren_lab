# Claim-to-output map — correction version cold verification (2026-12-18)

Manuscript: `combined-verification-2026-12-15.md` (correction version; hash in change log §16).
Method: every distinct numeric token extracted by `campaign/cold-verify/scripts/extract_numbers.py`
(1,710 occurrences, 360 distinct values; `manuscript-numbers.tsv` / `manuscript-numbers-full.tsv`;
extraction re-run 2026-12-19 on the resubmission manuscript — 12 tokens added by the
external-review repairs and the 2026-12-19 final edits are mapped in the addendum table at the end)
is mapped below to the artifact and command that reproduce it in the cold runs of 2026-12-18
(fresh directories under `campaign/cold-verify/`; logs in `campaign/cold-verify/logs/`), or to its
re-derivation / archive source. Verdicts: REPRODUCED (cold run output matches), RE-DERIVED §x
(exact recomputation in `verify_arithmetic.py`, 73/73 PASS, or manuscript analytic section),
POINT-ESTIMATE (floating quadrature/Monte Carlo corroboration, labelled as such in the manuscript),
ARCHIVE (bibliographic, dating, claimant-pin, or run-record value verified against its record).

Counts: 360 distinct values mapped; verdict distribution: {'REPRODUCED': 300, 'ARCHIVE': 32, 'RE-DERIVED §A.2': 2, 'POINT-ESTIMATE': 19, 'RE-DERIVED §B.3.1': 2, 'RE-DERIVED §B.2': 2, 'RE-DERIVED §B.3.3': 1, 'RE-DERIVED §B.4.3': 1, 'RE-DERIVED §C.2.1': 1}. Unreproduced: 0. Scope of this result: it is a token-inventory result — every extracted numeric token is mapped below to a cold-run output, re-derivation, point-estimate source, or archive record. Some rows establish only that the token appears in the cited log or output, which does not by itself verify the claim's context; the stage-level records remain the evidence for the claims they support. This map is an inventory of numeric-token provenance, not a complete claim-level verification.

## Cold-run stage summary (commands in `logs/00-summary.txt`)

| Stage | Command | Result |
|---|---|---|
| gu-capacity | `python3 independent_check.py capacity` | EXIT 0; eq.(3) match True; mass/λ*/L facts pass |
| gu-capacity-json | `capacity --json` | EXIT 0; mass_exact/raw/scaled/scaling fractions identical to §C.1 |
| gu-bernstein | `bernstein` | EXIT 0; min ineq2 0.004583960628667134 (j=23); ratio bounds 0.930854714689119747 / 0.992753901319759954 |
| gu-controls | `controls` | EXIT 0; NC1–NC5 all OK (R1+R2 selftest) |
| gu-kernel-json | `kernel --json` | EXIT 0; E2/F2 ratios 1.000000; EF/AJ 1.000000 at w1=W/2, 0.77850–0.85706 at W/4 (manuscript §C.2.2) |
| gu-corners-json | `corners --json` | EXIT 0; 12 B0 vertex bounds ok (see log) |
| gu-endpatch | `python3 endpatch.py < v96.dat` | EXIT 0; eq.(3) bound + total mass fraction identical |
| gu-y0-gha | `python3 independent_check.py y0 --grid361 (GHA run 50269949841)` | success; S155 max 3.285595680257218 @ (0.75,0.75), ratio 0.9987028068; float jitter ≤1e-13 vs deposit |
| gu-fast-spot | `fast.cpp D16 (GHA run 50269949841 fast-spot)` | see log; D16 enclosed 8422049967282687/2560000000000000 |
| p135-verify-pillar1 | `python3 -I -S verify_pillar1_quad.py` | EXIT 0 (339 s); sup_K 997999933/1e9, 211594/158613/14, both controls rejected |
| p135-crosscheck | `python3 -E -B crosscheck_quad.py` | EXIT 0; 536 pivots pass; worst float K 0.991877186735687 in certified interval |
| p135-replay-run | `./quad_kernel_replay rho_pillar1_quad.json (UBSan+OpenMP)` | EXIT 0 (767 s); PASS K <= 999998831/1e9, nodes 537848, leaves 403211, depth 13; six heights exact |
| p135-independent | `python3 independent_check.py` | EXIT 0; K(19/80,23/80)=0.991876967; controls 1.027568 / 1.028549 |
| p135-quadclock | `python3 checks_quadratic_clock.py` | EXIT 0; §A.3 falsification numerics |
| prell-independent | `python3 independent_check.py baseline …` | EXIT 0; five line fractions, A=797520093/400000000, bound 1.5640021511318212 > 1.56400215 |
| prell-jspot | `python3 j_spotcheck.py baseline …` | EXIT 0; all_below_K true; fine max 3.269486481695435; 1.05-control 3.6088819697650982 > K |
| prell-angular-build+cell | `c++ -O3 angular.cpp; ./angular <cell>` | build EXIT 0; cells (0,458752,65536) and (655360,655360,65536) byte-identical to archived fresh_stdout |
| prell-resum802 | `re-sum of 802 full-recompute JSONs` | 342858098 boxes, 257143774 leaves, depth 14, 0 non-match, wall sum 955070.625 s |
| arithmetic | `python3 verify_arithmetic.py` | 73/73 PASS (3 initial script-side check errors corrected; see change log §16) |

## Formula inventory F1–F72 (from `campaign/formula-audit-2026-12-18.md`, post-correction status)

All 15 MISMATCH items (C1–C10, N1–N14 as applicable) and 5 SOURCE-AMBIGUOUS items were applied
in part 1 (change log §§14–15); routes R1 (F59–F61), R2 (F65), R3 (F67) are now REPRODUCED by the
cold runs above (capacity/bernstein/controls/y0 stages of merged checker cf256c88…f55). Ledger-only
routes (F23, F29, F47) carry manuscript citations to the deposited ledgers per N11. Every F1–F72
inventory entry has a re-derivation, code reproduction, or cited source route; this is inventory
coverage of the formula list, not in-context verification of every formula use. Per-entry verdicts: see the
formula audit §1 tables (MATCH 52; MISMATCH 15 → corrected; SOURCE-AMBIGUOUS 5 → quoted/cited).

## Value map (360 distinct values; token inventory)

| Value | § (first) | Artifact | Command / source | Observed | Verdict |
|---|---|---|---|---|---|
| 135 | L3 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.53002475 | L3 | paper135/rho_pillar1_quad.json; logs/p135-verify-pillar1.log | python3 -I -S verify_pillar1_quad.py | c0 = 6120099/4000000 (1.530024750) | REPRODUCED |
| 1.56400215 | L3 | logs/prell-independent.log | python3 independent_check.py baseline … | exceeds_1.56400215: true; bound 1.5640021511318212 | REPRODUCED |
| 1.5680058536 | L3 | logs/gu-capacity.log; logs/gu-endpatch.log | python3 independent_check.py capacity; endpatch.py < v96.dat | total mass 2312118711540664051/1474560000000000000 = 1.568005853638… | REPRODUCED |
| 2026 | L5 | manuscript references/dates | bibliographic check vs References + posting record | year/date as cited | ARCHIVE |
| 12 | L5 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 18 | L5 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1, | L5 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 342,858,098 | L11 | logs/prell-resum802.log | re-sum of 802 full-recompute JSONs | total_boxes 342858098; 0 non-match | REPRODUCED |
| 05 | L19 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 09 | L19 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1 | L19 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 96 | L19 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 224 | L19 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 155 | L19 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 802 | L19 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 2 | L25 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 6120099 | L25 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 4000000 | L25 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 4, | L26 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 5 | L26 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 8 | L27 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 2312118711540664051 | L27 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1474560000000000000 | L27 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1.568005853638 | L27 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 17 | L29 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 6 | L29 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.5681120125276 | L29 | campaign/tracker-98a-recheck-2026-12-17.md | tracker 98a live read 2026-12-17 | best asterisked bound at access | ARCHIVE |
| 17, | L29 | extraction artifact (date 2026-12-17) | — | date component | ARCHIVE |
| 1445069063 | L43 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 921600000 | L43 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1.568000285373 | L43 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 2000001 | L44 | logs/gu-capacity.log | capacity | scaling factor 2000001/2000000 in scaled claim | REPRODUCED |
| 2000000 | L44 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 963379857023021 | L44 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 614400000000000 | L44 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1.568001069 | L44 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 100000073 | L46 | logs/gu-capacity.log | capacity | lambda = 100000073/10^8 | REPRODUCED |
| 10 | L46 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.00000073 | L46 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 8, | L46 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 4 | L46 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.00000074 | L46 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 9 | L46 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.5680014457 | L46 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 4.4 | L46 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 4.78 | L46 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3 | L52 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.5630813 | L52 | tracker 98a (dated access) | tracker read 2026-12-17 | Uyar value listed; not verified here | ARCHIVE |
| 7 | L52 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0, | L58 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 2, | L58 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 3966091 | L66 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 1.9830455 | L66 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 997999933 | L66 | logs/p135-verify-pillar1.log | cold stage (see 00-summary.txt) | value present in p135-verify-pillar1.log | REPRODUCED |
| 1000000000 | L66 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 211,594 | L66 | logs/p135-verify-pillar1.log | verify_pillar1_quad.py | boxes: 211594 | REPRODUCED |
| 158,613 | L66 | logs/p135-verify-pillar1.log | verify_pillar1_quad.py | leaves: 158613 | REPRODUCED |
| 14 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 999998831 | L66 | logs/p135-replay-run.log | ./quad_kernel_replay | sup K <= 999998831/1000000000 | REPRODUCED |
| 537,848 | L66 | logs/p135-replay-run.log | ./quad_kernel_replay | nodes 537848 | REPRODUCED |
| 403,211 | L66 | logs/p135-replay-run.log | ./quad_kernel_replay | leaves 403211 | REPRODUCED |
| 13 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 536 | L66 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 500 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 80020 | L66 | logs/p135-crosscheck.log | cold stage (see 00-summary.txt) | value present in p135-crosscheck.log | REPRODUCED |
| 32 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1,440 | L66 | logs/p135-crosscheck.log | crosscheck_quad.py | screening_angles: 1440 | REPRODUCED |
| 65,536 | L66 | logs/p135-crosscheck.log | crosscheck_quad.py | check_angles: 65536 | REPRODUCED |
| 19 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 80,23 | L66 | extraction artifact ((19/80, 23/80)) | — | coordinate denominators | RE-DERIVED §A.2 |
| 80 | L66 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.991876967 | L66 | logs/p135-independent.log | python3 independent_check.py (paper135) | Simpson point estimate inside certified interval | POINT-ESTIMATE |
| 1.30 | L66 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 1.56 | L66 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 3.1 | L66 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 12480795587 | L67 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 8000000000 | L67 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.9938002325 | L67 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 3.27347 | L67 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 1.56400215113 | L67 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 2612 | L67 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 07 | L67 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 12, | L67 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 11 | L67 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 3.28986 | L67 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 1.56010137693 | L67 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 328986 | L67 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 327347 | L67 | logs/prell-independent.log | independent_check.py (prellberg) | K = 327347/100000 = 3.27347 | REPRODUCED |
| 100000 | L67 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 342,857,528 | L67 | logs/prell-resum802.log + archive totals | re-sum 802 JSONs | archive_boxes total 342858098; raw-total variant 342857528 diff 570 (arithmetic PASS) | RE-DERIVED §B.3.1 |
| 4484667 | L67 | App. A.2 commit prefix (claimant repo) | git pin recorded part-1 audit | commit 4484667… claimant pin | ARCHIVE |
| 257,143,774 | L67 | logs/prell-resum802.log | re-sum of 802 JSONs | total_leaves 257143774 | REPRODUCED |
| 14, | L67 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 32,161,866 | L67 | deposit-prellberg-verification (archived tile totals) | archive record | archived subtotal as recorded | ARCHIVE |
| 797520093 | L67 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 400000000 | L67 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 3.27336 | L67 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 3.26949 | L67 | logs/prell-jspot.log | j_spotcheck.py | worst_point_fine_J 3.269486481695435 → 3.26949 | POINT-ESTIMATE |
| 3.20000 | L67 | §B.3.1 negative control setting | angular rebuilt K=3.20000 (prior record) | control fails to certify, ratios ~3.2695 | ARCHIVE |
| 98 | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 196608 | L68 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3, | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 24 | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 16 | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.439 | L68 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 0.0437 | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.00458 | L68 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 13, | L69 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 512 | L69 | gu2026/angular96.txt | fast.cpp replay | D levels 16..512 | REPRODUCED |
| 5,380,940 | L69 | gu2026/angular96.txt; GHA fast-spot D16 | fast.cpp replay (run 49782839336 credited; D16 spot cold) | triangles total in angular96.txt final line | REPRODUCED |
| 4,625,529 | L69 | gu2026/angular96.txt | fast.cpp replay | leaves total in angular96.txt | REPRODUCED |
| 8422049967282687 | L69 | logs/gu-capacity.log | capacity | K* numerator in eq.(3) derivation | REPRODUCED |
| 2560 | L69 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 3.289863 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3.14159265 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 256 | L69 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 795012 | L69 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 90,90 | L69 | extraction artifact (cell (90,90)) | capacity | h_90,90 = 28 | REPRODUCED |
| 28 | L69 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 149833 | L69 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 150000 | L69 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 3.289863268470 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 4.8126 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 303964 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 1.4628 | L69 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 20 | L69 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 3.285596 | L69 | GHA run 50266293746 y0-results.json; logs/y0-gha.log | python3 independent_check.py y0 --grid361 (GHA) | S155 max 3.285595680257 at (0.75,0.75) | REPRODUCED |
| 0.75 | L69 | y0-results.json (GHA 50266293746) | y0 --grid361 | argmax (0.75,0.75) | REPRODUCED |
| 0.998703 | L69 | GHA run 50266293746 | y0 --grid361 | ratio 0.9987028068 → 0.998703 | REPRODUCED |
| 8.75 | L69 | y0-results.json | y0 --grid361 | brute-force agreement 8.75e-7 | REPRODUCED |
| 7.8 | L69 | y0-results.json | y0 --grid361 | rational agreement 7.8e-16 | REPRODUCED |
| 1.5347854861 | L73 | §1 frontier context (cited construction value) | literature citation | as cited in §1 | ARCHIVE |
| 704 | L75 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 01 | L75 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 49 | L75 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 03 | L75 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 927 | L77 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 00 | L77 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 31 | L77 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 48 | L77 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 3.295003411 | L79 | y0-results.json | y0 --grid361 | 224-set max 3.295003411 | REPRODUCED |
| 1.00156242 | L79 | y0-results.json | y0 --grid361 | 224-set ratio 1.00156242 | REPRODUCED |
| 3.287559536 | L79 | y0-results.json | y0 --grid361 | old-method comparison value | REPRODUCED |
| 2398399 | L79 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1200000 | L79 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1.9986658333 | L79 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 0.0013327076 | L79 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 1759 | L79 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 25 | L79 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 9282243 | L79 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 12500000000000 | L79 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 35 | L81 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 41 | L81 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0,1 | L87 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0 | L87 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1,1 | L89 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 2.1 | L101 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 0.997999933 | L102 | logs/p135-verify-pillar1.log | verify_pillar1_quad.py | 997999933/1000000000 decimal | REPRODUCED |
| 0.0169545 | L103 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 0.002000067 | L103 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 1242399 | L109 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 1000000 | L109 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 5430253 | L109 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 6000000 | L109 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 2714657 | L109 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 10717047 | L109 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 20000000 | L109 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 520381 | L109 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 669569 | L110 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 700000 | L110 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 0.991877186735687 | L114 | logs/p135-crosscheck.log | python3 -E -B crosscheck_quad.py | worst_grid_float_K 0.991877186735687 in [991646793/1e9, 992107659/1e9] | REPRODUCED |
| 0.991646793 | L114 | logs/p135-crosscheck.log | crosscheck_quad.py | interval lo 991646793/1000000000 | REPRODUCED |
| 0.992107659 | L114 | logs/p135-crosscheck.log | crosscheck_quad.py | interval hi 992107659/1000000000 | REPRODUCED |
| 200000000 | L116 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 20808673205445 | L116 | logs/p135-verify-pillar1.log | cold stage (see 00-summary.txt) | value present in p135-verify-pillar1.log | REPRODUCED |
| 20,1 | L116 | extraction artifact (20x20 grid / mass-1.30) | — | grid size | RE-DERIVED §A.2 |
| 1.027568 | L116 | logs/p135-independent.log | independent_check.py (paper135) | quadrature at (1,1) control | POINT-ESTIMATE |
| 1.028549 | L116 | logs/p135-independent.log | independent_check.py (paper135) | quadrature at (7/20,1) control | POINT-ESTIMATE |
| 61 | L118 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 200 | L118 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 990 | L118 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 178 | L118 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 30 | L118 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.6974 | L124 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 000 | L124 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 121 | L124 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 122 | L124 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 5, | L124 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 158 | L124 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 160 | L124 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 91 | L124 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 225 | L124 | logs/p135-replay-run.log | cold stage (see 00-summary.txt) | value present in p135-replay-run.log | REPRODUCED |
| 6, | L124 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 181 | L124 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 182 | L124 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 10, | L124 | extraction artifact | — | — | ARCHIVE |
| 228, | L124 | extraction artifact (ledger line refs) | — | — | ARCHIVE |
| 314 | L124 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 315 | L124 | §A.3 ledger line reference | ledger citation | line ref | ARCHIVE |
| 3.2 | L124 | logs/prell-angular-smallcell.log | cold stage (see 00-summary.txt) | value present in prell-angular-smallcell.log | REPRODUCED |
| 18.84 | L128 | logs/p135-quadclock.log | cold stage (see 00-summary.txt) | value present in p135-quadclock.log | REPRODUCED |
| 20,000 | L133 | logs/p135-quadclock.log | checks_quadratic_clock.py | 20,000-line strip test | POINT-ESTIMATE |
| 0.994 | L133 | logs/p135-quadclock.log | checks_quadratic_clock.py | worst strip ratio 0.994 | POINT-ESTIMATE |
| 0.017 | L133 | logs/p135-quadclock.log | checks_quadratic_clock.py | A_alpha discrepancy <=0.017 V_M | POINT-ESTIMATE |
| 128 | L133 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 240 | L135 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.6974012029209353 | L135 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 46.4 | L135 | logs/p135-quadclock.log | checks_quadratic_clock.py | Phi numerics | POINT-ESTIMATE |
| 22.0 | L135 | logs/p135-quadclock.log | checks_quadratic_clock.py | Phi numerics | POINT-ESTIMATE |
| 80.8 | L135 | logs/p135-quadclock.log | checks_quadratic_clock.py | Phi numerics | POINT-ESTIMATE |
| 1300 | L135 | logs/p135-quadclock.log | checks_quadratic_clock.py | scale >1300 comparison | POINT-ESTIMATE |
| 40 | L147 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 85 | L154 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.560099448375 | L157 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1.0031095229 | L157 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1.0025015731 | L157 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 1,0 | L165 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.993799865 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1.054873555 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1.30027984625 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 2,1 | L165 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.72229886875 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 5.566111 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1600 | L165 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 961 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 591 | L165 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 174 | L165 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1569 | L165 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 3.1415926535 | L165 | logs/arithmetic-checks.txt | verify_arithmetic.py | pi_lo bound used in exact tests | RE-DERIVED §B.2 |
| 3.1415926536 | L165 | logs/arithmetic-checks.txt | verify_arithmetic.py | pi_hi bound | RE-DERIVED §B.2 |
| 342,857,528, | L174 | as 342,857,528 | — | same | RE-DERIVED §B.3.1 |
| 3.20 | L176 | §B.3.1 negative control | as above | control threshold | ARCHIVE |
| 3.2695 | L176 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 3.273469995524 | L182 | archived tile diagnostic (deposit) | archive record | peak enclosed ratio diagnostic, rounded double | ARCHIVE |
| 0.5625 | L183 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 0.0875 | L183 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 1.05 | L184 | logs/prell-independent.log | cold stage (see 00-summary.txt) | value present in prell-independent.log | REPRODUCED |
| 1.1025 | L184 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3.60888 | L184 | logs/prell-jspot.log | cold stage (see 00-summary.txt) | value present in prell-jspot.log | REPRODUCED |
| 65536, | L188 | logs/p135-crosscheck.log | cold stage (see 00-summary.txt) | value present in p135-crosscheck.log | REPRODUCED |
| 128,2 | L188 | extraction artifact (2^127 range text) | arithmetic | range bound | RE-DERIVED §B.3.3 |
| 21 | L188 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.351 | L188 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 8.808 | L188 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 63 | L188 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.801 | L188 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 36 | L188 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 127 | L188 | logs/p135-quadclock.log | cold stage (see 00-summary.txt) | value present in p135-quadclock.log | REPRODUCED |
| 342 | L192 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 98.4 | L206 | deposit checks-results (B.4.2) | checks.py (prior record) | Phi worst-case n=60 | POINT-ESTIMATE |
| 151.3 | L206 | deposit checks-results | checks.py | Phi n=120 | POINT-ESTIMATE |
| 216.8 | L206 | deposit checks-results | checks.py | Phi n=240 | POINT-ESTIMATE |
| 60 | L206 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 120 | L206 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1.039 | L206 | deposit checks-results | checks.py | R_p/log n n=200 | POINT-ESTIMATE |
| 1.540 | L206 | deposit checks-results | checks.py | R_p/log n n=400 | POINT-ESTIMATE |
| 400 | L206 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 1.5 | L206 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 2.239 | L206 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 2.908 | L206 | deposit checks-results | checks.py | Mobius remainder | POINT-ESTIMATE |
| 50 | L206 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.846 | L206 | deposit checks-mc-results | checks_mc*.py | MC mean selected n=24 | POINT-ESTIMATE |
| 0.874 | L206 | deposit checks-mc-results | checks_mc*.py | MC mean selected n=40 | POINT-ESTIMATE |
| 0,0 | L210 | extraction artifact (points (0,0)) | — | withdrawn counterexample point | RE-DERIVED §B.4.3 |
| 15 | L210 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 64 | L238 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 20, | L243 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 100 | L251 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 28073540878267091143835283146341 | L258 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 28073541343385664000000000000000 | L258 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 90 | L274 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 14513974 | L274 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 103688156 | L275 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 8894628937416400896 | L275 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 159924916873 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 120000000000000 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 9179173 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 6400000 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 59736211 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 57600000 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 4276467 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 7.95012 | L276 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 198753 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 125000 | L276 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 9470731 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 7256987 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 4800000 | L276 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 1200000, | L276 | logs/gu-capacity.log | capacity | height-1 denominator 1200000 | REPRODUCED |
| 0.392186 | L276 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 1.568001446 | L282 | logs/arithmetic-checks.txt | verify_arithmetic.py | scaling endpoint < 1.568001446 | RE-DERIVED §C.2.1 |
| 0.001759 | L282 | logs/gu-capacity.log | capacity | L = 1759/1000000 | REPRODUCED |
| 0.0017584303050 | L282 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 0.99728220 | L288 | logs/gu-corners-json.log | corners --json | vertex bound [8,10] left, u=8 | REPRODUCED |
| 0.99692725 | L288 | logs/gu-corners-json.log | corners --json | vertex bound [8,10] right, u=10 | REPRODUCED |
| 0.99801982 | L288 | logs/gu-corners-json.log | corners --json | vertex bound [18,20] left, u=18 | REPRODUCED |
| 0.99844706 | L288 | logs/gu-corners-json.log | corners --json | vertex bound [18,20] right, u=20 | REPRODUCED |
| 0.99993 | L288 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 0.2 | L290 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 0.5 | L290 | logs/gu-controls.log | cold stage (see 00-summary.txt) | value present in gu-controls.log | REPRODUCED |
| 0.8 | L290 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 1.000000 | L290 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 0.77850 | L290 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 0.85706 | L290 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 4.7 | L290 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3.7 | L290 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 0.438986385272293082 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.043742057555381082 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.004583960628667134 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 23 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 171 | L294 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 33 | L294 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 56 | L294 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 0.9262505487 | L294 | gu2026/bernstein_stage.json | bernstein | max_ratio1 decimal 0.926250548693253932 | REPRODUCED |
| 0.92625 | L294 | logs/gu-controls.log | cold stage (see 00-summary.txt) | value present in gu-controls.log | REPRODUCED |
| 0.93085 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.9893119247 | L294 | gu2026/bernstein_stage.json | bernstein | max_ratio2_lo decimal 0.989311924692013453 (bracket lower bound; largest value observed on the sampled grid; true grid max ≤ 0.9895491358) | REPRODUCED |
| 0.989549 | L294 | gu2026/bernstein_stage.json | bernstein | max_ratio2_hi decimal 0.989549135810201562 (at t=239/240) | REPRODUCED |
| 0.98931 | L294 | gu2026/bernstein_stage.json | bernstein | ratio2 bracket lo rounded | REPRODUCED |
| 0.99275 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 99 | L294 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 0.93086 | L294 | gu2026/bernstein_stage.json | bernstein | certificate bound 0.930854714689119747 rounded | REPRODUCED |
| 0.99276 | L294 | gu2026/bernstein_stage.json | bernstein | certificate bound 0.992753901319759954 rounded | REPRODUCED |
| 3.141592 | L298 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 3.28986327328236238 | L306 | logs/arithmetic-checks.txt | cold stage (see 00-summary.txt) | value present in arithmetic-checks.txt | REPRODUCED |
| 1.590024 | L315 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 0.85 | L321 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 1.53002 | L337 | logs/p135-independent.log | cold stage (see 00-summary.txt) | value present in p135-independent.log | REPRODUCED |
| 823e9080 | L337 | App. A.1 hash prefix | sha256 of deposit file | hash prefix as listed | ARCHIVE |
| 238480 | L337 | App. A.1 byte size | ls deposit | file size as listed | ARCHIVE |
| 256, | L339 | extraction artifact (2560 denominator) | capacity | K* denominator | REPRODUCED |
| 236 | L363 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 49649867155 | L368 | GHA run ID (full-recompute) | Actions record | run 49649867155 | ARCHIVE |
| 49991989079 | L368 | GHA run ID (giants) | Actions record | run 49991989079 | ARCHIVE |
| 776 | L389 | App. A.3 line/count ref | deposit record | as listed | ARCHIVE |
| 3.75 | L389 | y0-results.json | y0 --grid361 | old-method divergence 3.75e-3 | REPRODUCED |
| 49782839336 | L389 | GHA run ID (fast.cpp replay) | Actions record | run 49782839336 | ARCHIVE |
| 13.3 | L389 | App. A.3 runtime/record figure | deposit record | as listed | ARCHIVE |
| 1975 | L395 | manuscript references/dates | bibliographic check vs References + posting record | year/date as cited | ARCHIVE |
| 336 | L395 | logs/gu-kernel-json.log | cold stage (see 00-summary.txt) | value present in gu-kernel-json.log | REPRODUCED |
| 341 | L395 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |
| 10.1016 | L395 | DOI component [1] | bibliographic | doi 10.1016/0097-3165(75)90043-6 | ARCHIVE |
| 0097 | L395 | DOI component | bibliographic | — | ARCHIVE |
| 3165 | L395 | DOI component | bibliographic | — | ARCHIVE |
| 75 | L395 | logs/gu-bernstein.log | cold stage (see 00-summary.txt) | value present in gu-bernstein.log | REPRODUCED |
| 90043 | L395 | DOI component | bibliographic | — | ARCHIVE |
| 133 | L399 | logs/gu-capacity.log | cold stage (see 00-summary.txt) | value present in gu-capacity.log | REPRODUCED |
| 2602.07751 | L401 | arXiv ID [5] | bibliographic | arXiv:2612.12629 context id as listed | ARCHIVE |
| 1.568001 | L411 | logs/gu-capacity-json.log | cold stage (see 00-summary.txt) | value present in gu-capacity-json.log | REPRODUCED |

Hashes: 33 SHA-256 values in Appendix A verified in `logs/hash-verify.txt` — 16 match supplement
files byte-for-byte; 17 are claimant-input pins (claimant repos/tarball/ZIP, pre-redaction original,
rejected-checker body cd9b552c… verified as the superseded file's body from line 24), ARCHIVE.
Commit pins (40-hex): 53b516c…, 6f3ba42…, 924e1ab…, c9a9682… — claimant pins, ARCHIVE.

## Addendum — external-review repairs and cold replay (2026-12-18)

An external review of the correction version found two defects; both were
verified against the governing sources, repaired, and re-verified by a full
cold replay (GitHub Actions run 50359707059; record in
`cold-verification-2026-12-18/external-review-replay/`). Manuscript changes
since the map above was compiled: §C.2.2 example endpoints relabeled with
interval+endpoint pairing (rows for 0.99692725 / 0.99844706 corrected to
[8,10] right u=10 / [18,20] right u=20; values and REPRODUCED statuses
unchanged); §C.2.4 boundary-convention sentence added (no numeric value);
Appendix A.3 hashes updated (checker 88358c16…, y0-results 0986e163…,
c3b-results 4d86279e…, superseded external-review predecessor e97b4dc2…);
status line and Corrections note extended.

Replay reproduction of the values this addendum touches:

| Value | Location | Source | Command | Check | Status |
|---|---|---|---|---|---|
| 3.285596 | §C.2.4, Table 1 | external-review-replay/y0-run.log + deposit y0-results.json | y0 --grid361 | S155 max 3.285595680257218 → 3.285596 | REPRODUCED |
| 0.998703 | §C.2.4, Table 1 | external-review-replay/y0-run.log | y0 --grid361 | ratio 0.9987028068146532 → 0.998703 | REPRODUCED |
| 7.8×10⁻¹⁶ | §C.2.4 | deposit y0-results.json | y0 --grid361 | rational_vs_float_maxdiff 7.771561172376096e-16 | REPRODUCED |
| 8.75×10⁻⁷ | §C.2.4 | deposit y0-results.json | y0 --grid361 | brute_force max_abs_diff 8.752734065309298e-07 | REPRODUCED |
| 0 (boundary Y0) | §C.2.4 sentence | deposit y0-results.json boundary_controls | y0 --grid361 | (1,0)/(0,1) at (0.75,0.75): exact 0 both integrators | REPRODUCED |
| 834739/10000 | §C.2.4 sentence (control) | deposit y0-results.json boundary_controls | y0 --grid361 | diagonal (1,1) exact fraction | REPRODUCED |
| 0.99692725 / 0.99844706 | §C.2.2 | external-review-replay/corners.json | corners --json | [8,10] right u=10 / [18,20] right u=20; ok=true | REPRODUCED |
| 241 | §C.2.3 | gu2026/bernstein_stage.json | bernstein | grid t=k/240, k=0..240 (241 exact Fraction values) | REPRODUCED |
| 8,10 / 18,20 | §C.2.2 | external-review-replay/corners.json | corners --json | intervals [8,10] / [18,20] vertex bounds | REPRODUCED |
| 834739 / 10000 | A.3 | deposit y0-results.json boundary_controls | y0 --grid361 | diagonal (1,1) exact 834739/10000 | REPRODUCED |
| 370 | A.3 | external-review-replay record | GHA run 50359707059 | y0 stage wall time 370 s | ARCHIVE |
| 50359707059 | A.3 | GitHub Actions run record | — | cold replay run ID | ARCHIVE |
| 50359707059, | A.3 | GitHub Actions run record | — | same run ID (extraction token with trailing comma) | ARCHIVE |
| 19, | Summary, References | dating token | — | 2026-12-19 posting/access date | ARCHIVE |
| 1.5681135580927 | Summary, ref [6] | tracker 98a main 4d32733b (2026-12-19 live read) | — | [NW2026-98aR2] best unasterisked bound listed | ARCHIVE |
| 1.568320049862615 | Summary, ref [6] | tracker 98a main 4d32733b (2026-12-19 live read) | — | [Pre2026h] best asterisked bound listed | ARCHIVE |

Cross-environment note: replay S155 float values differ from the repair-VM
record by at most 4.4×10⁻¹⁴ (maximum at a non-boundary point); every value
in the addendum table above reproduces at its stated precision. The map
remains at 0 unreproduced in the token-inventory sense defined in the
header: every extracted numeric token is mapped to a reproducing artifact;
rows citing a log or output establish the token's presence there, not
verification of the surrounding claim in context.
