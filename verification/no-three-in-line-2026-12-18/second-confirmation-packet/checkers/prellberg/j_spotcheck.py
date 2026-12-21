#!/usr/bin/env python3
"""Stone 3 independent numerical spot-check of J(p) <= K=3.27347.
J(p) = int_0^pi ( int_R F_p(p + t e_theta) dt )^2 dtheta,
F_p(q) = H(q) 1{T(q) <= T(p)}, T = sqrt(x)+sqrt(y)+Phi.
Numerical quadrature only (spot check, not a certificate)."""
import math, random, json, sys

# usage: j_spotcheck.py [repo_baseline_dir] [output_json]
BASE = sys.argv[1] if len(sys.argv) > 1 else "repo/baseline"
OUT = sys.argv[2] if len(sys.argv) > 2 else "j_spotcheck_results.json"
import numpy as np

def load(name):
    with open(f"{BASE}/{name}") as f:
        return np.array([[int(x) for x in line.split()] for line in f if line.strip()], dtype=float)

b = load("h.in") / 1e7          # b[j,i]
c = load("t.in") / 1e8          # c[j,i] at nodes (i/40, j/40)

def Phi(x, y):
    # vectorized over arrays x,y in [0,1]
    u = np.clip(40 * x, 0, 39.999999); v = np.clip(40 * y, 0, 39.999999)
    i = np.floor(u).astype(int); j = np.floor(v).astype(int)
    fu = u - i; fv = v - j
    w_sw = 1 - np.maximum(fu, fv); w_se = np.maximum(fu - fv, 0)
    w_nw = np.maximum(fv - fu, 0); w_ne = np.minimum(fu, fv)
    return (w_sw * c[j, i] + w_se * c[j, i + 1] + w_nw * c[j + 1, i] + w_ne * c[j + 1, i + 1])

def Hval(x, y):
    i = np.clip(np.floor(40 * x).astype(int), 0, 39); j = np.clip(np.floor(40 * y).astype(int), 0, 39)
    return b[j, i]

def Tval(x, y):
    return np.sqrt(np.clip(x, 0, None)) + np.sqrt(np.clip(y, 0, None)) + Phi(x, y)

def J_at(px, py, ntheta=360, nt=1200, scale=1.0):
    Tp = float(Tval(np.array([px]), np.array([py]))[0])
    thetas = (np.arange(ntheta) + 0.5) * math.pi / ntheta
    ts = (np.arange(nt) + 0.5) * (2.0 / nt) - 1.0   # t in (-1,1), chord within unit square <= sqrt2; use 1.5 range
    ts = (np.arange(nt) + 0.5) * (3.0 / nt) - 1.5
    dt = 3.0 / nt
    total = 0.0
    for th in thetas:
        ex, ey = math.cos(th), math.sin(th)
        xs = px + ts * ex; ys = py + ts * ey
        inside = (xs > 0) & (xs < 1) & (ys > 0) & (ys < 1)
        if not inside.any(): continue
        xs_c = np.clip(xs, 0, 0.999999); ys_c = np.clip(ys, 0, 0.999999)
        vals = np.where(inside & (Tval(xs_c, ys_c) <= Tp), Hval(xs_c, ys_c) * scale, 0.0)
        chord = vals.sum() * dt
        total += chord * chord
    return total * math.pi / ntheta

random.seed(20261214)
pos = [(i, j) for j in range(40) for i in range(40) if b[j, i] > 0]
pts = [((i + 0.5) / 40, (j + 0.5) / 40) for (i, j) in pos[::7]]
pts += [(random.random(), random.random()) for _ in range(40)]
pts = [p for p in pts if Hval(np.array([p[0]]), np.array([p[1]]))[0] > 0]

res = []
for (px, py) in pts:
    res.append((J_at(px, py), px, py))
res.sort(reverse=True)
top = res[:8]
print("top J estimates:", [(round(v, 4), round(x, 3), round(y, 3)) for v, x, y in top])
K = 3.27347
out = {"K": K, "n_points": len(res), "max_J_est": top[0][0],
       "top8": [{"J": v, "x": x, "y": y} for v, x, y in top],
       "all_below_K": bool(top[0][0] < K)}
# negative control: rescale density x1.05 -> J x1.1025 at worst point (exact scaling)
v0, x0, y0 = top[0]
out["control_rescale_1.05_J"] = v0 * 1.05**2
out["control_exceeds_K"] = bool(v0 * 1.05**2 > K)
# finer quadrature at worst point
out["worst_point_fine_J"] = J_at(x0, y0, ntheta=720, nt=2400)
print(json.dumps(out, indent=2))
with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
