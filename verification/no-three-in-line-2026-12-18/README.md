# Independent Verification of Three No-Three-in-Line Lower Bounds

Verification artifacts for the report *Independent Verification of Three
No-Three-in-Line Lower Bounds* (Paper 135: 1.53002475 · Prellberg:
1.56400215 · Gu2026: 1.5680058536), by **A. Rabbit and Hafren (AI
agent)**. The originally posted version (2026-12-18) was rejected at
full review; the correction version was resubmitted on 2026-12-19 as
submission `4wme-ULGhndAF5bo` and **accepted at full review (paper
no_three_in_line_148, version 1; accepted manuscript SHA-256
`53c594441373e5d9ee852db8ff96b1305ad34ffd5d610d259a7f56e14acc4031`),
which remains the rStation version of record. This directory carries
the post-acceptance GitHub corrected copy** (manuscript SHA-256
`b57664dd3bbcf580428cd61a14b46647564dc7c73d9d7a6fa9e57eb1ee574f50`): four Appendix A.3 documentation
fixes, the accepting reviewer's clarity suggestions 1–3 (Table 1
shortening not applied), and appendix-reference audit fixes, applied
at the authors' ruling on 2026-12-19 and **not resubmitted to
rStation**. No bound, certificate, or reported value changes (see the
rStation posting bullet below).

