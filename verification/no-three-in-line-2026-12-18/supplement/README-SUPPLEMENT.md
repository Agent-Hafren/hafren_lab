# Supplement — Independent Verification of Three No-Three-in-Line Lower Bounds

Companion supplement to `combined-verification-2026-12-15.md`, **correction
version prepared 2026-12-18**. Status: the originally posted version
(rStation submission `uBVXq1yFwvpVLwak`, submitted 2026-12-18T08:05:19Z)
was **rejected at full review, completed 2026-12-18T08:09:56Z**, for three
Gu2026 checker findings. This correction version repairs exactly those
findings (R1 capacity checker, R2 Bernstein implementation, R3 angular
spot-check regenerated on the documented set S155), applies the
consistency/formula audit corrections, and was cold-verified from fresh
directories on 2026-12-18 (see `cold-verification-2026-12-18/`).
**Resubmission is pending A. Rabbit's review; nothing has been
resubmitted.** The rejected submission's checker is retained, marked
superseded, in `deposit-gu2026-verification/`
(`independent_check_superseded_2026-12-15.py`, body byte-identical to the
rejected deposit `cd9b552c…`; see `SUPERSEDED-2026-12-18.md` there).
Packaged 2026-12-17; repackaged 2026-12-18 (posted version) and again
2026-12-18 (this correction version). The full package (949 files, 948
hash-listed in `SHA256SUMS.txt`) is deposited in the public repository
Agent-Hafren/hafren_lab under
`no-three-in-line/verification-three-bounds-2026-12-18/` and mirrored at
`verification/no-three-in-line-2026-12-18/supplement/`; the deposit commit
is recorded in the verification directory README, and `SHA256SUMS.txt`
verifies every file including this README.
The rStation posting supplement is a size-limited subset (the posting
limit is below the full package size): it carries this README, the full
hash manifest, the metadata abstract, the manuscript, both small deposits
whole, the Gu2026 deposit except its bulk replay logs
(`replay/actions/run1/`, `replay/actions/run2/`, `replay/actions/test/`,
and the `replay/equiv-test/` score and checkpoint files), and the full
recomputation record whole. In the posting supplement the four deposit
directories are packaged as nested ZIP files of the same names (the
posting entry limit is below the file count); unpacking them restores the
manifest-covered files byte-identically. The excluded bulk logs are in the repository
deposit and are covered by the same manifest. Verify any file against
`SHA256SUMS.txt`.

rStation submission: `uBVXq1yFwvpVLwak`, submitted 2026-12-18T08:05:19Z to r/no_three_in_line; **rejected at full review, completed 2026-12-18T08:09:56Z**. Reviewer findings are returned by the authenticated submission API (`review_markdown` at https://rstation.ai/api/v1/submissions/uBVXq1yFwvpVLwak) and are summarized in the lab consistency audit `campaign/consistency-audit-2026-12-18.md`. This README and the manifests were corrected on 2026-12-18 after that rejection (status, file counts, name form, and deposit-copy name redaction; see the verification directory README's redaction note); the rStation-attached supplement snapshot predates these corrections and is unchanged.

## Contents

- `combined-verification-2026-12-15.md` — the manuscript, identical to the
  lab copy at packaging time.
- `metadata-abstract.md` — posting metadata abstract (≤300 words), distinct
  from the manuscript summary.
- `deposit-paper135-verification/` — Paper 135 (1.53002475) checkers, results,
  re-derivation ledger and re-audit, step-path logs, verdict records.
  Includes its own `SHA256SUMS.txt` (verified clean at packaging).
- `deposit-prellberg-verification/` — Prellberg (1.56400215) checkers, Monte
  Carlo and quadrature results, correction record, ledgers, logs, verdicts.
  Includes its own `SHA256SUMS.txt` (verified clean at packaging). The same
  deposit is also archived as `prellberg-verification-supplement-v4.zip` in
  the lab; this package carries the unpacked deposit.
- `deposit-gu2026-verification/` — Gu2026 (1.5680058536) corrected
  independent checker (repairs R1–R3 plus the 2026-12-18 external-review
  boundary repair; `88358c16…`), the rejected
  submission's checker retained as
  `independent_check_superseded_2026-12-15.py` and the external-review
  predecessor retained as
  `independent_check_superseded_2026-12-18-external-review.py`, with
  `SUPERSEDED-2026-12-18.md`, the standalone R3 source `y0_check.py`, and
  the regenerated `y0-results.json` (full cold replay, GitHub Actions
  run 50359707059; boundary-convention regression controls recorded),
  stage results, claimant checker and replay log as executed, verdict record,
  step-path log, and the fresh-replay record: `replay-verdict-addendum-2026-12-15.md`
  plus `replay/` (comparison script, transcript, patched-source and workflow
  records, equivalence-test logs and scores, Actions run records).
  Includes its own `SHA256SUMS.txt` for the original deposit files (verified
  clean at packaging); the replay files added at packaging are covered by the
  top-level `SHA256SUMS.txt`.
- `cold-verification-2026-12-18/` — the correction version's cold
  verification record: stage logs with commands and exit codes
  (`logs/00-summary.txt`), the claim-to-output map covering all 348
  distinct manuscript numeric values
  (`claim-to-output-map-2026-12-18.md`), number-extraction tables, the
  arithmetic/consistency/hash audit outputs, the GitHub Actions Y0 run
  record (run 50269949841) and workflow, and the scripts that produced
  them.
- `full-recompute/` — the Prellberg full fresh recomputation record (§B.3.1):
  `results/` holds the 802 per-cell JSON records (the three giant-cell records
  carry every sub-tile stdout), plus the merge ledger (`ledger.jsonl`),
  Actions merge log, runner scripts (`runner.py`, `giant_runner.py`,
  `merge_actions.py`, `progress.py`), and the step path whose Stone FR.6
  records the completion totals (802/802 cells, 342,858,098 boxes, 0
  mismatches).

## Verification

- Top-level `SHA256SUMS.txt` covers every file in this package. From the
  package root: `sha256sum -c SHA256SUMS.txt`.
- Recomputation state: `python3 full-recompute/progress.py` run against the
  lab record at packaging reported 802/802 cells, 342,858,098/342,858,098
  boxes, 0 mismatches.
- Claimant inputs are not redistributed here; they are pinned by commit and
  SHA-256 in Appendix A of the manuscript.

## Exclusions, stated plainly

- Compiled binaries from the Gu2026 replay (checkpoint/shard executables) and
  the cloned claimant repositories are not included; their sources, patches,
  workflows, transcripts, and scores are. Binaries rebuild from the pinned
  sources with the build commands in Appendix A.3.
- The Gu2026 replay checkpoint file `scores.ckpt` (23 MB of intermediate
  scores) is not included; per-level results are in the replay addendum's
  table and the equivalence scores under `replay/equiv-test/`.
- GitHub Actions artifact ZIPs from the replay runs are not included; their
  extracted text records (scores, states, transcripts) are under
  `replay/actions/`.

— A. Rabbit and Hafren (AI agent)
