#!/usr/bin/env python3
"""Full fresh recomputation of Prellberg's angular certificate, cell by cell.

Resumable: each completed cell leaves results/<x>-<y>-<d>.json (atomic write);
restarts skip cells with a result file. Single worker by design (shared CPU).
Compares fresh stdout byte-for-byte (after strip) against Kirschenman's
archived record for the same cell; mismatches are recorded and flagged,
never silently passed.
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
N3IL = HERE.parents[1]
REPO = N3IL / 'stone3' / 'repo'
BASELINE = REPO / 'baseline'
RESULTS = HERE / 'results'
LEDGER = HERE / 'ledger.jsonl'
EXE = HERE / 'angular'
LOCK = HERE / 'runner.lock'

EXPECTED = {
    'h.in': 'ab4cb6874e6927d74b2eacaf9d4de473fbfc25386b242f26f710cb60f94b0ec5',
    't.in': '004c26edbf39ab8d4bfcc063c04a6f90ffcafb555085b24e48285ca9e8ec2df2',
    'angular.cpp': 'a7dcfdcdb57a48fd5c0bda43effdea5c778d625c64b08cc196c205619b0e356d',
}

def log(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)

def atomic_write(path, text):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(text)
    os.replace(tmp, path)

def verify_inputs_and_build():
    for name, digest in EXPECTED.items():
        p = (REPO / 'target' / name) if name == 'angular.cpp' else (BASELINE / name)
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if got != digest:
            raise SystemExit(f'input hash mismatch: {p}')
    if not EXE.exists():
        subprocess.run(['c++', '-O3', '-std=c++17', str(REPO / 'target' / 'angular.cpp'),
                        '-o', str(EXE)], check=True)
        log('built angular verifier')

def parse_counts(stdout):
    words = stdout.split()
    counts = [tuple(map(int, e.split('/'))) for e in words[6:]]
    return sum(t for t, _ in counts), sum(p for _, p in counts), len(counts) - 1

def run_cell(cell):
    tile = cell['tile']
    started = time.monotonic()
    r = subprocess.run([str(EXE), *map(str, tile)], cwd=BASELINE,
                       capture_output=True, text=True)
    wall = time.monotonic() - started
    fresh = r.stdout.strip()
    match = (r.returncode == 0 and not r.stderr and fresh == cell['stdout'].strip())
    boxes, leaves, depth = (parse_counts(fresh) if fresh else (0, 0, -1))
    result = {
        'tile': tile, 'cell_ij': [tile[0] // 65536, tile[1] // 65536],
        'boxes': boxes, 'leaves': leaves, 'depth': depth,
        'archive_boxes': cell['boxes'], 'archive_leaves': cell['leaves'],
        'match': match, 'returncode': r.returncode,
        'stderr_first_line': (r.stderr.splitlines() or [''])[0][:200],
        'wall_seconds': round(wall, 3),
        'finished_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'fresh_stdout': fresh, 'archive_stdout': cell['stdout'].strip(),
    }
    name = '%d-%d-%d.json' % tuple(tile)
    atomic_write(RESULTS / name, json.dumps(result, indent=1, sort_keys=True) + '\n')
    with open(LEDGER, 'a') as f:
        f.write(json.dumps({k: result[k] for k in
                ('tile', 'boxes', 'leaves', 'depth', 'match', 'wall_seconds', 'finished_utc')}) + '\n')
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tiles', help='comma-separated x-y-d tiles to run (sanity mode)')
    ap.add_argument('--max-cells', type=int, default=0)
    args = ap.parse_args()
    RESULTS.mkdir(parents=True, exist_ok=True)
    cells = json.loads((HERE / 'archive_cells.json').read_text())
    if args.tiles:
        want = {tuple(map(int, t.split('-'))) for t in args.tiles.split(',')}
        cells = [c for c in cells if tuple(c['tile']) in want]
    verify_inputs_and_build()
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text().strip())
            os.kill(pid, 0)
            raise SystemExit(f'another runner is alive (pid {pid}); refusing to start')
        except (ValueError, ProcessLookupError):
            pass
    LOCK.write_text(str(os.getpid()))
    done = sum(1 for c in cells if (RESULTS / ('%d-%d-%d.json' % tuple(c['tile']))).exists())
    log(f'runner start pid={os.getpid()} cells={len(cells)} already_done={done}')
    total_boxes = sum(c['boxes'] for c in cells)
    run = 0
    try:
        for cell in cells:
            name = '%d-%d-%d.json' % tuple(cell['tile'])
            if (RESULTS / name).exists():
                continue
            res = run_cell(cell)
            run += 1
            flag = 'MATCH' if res['match'] else '*** MISMATCH ***'
            log(f"cell {res['cell_ij']} tile={res['tile']} boxes={res['boxes']} "
                f"depth={res['depth']} wall={res['wall_seconds']}s {flag}")
            if args.max_cells and run >= args.max_cells:
                log('max-cells reached; stopping')
                break
    finally:
        LOCK.unlink(missing_ok=True)
        log(f'runner stop: ran {run} cells this session; total_boxes_all_cells={total_boxes}')

if __name__ == '__main__':
    main()
