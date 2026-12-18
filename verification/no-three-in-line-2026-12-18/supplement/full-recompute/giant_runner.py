#!/usr/bin/env python3
"""Local runner for giant cells that would exceed the GitHub Actions
350-minute job limit. Writes the same per-cell JSON format into results/;
skips cells already present (local main runner or Actions merge may have
produced them). Runs alongside runner.py; atomic writes make concurrent
production of the same cell safe (identical content dedupes at merge).
"""
import json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
N3IL = HERE.parents[1]
BASELINE = N3IL / 'stone3' / 'repo' / 'baseline'
RESULTS = HERE / 'results'
EXE = HERE / 'angular'
THRESHOLD = int(sys.argv[1]) if len(sys.argv) > 1 else 4_000_000


def parse_counts(stdout):
    words = stdout.split()
    counts = [tuple(map(int, e.split('/'))) for e in words[6:]]
    return sum(t for t, _ in counts), sum(p for _, p in counts), len(counts) - 1


def main():
    cells = json.loads((HERE / 'archive_cells.json').read_text())
    giants = sorted([c for c in cells if c['boxes'] > THRESHOLD],
                    key=lambda c: -c['boxes'])
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} giant runner: "
          f"{len(giants)} cells over {THRESHOLD:,} boxes", flush=True)
    for cell in giants:
        tile = cell['tile']
        name = '%d-%d-%d.json' % tuple(tile)
        if (RESULTS / name).exists():
            print(f"skip {tile} (already present)", flush=True)
            continue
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
            'source': 'local-giant-runner',
        }
        if (RESULTS / name).exists():
            print(f"skip write {tile} (appeared during run)", flush=True)
            continue
        tmp = RESULTS / (name + '.giant.tmp')
        tmp.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
        os.replace(tmp, RESULTS / name)
        flag = 'MATCH' if match else '*** MISMATCH ***'
        print(f"{result['finished_utc']} giant {tile} boxes={boxes} "
              f"wall={result['wall_seconds']}s {flag}", flush=True)
    print('giant runner done', flush=True)


if __name__ == '__main__':
    main()
