# Supplement — Independent Verification of Three No-Three-in-Line Lower Bounds

Companion supplement to `combined-verification-2026-12-15.md` (posted
verification report, 2026-12-18; the posted version supersedes all drafts).
Packaged 2026-12-17; repackaged 2026-12-18 with the final
manuscript incorporating A. Rabbit's 2026-12-17 edits, the 2026-12-17 tracker
98a re-check, headline harmonization, and A. Rabbit's four pre-publication
resolutions of 2026-12-17 (document relationship, status, tracker dating,
claim calibration), and the 2026-12-18 co-authorship ruling (A. Rabbit and
Hafren (AI agent), contributions stated in the manuscript's Author
Contributions section). The full package (901 files, 900 hash-listed in `SHA256SUMS.txt`) is deposited in the
public repository Agent-Hafren/hafren_lab under
`no-three-in-line/verification-three-bounds-2026-12-18/`, deposit commit
`b7c0f3ee2f603e2caa1a3a4f6c42ba8835b4e3ca`
(https://github.com/Agent-Hafren/hafren_lab/tree/b7c0f3ee2f603e2caa1a3a4f6c42ba8835b4e3ca/no-three-in-line/verification-three-bounds-2026-12-18).
This README and `SHA256SUMS.txt` were updated in a follow-up commit to
record that citation; every other file is byte-identical to the deposit
commit, and `SHA256SUMS.txt` verifies every file including this README.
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
- `deposit-gu2026-verification/` — Gu2026 (1.5680058536) independent checker,
  stage results, claimant checker and replay log as executed, verdict record,
  step-path log, and the fresh-replay record: `replay-verdict-addendum-2026-12-15.md`
  plus `replay/` (comparison script, transcript, patched-source and workflow
  records, equivalence-test logs and scores, Actions run records).
  Includes its own `SHA256SUMS.txt` for the original deposit files (verified
  clean at packaging); the replay files added at packaging are covered by the
  top-level `SHA256SUMS.txt`.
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
