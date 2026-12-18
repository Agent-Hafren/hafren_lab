#!/usr/bin/env python3
"""Sweep Monte Carlo, occupation = number of selected sites on L_iv (direct count)."""
import json, math, random
from math import gcd
random.seed(20261214)

def line_info(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
    if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
    return (dx, dy, dx*a[1]-dy*a[0]), max(abs(dx), abs(dy))

def trial(n, sites, masses, order):
    W = {s: 1.0 for s in order}
    active = set(order); selected = []
    H = 3; thr = n**0.8; Z = {}
    # occupation cache: line key -> count of selected on it; update on selection:
    # when i is selected, every line through i and a previously selected u gains one;
    # lines through i alone have count 1 but are only queried via pairs (i,v) later,
    # where occupation = 1 iff some selected u lies on line(i,v) iff key(i,v) in occ1.
    occ = {}  # key -> number selected on that line (only lines with >=2 selected stored fully;
    # for >=1 test we also store keys through selected pairs; single-selected lines:
    # key(i,v) has a selected site iff i selected (i itself) -> occupation before i's trial
    # counts selected sites != i on line(i,v): that is occ.get(key,0) where occ counts
    # selected sites on the line excluding... maintain directly:
    sel_lines = {}  # key -> count selected
    for pos, i in enumerate(order):
        if i not in active: continue
        p = masses[i]*W[i]
        X = 1 if random.random() < p else 0
        for v in order[pos+1:]:
            if v not in active: continue
            key, h = line_info(i, v)
            cnt = sel_lines.get(key, 0)  # selected sites on line(i,v) so far (i not yet counted)
            a = 1.0 if cnt >= 1 else (0.5 if h <= H else 0.0)
            if a > 0:
                W[v] *= (1-a*X)/(1-a*p)
        if X:
            # i becomes selected: lines through i and each selected u now have count>=2;
            # lines through i and any future v have count 1 via i: record by marking
            # keys (i,v) lazily: instead increment sel_lines for keys (u,i), and store
            # i in selected; occupation for pair (i',v) later uses sel_lines.get(key)
            # where key(i',v) equals key(u,i') for u on it. To make count>=1 visible for
            # lines with exactly one selected site s, note key(i',v)==key(s,v) iff s on
            # line(i',v); sel_lines must contain key(s,v) for all v: too many. Direct:
            selected.append(i)
            for u in selected[:-1]:
                key, _ = line_info(u, i)
                sel_lines[key] = sel_lines.get(key, 1) + 1
            # mark lines through i with count 1 for future queries via a set of
            # (selected site) checks: handled by occ1 below
        # rebuild occupation view: cnt for pair (i,v) at next trials computed from
        # sel_lines plus single-selected lines: patch sel_lines for lines through i
        if X:
            for v in order[pos+1:]:
                key, _ = line_info(i, v)
                if sel_lines.get(key, 0) == 0:
                    sel_lines[key] = 1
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
for n, trials in [(24, 120), (40, 60)]:
    sites = [(x, y) for x in range(n) for y in range(n)]
    def Hfun(x, y): return 2.2*math.exp(-((x-0.45)**2+(y-0.45)**2)/0.08)
    lam = 1.2
    masses = {s: lam*Hfun((s[0]+0.5)/n, (s[1]+0.5)/n)/n for s in sites}
    order = sorted(sites, key=lambda s: math.sqrt((s[0]+0.5)/n)+math.sqrt((s[1]+0.5)/n))
    tot_m = sum(masses.values())
    sizes = []; legals = 0; zsum = {}
    for _ in range(trials):
        sz, legal, Z = trial(n, sites, masses, order)
        sizes.append(sz); legals += legal
        for s, z in Z.items(): zsum[s] = zsum.get(s, 0.0)+z
    zmeans = [zsum[s]/trials for s in order]
    rows.append({"n": n, "sum_m": tot_m, "mean_selected": sum(sizes)/trials,
                 "ratio": (sum(sizes)/trials)/tot_m, "legal": legals, "trials": trials,
                 "Z_mean_avg": sum(zmeans)/len(zmeans),
                 "Z_mean_min": min(zmeans), "Z_mean_max": max(zmeans)})
    print(rows[-1], flush=True)
import sys as _sys
OUT = _sys.argv[1] if len(_sys.argv) > 1 else "checks-mc-results.json"
json.dump(rows, open(OUT, "w"), indent=1)
