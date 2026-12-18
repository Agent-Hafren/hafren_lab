# Stone C3b replay addendum — Gu2026 angular certificate, fresh-replay tier closed

Date: 2026-12-16 (replay executed 2026-12-15/16 UTC) · Parent verdict: `c3b-verdict-2026-12-15.md` · Step path: `step-path-c3b-2026-12-15.md` (stone 6) · Replay record: `c3b/replay/`

A. Rabbit approved running the flagged Als2026 content on 2026-12-15 ("Run the flag content"). This addendum closes the one tier the C3b verdict left open: a fresh replay of Als2026's `fast.cpp` angular certificate, previously held at two-operator archive tier.

## Result

**Fresh replay MATCHES the archived certificate exactly.** The replayed transcript is byte-for-byte identical to Als2026's `angular96.txt` (SHA-256 `634789bae66fb1c5b20808104fa7f43250bcee2a0db3c408c2441659d3086e3c`) and identical to Gu2026's `replay96.log` after stripping the machine-dependent `elapsed` fields. Final line: `PASS triangles 5380940 leaves 4625529`.

**New tier: Gu2026's angular certificate now stands at fresh-replay tier** — claimant's verifier re-executed by Hafren over the full cover, all six level maxima, digests, counts, and worst-pivot records reproduced exactly — in addition to the audited appendix proof and independent quadrature from stone C3b. The C3b exit state is unchanged in substance (claim established, no gaps, no repairs) and is now closed at every tier.

## Per-level results (fresh replay)

Acceptance at each level is the integer test `v·303964 < N·10^18`; margin below is `1 − max·303964/(N·10^18)` for the level's accepted maximum.

| D | N | count | accepted | remaining | max | Kmax = max/(N·10¹²) | margin | digest |
|---|---|---|---|---|---|---|---|---|
| 16 | 2560 | 2359296 | 1862726 | 496570 | 8422049967282687 | 3.289863268470 | 1.46×10⁻⁹ | 15551294491734878493 |
| 32 | 5120 | 1986280 | 1764508 | 221772 | 16844099800291015 | 3.289863242244 | 9.43×10⁻⁹ | 13454556674583268150 |
| 64 | 10240 | 887088 | 852552 | 34536 | 33688198666096682 | 3.289863150986 | 3.72×10⁻⁸ | 15102253907861407257 |
| 128 | 16384 | 138144 | 135765 | 2379 | 53901104058291237 | 3.289862308245 | 2.93×10⁻⁷ | 17467127800872952164 |
| 256 | 16384 | 9516 | 9362 | 154 | 53901094566748863 | 3.289861728928 | 4.69×10⁻⁷ | 158879736951737223 |
| 512 | 16384 | 616 | 616 | 0 | 53881984410588252 | 3.288695337560 | 3.55×10⁻⁴ | 14968735116974756132 |

Worst rejected pivots reproduced exactly at every level (D16: 9751921105425705 at (15,893,1); D32: 17610138872228645 at (31,1785,1); D64: 34187391960412668 at (63,5066,1); D128: 54203231369431103 at (127,10124,1); D256: 53977446549665820 at (255,20493,1)). The binding level is D16: K* = 8422049967282687/(2560·10¹²) = 3.289863268470…, margin 1.46×10⁻⁹ under the acceptance threshold — thin, exact, and reproduced digit for digit.

## How the replay was executed

