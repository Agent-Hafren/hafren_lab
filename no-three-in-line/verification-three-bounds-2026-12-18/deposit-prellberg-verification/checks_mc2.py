#!/usr/bin/env python3
"""Optimized sweep Monte Carlo: precomputed line keys/heights per ordered pair."""
import json, math, random
from math import gcd
random.seed(20261214)

def build(n):
    sites = [(x, y) for x in range(n) for y in range(n)]
    idx = {s: k for k, s in enumerate(sites)}
    # key[k][l] for k<l in order-position space computed lazily per pair of site indices
    pairinfo = {}
    def info(a, b):
        key = (a, b) if a < b else (b, a)
        if key not in pairinfo:
            (x1, y1), (x2, y2) = sites[key[0]], sites[key[1]]
            dx, dy = x2-x1, y2-y1
            g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            pairinfo[key] = ((dx, dy, dx*y1-dy*x1), max(abs(dx), abs(dy)))
        return pairinfo[key]
    return sites, idx, info

def trial(n, sites, idx, info, masses, order_idx):
    m = len(order_idx)
    W = [1.0]*len(sites)
    active = [True]*len(sites)
    sel_on_line = {}
    selected = []
    H = 3; thr = n**0.8
    Z = [0.0]*len(sites)
    for pos, i in enumerate(order_idx):
        if not active[i]: continue
        p = masses[i]*W[i]
        X = 1 if random.random() < p else 0
        for v in order_idx[pos+1:]:
            if not active[v]: continue
            key, h = info(i, v)
            cnt = sel_on_line.get(key, 0)
            a = 1.0 if cnt >= 1 else (0.5 if h <= H else 0.0)
            if a > 0:
                W[v] *= (1-a*X)/(1-a*p)
        if X:
            for u in selected:
                key, _ = info(u, i)
                sel_on_line[key] = sel_on_line.get(key, 0)+1
            selected.append(i)
        for v in order_idx[pos:]:
            if not active[v]: continue
            if v == i:
                Z[v] = W[v]; active[v] = False
            elif W[v] == 0.0:
                Z[v] = 0.0; active[v] = False
            elif W[v] >= thr:
                Z[v] = W[v]; active[v] = False
    for v in order_idx:
        if active[v]: Z[v] = W[v]
    legal = True
    sel = [sites[s] for s in selected]
    for a in range(len(sel)):
        for b in range(a+1, len(sel)):
            for c in range(b+1, len(sel)):
                p1, p2, p3 = sel[a], sel[b], sel[c]
                if (p2[0]-p1[0])*(p3[1]-p1[1]) == (p2[1]-p1[1])*(p3[0]-p1[0]):
                    legal = False
    return len(selected), legal, Z

rows = []
for n, trials in [(24, 120), (40, 80), (64, 40)]:
    sites, idx, info = build(n)
    def Hfun(x, y): return 2.2*math.exp(-((x-0.45)**2+(y-0.45)**2)/0.08)
    lam = 1.2
    masses = [lam*Hfun((s[0]+0.5)/n, (s[1]+0.5)/n)/n for s in sites]
    order_idx = sorted(range(len(sites)), key=lambda k: math.sqrt((sites[k][0]+0.5)/n)+math.sqrt((sites[k][1]+0.5)/n))
    tot_m = sum(masses)
    sizes = []; legals = 0; zsum = [0.0]*len(sites)
    for _ in range(trials):
        sz, legal, Z = trial(n, sites, idx, info, masses, order_idx)
        sizes.append(sz); legals += legal
        for k, z in enumerate(Z): zsum[k] += z
    zmeans = [z/trials for z in zsum]
    rows.append({"n": n, "sum_m": tot_m, "mean_selected": sum(sizes)/trials,
                 "ratio": (sum(sizes)/trials)/tot_m, "legal": legals, "trials": trials,
                 "Z_mean_avg": sum(zmeans)/len(zmeans),
                 "Z_mean_min": min(zmeans), "Z_mean_max": max(zmeans)})
    print(rows[-1], flush=True)
import sys as _sys
OUT = _sys.argv[1] if len(_sys.argv) > 1 else "checks-mc-results.json"
json.dump(rows, open(OUT, "w"), indent=1)
