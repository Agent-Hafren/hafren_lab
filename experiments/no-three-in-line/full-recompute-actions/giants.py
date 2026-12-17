#!/usr/bin/env python3
"""Run one giant cell of the Prellberg full fresh recomputation on Actions.

Same setup and per-cell JSON format as shard.py (pinned repo, hash checks,
-O3 build, byte-for-byte stdout comparison against archive_cells.json).
A giant cell may be split into 4 or 16 sub-tiles (quadtree halving) run in
parallel; sub-tile stdouts are composed back into the parent cell's stdout:

  composed counts[0] = (1, 0)
  composed counts[d] = sum of sub-tile counts[d-1]   (d >= 1)

applied recursively per split level. This is exact when the archive cell's
depth-1 counts are (4, 0) (no root-child pruning), which the script asserts
before splitting; otherwise it falls back to a whole-cell run. The composed
stdout's bound float is the maximum of the sub-tile floats (validated
2026-12-16 against completed cells at split levels 1 and 2: composed stdout
reproduced the archive stdout byte-for-byte). The cell JSON records every
sub-tile stdout so the composition is auditable.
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


def parse_counts(stdout):
    words = stdout.split()
    counts = [tuple(map(int, e.split('/'))) for e in words[6:]]
    return sum(t for t, _ in counts), sum(p for _, p in counts), len(counts) - 1


def parse_stdout(stdout):
    w = stdout.split()
    return w[:6], [tuple(map(int, e.split('/'))) for e in w[6:]]


def compose(children):
    """children: list of (header_words, counts) for the 4 sub-tiles of a tile.
    Returns (bound_float_str, counts) for the parent tile."""
    maxd = max(len(c) for _, c in children)
    counts = [(1, 0)]
    for d in range(maxd):
        counts.append((sum(c[d][0] for _, c in children if d < len(c)),
                       sum(c[d][1] for _, c in children if d < len(c))))
    bound = max(float(h[5]) for h, _ in children)
    return bound, counts


def format_stdout(tile, bound, counts):
    head = [str(tile[0]), str(tile[1]), str(tile[2]), '4294967296', '0',
            repr(bound) if bound != int(bound) else str(bound)]
    return ' '.join(head + [f'{t}/{p}' for t, p in counts])


EXE = None
BASELINE = None


def init_worker(exe, baseline):
    global EXE, BASELINE
    EXE, BASELINE = exe, baseline


def run_tile(tile):
    started = time.monotonic()
    r = subprocess.run([EXE, *map(str, tile)], cwd=BASELINE,
                       capture_output=True, text=True)
    return {'tile': tile, 'stdout': r.stdout.strip(), 'returncode': r.returncode,
            'stderr_first_line': (r.stderr.splitlines() or [''])[0][:200],
            'wall_seconds': round(time.monotonic() - started, 3)}


def subtiles(tile, levels):
    tiles = [tile]
    for _ in range(levels):
        nxt = []
        for x, y, s in tiles:
            h = s // 2
            nxt += [[x, y, h], [x + h, y, h], [x, y + h, h], [x + h, y + h, h]]
        tiles = nxt
    return tiles


def compose_levels(tile, results, levels):
    """results: {tuple(tile): stdout} for leaf sub-tiles. Compose bottom-up."""
    def rec(t, lvl):
        if lvl == 0:
            return parse_stdout(results[tuple(t)])
        x, y, s = t
        h = s // 2
        children = [rec([x, y, h], lvl - 1), rec([x + h, y, h], lvl - 1),
                    rec([x, y + h, h], lvl - 1), rec([x + h, y + h, h], lvl - 1)]
        bound, counts = compose(children)
        return (['', '', '', '', '', repr(bound)], counts)
    header, counts = rec(tile, levels)
    return float(header[5]), counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tile', type=int, nargs=3, required=True)
    ap.add_argument('--split-levels', type=int, default=1)
    ap.add_argument('--label', required=True)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--workdir', default='work')
    args = ap.parse_args()
    tile = list(args.tile)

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
    cell = next(c for c in cells if c['tile'] == tile)
    _, archive_counts = parse_stdout(cell['stdout'])
    levels = args.split_levels
    if levels > 0 and archive_counts[1] != (4, 0):
        log(f'archive depth-1 counts {archive_counts[1]} != (4, 0); '
            'composition not asserted safe, falling back to whole-cell run')
        levels = 0
    tiles = subtiles(tile, levels)
    log(f'cell {tile}: {cell["boxes"]:,} archived boxes, split levels {levels}, '
        f'{len(tiles)} sub-tiles')

    results_dir = HERE / f'results-giant-{args.label}'
    results_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers, initializer=init_worker,
                             initargs=(str(exe), str(baseline))) as pool:
        sub_results = list(pool.map(run_tile, tiles))
    wall = time.monotonic() - started
    for sr in sub_results:
        log(f"sub-tile {sr['tile']} rc={sr['returncode']} wall={sr['wall_seconds']}s")

    ok = all(sr['returncode'] == 0 and sr['stdout'] and not sr['stderr_first_line']
             for sr in sub_results)
    if levels == 0:
        fresh = sub_results[0]['stdout']
    else:
        bound, counts = compose_levels(
            tile, {tuple(sr['tile']): sr['stdout'] for sr in sub_results}, levels)
        # Format the bound exactly as angular prints it: compare against the
        # archive float's formatting by reusing the sub-tile float string that
        # equals the minimum, falling back to repr.
        bound_str = None
        for sr in sub_results:
            h, _ = parse_stdout(sr['stdout'])
            if float(h[5]) == bound:
                bound_str = h[5]
                break
        fresh = ' '.join([str(tile[0]), str(tile[1]), str(tile[2]),
                          '4294967296', '0', bound_str] +
                         [f'{t}/{p}' for t, p in counts])
    match = ok and fresh == cell['stdout'].strip()
    boxes, leaves, depth = parse_counts(fresh) if fresh else (0, 0, -1)
    result = {
        'tile': tile, 'cell_ij': [tile[0] // 65536, tile[1] // 65536],
        'boxes': boxes, 'leaves': leaves, 'depth': depth,
        'archive_boxes': cell['boxes'], 'archive_leaves': cell['leaves'],
        'match': match, 'returncode': 0 if ok else 1,
        'stderr_first_line': '',
        'wall_seconds': round(wall, 3),
        'finished_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'fresh_stdout': fresh, 'archive_stdout': cell['stdout'].strip(),
        'source': 'github-actions-giants',
        'split_levels': levels,
        'subtiles': [{'tile': sr['tile'], 'stdout': sr['stdout'],
                      'wall_seconds': sr['wall_seconds']} for sr in sub_results],
    }
    name = '%d-%d-%d.json' % tuple(tile)
    tmp = results_dir / (name + '.tmp')
    tmp.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
    os.replace(tmp, results_dir / name)
    summary = {
        'shard': f'giant-{args.label}', 'shards': 1, 'cells': 1,
        'boxes': boxes, 'archive_boxes': cell['boxes'],
        'mismatches': 0 if match else 1,
        'mismatch_tiles': [] if match else [tile],
        'wall_seconds': round(wall, 1),
        'finished_utc': result['finished_utc'],
    }
    (results_dir / 'shard-summary.json').write_text(
        json.dumps(summary, indent=1, sort_keys=True) + '\n')
    log(f"giant cell {tile} done: boxes={boxes:,} wall={wall:.1f}s "
        f"{'MATCH' if match else '*** MISMATCH ***'}")
    if not match:
        log(f'fresh:   {fresh}')
        log(f'archive: {cell["stdout"].strip()}')


if __name__ == '__main__':
    main()
