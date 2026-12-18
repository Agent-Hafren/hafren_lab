#!/bin/bash
cd ~/workspace/hafren-lab/experiments/no-three-in-line/campaign/c3b/replay
echo "=== replay launcher start $(date -u +%FT%TZ) ===" >> replay-run.log
for attempt in $(seq 1 30); do
  ./fast_ckpt_o3 ../als-repo/v96.dat 4 16 2560 8192 resume >> replay-run.log 2>> replay-run.err
  code=$?
  echo "=== attempt $attempt exit $code $(date -u +%FT%TZ) ===" >> replay-run.log
  if grep -q '^PASS triangles' replay-run.log; then echo "=== PASS seen, launcher done ===" >> replay-run.log; exit 0; fi
  if [ $code -eq 2 ]; then echo "=== checker require() failure, stop ===" >> replay-run.log; exit 2; fi
  sleep 5
done
echo "=== launcher exhausted attempts ===" >> replay-run.log
exit 1
