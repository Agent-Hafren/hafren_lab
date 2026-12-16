#!/usr/bin/env python3
"""C15 single wander run: builds stdin, runs ./wander, verifies, writes JSON.
Usage: run_one.py n seed init modeset wmax outname
init: empty | path to JSON with 'set' at same n
"""
import json, math, os, subprocess, sys, time
from collections import defaultdict
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))

def verify(pts):
    S = list(pts); total = 0
    for i in range(len(S)):
        x0, y0 = S[i]; slopes = defaultdict(int)
        for j in range(len(S)):
            if j == i: continue
            dx, dy = S[j][0]-x0, S[j][1]-y0
            g = gcd(abs(dx), abs(dy)); dx//=g; dy//=g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            slopes[(dx, dy)] += 1
        for c in slopes.values(): total += c*(c-1)//2
    return total//3

def main():
    n, seed, init, modeset, wmax, outname = (int(sys.argv[1]), int(sys.argv[2]),
        sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    pts = []
    if init != 'empty':
        d = json.load(open(init))
        pts = [tuple(p) for p in d['set']]
        assert d['n'] == n, (d['n'], n)
    inp = f"{n} {wmax} {seed} {modeset}\n{len(pts)}\n" + "\n".join(f"{x} {y}" for x, y in pts) + "\n"
    t0 = time.time()
    r = subprocess.run([os.path.join(HERE, 'wander')], input=inp,
                       capture_output=True, text=True)
    wall = time.time() - t0
    rows = r.stdout.strip().splitlines()
    size = int(rows[0])
    S = [tuple(map(int, row.split())) for row in rows[1:1+size]]
    assert len(S) == size
    t = verify(S)
    assert t == 0, f"INVALID {t} triples"
    ckpts, stats = [], []
    for line in r.stderr.splitlines():
        if line.startswith('CKPT'):
            _, w, b, c = line.split()
            ckpts.append({'w': int(w), 'best': int(b), 'cur': int(c)})
        elif line.startswith('STAT'):
            kv = dict(p.split('=') for p in line.split()[1:])
            stats.append({k: int(v) for k, v in kv.items()})
    out = {'n': n, 'points': size, 'ratio': round(size/n, 4), 'triples': 0,
           'seed': seed, 'init': init, 'modeset': modeset, 'wmax': wmax,
           'wall_s': round(wall, 1), 'ckpts': ckpts, 'mode_stats': stats,
           'set': [list(p) for p in S]}
    json.dump(out, open(os.path.join(HERE, outname), 'w'))
    print(f"n={n} seed={seed} init={init} modeset={modeset} w={wmax} -> {size} ({size/n:.4f}) wall {wall:.0f}s")

if __name__ == '__main__':
    main()
