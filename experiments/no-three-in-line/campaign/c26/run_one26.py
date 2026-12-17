#!/usr/bin/env python3
"""C26 single combination-stone run.

Usage: run_one26.py ARM N SEED WMAX
Miner: wander_c26 (C23 wander_mask + per-cell acceptance byte qmap;
two-pass refill, pass1 accept prob q/256, pass2 accept all feasible).
Init: ../c23/inits/b0_n{n}_s{seed}{seed}_K256.json (minforb-K256) for
n<=400; c26/inits for n=600 if present, else ../c18 n600 sets.

Arms:
  base      q=255 everywhere (free wander control; C23-equivalent)
  softB05   Beatty-row soft prior s=0.5 (sacrifice rows q=128)
  softB09   Beatty-row soft prior s=0.9 (sacrifice rows q=26)
  softR09   random-row soft prior s=0.9 (control, C23 randrow10 rows)
  softP09   periodic-row soft prior s=0.9 (control, y%10==9)
  vtx1      c=1 thin-stock bias: stock q=255, else q=26
  vtx2      c=2 thin-stock bias (control)
  vtxR      random equal-size stock bias (C24 random-stock control)
  combo     softB09 x vtx1 multiplicative q
  comboOct  combo + octagon mask (C22 def)
  msB       modelset mask + softB09 (reserve, if I1 live)
  msV       modelset mask + vtx1 (reserve, if I2 live)
  msCombo   modelset mask + combo (reserve)
  brow10/randrow10/rrow10  hard-mask C23 arms (Arm 0.3 equivalence only)
Thin stock: p=largest prime <= n-1, centred X=2x-(n-1)+c, Y=2y-(n-1),
cell in stock iff Y%p == X^2%p. Beatty rows: Sturmian alpha=PHI1*0.16.
Exact verify: slope-count + independent line-walk brute force.
Atomic write; skip if output exists.
"""
import json, math, os, random, subprocess, sys, time
from collections import defaultdict
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
CAMP = os.path.dirname(HERE)
PHI1 = 0.618033988749895

def sturmian(alpha, n):
    return [math.floor((y+1)*alpha) - math.floor(y*alpha) for y in range(n)]

def primes_upto(m):
    sieve = [True]*(m+1); sieve[0:2] = [False, False]
    for i in range(2, int(m**0.5)+1):
        if sieve[i]:
            sieve[i*i::i] = [False]*len(sieve[i*i::i])
    return [i for i, v in enumerate(sieve) if v]

def stock(n, c):
    p = max(q for q in primes_upto(n) if q <= n-1)
    S = set()
    for x in range(n):
        X = 2*x-(n-1)+c; v = (X*X) % p
        for y in range(n):
            if (2*y-(n-1)) % p == v:
                S.add((x, y))
    return S, p

