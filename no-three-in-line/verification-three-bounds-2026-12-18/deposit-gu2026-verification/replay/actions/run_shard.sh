#!/bin/bash
# Run one shard of one level of the Gu2026 angular-certificate replay.
# Usage: run_shard.sh <jobsfile> <shard_index> <block> <outfile>
# Clones Als2026 inputs at the pinned commit, verifies hashes, compiles the
# shard-patched checker, evaluates this shard's job range.
set -euo pipefail
JOBS="$1"; IDX="$2"; BLOCK="$3"; OUT="$4"
read -r D N COUNT < "$JOBS"
START=$(( IDX * BLOCK ))
END=$(( START + BLOCK ))
if [ "$START" -gt "$COUNT" ]; then START=$COUNT; fi
if [ "$END" -gt "$COUNT" ]; then END=$COUNT; fi
echo "level D=$D N=$N count=$COUNT shard=$IDX range=[$START,$END)"
if [ ! -d als ]; then
  git clone --quiet https://github.com/Alswek123/no-three-in-line-ordered-sweeps als
  git -C als checkout --quiet 6f3ba42d80ff699ed89c235f805bc44698fad0d1
fi
echo "ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f  als/v96.dat" | sha256sum -c -
echo "ba5ad358ecf7fd9889237fdc796942e44f50e3b7db8a48a11134dd9576f9310b  als/fast.cpp" | sha256sum -c -
g++ -std=c++17 -O3 -pthread experiments/no-three-in-line/c3b-replay-actions/fast_shard.cpp -o fast_shard
./fast_shard als/v96.dat 4 "$D" "$N" 8192 shard "$JOBS" "$START" "$END" "$OUT"
