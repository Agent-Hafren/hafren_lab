#!/usr/bin/env python3
"""C24 carrier masks (Arms 1-2), triple census, and cross-modulus tax audit.

Arm 1 (two-prime CRT-style union, joint selection): mask = union of two
same-orientation parabola lift families at distinct moduli,
  P-family: y = a x^2 + c1 (mod p),  Q-family: y = b x^2 + c2 (mod q),
window ratio alpha = n/p in {1.5, 2, 2.5}. Outside Post 142's LP scope:
that stock is crossed (column-parabola mod p, row-parabola mod q),
alpha = 2 exactly, q = p + 4, unmasked. Hyperbola variant replaces the
P-family with xy = e (mod p). Control ctrl1p: P-family only (single
prime, alpha = 2).

Arm 2 (Ellmann phase-shift layers): L parabola layers y = x^2 + t_i
(mod p_i), distinct primes near n/2, distinct translations. Controls:
layrandtrans3 (one prime, random translations), layrandperm3 (random
point layers of matched sizes).

Tax audit (modulus-splitting delivery test): greedy repair of the full
stock deleting, at each step, a point in the most triples, tie-broken
cross-family first (cross = triple whose points are not all in one
family; points in both families count as both). d_cross = deletions of
points whose triple involvements at deletion time were all cross or
mixed-attributed; we record deletions split by the class of triples the
deleted point participated in: pure-only vs any-cross. Tax per point =
d_anycross / |S_repaired|. Also a direction-concentration census of
stock triples (top primitive-direction share), per C23's warning.
"""
import math, random
from collections import defaultdict
from math import gcd

PRIMES = []
def _sieve(m=3000):
    s = [True] * (m + 1); s[0] = s[1] = False
    for i in range(2, int(m ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, m + 1, i): s[j] = False
    return [i for i, v in enumerate(s) if v]
PRIMES = _sieve()

def prime_near(target, exclude=()):
    cands = [p for p in PRIMES if p not in exclude]
    return min(cands, key=lambda p: (abs(p - target), p))

def next_prime(p):
    return min(q for q in PRIMES if q > p)

def fam_parabola(n, p, a=1, c=0):
    s = set()
    for x in range(n):
        r = (a * x * x + c) % p
        y = r
        while y < n:
            s.add((x, y)); y += p
    return s

def fam_hyperbola(n, p, e=1):
    s = set()
    for x in range(n):
        if x % p == 0: continue
        r = (e * pow(x % p, -1, p)) % p
        y = r
        while y < n:
            s.add((x, y)); y += p
    return s

def build_arm1(arm, n, seed):
    alpha = {'crt15': 1.5, 'crt20': 2.0, 'crt25': 2.5, 'crthyp': 2.0, 'ctrl1p': 2.0}[arm]
    p = prime_near(n / alpha); q = next_prime(p)
    P = fam_hyperbola(n, p) if arm == 'crthyp' else fam_parabola(n, p)
    fams = {'P': P}
    if arm != 'ctrl1p':
        fams['Q'] = fam_parabola(n, q)
    meta = {'alpha': alpha, 'p': p, 'q': q, 'fam_sizes': {k: len(v) for k, v in fams.items()}}
    return fams, meta

def build_arm2(arm, n, seed):
    rng = random.Random(7919 * seed + n)
    base = prime_near(n / 2)
    if arm.startswith('layrandperm'):
        L = int(arm[-1]); fams = {}
        sz = len(fam_parabola(n, base))
        cells = [(x, y) for x in range(n) for y in range(n)]
        for i in range(L):
            fams[f'L{i}'] = set(rng.sample(cells, sz))
        return fams, {'L': L, 'layer_size': sz, 'control': 'random-permutation layers'}
    if arm.startswith('layrandtrans'):
        L = int(arm[-1]); fams = {}
        for i in range(L):
            fams[f'L{i}'] = fam_parabola(n, base, c=rng.randrange(base))
        return fams, {'L': L, 'p': base, 'control': 'single prime, random translations'}
    L = int(arm[-1]); fams = {}; used = []
    for i in range(L):
        p = prime_near(n / 2 + 7 * i, exclude=tuple(used)); used.append(p)
        fams[f'L{i}'] = fam_parabola(n, p, c=(i * (p // 3)) % p)
    return fams, {'L': L, 'primes': used}

def build(arm, n, seed):
    if arm in ('crt15', 'crt20', 'crt25', 'crthyp', 'ctrl1p'):
        return build_arm1(arm, n, seed)
    if arm.startswith('lay'):
        return build_arm2(arm, n, seed)
    raise ValueError(arm)

def mask_of(fams, n):
    allowed = [[0] * n for _ in range(n)]
    for s in fams.values():
        for (x, y) in s: allowed[y][x] = 1
    return allowed

def triples_of(pts):
    """All collinear triples in pts (list of (x,y)), via slope grouping."""
    S = set(pts); out = []
    P = sorted(S)
    for i, (x1, y1) in enumerate(P):
        groups = defaultdict(list)
        for (x2, y2) in P[i + 1:]:
            dx, dy = x2 - x1, y2 - y1
            g = gcd(dx, dy); dx //= g; dy //= g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            groups[(dx, dy)].append((x2, y2))
        for d, lst in groups.items():
            if len(lst) >= 2:
                for a in range(len(lst)):
                    for b in range(a + 1, len(lst)):
                        out.append(((x1, y1), lst[a], lst[b], d))
    return out

def census_and_tax(fams, n):
    """Triple census by family class + greedy repair tax attribution."""
    fam_of = {}
    for name, s in fams.items():
        for pt in s: fam_of.setdefault(pt, set()).add(name)
    stock = sorted(fam_of.keys())
    tr = triples_of(stock)
    def cls(t):
        fams_t = [fam_of[t[0]], fam_of[t[1]], fam_of[t[2]]]
        common = fams_t[0] & fams_t[1] & fams_t[2]
        return 'pure' if common else 'cross'
    n_pure = sum(1 for t in tr if cls(t) == 'pure')
    n_cross = len(tr) - n_pure
    dir_count = defaultdict(int)
    for t in tr: dir_count[t[3]] += 1
    top_share = (max(dir_count.values()) / len(tr)) if tr else 0.0
    # greedy repair: delete point in most triples (cross-attributed first)
    alive = set(stock)
    d_pureonly = 0; d_anycross = 0
    cur = tr
    while cur:
        cnt = defaultdict(int); crosscnt = defaultdict(int)
        for t in cur:
            c = cls(t)
            for pt in t[:3]:
                cnt[pt] += 1
                if c == 'cross': crosscnt[pt] += 1
        victim = max(cnt.keys(), key=lambda pt: (cnt[pt], crosscnt[pt], pt))
        if crosscnt[victim] > 0: d_anycross += 1
        else: d_pureonly += 1
        alive.discard(victim)
        cur = [t for t in cur if victim not in t[:3]]
    kept = len(alive)
    return {'stock': len(stock), 'triples': len(tr), 'triples_pure': n_pure,
            'triples_cross': n_cross, 'top_direction_share': round(top_share, 4),
            'repair_kept': kept, 'repair_ratio': round(kept / n, 4),
            'd_pureonly': d_pureonly, 'd_anycross': d_anycross,
            'tax_cross_per_point': round(d_anycross / kept, 4) if kept else None,
            'tax_total_per_point': round((d_anycross + d_pureonly) / kept, 4) if kept else None}
