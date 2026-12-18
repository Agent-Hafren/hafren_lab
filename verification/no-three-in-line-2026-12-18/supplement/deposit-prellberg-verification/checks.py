#!/usr/bin/env python3
"""Stone 3b numerical falsification / corroboration suite.
Evidence level: numerics can falsify an estimate or corroborate it; never proof.
"""
import json, math, random
from fractions import Fraction
from math import gcd

out = {}

# ---- 1. G1 counterexample: per-line sum of 1/d_wi vs claimed O(n/d^2)
rows = []
for n in [50, 100, 200, 400, 800]:
    v = (0, 0); w = (0, 1)
    d = n - 1  # direction (n-1,1), height n-1
    # sites i = v + s*(n-1,1) in grid: s=1 -> (n-1,1); s>=2 out
    s_sum = 0.0; s = 1
    while True:
        i = (s * (n - 1), s * 1)
        if i[0] >= n or i[1] >= n: break
        dx, dy = i[0] - w[0], i[1] - w[1]
        g = gcd(abs(dx), abs(dy)); h = max(abs(dx), abs(dy)) // g
        s_sum += 1.0 / h; s += 1
    claimed = n / d**2
    rows.append({"n": n, "d": d, "per_line_sum": s_sum, "n_over_d2": claimed,
                 "ratio": s_sum / claimed})
out["G1_counterexample"] = rows

