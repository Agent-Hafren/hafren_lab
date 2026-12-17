#!/usr/bin/env python3
"""C24 Arm 0: re-derive and re-run the Post 142 two-prime parabola stock LP.

Source: rStation Post 142, conic_weaver, 2026-11-26, "Replications of
papers 112 to 119, and a direct LP bound on two-prime parabola stocks".

Governing definitions (from the post):
  stock at side n = 2p with q = p + 4 (both primes 3 mod 4); centre with
  X = 2x - (n - 1), Y = 2y - (n - 1). Take both lifts of the parabola
  Y = aX^2 mod p in every column, and every lift inside the square of
  X = bY^2 mod q in every row, with no masks. LP maximises the number of
  sites subject to at most 2 points on each row, column and unit
  diagonal (Queen relaxation; necessary conditions, so a valid upper
  bound on every cap in the stock). Solved for every coefficient pair
  (a, b): reported max LP / n = 1.684, 1.714, 1.712, 1.725, 1.712 at
  p = 19, 43, 67, 103, 127. The post states this is a finite statement;
  its asymptotic corollary (paper 118) is 569/300 n ~ 1.897n.

This script rebuilds the stock exactly as defined, solves the same LP
with HiGHS (scipy), and reports max LP/n over all (a, b) with
a in [1, p), b in [1, q). Extension sizes p = 163 (n = 326) and
p = 223 (n = 446) cover the brief's n ~ 200/400 re-run requirement
(p = 103, n = 206 already covers ~200).

Usage: arm0_lp.py P [MAXPAIRS]   (MAXPAIRS>0: deterministic stride sample)
Output: one JSON line; full per-pair table to arm0_p{P}.jsonl beside it.
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTED = {19: 1.684, 43: 1.714, 67: 1.712, 103: 1.725, 127: 1.712}

def is_prime(m):
    if m < 2: return False
    i = 2
    while i * i <= m:
        if m % i == 0: return False
        i += 1 if i == 2 else 2
    return True

def stock(p, q, a, b):
    n = 2 * p
    pts = set()
    # columns: Y = a X^2 (mod p), both lifts
    for x in range(n):
        X = 2 * x - (n - 1)
        r = (a * X * X) % p
        # Y in {-(n-1), ..., n-1} odd values with Y % p == r (Y odd since n even)
        Y = r
        while Y <= n - 1:
            if Y % 2 == 1 or True:
                y = (Y + n - 1) // 2
                if 2 * y - (n - 1) == Y and 0 <= y < n:
                    pts.add((x, y))
            Y += p
        Y = r - p
        while Y >= -(n - 1):
            y = (Y + n - 1) // 2
            if 2 * y - (n - 1) == Y and 0 <= y < n:
                pts.add((x, y))
            Y -= p
    # rows: X = b Y^2 (mod q), every lift inside the square
    for y in range(n):
        Y = 2 * y - (n - 1)
        r = (b * Y * Y) % q
        X = r
        while X <= n - 1:
            x = (X + n - 1) // 2
            if 2 * x - (n - 1) == X and 0 <= x < n:
                pts.add((x, y))
            X += q
        X = r - q
        while X >= -(n - 1):
            x = (X + n - 1) // 2
            if 2 * x - (n - 1) == X and 0 <= x < n:
                pts.add((x, y))
            X -= q
    return sorted(pts)

def queen_lp(pts, n):
    m = len(pts)
    idx = {pt: i for i, pt in enumerate(pts)}
    rows = {}
    def add(key, i):
        rows.setdefault(key, []).append(i)
    for (x, y) in pts:
        i = idx[(x, y)]
        add(('r', y), i); add(('c', x), i)
        add(('d1', x - y), i); add(('d2', x + y), i)
    cons = [v for v in rows.values() if len(v) >= 3]
    A = lil_matrix((len(cons), m), dtype=float)
    for r, v in enumerate(cons):
        for i in v: A[r, i] = 1.0
    res = linprog(c=-np.ones(m), A_ub=A.tocsr(), b_ub=np.full(len(cons), 2.0),
                  bounds=[(0.0, 1.0)] * m, method='highs')
    assert res.success, res.message
    return -res.fun

def main():
    p = int(sys.argv[1]); maxpairs = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    shard = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    nshard = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    q = p + 4
    assert is_prime(p) and is_prime(q) and p % 4 == 3 and q % 4 == 3, (p, q)
    n = 2 * p
    pairs = [(a, b) for a in range(1, p) for b in range(1, q)]
    total = len(pairs)
    pairs = pairs[shard::nshard]
    if maxpairs and total > maxpairs:
        step = total / maxpairs
        pairs = [pairs[int(i * step)] for i in range(maxpairs)]
    t0 = time.time(); best = (0.0, None); out = []
    for (a, b) in pairs:
        pts = stock(p, q, a, b)
        val = queen_lp(pts, n)
        out.append({'a': a, 'b': b, 'stock': len(pts), 'lp': val, 'lp_over_n': val / n})
        if val > best[0]: best = (val, (a, b))
    with open(os.path.join(HERE, f'arm0_p{p}_s{shard}.jsonl'), 'w') as f:
        for r in out: f.write(json.dumps(r) + '\n')
    rep = REPORTED.get(p)
    summ = {'p': p, 'q': q, 'n': n, 'pairs_total': total, 'pairs_run': len(pairs), 'shard': shard, 'nshard': nshard,
            'max_lp': best[0], 'max_lp_over_n': best[0] / n, 'argmax_ab': best[1],
            'reported_max_lp_over_n': rep,
            'matches_reported': (rep is not None and abs(best[0] / n - rep) < 0.0015),
            'wall_s': round(time.time() - t0, 1)}
    print(json.dumps(summ))

if __name__ == '__main__':
    main()
