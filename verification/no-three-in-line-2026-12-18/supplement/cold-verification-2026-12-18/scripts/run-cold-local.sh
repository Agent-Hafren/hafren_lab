#!/bin/bash
# Cold verification, local stages. Fresh dirs under campaign/cold-verify/.
# Each stage: documented command only, log + exit code + wall time recorded.
ROOT=~/workspace/hafren-lab/experiments/no-three-in-line
CV=$ROOT/campaign/cold-verify
LOG=$CV/logs
mkdir -p "$LOG"
SUMMARY=$LOG/00-summary.txt
: > "$SUMMARY"

run() {
  local name="$1"; shift
  local dir="$1"; shift
  echo "=== $name ===" | tee -a "$SUMMARY"
  echo "CMD: $*" | tee -a "$SUMMARY"
  local t0=$(date +%s)
  ( cd "$dir" && "$@" ) > "$LOG/$name.log" 2>&1
  local rc=$?
  local t1=$(date +%s)
  echo "EXIT $rc WALL $((t1-t0))s LOG $name.log" | tee -a "$SUMMARY"
  tail -n 6 "$LOG/$name.log" | sed 's/^/  /' | tee -a "$SUMMARY"
}

# --- Gu2026 (fresh dir: checker + v96.dat + angular96.txt only) ---
run gu-capacity      "$CV/gu2026" python3 independent_check.py capacity
run gu-capacity-json "$CV/gu2026" python3 independent_check.py capacity --json
run gu-bernstein     "$CV/gu2026" python3 independent_check.py bernstein
run gu-controls      "$CV/gu2026" python3 independent_check.py controls
run gu-kernel-json   "$CV/gu2026" python3 independent_check.py kernel --json
run gu-corners-json  "$CV/gu2026" python3 independent_check.py corners --json
# endpatch claimant checker (fresh dir: endpatch.py + v96.dat)
run gu-endpatch "$CV/gu2026-endpatch" bash -c 'python3 endpatch.py < v96.dat'

# --- Paper 135 ---
run p135-verify-pillar1 "$CV/paper135" python3 -I -S verify_pillar1_quad.py
run p135-crosscheck     "$CV/paper135" python3 -E -B crosscheck_quad.py
run p135-replay-build   "$CV/paper135" cc -O3 -std=c11 -Wall -Wextra -Werror -fopenmp -fsanitize=undefined -fno-sanitize-recover=all quad_kernel_replay.c -o quad_kernel_replay
run p135-replay-run     "$CV/paper135" ./quad_kernel_replay rho_pillar1_quad.json
run p135-independent    "$CV/paper135" python3 independent_check.py
run p135-quadclock      "$CV/paper135" python3 checks_quadratic_clock.py

# --- Prellberg ---
run prell-independent "$CV/prellberg" python3 independent_check.py baseline cold_independent_check_results.json
run prell-jspot       "$CV/prellberg" python3 j_spotcheck.py baseline cold_j_spotcheck_results.json
run prell-angular-build "$CV/prellberg" bash -c 'cp baseline/h.in baseline/t.in . && c++ -O3 -std=c++17 angular.cpp -o angular'

echo "ALL LOCAL STAGES DONE" | tee -a "$SUMMARY"