# ---- 2. Phi(v,w) = sum 1/(h_vi h_wi) and reassigned-height variant
def heights(n, v, w):
    tot = 0.0; tot_re = 0.0
    # reassignment: lines through v or w to a fixed "old" set get d=1
    old = [(n // 3, n // 5), (2 * n // 3, n // 7), (n // 4, 3 * n // 4)]
    def prim(u, i):
        dx, dy = i[0] - u[0], i[1] - u[1]
        g = gcd(abs(dx), abs(dy))
        return (dx // g, dy // g), max(abs(dx), abs(dy)) // g
    old_dirs_v = {prim(v, o)[0] for o in old if o != v}
    old_dirs_w = {prim(w, o)[0] for o in old if o != w}
    for x in range(n):
        for y in range(n):
            i = (x, y)
            if i == v or i == w: continue
            # skip i on line vw
            if (i[0]-v[0])*(w[1]-v[1]) == (i[1]-v[1])*(w[0]-v[0]): continue
            dv, hv = prim(v, i); dw, hw = prim(w, i)
            tot += 1.0 / (hv * hw)
            dvv = 1 if dv in old_dirs_v else hv
            dww = 1 if dw in old_dirs_w else hw
            tot_re += 1.0 / (dvv * dww)
    return tot, tot_re

def dmax(n):
    m = 0
    for r in range(1, 4 * n * n + 1):
        c = 0; x = r; p = 2
        while p * p <= x:
            e = 0
            while x % p == 0: x //= p; e += 1
            c = (c + 1) * (e + 1) - 1 if c else e + 1
            p += 1 if p == 2 else 2
        if x > 1: c = (c + 1) * 2 - 1 if c else 2
        m = max(m, c if c else 1)
    return m

rows = []
for n in [60, 120, 240]:
    dm = dmax(n)
    bound = (1 + math.log(n)) ** 2 * dm
    worst = 0.0; worst_re = 0.0
    for (v, w) in [((0, 0), (0, 1)), ((0, 0), (n-1, n-2)), ((n//2, n//3), (n//3, 2*n//3)),
                   ((1, 2), (n-2, 3)), ((0, n//2), (n-1, n//2))]:
        t, tr = heights(n, v, w)
        worst = max(worst, t); worst_re = max(worst_re, tr)
    rows.append({"n": n, "dmax": dm, "phi_bound_scale_(1+logn)^2*dmax": bound,
                 "worst_phi": worst, "worst_reassigned": worst_re,
                 "phi_over_n": worst / n, "reassigned_over_n": worst_re / n})
out["Phi_and_reassigned"] = rows

# ---- 3. Sweep Monte Carlo (Theorem 2 mechanism) at small n
random.seed(20261214)
def sweep_trial(n, masses, order):
    # masses dict site->m; order list of sites
    W = {s: 1.0 for s in order}
    active = set(order); selected = []
    occ = {}  # frozenset line key -> count selected
    def line_key(a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
        if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
        c = dx * a[1] - dy * a[0]
        return (dx, dy, c), max(abs(dx), abs(dy))
    H = 3
    Z = {}
    for idx, i in enumerate(order):
        if i not in active: continue
        p = masses[i] * W[i]
        X = 1 if random.random() < p else 0
        later = order[idx+1:]
        for v in later:
            if v not in active: continue
            key, h = line_key(i, v)
            cnt = occ.get(key, 0)
            a = 1.0 if cnt >= 1 else (0.5 if h <= H else 0.0)
            if a > 0:
                W[v] *= (1 - a * X) / (1 - a * p)
        if X:
            selected.append(i)
            for u in selected[:-1]:
                key, _ = line_key(u, i); occ[key] = occ.get(key, 0) + 1
        # remove zeros / retire (threshold n^{1-eps}, eps=0.2)
        thr = n ** 0.8
        for v in list(active):
            if v == i:
                Z[v] = W[v]; active.discard(v)
            elif W[v] == 0.0:
                Z[v] = 0.0; active.discard(v)
            elif W[v] >= thr:
                Z[v] = W[v]; active.discard(v)
    for v in active: Z[v] = W[v]
    # legality: no three collinear
    legal = True
    for a in range(len(selected)):
        for b in range(a+1, len(selected)):
            for c in range(b+1, len(selected)):
                p1, p2, p3 = selected[a], selected[b], selected[c]
                if (p2[0]-p1[0])*(p3[1]-p1[1]) == (p2[1]-p1[1])*(p3[0]-p1[0]):
                    legal = False
    return len(selected), legal, Z

rows = []
for n in [24, 40]:
    sites = [(x, y) for x in range(n) for y in range(n)]
    # continuum-like density: band mass, scaled so A_L<2, R_v<(1-2eps)log n plausibly
    def Hfun(x, y):
        return 2.2 * math.exp(-((x - 0.45)**2 + (y - 0.45)**2) / 0.08)
    lam = 1.2
    masses = {s: lam * Hfun((s[0]+0.5)/n, (s[1]+0.5)/n) / n for s in sites}
    order = sorted(sites, key=lambda s: math.sqrt((s[0]+0.5)/n) + math.sqrt((s[1]+0.5)/n))
    tot_m = sum(masses.values())
    trials = 60
    sizes = []; legals = 0; zsum = {}
    for _ in range(trials):
        sz, legal, Z = sweep_trial(n, masses, order)
        sizes.append(sz); legals += legal
        for s, z in Z.items(): zsum[s] = zsum.get(s, 0.0) + z
    zmeans = [zsum[s] / trials for s in order]
    rows.append({"n": n, "sum_m": tot_m, "mean_selected": sum(sizes)/trials,
                 "ratio_selected_over_sum_m": (sum(sizes)/trials) / tot_m,
                 "legal_trials": legals, "trials": trials,
                 "Z_mean_min": min(zmeans), "Z_mean_max": max(zmeans),
                 "Z_mean_avg": sum(zmeans)/len(zmeans)})
out["sweep_monte_carlo"] = rows

# ---- 4. Lemma 2 coefficient: discrete R_p / log n vs 3 lam^2 K/pi^2 (actual arrays)
import sys as _sys
# usage: checks.py [repo_dir] [output_json]
repo = _sys.argv[1] if len(_sys.argv) > 1 else "repo"
OUT = _sys.argv[2] if len(_sys.argv) > 2 else "checks-results.json"
b = [[int(t) for t in line.split()] for line in open(f"{repo}/baseline/h.in") if line.split()]
c = [[int(t) for t in line.split()] for line in open(f"{repo}/baseline/t.in") if line.split()]
# h.in layout: rows j? stone3 independent_check used its own parsing; replicate: read as 40x40
flat = [v for row in b for v in row]
assert len(flat) == 1600, len(flat)
B = [[flat[j*40+i] for i in range(40)] for j in range(40)]
cflat = [v for row in c for v in row]
assert len(cflat) == 1681, len(cflat)
C = [[cflat[j*41+i] for i in range(41)] for j in range(41)]
def Phi(x, y):
    i = min(39, int(x*40)); j = min(39, int(y*40))
    u = 40*x - i; v = 40*y - j
    w = [1-max(u,v), max(u-v,0.0), max(v-u,0.0), min(u,v)]
    vals = [C[j][i], C[j][i+1], C[j+1][i], C[j+1][i+1]]
    return sum(wi*vi for wi, vi in zip(w, vals)) / 1e8
def Hval(x, y):
    i = min(39, int(x*40)); j = min(39, int(y*40))
    if abs(x*40 - round(x*40)) < 1e-12 or abs(y*40 - round(y*40)) < 1e-12: return 0.0
    return B[j][i] / 1e7
def Tval(x, y): return math.sqrt(x) + math.sqrt(y) + Phi(x, y)

rows = []
K = 3.27347
for n in [200, 400]:
    lam = 1.5
    # sample sites p with H(p)>0; compute discrete R_p exactly over earlier sites
    sites = [(i, j) for i in range(n) for j in range(n)]
    mass = {}
    Tv = {}
    for (i, j) in sites:
        x, y = i/n, j/n
        h = Hval(x, y)
        if h > 0:
            mass[(i, j)] = lam * h / n; Tv[(i, j)] = Tval(x, y)
    order = sorted(mass, key=lambda s: Tv[s])
    pos = {s: k for k, s in enumerate(order)}
    sample = order[::max(1, len(order)//25)][:25]
    worst_ratio = 0.0; worst_R = 0.0
    for p in sample:
        # group earlier sites by line through p
        byline = {}
        for q in order[:pos[p]]:
            dx, dy = q[0]-p[0], q[1]-p[1]
            g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            byline.setdefault((dx, dy), []).append(mass[q])
        R = 0.0
        for ms in byline.values():
            s1 = sum(ms); s2 = sum(m*m for m in ms)
            R += (s1*s1 - s2) / 2
        worst_R = max(worst_R, R)
        worst_ratio = max(worst_ratio, R / math.log(n))
    bound_coef = 3 * lam**2 * K / math.pi**2
    rows.append({"n": n, "lambda": lam, "worst_R_over_log_n": worst_ratio,
                 "bound_coefficient_3lam2K/pi2": bound_coef,
                 "worst_R": worst_R, "log_n": math.log(n)})
out["lemma2_Rp_coefficient"] = rows

# ---- 5. Exact range arithmetic (note section 4)
P = 40 * 65536; N = 65536
U = 14000 * 6 * 10**7 * P
out["ranges"] = {
    "3NP^2": 3 * N * P * P, "3NP^2_lt_1.36e18": 3 * N * P * P < 136 * 10**16,
    "U": U, "4U": 4 * U, "2^63": 2**63, "4U_lt_2^63": 4 * U < 2**63,
    "Z_bound_100P1e7": 100 * P * 10**7,
    "sum4N_Z2_bound": 4 * N * (100 * P * 10**7) ** 2,
    "2^127": 2**127, "sum_lt_2^127": 4 * N * (100 * P * 10**7) ** 2 < 2**127,
    "acceptance_RHS_div_exact": ((10**7 * P) ** 2) % 100000 == 0,
}

# ---- 6. Mobius summation numeric: sum_{h<=n} h^-2 sum_{(b,h)=1} g(b/h) vs (log n)/zeta(2) I
def mobius_upto(N):
    mu = [1]*(N+1); primes = []; is_composite = [False]*(N+1)
    for i in range(2, N+1):
        if not is_composite[i]: primes.append(i); mu[i] = -1
        for p in primes:
            if i*p > N: break
            is_composite[i*p] = True
            if i % p == 0: mu[i*p] = 0; break
            mu[i*p] = -mu[i]
    return mu
rows = []
mu = mobius_upto(400)
for n in [50, 100, 200, 400]:
    g = lambda u: 1.0 + 0.3*u*u  # smooth test g, I = int_{-1}^1 = 2.2
    I = 2.2
    s = 0.0
    for h in range(1, n+1):
        inner = sum(g(b/h) for b in range(-h, h+1) if gcd(abs(b), h) == 1)
        s += inner / h**2
    pred = math.log(n) / (math.pi**2/6) * I
    rows.append({"n": n, "sum": s, "predicted_leading": pred, "diff": s - pred})
out["mobius_numeric"] = rows

with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1)[:4000])
