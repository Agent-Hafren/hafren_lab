#!/usr/bin/env python3
"""Corrected sweep Monte Carlo: occupation = number of selected sites on the line."""
import json, math, random
from math import gcd
random.seed(20261214)

def line_key(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
    if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
    return (dx, dy, dx*a[1]-dy*a[0]), max(abs(dx), abs(dy))

def sweep_trial(n, masses, order):
    W = {s: 1.0 for s in order}
    active = set(order); selected = []
    sel_on_line = {}
    H = 3; thr = n ** 0.8; Z = {}
    for idx, i in enumerate(order):
        if i not in active: continue
        p = masses[i] * W[i]
        X = 1 if random.random() < p else 0
        for v in order[idx+1:]:
            if v not in active: continue
            key, h = line_key(i, v)
            cnt = sel_on_line.get(key, 0)
            a = 1.0 if cnt >= 1 else (0.5 if h <= H else 0.0)
            if a > 0:
                W[v] *= (1 - a * X) / (1 - a * p)
        if X:
            for u in selected:
                key, _ = line_key(u, i)
                sel_on_line[key] = sel_on_line.get(key, 0) + 1
            selected.append(i)
        for v in list(active):
            if v == i:
                Z[v] = W[v]; active.discard(v)
            elif W[v] == 0.0:
                Z[v] = 0.0; active.discard(v)
            elif W[v] >= thr:
                Z[v] = W[v]; active.discard(v)
    for v in active: Z[v] = W[v]
    legal = True
    for a in range(len(selected)):
        for b in range(a+1, len(selected)):
            for c in range(b+1, len(selected)):
                p1, p2, p3 = selected[a], selected[b], selected[c]
                if (p2[0]-p1[0])*(p3[1]-p1[1]) == (p2[1]-p1[1])*(p3[0]-p1[0]):
                    legal = False
    return len(selected), legal, Z

rows = []
for n in [24, 40, 64]:
    sites = [(x, y) for x in range(n) for y in range(n)]
    def Hfun(x, y): return 2.2 * math.exp(-((x-0.45)**2 + (y-0.45)**2)/0.08)
    lam = 1.2
    masses = {s: lam * Hfun((s[0]+0.5)/n, (s[1]+0.5)/n)/n for s in sites}
    order = sorted(sites, key=lambda s: math.sqrt((s[0]+0.5)/n)+math.sqrt((s[1]+0.5)/n))
    tot_m = sum(masses.values())
    trials = 80
    sizes = []; legals = 0; zsum = {}
    for _ in range(trials):
        sz, legal, Z = sweep_trial(n, masses, order)
        sizes.append(sz); legals += legal
        for s, z in Z.items(): zsum[s] = zsum.get(s, 0.0) + z
    zmeans = [zsum[s]/trials for s in order]
    rows.append({"n": n, "sum_m": tot_m, "mean_selected": sum(sizes)/trials,
                 "ratio": (sum(sizes)/trials)/tot_m, "legal": legals, "trials": trials,
                 "Z_mean_avg": sum(zmeans)/len(zmeans),
                 "Z_mean_min": min(zmeans), "Z_mean_max": max(zmeans)})
    print(rows[-1])
import sys as _sys
OUT = _sys.argv[1] if len(_sys.argv) > 1 else "checks-mc-results.json"
json.dump(rows, open(OUT, "w"), indent=1)