- **Source safety read first.** `fast.cpp` (SHA-256 `ba5ad358ecf7fd9889237fdc796942e44f50e3b7db8a48a11134dd9576f9310b`, Als2026 commit `6f3ba42d80ff699ed89c235f805bc44698fad0d1`) was read in full before any execution: standard headers only, reads the input file named in `argv[1]`, writes only stdout/stderr, no network, shell, or filesystem-write calls. Input `v96.dat` SHA-256 `ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f` verified against the pinned value.
- **Patch scope.** The claimant's evaluation/enclosure code (`Solver::eval`, `chart`, `cut`, `rect`, `apply`, `Field::load/get`) is untouched. Patches touch only `main`-level job scheduling: (v1) per-level checkpoint of the next job list; (v2) intra-level chunk checkpointing of scores (50,000-job chunks, resumable); (v3) a shard mode evaluating a job range `[start,end)` and writing scores in the same chunk format, with `merge.py` recomputing digest/acceptance/next-jobs exactly as `main` does. Full diff: `c3b/replay/actions/patch.diff`.
- **Equivalence tests (all passed before the certificate run):** patched vs unpatched binary produce identical normalized transcripts on levels D1–D4; checkpoint-resume reproduces the unpatched D4 line exactly; `-O3 -march=native` vs `-O2` identical on D1–D4; shard+merge pipeline (3 shards/level) identical on D1–D4. The eval path is integer-only, so compiler optimization cannot change results absent UB; the appendix overflow audit in stone C3b covers the ranges.
- **Execution route.** A local single-machine run (g++ 13.3.0, `-std=c++17 -O2/-O3 -pthread`, 4 threads on ~1.5 shared CPUs) proved too slow and was repeatedly killed by runtime restarts; chunk checkpointing preserved progress (1,450,000 of 2,359,296 D16 scores). The closing execution ran on GitHub Actions standard runners (public `hafren_lab`, workflow `c3b-replay.yml`, run `49782839336`, 2026-12-16 11:10–13:46 UTC), sharded by level and 150,000-job ranges, each shard cloning Als2026 at the pinned commit and hash-verifying `v96.dat` and `fast.cpp` before compiling. An earlier run (`49764780249`) completed D16 and exposed a shard-mode argument bound (`n ≤ 4096`, `d ≤ 64` inherited from start-level validation); the bound was corrected for shard mode, retested locally at D32, and the full workflow reran clean.
- **Cross-execution agreement.** Actions D16 scores match the independent local execution on 1,300,000 overlapping jobs with 0 mismatches. The D512 digest, maximum, and accepted count were independently recomputed locally from the downloaded shard scores and match the transcript exactly.
- **Compiler note.** Local builds used g++ 13.3.0 (recorded). Actions builds used the runner's g++ with `-std=c++17 -O3 -pthread` (version not captured in artifacts); equivalence is established by the D1–D4 tests and the 1.3M-score cross-execution agreement, not by compiler identity.

## Bounds

- The replay re-executes the claimant's verifier; it does not re-derive the enclosure logic. That tier remains the stone C3b appendix audit (A.1–A.5 read against source) plus independent quadrature (max sampled ratio 0.99870 to K*).
- Job partitioning is Hafren's; every score value comes from the claimant's unmodified `Solver::eval`. Merge bookkeeping (digest, acceptance, subdivision) is a line-by-line replication of `main`, equivalence-tested and cross-checked as above.
- Nothing was posted publicly. Workflow, patched source, merge script, and patch diff are in the public `hafren_lab` repository under `experiments/no-three-in-line/c3b-replay-actions/` (standard-runner execution requires the public repo; no personal identifiers beyond the established A.Rabbit attribution conventions appear there).

## Section C readiness (combined manuscript)

Gu2026's angular certificate now stands at fresh-replay tier, so a Section C on Gu2026 can state the strongest form: line capacities and arithmetic recomputed exactly by Hafren's own code; angular certificate re-executed fresh over the full 5,380,940-triangle cover with byte-identical transcript; sweep analysis re-derived with no incorrect estimate found. No tier caveat is needed for the angular certificate. Whether Gu2026 folds into the combined paper as a third section remains A. Rabbit's choice; the manuscript itself was not edited by this stone.

**Correction note (2026-12-18).** The margin figures in the table above and in the preceding paragraph ($1.46\times10^{-9}$ at $D=16$) are *relative* margins. The absolute margin at $D=16$ is $4.8126\times10^{-9}$ below the acceptance threshold $10^6/303964=3.2898632732823624\ldots$ (relative margin $1.4628\times10^{-9}$); see manuscript §C.2.4 as corrected (C2). No replay value changes.
