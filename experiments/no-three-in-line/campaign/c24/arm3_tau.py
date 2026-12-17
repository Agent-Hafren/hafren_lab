#!/usr/bin/env python3
"""C24 Arm 3: exchange-graph tau minimization (E6, unrun sub-variant).

Frame: HJSW 3(p-1) cap in [0, 2p)^2 from hyperbola lifts
  (i + a p, j + b p),  i*j = 1 (mod p), i, j in [1, p-1], a, b in {0,1},
with one (a, b) lift class deleted (verified cap at runtime; the class
whose deletion gives triples = 0). Targets A: points of the deleted
class. For target t, blocker pairs are pairs of frame points collinear
with t (frame is a cap, so every line through t holds at most 2 frame
points; adding t forces deleting at least one point from each blocker
pair). G_A: frame vertices, edges = blocker pairs over t in A.
tau(G_A) = min vertex cover (exact, HiGHS MILP via scipy). Net gain of
A is |A| - tau. Greedy: grow A choosing the target minimizing
tau(G_A)/|A|. Delivery threshold (pre-stated): tau/|A| < 1 sustained
on a positive-density target set. Reference: Paper 115 replication,
~58 deletions per net point, stable across p.

Usage: arm3_tau.py P [MAXA]
Output: arm3_p{P}.json beside this file + one JSON summary line.
"""
import json, os, sys, time
from collections import defaultdict
from math import gcd
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

HERE = os.path.dirname(os.path.abspath(__file__))

def triples_count(pts):
    S = sorted(set(pts)); t = 0
    for i, (x1, y1) in enumerate(S):
        g = defaultdict(int)
        for (x2, y2) in S[i + 1:]:
            dx, dy = x2 - x1, y2 - y1
            gg = gcd(dx, dy); dx //= gg; dy //= gg
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            g[(dx, dy)] += 1
        t += sum(c * (c - 1) // 2 for c in g.values())
    return t // 3

def hjsw(p):
    # C7's verified form: h=(p-1)//2, y0=(h+Z) mod p, delete lifts in J^2,
    # J={h+1..h+p} (centre square). Keeps 3(p-1).
    h = (p - 1) // 2
    J = set(range(h + 1, h + p + 1))
    F, A = [], []
    for X in range(1, p):
        Z = pow(X, -1, p)
        y0 = (h + Z) % p
        for (x, y) in [(X, y0), (X, y0 + p), (X + p, y0), (X + p, y0 + p)]:
            (A if (x in J and y in J) else F).append((x, y))
    assert triples_count(F) == 0, triples_count(F)
    return F, A, 'J^2-centre'

def blocker_pairs(F, t):
    groups = defaultdict(list)
    tx, ty = t
    for (x, y) in F:
        dx, dy = x - tx, y - ty
        g = gcd(dx, dy); dx //= g; dy //= g
        if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
        groups[(dx, dy)].append((x, y))
    pairs = []
    for lst in groups.values():
        for a in range(len(lst)):
            for b in range(a + 1, len(lst)):
                pairs.append((lst[a], lst[b]))
    return pairs

def tau_exact(F, edges):
    idx = {pt: i for i, pt in enumerate(F)}
    m = len(F)
    if not edges: return 0
    A = lil_matrix((len(edges), m), dtype=float)
    for r, (u, v) in enumerate(edges):
        A[r, idx[u]] = 1.0; A[r, idx[v]] = 1.0
    cons = LinearConstraint(A.tocsr(), lb=np.ones(len(edges)), ub=np.full(len(edges), np.inf))
    res = milp(c=np.ones(m), constraints=cons, integrality=np.ones(m),
               bounds=Bounds(0, 1), options={'time_limit': 120})
    assert res.success, res.message
    return int(round(res.fun))

def main():
    p = int(sys.argv[1]); maxa = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    t0 = time.time()
    F, targets, cls = hjsw(p)
    assert len(F) == 3 * (p - 1), len(F)
    pairs_of = {t: blocker_pairs(F, t) for t in targets}
    A = []; edges = set(); curve = []
    remaining = list(targets)
    while remaining and len(A) < maxa:
        best = None
        for t in remaining:
            e2 = edges | set(pairs_of[t])
            tau = tau_exact(F, sorted(e2))
            ratio = tau / (len(A) + 1)
            key = (ratio, tau, t)
            if best is None or key < best[0]: best = (key, t, tau, e2)
        _, t, tau, edges = best
        A.append(t); remaining.remove(t)
        net = len(A) - tau
        curve.append({'k': len(A), 'tau': tau, 'tau_over_A': round(tau / len(A), 4),
                      'net': net, 'del_per_net': (round(tau / net, 2) if net > 0 else None),
                      'edges': len(edges)})
    best_ratio = min(c['tau_over_A'] for c in curve)
    sustained = [c for c in curve if c['tau_over_A'] < 1]
    out = {'p': p, 'n': 2 * p, 'frame': len(F), 'deleted_class': cls,
           'targets_total': len(targets), 'curve': curve,
           'best_tau_over_A': best_ratio,
           'delivery_tau_lt_1': bool(sustained),
           'density_at_best': None, 'wall_s': round(time.time() - t0, 1)}
    if curve:
        bk = min(curve, key=lambda c: c['tau_over_A'])
        out['density_at_best'] = round(bk['k'] / (2 * p), 4)
        out['del_per_net_at_best'] = bk['del_per_net']
    json.dump(out, open(os.path.join(HERE, f'arm3_p{p}.json'), 'w'))
    print(json.dumps({k: out[k] for k in ('p', 'n', 'frame', 'best_tau_over_A',
                                           'delivery_tau_lt_1', 'density_at_best',
                                           'del_per_net_at_best', 'wall_s')}))

if __name__ == '__main__':
    main()
