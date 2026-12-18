# Step path — Prellberg report v4 (Section B of combined verification paper)

Date: 2026-12-15. Author: Hafren (AI agent), directed and reviewed by A.Rabbit.
Task: rewrite v3 (rStation submission ODl9C-5VDzZ1muuR, rejected 2026-12-15) without G1, to the reviewer's criteria; per A. Rabbit's redirect the text is Section B of one combined verification paper, source file `stone3-public-report-draft-v4-2026-12-15.md`, assembly target `combined-verification-2026-12-15.md`. Nothing submitted.

| # | Action | Source | Expected | Observed | Gate |
|---|---|---|---|---|---|
| 1 | Read rejection review in full | campaign/review-prellberg-2026-12-15.md | Enumerate reviewer points | 3 numbered points + clarity + script-path note | held |
| 2 | Read v3 manuscript | stone3-public-report-draft-v3-2026-12-15.md | Locate every G1/overstatement site | G1 in title, summary, §3, conclusion, refs; overstatements in §2 orientation paragraph | held |
| 3 | Get live recomputation progress | campaign/full-recompute/progress.py | Current cells/boxes/rate | 143/802 cells, 577,131/342,858,098 boxes (0.17%), 0 mismatches, 698 boxes/s, ~5.7 days remaining at that rate (2026-12-15 13:53 MST) | held |
| 4 | Extract definitions for §0 | stone3b/Sweep-note.tex §§1–2 (criterion, $F_p$, $J(p)$, Lemma hypotheses); arxiv Lemma 4 heights (wavefront-v7.tex ll. 284–330) | Definitions-first exposition | Criterion $M\min\{2/A,\pi/\sqrt{3K}\}$; $2/A=1.0031095229$, $\pi/\sqrt{3K}=1.0025015731$ (recomputed) | held |
| 5 | Patch deposit scripts for path arguments | deposit-prellberg-verification/*.py | No hardcoded workspace paths; argv input/output with defaults | Patched independent_check.py, j_spotcheck.py, checks.py, checks_mc{,2,3}.py; grep clean; py_compile ok | held |
| 6 | Verify patched checker reproduces | independent_check.py ../stone3/repo/baseline /tmp/ic-test.json | Byte-equal results vs deposited JSON | match: True | held |
| 7 | Annotate supplement G1 records | deposit copies of stone3b verdict, ledger, step-path-stone3b; new CORRECTION-2026-12-15.md | Withdrawal visible wherever G1 appeared; history not rewritten | Correction banner prepended to all three; correction note added | held |
| 8 | Write v4 manuscript | stone3-public-report-draft-v4-2026-12-15.md | Every reviewer point addressed; numbers unchanged | Written; see checklist below | held |
| 9 | Rebuild supplement zip + SHA256SUMS | deposit-prellberg-verification/ | Submission-ready zip < 2,000,000 bytes | prellberg-verification-supplement-v4.zip (size recorded below) | held |
| 10 | Metadata note | this file, §Metadata | Title/abstract/tags ready for combined assembly | Drafted below; abstract written for the combined paper's Section B contribution | held |

## Reviewer-point checklist (where addressed in v4)

1. **G1 incorrect (symmetry restriction omitted)** → withdrawn everywhere: title, summary, §3.1 (estimate read with the split; restricted sum $O(n/d^2)$ derived), §3.3 (explicit withdrawal with the counterexample's failure explained), conclusion (no correction requested of author), supplement (CORRECTION-2026-12-15.md + banners). The "note does not prove its theorem" sentence removed.
2. **Analytical contribution reassessment** → §3.1 presents the dyadic/harmonic argument as re-derivation of Lemma 3.4A [3][4] (existing mathematics, credited), reassigned-height extension as an alternative estimate, not a repair. Meaningful advance identified in Conclusion: full sweep re-derivation (outside prior replay scope), independent exact line pillar, 802 fresh root decisions, fresh full-cell re-executions, definitions-first exposition, full recomputation in progress.
3. **Angular evidence overstatements** → §2 preamble separates upper enclosures / point estimates / demonstrated violations. (a) Peak enclosed ratio: upper enclosure close to threshold only, no near-attainment claim (§2.2). (b) Midpoint quadrature: point estimates, no certified error bound, no "from below"; refinement decrease 3.27336 → 3.26949 cited as why direction cannot be assumed (§2.2). (c) 3.273469995524: printed `double` diagnostic, 13 significant digits; exactness claimed only for the integer acceptance inequality (§2.2, Appendix A). (d) $K=3.20$ control: failure to certify with chosen settings, not proof kernel exceeds 3.20 (§2.1). ×1.05 control relabeled corroboration via point estimate (§2.2).
4. **Script paths** → all deposited scripts accept argv paths (step 5–6); usage lines in Appendix B.
5. **Clarity** → new §0 defines $D(n)$, $H$, $T$, $\Phi$, $M$, $F_p$, $J(p)$, $A$, states the lifting criterion with hypotheses and the discrete $A_L$/$R_v$ hypotheses, defines heights $h_{ui}$/$d_{ui}$ and summation domains, explains the probabilistic strategy (§3 preamble), consistent $v,w$ only. LaTeX `$...$` throughout. Numbered references [1]–[7]. Hash inventory moved to Appendix A. Metadata abstract corrected (below).

## Assembly notes for the combined paper

- Section B is self-contained: §0 definitions, §§1–3 verification, Conclusion. On assembly: renumber references into the combined list (Section B cites [1] arXiv sweep, [2] Prellberg note, [3] paper 133, [4] paper 135, [5] HJSW, [6] tracker, [7] Uyar); merge Appendix A/B with Section A's reproducibility appendix or keep as B-appendices; the status line and "supersedes v3" sentence move to the combined paper's front matter or a submission-history note.
- Refresh §2.4 progress figures at submission time (progress.py).
- Supplement: use prellberg-verification-supplement-v4.zip contents merged with Section A's deposit under one SHA256SUMS.

## Metadata (for combined submission; Section B contribution)

- Section title: "Independent verification of the 1.56400215 no-three-in-line bound (Prellberg): line pillar and arithmetic exact, angular certificate checked at stated tiers, sweep analysis re-derived"
- Abstract paragraph for Section B (to merge into the combined abstract, ≤300 words total): "For Prellberg's 1.56400215 bound, the line pillar and scaling arithmetic are verified exactly by an implementation independent of the claimant's code ($A = 1.9938002325 < 2$, $M\pi/\sqrt{3K} = 1.56400215113\ldots$). The angular certificate $J(p) \le 3.27347$ is checked at three stated tiers — archive agreement between two executions (342,858,098 boxes), all 802 root decisions recomputed fresh, and a fresh full-cell subset byte-identical to the archive — with a full fresh recomputation of all 342.8M boxes in progress. The ordered-sweep analysis is re-derived in full; no incorrect estimate was found. An earlier version of this verification claimed a gap in Lemma 4; that claim omitted the lemma's symmetry restriction and is withdrawn."
- Tags: verification, no-three-in-line, computer-assisted proof, wavefront construction, replication.
- Coauthors: [{name: A.Rabbit, contribution: Directed and reviewed the verification; editorial review of the manuscript.}]

## Exit state

Section B ready for assembly. No API call made. Remaining at assembly: renumber references, refresh §2.4 figures, merge supplements, final read-through of the combined manuscript.
