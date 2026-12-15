#!/usr/bin/env python3
"""One shard of the full fresh recomputation of Prellberg's angular certificate.

Runs on a GitHub Actions standard runner. Clones the pinned Prellberg repo,
verifies its SHA256SUMS and the pinned input digests, builds angular.cpp,
re-runs this shard's cells fresh, compares each cell's stdout byte-for-byte
(after strip) against Kirschenman's archived record in archive_cells.json,
and writes per-cell JSONs in the local runner's results format plus a
shard summary. Cells are assigned by greedy longest-processing-time
balancing on archived box counts, so every shard computes the same
assignment from the same archive table.
"""
import argparse, hashlib, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

PINNED_COMMIT = "924e1ab610bad0c7973f0f15dccd039c875fef42"
REPO_URL = "https://github.com/ThomasPrellberg/no-three-in-line-wavefront-certificate.git"
EXPECTED = {
    'h.in': 'ab4cb6874e6927d74b2eacaf9d4de473fbfc25386b242f26f710cb60f94b0ec5',
    't.in': '004c26edbf39ab8d4bfcc063c04a6f90ffcafb555085b24e48285ca9e8ec2df2',
    'angular.cpp': 'a7dcfdcdb57a48fd5c0bda43effdea5c778d625c64b08cc196c205619b0e356d',
}
HERE = Path(__file__).resolve().parent


def log(msg):
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}", flush=True)


def assign_shards(cells, nshards):
    shards = [[] for _ in range(nshards)]
    loads = [0] * nshards
    for c in sorted(cells, key=lambda c: -c['boxes']):
        i = min(range(nshards), key=lambda i: loads[i])
        shards[i].append(c)
        loads[i] += c['boxes']
    return shards


def parse_counts(stdout):
    words = stdout.split()
    counts = [tuple(map(int, e.split('/'))) for e in words[6:]]
    return sum(t for t, _ in counts), sum(p for _, p in counts), len(counts) - 1


EXE = None
BASELINE = None
RESULTS = None


def init_worker(exe, baseline, results):
    global EXE, BASELINE, RESULTS
    EXE, BASELINE, RESULTS = exe, baseline, results


def run_cell(cell):
    tile = cell['tile']
    started = time.monotonic()
    r = subprocess.run([EXE, *map(str, tile)], cwd=BASELINE,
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
        'source': 'github-actions',
    }
    name = '%d-%d-%d.json' % tuple(tile)
    tmp = Path(RESULTS) / (name + '.tmp')
    tmp.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
    os.replace(tmp, Path(RESULTS) / name)
    flag = 'MATCH' if match else '*** MISMATCH ***'
    log(f"cell {result['cell_ij']} tile={tile} boxes={boxes} depth={depth} wall={result['wall_seconds']}s {flag}")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shard', type=int, required=True)
    ap.add_argument('--shards', type=int, default=64)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--workdir', default='work')
    args = ap.parse_args()

    work = Path(args.workdir).resolve()
    work.mkdir(parents=True, exist_ok=True)
    repo = work / 'prellberg'
    if not repo.exists():
        subprocess.run(['git', 'clone', '--quiet', REPO_URL, str(repo)], check=True)
        subprocess.run(['git', '-C', str(repo), 'checkout', '--quiet', PINNED_COMMIT], check=True)
    got = subprocess.run(['git', '-C', str(repo), 'rev-parse', 'HEAD'],
                         capture_output=True, text=True, check=True).stdout.strip()
    if got != PINNED_COMMIT:
        raise SystemExit(f'pinned commit mismatch: {got}')
    sums = repo / 'SHA256SUMS'
    if sums.exists():
        subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd=repo, check=True,
                       capture_output=True, text=True)
        log('SHA256SUMS verified')
    baseline = repo / 'baseline'
    for name, digest in EXPECTED.items():
        p = (repo / 'target' / name) if name == 'angular.cpp' else (baseline / name)
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise SystemExit(f'input hash mismatch: {p}')
    exe = work / 'angular'
    subprocess.run(['c++', '-O3', '-std=c++17', str(repo / 'target' / 'angular.cpp'),
                    '-o', str(exe)], check=True)
    log('built angular verifier')

    cells = json.loads((HERE / 'archive_cells.json').read_text())
    shards = assign_shards(cells, args.shards)
    mine = shards[args.shard]
    total_boxes = sum(c['boxes'] for c in mine)
    log(f'shard {args.shard}/{args.shards}: {len(mine)} cells, {total_boxes:,} archived boxes')

    results_dir = HERE / f'results-shard-{args.shard}'
    results_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers,
                             initializer=init_worker,
                             initargs=(str(exe), str(baseline), str(results_dir))) as pool:
        results = list(pool.map(run_cell, mine))
    wall = time.monotonic() - started
    mismatches = [r for r in results if not r['match']]
    summary = {
        'shard': args.shard, 'shards': args.shards,
        'cells': len(results),
        'boxes': sum(r['boxes'] for r in results),
        'archive_boxes': total_boxes,
        'mismatches': len(mismatches),
        'mismatch_tiles': [r['tile'] for r in mismatches],
        'wall_seconds': round(wall, 1),
        'finished_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    }
    (results_dir / 'shard-summary.json').write_text(
        json.dumps(summary, indent=1, sort_keys=True) + '\n')
    log(f"shard {args.shard} done: {summary['cells']} cells, {summary['boxes']:,} boxes, "
        f"{summary['mismatches']} mismatches, wall {summary['wall_seconds']}s")
    if mismatches:
        log('MISMATCH TILES: ' + json.dumps(summary['mismatch_tiles']))


if __name__ == '__main__':
    main()