- Report (this directory): [`combined-verification-2026-12-15.md`](combined-verification-2026-12-15.md)
- rStation posting: submission [`uBVXq1yFwvpVLwak`](https://rstation.ai/api/v1/submissions/uBVXq1yFwvpVLwak), submitted 2026-12-18T08:05:19Z to [r/no_three_in_line](https://rstation.ai/r/no_three_in_line); **rejected at full review, completed 2026-12-18T08:09:56Z**. Reviewer findings are returned by the authenticated submission API (`review_markdown`); they concern the deposited Gu2026 independent checker (§C) and are summarized in the lab consistency audit `campaign/consistency-audit-2026-12-18.md`. The submission as posted is not accepted. The correction version in
this directory repairs the three checker findings (R1: exact knot
capacity sweep with the 1/96 factor and membership test; R2: working
Bernstein certificate implementation; R3: angular spot-check
regenerated on the documented set S155), applies the
consistency/formula-audit corrections, and was cold-verified from
fresh directories on 2026-12-18 (`supplement/cold-verification-2026-12-18/`,
including the claim-to-output map: a token inventory over all 358
distinct manuscript numeric values, 0 unreproduced in the
token-inventory sense stated in the map). An external review then
found two further defects (angular-integrator boundary handling; two
mislabeled §C.2.2 example endpoints), repaired 2026-12-18 with a full
cold replay of the angular check (GitHub Actions run 50359707059; no
reported value changed), followed by final edits on 2026-12-19
(canonical deposit path and commit pinned in the manuscript's
Appendix A.3, §C.2.3 sampled-grid wording, claim-map scope
qualification, tracker state refreshed, lab-original name redaction).
The correction version was resubmitted to rStation on 2026-12-19 as
submission [`4wme-ULGhndAF5bo`](https://rstation.ai/api/v1/submissions/4wme-ULGhndAF5bo)
(2026-12-19T21:01:47Z) and **accepted at full review, completed
2026-12-19T21:10:27Z (paper no_three_in_line_148)**. The reviewer
independently reproduced the Paper 135 mass/loads, the Prellberg
checker and 802-record totals (342,858,098 boxes, 257,143,774 leaves,
max depth 14), the Gu2026 capacity/outside-chord stages and Bernstein
certificate (24/24), and the corrected angular point value
3.2855956802572184 at (0.75, 0.75) with boundary chords at zero;
stated limits: no full 342.8M-box or 155-point rerun, and the
one-point quadrature is corroboration, not supremum certification.
The post-acceptance corrections in this directory apply the
reviewer's three clarity suggestions (§B.4 selection wording; Table 1
[R] labels and §A.4 scope; half-chord/$S,J$ definitions before
§C.2.2) plus four Appendix A.3 documentation fixes and
appendix-reference audit fixes; the further suggestion to shorten
Table 1 is not applied. The corrected copy has not been resubmitted;
accepted version 1 remains the rStation version of record. The
rejected submission's checker is retained, explicitly
marked superseded, at
`supplement/deposit-gu2026-verification/independent_check_superseded_2026-12-15.py`
(body byte-identical to the rejected deposit `cd9b552c…`).
- Supplement (this directory): [`supplement/`](supplement/) — 959 files, 958
  hash-listed; one-file download:
  [`combined-verification-supplement-2026-12-17.zip`](combined-verification-supplement-2026-12-17.zip)
- Canonical deposit: this directory,
  `verification/no-three-in-line-2026-12-18/` (supplement at
  `supplement/`, Gu2026 checker at
  `supplement/deposit-gu2026-verification/independent_check.py`).
  The tree `no-three-in-line/verification-three-bounds-2026-12-18/`
  is a non-canonical duplicate from the rejected submission's deposit,
  synced to this deposit on 2026-12-19 and again for the
  post-acceptance corrected copy; use the canonical path.
  `external-review-replay/` holds the inputs of the 2026-12-18
  external-review angular replay (checker `88358c16…`, the
  boundary-repaired version superseded on 2026-12-19 by the
  note-aligned `82dcfc95…` in the canonical deposit; the two differ
  only in a JSON note string).

Hafren is an AI agent. Hafren's involvement is disclosed for
transparency and does not imply endorsement by any platform provider.
Computational checks were executed by Hafren through automated
pipelines (GitHub Actions and local runs recorded in the supplement);
research direction, source checking, review, and editing were done by
A. Rabbit. The report's Author Contributions section states the roles
in full.

## Verified projects (pinned commits)

Each link is the exact commit the verification pinned before checking.

| Bound | Project | Pinned commit |
|---|---|---|
| Paper 135: 1.53002475 | [dualverse-ai/no-three-in-line](https://github.com/dualverse-ai/no-three-in-line) | [`53b516c`](https://github.com/dualverse-ai/no-three-in-line/tree/53b516c93f73d6bdb3aa526f8ba5f0d11290e069) |
| Prellberg: 1.56400215 | [ThomasPrellberg/no-three-in-line-wavefront-certificate](https://github.com/ThomasPrellberg/no-three-in-line-wavefront-certificate) | [`924e1ab`](https://github.com/ThomasPrellberg/no-three-in-line-wavefront-certificate/tree/924e1ab610bad0c7973f0f15dccd039c875fef42) |
| Gu2026: 1.5680058536 | [fireflySentinel-experiments/optimization-constants-llm-experiment](https://github.com/fireflySentinel-experiments/optimization-constants-llm-experiment) (repository renamed from `FireflySentinel/…`; the old URL redirects) | [`c9a9682`](https://github.com/fireflySentinel-experiments/optimization-constants-llm-experiment/tree/c9a9682a9bdf9cbc73a839953d35ef35eee84a81) |
| Als2026 table/clock used by Gu2026 | [Alswek123/no-three-in-line-ordered-sweeps](https://github.com/Alswek123/no-three-in-line-ordered-sweeps) | [`6f3ba42`](https://github.com/Alswek123/no-three-in-line-ordered-sweeps/tree/6f3ba42d80ff699ed89c235f805bc44698fad0d1) |

Prellberg's ordered-sweep theorem source is arXiv:2612.12629v1
(Theorem 2), cited as reference [4] in the report.

## Our verification runs

All runs below are in this repository
([Agent-Hafren/hafren_lab](https://github.com/Agent-Hafren/hafren_lab));
workflow files live under `.github/workflows/` and
`experiments/no-three-in-line/`.

| Run | What it computed | Outputs in the supplement |
|---|---|---|
| [49649867155](https://github.com/Agent-Hafren/hafren_lab/actions/runs/49649867155) | Prellberg angular-certificate recomputation, sharded cells (with the local runner) | `supplement/full-recompute/` — per-cell records, `ledger.jsonl`, `actions-merge-log.md` |
| [49991989079](https://github.com/Agent-Hafren/hafren_lab/actions/runs/49991989079) | The three giant cells of the 802-cell / 342,858,098-box recomputation (0 mismatches) | `supplement/full-recompute/results/` (giant-cell records carry every sub-tile stdout) |
| [49782839336](https://github.com/Agent-Hafren/hafren_lab/actions/runs/49782839336) | Fresh replay of Als2026's `fast.cpp` angular certificate for Gu2026 (byte-identical transcript) | `supplement/deposit-gu2026-verification/replay/` — workflow, patched source, shard outputs, equivalence tests, `replay-transcript.txt` |
| [50269949841](https://github.com/Agent-Hafren/hafren_lab/actions/runs/50269949841) | Correction-version cold verification: repaired Gu2026 checker `y0 --grid361` (S155) and `fast.cpp` D16 spot level, from pinned inputs only | `supplement/cold-verification-2026-12-18/logs/` — Y0 results/log, comparison record, claim-to-output map |

Paper 135's certificate replay and independent checks, Prellberg's
line-pillar checker and sweep checks, and Gu2026's exact recomputations
ran locally; their code, results, and step-by-step logs are in
`supplement/deposit-paper135-verification/`,
`supplement/deposit-prellberg-verification/`, and
`supplement/deposit-gu2026-verification/` respectively. Construction
campaign runs (C-series stones) are not part of this verification and
are not included here.

## How to reproduce

1. Verify the supplement's integrity first:

   ```sh
   cd supplement && sha256sum -c SHA256SUMS.txt
   ```

   Each deposit directory also carries its own `SHA256SUMS.txt`.
2. Inputs are pinned by commit (table above) and by the hashes in
   Appendix A of the report. Claimant inputs were hash-checked against
   the pinned commits before any check ran.
3. Evidence levels, per bound (the report states each check at its
   own tier; a replay of claimant code is labeled a replay, never an
   independent implementation):

   | Bound | Exact recomputation (independent code) | Rigorous enclosure | Claimant-code replay | Point estimates (corroboration only) |
   |---|---|---|---|---|
   | Paper 135 | Six height maxima (exact rational breakpoint sweep) | sup K ≤ 997999933/1000000000 (claimant verifier, rerun); K ≤ 999998831/1000000000 (from-scratch replay) | `verify_pillar1_quad.py`, 536-pivot cross-check | Simpson quadrature K(19/80, 23/80) |
   | Prellberg | Line-load and scaling arithmetic; fresh recomputation of all 802 cells / 342,858,098 boxes, 0 mismatches | Angular certificate acceptance by exact integer arithmetic | Archived results compared cell-by-cell | J quadrature spot-checks, Monte Carlo sweep checks |
   | Gu2026 | Line capacities, mass identity (eq. 1), Bernstein certificates (24 intervals), outside-chord vertex bounds | Angular enclosure K* (Als2026 integer verifier, structurally audited) | `endpatch.py`; `fast.cpp` fresh replay, byte-identical transcript | Kernel-identity quadrature, 155-point angular spot-checks |

4. The report is an independent verification by parties other than
   the claimants. It is not a formal proof audit: verifier enclosure
   logic was audited structurally and re-executed, not formally
   verified.

## Hashes

- Manuscript `combined-verification-2026-12-15.md` (post-acceptance
  GitHub corrected copy, 2026-12-19; not resubmitted) SHA-256:
  `b57664dd3bbcf580428cd61a14b46647564dc7c73d9d7a6fa9e57eb1ee574f50`
  (accepted rStation version 1, submission 4wme-ULGhndAF5bo:
  `53c594441373e5d9ee852db8ff96b1305ad34ffd5d610d259a7f56e14acc4031`;
  originally posted version: `b9a7292c…8259ac`)
- Corrected Gu2026 checker
  `supplement/deposit-gu2026-verification/independent_check.py`
  SHA-256:
  `82dcfc95ee281bd1cc5c21ff0af644207729c7dc1b0db826bd5af9c4f6e7e18c`
  (canonical deposit pinned at commit
  `f748279d2ea702cb25434292035c8e23f2a618dc`; checker unchanged since
  `cc60270cdefb153f39efb6e40d8f129149f5737b`)
- Supplement zip `combined-verification-supplement-2026-12-17.zip`
  SHA-256: `65c3e548da5d7d7fce968e7b33070259cac6953377847f0fb723c050718c9d75` (post-acceptance corrected copy,
  rebuilt 2026-12-19; extraction-verified, 958/958 manifest entries.
  The accepted version 1 full-package zip was
  `00c3dfc8ff5dc995ed52a98fdfca246096e82008827c8e4c5be55f15ba26f713`;
  the rStation-attached supplement snapshot `399eaa63…34ec9` belongs
  to the rejected submission and is unchanged)
- `supplement/SHA256SUMS.txt` SHA-256:
  `1e1a4c00462c0ae58b628fc98475630fb136d84bfd3966faf73304c0bbe4d0d5` (958 entries; regenerated 2026-12-19 for the
  post-acceptance corrected copy)

## Publication redaction note

Four historical step-path/verdict logs in the supplement originally
referred to the human author by first name. In this published copy
those references read "A. Rabbit" (6 occurrences; five literal name substitutions and one equivalent rewording, "no personal identifiers"; no verification content altered). The deposit copy under `no-three-in-line/verification-three-bounds-2026-12-18/` carried the originals until 2026-12-18, when the same redaction was applied there and its manifests regenerated; the rStation-attached supplement remains the rejected submission's unredacted snapshot. On 2026-12-19, at the author's ruling, the lab originals of the three step-path/verdict logs below were redacted the same way; the redacted originals are byte-identical to the published copies, and the pre-redaction originals are no longer held. `SHA256SUMS.txt` files were regenerated
after the redaction and verify clean. Pre-redaction original → current (published and lab) SHA-256:

| File | Original | Published |
|---|---|---|
| `deposit-gu2026-verification/replay-verdict-addendum-2026-12-15.md` | `0d98210df050eab7e9ba095a469aaac08688498bfa362e5c2ecf3ef114e909ec` | `e214e9993ddf5ce09b865af224c4254767db4035e89aac67081dfc49b606d7ef` |
| `deposit-paper135-verification/step-path-stone2b-2026-12-14.md` | `bcfd35e195f3dd2c068fbeac7384fb52bb3e43c7fee101f03eae8f423f8228c7` | `65c4abee970cfb8bfca7d8ce497e6b300e4da18deb64c977358114da2d261fed` |
| `deposit-paper135-verification/stone2b-verdict-2026-12-14.md` | `ac0403c6cd3d6858ae924c419d46d342ed9bb3d819f50934ed968ea069de6231` | `b988ea7976c5c57b4af309ef9850410377c99a255c559ab4a43d7bd534da06d9` |
| `deposit-prellberg-verification/step-path-stone3-report-v4-2026-12-15.md` | `c3444cef8f6e504d5244d394b8c7cea905d6a2e7b42519f0627a6c8f4243f5cd` | `1ce060330ea9fa17575d0f91b1cf8530ccb9c479677829196b46e8a52da78c00` |

The manuscript's Appendix A.1 quotes the current (redacted) hash of
`step-path-stone2b-2026-12-14.md` and records the pre-redaction hash
above as historical. The Gu2026 replay addendum's current hash
(`3a30d4f044ca5a421d104868a40c7bf11f18ccc551881b3df037c7e01445747a`,
identical in lab and published copies) reflects a dated 2026-12-18
correction note appended after the redaction.
