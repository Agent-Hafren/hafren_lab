#!/usr/bin/env python3
"""C23 single aperiodic-construction run.

Usage: run_one.py ARM N SEED WMAX
Arms (mask/caps in full square; miner wander_mask modeset 6):
  square     no restriction (matched baseline)
  brow05/10/15/20  Beatty row sacrifice, Sturmian alpha=0.618033988749895*c
                   c=0.08/0.16/0.24/0.32 (densities ~0.049/0.099/0.148/0.198)
  brow10cap1 Beatty rows density ~0.099 capped at 1 point (soft sacrifice)
  fibcap     Sturmian alpha=1/phi^2=0.381966 rows capped at 1 (Fibonacci density)
  rrow10     rational control: sacrifice y%10==9 (periodic, density 0.1)
  randrow10  random control: exactly round(0.1n) sacrificed rows (seeded)
  bcol10     Beatty column sacrifice alpha~0.099
  bboth05    Beatty rows+cols alpha~0.049 each
  modelset   cut-and-project mask: frac(x*a1+y*a2)<0.88, a1=phi-1, a2=sqrt2-1
  bseed      no mask; init = two Beatty graphs (tests seeding vs masking)
Init (all arms except bseed): inits/b0_n{n}_s{seed}11_K256.json (minforb-K256, C17),
mask-filtered by miner feasibility. Exact verify: slope-count triple counter
(primary) + independent line-walk brute force (cross-check). Atomic write,
skip if output exists.
"""
import json, math, os, random, subprocess, sys, time
from collections import defaultdict
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
PHI1 = 0.618033988749895  # phi-1 = 1/phi

def sturmian(alpha, n):
    return [math.floor((y+1)*alpha) - math.floor(y*alpha) for y in range(n)]

def build(arm, n, seed):
    rowcap = [2]*n; colcap = [2]*n
    allowed = [[1]*n for _ in range(n)]
    meta = {}
    if arm == 'square' or arm == 'bseed':
        pass
    elif arm in ('brow05','brow10','brow15','brow20'):
        c = {'brow05':0.08,'brow10':0.16,'brow15':0.24,'brow20':0.32}[arm]
        alpha = PHI1*c; s = sturmian(alpha, n)
        for y in range(n):
            if s[y] == 1: allowed[y] = [0]*n
        meta = {'alpha': alpha, 'sacrificed': sum(s)}
    elif arm == 'brow10cap1':
        alpha = PHI1*0.16; s = sturmian(alpha, n)
        for y in range(n):
            if s[y] == 1: rowcap[y] = 1
        meta = {'alpha': alpha, 'capped': sum(s)}
    elif arm == 'fibcap':
        alpha = 0.3819660112501051; s = sturmian(alpha, n)
        for y in range(n):
            if s[y] == 1: rowcap[y] = 1
        meta = {'alpha': alpha, 'capped': sum(s)}
    elif arm == 'rrow10':
        sac = [y for y in range(n) if y % 10 == 9]
        for y in sac: allowed[y] = [0]*n
        meta = {'sacrificed': len(sac)}
    elif arm == 'randrow10':
        rng = random.Random(1000*seed + n)
        k = round(0.1*n); sac = rng.sample(range(n), k)
        for y in sac: allowed[y] = [0]*n
        meta = {'sacrificed': k}
    elif arm == 'bcol10':
        alpha = PHI1*0.16; s = sturmian(alpha, n)
        for x in range(n):
            if s[x] == 1:
                for y in range(n): allowed[y][x] = 0
        meta = {'alpha': alpha, 'sacrificed': sum(s)}
    elif arm == 'bboth05':
        alpha = PHI1*0.08; s = sturmian(alpha, n)
        for y in range(n):
            if s[y] == 1: allowed[y] = [0]*n
        for x in range(n):
            if s[x] == 1:
                for y in range(n): allowed[y][x] = 0
        meta = {'alpha': alpha, 'sacrificed': sum(s)}
    elif arm == 'modelset':
        a1, a2, w = PHI1, math.sqrt(2)-1, 0.88
        for y in range(n):
            for x in range(n):
                if (x*a1 + y*a2) % 1.0 >= w: allowed[y][x] = 0
        meta = {'a1': a1, 'a2': a2, 'window': w,
                'allowed_frac': sum(sum(r) for r in allowed)/(n*n)}
    else:
        raise ValueError(arm)
    return rowcap, colcap, allowed, meta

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

def brute(pts, n):
    S = set(tuple(p) for p in pts); L = sorted(S); t = 0
    for i in range(len(L)):
        for j in range(i+1, len(L)):
            (x1,y1),(x2,y2) = L[i], L[j]
            dx, dy = x2-x1, y2-y1
            g = gcd(abs(dx), abs(dy)); dx//=g; dy//=g
            x, y = x2+dx, y2+dy
            while 0 <= x < n and 0 <= y < n:
                if (x, y) in S: t += 1
                x += dx; y += dy
    return t

def main():
    arm, n, seed, wmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs(os.path.join(HERE, 'sets'), exist_ok=True)
    outpath = os.path.join(HERE, f"sets/{arm}_n{n}_s{seed}.json")
    if os.path.exists(outpath):
        print('cached', outpath); return
    rowcap, colcap, allowed, meta = build(arm, n, seed)
    if arm == 'bseed':
        pts = []
        for i in range(n):
            y1 = math.floor(i*PHI1); pts.append((i, y1)); pts.append((i, n-1-y1))
        pts = sorted(set(pts))
    else:
        d = json.load(open(os.path.join(HERE, f"inits/b0_n{n}_s{seed}{seed}_K256.json")))
        pts = [tuple(p) for p in d['set']]
    # C input order: header, rowcap, colcap, k, points, mask lines
    inp = f"{n} {wmax} {seed} 6\n"
    inp += " ".join(map(str, rowcap)) + "\n"
    inp += " ".join(map(str, colcap)) + "\n"
    inp += f"{len(pts)}\n" + "\n".join(f"{x} {y}" for x, y in pts) + "\n"
    inp += "\n".join("".join(str(b) for b in row) for row in allowed) + "\n"
    t0 = time.time()
    r = subprocess.run([os.path.join(HERE, 'wander_mask')], input=inp,
                       capture_output=True, text=True)
    wall = time.time() - t0
    assert r.returncode == 0, r.stderr[:800]
    rows = r.stdout.strip().splitlines()
    size = int(rows[0])
    S = [tuple(map(int, row.split())) for row in rows[1:1+size]]
    assert len(S) == size and len(set(S)) == size
    assert all(allowed[y][x] == 1 for x, y in S), "point outside mask"
    rc = defaultdict(int); cc = defaultdict(int)
    for x, y in S: rc[y] += 1; cc[x] += 1
    assert all(rc[y] <= rowcap[y] for y in range(n))
    assert all(cc[x] <= colcap[x] for x in range(n))
    t = verify(S); tb = brute(S, n)
    assert t == 0 and tb == 0, (t, tb)
    ckpts = [ln.split() for ln in r.stderr.splitlines() if ln.startswith('CKPT')]
    out = {'arm': arm, 'n': n, 'seed': seed, 'wmax': wmax, 'size': size,
           'ratio': size/n, 'triples': 0, 'brute_triples': 0, 'wall_s': wall,
           'meta': meta, 'ckpts': ckpts, 'set': [list(p) for p in S]}
    tmp = outpath + '.tmp'
    json.dump(out, open(tmp, 'w')); os.replace(tmp, outpath)
    print(f"{arm} n={n} s={seed} size={size} ratio={size/n:.4f} wall={wall:.1f}s")

if __name__ == '__main__':
    main()
