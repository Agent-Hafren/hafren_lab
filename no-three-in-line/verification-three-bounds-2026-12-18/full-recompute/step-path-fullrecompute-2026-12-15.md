# Full fresh angular recomputation — step path

Started 2026-12-15. A.Rabbit directed that the full fresh recomputation of Prellberg's angular certificate (342,858,098 boxes) is not held for good; run it. This closes the last computational tier left open by stone 3 (archive + fresh roots + 29 fresh full cells).

## Stone FR.1 — inputs re-verified
- Action: repo at commit 924e1ab610bad0c7973f0f15dccd039c875fef42; `sha256sum -c SHA256SUMS` passes on every file. Runner additionally hashes h.in, t.in, angular.cpp against check.py's pinned digests before building.
- Observed: all OK. Archive cell table extracted from Kirschenman's ZIP (98a-15640-03a28c005c596dc5.zip): 802 cells, total 342,858,098 boxes / 257,143,774 leaves, matching the stone 3 archive tier exactly.
- Gate state: held.

## Stone FR.2 — runner built
- `campaign/full-recompute/runner.py`: compiles angular.cpp once (c++ -O3 -std=c++17, assertions on), enumerates the 802 cells in ascending archived-box order, runs the verifier per whole cell (cwd=baseline, as check.py's run_tile does), compares fresh stdout byte-for-byte (after strip) against the archived record, writes per-cell JSON atomically (temp + rename) under `results/`, appends to `ledger.jsonl`. Restarts skip cells with a result file. A lock file prevents double-runs; a stale lock (dead pid) is ignored. Mismatches are recorded in the result JSON and flagged `*** MISMATCH ***` in the log; the sweep continues.
- Single worker by design: the VM is shared (~1.5 cores) with other campaign work. No parallelization.
- Gate state: held.

## Stone FR.3 — sanity check against stone 3 records
- Offline: runner's archive table reproduces stone 3's fresh-sample archive_stdout exactly for all 4 stratified cells.
- Live: runner re-ran 3 cells fresh — [0,1048576] (1 box, depth 0), [327680,1048576] (20,729 boxes, 37.8s), [0,1966080] (22,193 boxes, 40.3s) — all MATCH, ~550 boxes/s on the non-trivial cells.
- Gate state: held. Runner comparison logic validated against known-good records before the full sweep.

## Stone FR.4 — full sweep launched
- Launched detached: `nohup python3 runner.py >> runner.log 2>&1 &` (pid 3547 at launch, 2026-12-15T20:40Z). Verified running: 130/802 cells complete within ~2 minutes of launch (ascending order front-loads small cells), 0 mismatches.
- Measured rate at launch check: 843 boxes/s over the first 184s of verifier wall time (small-cell biased); ~550 boxes/s on 20k-box cells. Projected total: 342.8M boxes at 550–840 boxes/s is roughly 4.7–7.2 days of single-worker wall time. Estimate basis: measured throughput only; rate will move with shared-CPU contention from parallel campaign work (C2a/C2b).
- Check progress: `python3 ~/workspace/hafren-lab/experiments/no-three-in-line/campaign/full-recompute/progress.py`
- Relaunch after any interruption (VM replacement kills the process; checkpoints persist): `cd ~/workspace/hafren-lab/experiments/no-three-in-line/campaign/full-recompute && nohup python3 runner.py >> runner.log 2>&1 &` — completed cells are skipped.
- Gate state: running; exit state pending sweep completion (802/802 with match/mismatch tally).

## Stone FR.5 — moved to free GitHub Actions runners (2026-12-15)
- A.Rabbit directed use of free options. hafren_lab confirmed public (Actions standard runners free/unlimited on public repos). Local runner continues; results merge by cell with dedupe.
- Design: `experiments/no-three-in-line/full-recompute-actions/shard.py` + `.github/workflows/full-recompute.yml` in Agent-Hafren/hafren_lab. 64 shards balanced by archived box counts (greedy LPT; loads 5.23M–10.70M boxes, the max being one indivisible 10.7M-box cell), 4 workers per standard ubuntu-latest runner, timeout 350 min, per-shard artifact upload. Each shard clones Prellberg at pinned commit 924e1ab, verifies SHA256SUMS and pinned digests, builds angular.cpp, compares fresh stdout byte-for-byte against archive_cells.json, writes local-format per-cell JSONs. Smoke-tested end-to-end locally before dispatch (2 cells MATCH).
- Run: https://github.com/Agent-Hafren/hafren_lab/actions/runs/49649867155 (dispatched 2026-12-15T21:18Z). Observed concurrency 5–6 jobs (account limit below the documented 20). First completions: shard 13 (24 cells, 5,231,220 boxes, 0 mismatches, wall 6776s), shard 21 (11 cells, 5,241,339 boxes, 0 mismatches, 7263s), shard 24 (11 cells, 5,263,455 boxes, 0 mismatches, 7279s). Per-job aggregate ≈720 boxes/s; steady-state projection ≈21h for the remaining boxes at 6 concurrent jobs (measured-rate estimate).
- Merge: `campaign/full-recompute/merge_actions.py` downloads artifacts and merges by tile into results/ (identical MATCH dedupes; conflicts reported, never overwritten). Cron `fullrecompute-actions-merge` (30 min) merges incrementally, logs to actions-merge-log.md, reports only on mismatch/conflict/completion. At first merge: 211/802 cells, 18.46M/342.86M boxes (5.38%), 0 mismatches.
- Giant cells: 6 cells exceed 4M boxes (largest 10,702,637); at measured runner rates the largest would exceed the 350-min job limit. `giant_runner.py` (launched 2026-12-15T23:14Z) covers cells >4M boxes locally in descending order, writing the same results format; Actions shards containing them salvage their other cells via artifact upload on timeout, and merge dedupes. Local main runner (ascending order) also continues; it was relaunched after a service restart killed pid 3547 (checkpoints intact).
- Gate state: running; exit state pending 802/802 with match/mismatch tally across Actions + local sources.

## Bounds
This recomputation re-executes the claimant's verifier (angular.cpp) fresh on every cell and compares against Kirschenman's archived records. It closes the "fresh full-cell" tier for all 802 cells. It does not independently re-derive the enclosure logic; that rests on the stone 3 structure audit plus the independent J quadrature. A mismatch on any cell would be a finding against the archive tier and is recorded as such.

## Stone FR.6 — full sweep complete (2026-12-17)
- Action: final Actions merges run (`merge_actions.py 49649867155`, then `merge_actions.py 49991989079`, then `progress.py`); both workflow runs checked with `gh_agent.py run-jobs`. The last missing cell arrived from the giant-cells run: giant-1-25, tile [65536, 1638400, 65536], cell [1, 25], 10,702,637 boxes, wall 17738.4s, finished 2026-12-17T11:22:27Z.
- Observed: 802/802 cells; boxes 342,858,098/342,858,098 (100.00%); mismatches 0. Every result has match=true with fresh stdout byte-identical to the archived record (independent recheck: 0 cells with match=false, box-count mismatch, or stdout mismatch). Verifier wall time summed across per-cell records: 955071s; progress.py measured rate 359 boxes/s. Result timestamps span 2026-12-15T20:39:06Z to 2026-12-17T11:22:27Z.
- Sources: GitHub Actions 615 cells (612 from run 49649867155 shards, 318,944,116 boxes, wall 902432.9s; 3 from run 49991989079 giants, 20,501,371 boxes, wall 39617.5s; Actions total 339,445,487 boxes) and local main runner 187 cells (3,412,611 boxes, wall 13020.3s). No final cell came from the local giant runner; all three giant cells are GitHub Actions results, as directed.
- Run states at completion: run 49649867155 — 64 jobs completed, 61 success, 3 cancelled (shards 0, 2, 4; their completed cells were salvaged via artifacts, nothing re-dispatched). Run 49991989079 — 3 jobs completed, all success. No merge conflicts.
- Cleanup: no local runner processes were running at the completion check (runner.lock pid 14349 dead; no runner.py/giant_runner.py/angular processes in ps). The merge job disables itself on completion; the watchdog disable is recorded in the completion report.
- Gate state: closed. Exit state reached: 802/802 with 0 mismatches across Actions + local sources. The "fresh full-cell" tier is complete for all 802 cells; the Bounds above still apply (verifier re-execution, not independent re-derivation of the enclosure logic).