def build(arm, n, seed):
    rowcap = [2]*n; colcap = [2]*n
    allowed = [[1]*n for _ in range(n)]
    q = [[255]*n for _ in range(n)]
    meta = {}
    sacB = [y for y in range(n) if sturmian(PHI1*0.16, n)[y] == 1]
    rng = random.Random(1000*seed + n)
    sacR = rng.sample(range(n), round(0.1*n))
    sacP = [y for y in range(n) if y % 10 == 9]
    def rowprior(rows, qv):
        for y in rows:
            q[y] = [qv]*n
    def stockbias(S, qv):
        for y in range(n):
            for x in range(n):
                q[y][x] = 255 if (x, y) in S else qv
    def modelset():
        a1, a2, w = PHI1, math.sqrt(2)-1, 0.88
        for y in range(n):
            for x in range(n):
                if (x*a1 + y*a2) % 1.0 >= w:
                    allowed[y][x] = 0
        meta['allowed_frac'] = sum(sum(r) for r in allowed)/(n*n)
    if arm == 'base':
        pass
    elif arm == 'softB05':
        rowprior(sacB, 128); meta = {'sac_rows': len(sacB), 'q_sac': 128}
    elif arm == 'softB09':
        rowprior(sacB, 26); meta = {'sac_rows': len(sacB), 'q_sac': 26}
    elif arm == 'softR09':
        rowprior(sacR, 26); meta = {'sac_rows': len(sacR), 'q_sac': 26}
    elif arm == 'softP09':
        rowprior(sacP, 26); meta = {'sac_rows': len(sacP), 'q_sac': 26}
    elif arm in ('vtx1', 'vtx2'):
        c = 1 if arm == 'vtx1' else 2
        S, p = stock(n, c); stockbias(S, 26)
        meta = {'c': c, 'p': p, 'stock_size': len(S), 'q_other': 26}
    elif arm == 'vtxR':
        S1, p = stock(n, 1)
        rng2 = random.Random(777000 + 1000*seed + n)
        cells = [(x, y) for y in range(n) for x in range(n)]
        S = set(rng2.sample(cells, len(S1))); stockbias(S, 26)
        meta = {'stock_size': len(S), 'q_other': 26, 'matched_to': 'c1'}
    elif arm in ('combo', 'comboOct', 'msCombo'):
        S, p = stock(n, 1)
        for y in range(n):
            qy = 26 if y in sacB else 255
            for x in range(n):
                q[y][x] = round(qy * (255 if (x, y) in S else 26) / 255)
        meta = {'c': 1, 'p': p, 'stock_size': len(S), 'sac_rows': len(sacB)}
        if arm == 'comboOct':
            for y in range(n):
                for x in range(n):
                    dx = x + 0.5 - n/2; dy = y + 0.5 - n/2
                    if abs(dx) + abs(dy) > n - 0.25*n:
                        allowed[y][x] = 0
            meta['allowed_frac'] = sum(sum(r) for r in allowed)/(n*n)
        if arm == 'msCombo':
            modelset()
    elif arm == 'msB':
        modelset(); rowprior(sacB, 26); meta['sac_rows'] = len(sacB)
    elif arm == 'msV':
        modelset(); S, p = stock(n, 1); stockbias(S, 26)
        meta.update({'c': 1, 'p': p, 'stock_size': len(S)})
    elif arm in ('brow10', 'randrow10', 'rrow10'):
        rows = {'brow10': sacB, 'randrow10': sacR, 'rrow10': sacP}[arm]
        for y in rows:
            allowed[y] = [0]*n
        meta = {'sacrificed': len(rows)}
    else:
        raise ValueError(arm)
    return rowcap, colcap, allowed, q, meta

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
            (x1, y1), (x2, y2) = L[i], L[j]
            dx, dy = x2-x1, y2-y1
            g = gcd(abs(dx), abs(dy)); dx//=g; dy//=g
            x, y = x2+dx, y2+dy
            while 0 <= x < n and 0 <= y < n:
                if (x, y) in S: t += 1
                x += dx; y += dy
    return t

def load_init(n, seed):
    p = os.path.join(CAMP, 'c23', 'inits', f'b0_n{n}_s{seed}{seed}_K256.json')
    if os.path.exists(p):
        d = json.load(open(p)); return [tuple(q) for q in d['set']], os.path.basename(p)
    p = os.path.join(HERE, 'inits', f'b0_n{n}_s{seed}{seed}_K256.json')
    if os.path.exists(p):
        d = json.load(open(p)); return [tuple(q) for q in d['set']], os.path.basename(p)
    # n=600 fallback: C18 n600 sets as inits (seed1->empty_s1, seed2->empty_s2, seed3->mix6_s1)
    m = {1: 'n600_empty_s1.json', 2: 'n600_empty_s2.json', 3: 'n600_mix6_s1.json'}
    p = os.path.join(CAMP, 'c18', m[seed])
    d = json.load(open(p)); return [tuple(q) for q in d['set']], 'c18/' + m[seed]

def main():
    arm, n, seed, wmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs(os.path.join(HERE, 'sets'), exist_ok=True)
    outpath = os.path.join(HERE, f"sets/{arm}_n{n}_s{seed}_w{wmax}.json")
    if os.path.exists(outpath):
        print('cached', outpath); return
    rowcap, colcap, allowed, q, meta = build(arm, n, seed)
    pts, initname = load_init(n, seed)
    meta['init'] = initname
    inp = f"{n} {wmax} {seed} 6\n"
    inp += " ".join(map(str, rowcap)) + "\n"
    inp += " ".join(map(str, colcap)) + "\n"
    inp += f"{len(pts)}\n" + "\n".join(f"{x} {y}" for x, y in pts) + "\n"
    inp += "\n".join("".join(str(b) for b in row) for row in allowed) + "\n"
    inp += "\n".join("".join(f"{v:02x}" for v in row) for row in q) + "\n"
    t0 = time.time()
    r = subprocess.run([os.path.join(HERE, 'wander_c26')], input=inp,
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
    print(f"{arm} n={n} s={seed} w={wmax} size={size} ratio={size/n:.4f} wall={wall:.1f}s")

if __name__ == '__main__':
    main()
