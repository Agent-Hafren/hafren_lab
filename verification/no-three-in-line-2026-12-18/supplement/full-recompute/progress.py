#!/usr/bin/env python3
"""Progress report for the full fresh angular recomputation."""
import json, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
cells = json.loads((HERE / 'archive_cells.json').read_text())
total_boxes = sum(c['boxes'] for c in cells)
results = []
for p in sorted((HERE / 'results').glob('*.json')):
    results.append(json.loads(p.read_text()))
done_boxes = sum(r['boxes'] for r in results)
wall = sum(r['wall_seconds'] for r in results)
mismatch = [r for r in results if not r['match']]
rate = done_boxes / wall if wall else 0
remaining = total_boxes - done_boxes
print(f"cells: {len(results)}/802  boxes: {done_boxes:,}/{total_boxes:,} ({100*done_boxes/total_boxes:.2f}%)")
print(f"mismatches: {len(mismatch)}")
for r in mismatch:
    print('  MISMATCH', r['tile'], 'fresh boxes', r['boxes'], 'archive boxes', r['archive_boxes'])
if rate:
    print(f"measured rate: {rate:.0f} boxes/s over {wall:.0f}s of verifier wall time")
    print(f"projected remaining: {remaining/rate/3600:.1f} hours ({remaining/rate/86400:.2f} days) at that rate")
lock = HERE / 'runner.lock'
if lock.exists():
    pid = lock.read_text().strip()
    alive = os.path.exists(f'/proc/{pid}')
    print(f"runner: {'alive' if alive else 'NOT alive'} (pid {pid})")
else:
    print('runner: no lock file (not running)')
