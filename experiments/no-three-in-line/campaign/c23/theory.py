#!/usr/bin/env python3
"""C23 theory: exact collinear-triple counts in Beatty-graph point sets.

Sets (all counts exact, slope-count per point, O(m^2)):
  G1(alpha): {(i, floor(i*alpha)) : i=0..n-1}
  G2(alpha): G1 plus mirror graph {(i, n-1-floor(i*alpha))} (2 points/column)
Alphas: badly approximable irrationals (phi-1, sqrt2-1, sqrt3-1), generic
irrationals (e-2, pi-3), rational controls (3/5, 5/8, 2/5, 1/3, 7/10,
13/21 Fibonacci convergent). n = 200, 400, 800.
Also: direction-resolved triple counts for G1 at n=400 (which slopes carry
the triples), and the random-set comparison: expected triples for m random
points in n x n estimated by exact Monte Carlo (20 trials, seeded) — labeled
as Monte Carlo estimate, not exact.
Output: theory/theory.json + printed table.
"""
import json, math, os, random
from collections import defaultdict
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))

def count_triples(pts, directions=None):
    S = list(pts); total = 0
    for i in range(len(S)):
        x0, y0 = S[i]; slopes = defaultdict(int)
        for j in range(len(S)):
            if j == i: continue
            dx, dy = S[j][0]-x0, S[j][1]-y0
            g = gcd(abs(dx), abs(dy)); dx//=g; dy//=g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            slopes[(dx, dy)] += 1
        for d, c in slopes.items():
            t = c*(c-1)//2; total += t
            if directions is not None and t: directions[d] += t
    return total//3

def g1(alpha, n):
    return [(i, math.floor(i*alpha)) for i in range(n)]

def g2(alpha, n):
    pts = set()
    for i in range(n):
        y = math.floor(i*alpha); pts.add((i, y)); pts.add((i, n-1-y))
    return sorted(pts)

ALPHAS = {
    'phi-1': (math.sqrt(5)-1)/2, 'sqrt2-1': math.sqrt(2)-1,
    'sqrt3-1': math.sqrt(3)-1, 'e-2': math.e-2, 'pi-3': math.pi-3,
    '3/5': 3/5, '5/8': 5/8, '2/5': 2/5, '1/3': 1/3, '7/10': 7/10,
    '13/21': 13/21,
}

def main():
    out = {'g1': {}, 'g2': {}, 'directions_g1_n400': {}, 'random_mc': {}}
    for name, a in ALPHAS.items():
        out['g1'][name] = {}; out['g2'][name] = {}
        for n in (200, 400, 800):
            t1 = count_triples(g1(a, n))
            out['g1'][name][n] = t1
            print(f"G1 {name:9s} n={n} triples={t1}")
        for n in (200, 400):
            t2 = count_triples(g2(a, n))
            out['g2'][name][n] = t2
            print(f"G2 {name:9s} n={n} triples={t2} pts={len(g2(a,n))}")
    for name, a in ALPHAS.items():
        d = defaultdict(int)
        count_triples(g1(a, 400), d)
        top = sorted(d.items(), key=lambda kv: -kv[1])[:8]
        out['directions_g1_n400'][name] = {f"{dx},{dy}": v//3 for (dx, dy), v in top}
        print(f"DIR {name}: {out['directions_g1_n400'][name]}")
    # Monte Carlo random comparison (estimate, seeded): m=n random points
    for n in (200, 400):
        rng = random.Random(42 + n); vals = []
        cells = [(x, y) for x in range(n) for y in range(n)]
        for _ in range(20):
            pts = rng.sample(cells, n)
            vals.append(count_triples(pts))
        out['random_mc'][n] = {'m': n, 'mean_triples': sum(vals)/len(vals),
                               'min': min(vals), 'max': max(vals), 'trials': 20}
        print(f"RANDOM m=n={n}: mean triples {sum(vals)/len(vals):.1f}")
    os.makedirs(os.path.join(HERE, 'theory'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'theory/theory.json'), 'w'), indent=1)
    print("written theory/theory.json")

if __name__ == '__main__':
    main()
