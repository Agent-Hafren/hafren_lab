#!/usr/bin/env python3
"""C24 single run: ARM N SEED WMAX.

Builds the carrier mask (carriers.py), runs wander_mask (modeset 6,
minforb-K256 init from C23 inits, mask-filtered by miner feasibility),
exact-verifies the returned set (slope-count triple counter), runs the
cross-modulus tax audit on the stock, and writes sets/{arm}_n{n}_s{seed}.json
atomically (skip if exists). Arms: square (pipeline sanity), crt15/20/25,
crthyp, ctrl1p, lay2..lay5, layrandtrans3, layrandperm3.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carriers

HERE = os.path.dirname(os.path.abspath(__file__))

def count_triples(pts):
    return len(carriers.triples_of(pts))

def main():
    arm, n, seed, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    outdir = os.path.join(HERE, 'sets'); os.makedirs(outdir, exist_ok=True)
    outp = os.path.join(outdir, f'{arm}_n{n}_s{seed}_w{w}.json')
    if os.path.exists(outp):
        print('skip', outp); return
    t0 = time.time()
    if arm == 'square':
        fams = {'ALL': {(x, y) for x in range(n) for y in range(n)}}
        meta = {'control': 'full square'}
    else:
        fams, meta = carriers.build(arm, n, seed)
    allowed = carriers.mask_of(fams, n)
    initp = os.path.join(HERE, 'inits', f'b0_n{n}_s{seed}{seed}_K256.json')
    init = []
    if os.path.exists(initp):
        d = json.load(open(initp))
        init = d['set'] if isinstance(d, dict) else d
        init = [(int(x), int(y)) for x, y in init if allowed[int(y)][int(x)]]
    # miner input: n wander seed modeset / rowcap / colcap / k / x y... / mask lines
    inp = [f'{n} {w} {seed} 6', ' '.join(['2'] * n), ' '.join(['2'] * n), str(len(init))]
    inp += [f'{x} {y}' for x, y in init]
    inp += [''.join(str(allowed[y][x]) for x in range(n)) for y in range(n)]
    r = subprocess.run([os.path.join(HERE, 'wander_mask')], input='\n'.join(inp),
                       capture_output=True, text=True, timeout=3600)
    lines = r.stdout.strip().splitlines()
    size = int(lines[0]); pts = [tuple(map(int, l.split())) for l in lines[1:1 + size]]
    assert len(pts) == size, (len(pts), size)
    tr = count_triples(pts)
    assert tr == 0, f'triples={tr}'
    tax = None
    if arm != 'square':
        tax = carriers.census_and_tax(fams, n)
    res = {'arm': arm, 'n': n, 'seed': seed, 'w': w, 'size': size,
           'ratio': round(size / n, 4), 'triples': tr, 'meta': meta,
           'tax': tax, 'points': [list(p) for p in pts],
           'wall_s': round(time.time() - t0, 1)}
    tmp = outp + '.tmp'
    json.dump(res, open(tmp, 'w')); os.rename(tmp, outp)
    print(json.dumps({k: res[k] for k in ('arm', 'n', 'seed', 'w', 'size', 'ratio', 'triples', 'wall_s')}))

if __name__ == '__main__':
    main()
