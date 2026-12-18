"""Hafren's independent check of Paper 135 Pillar 1 (stone 2).

Implemented from the definitions in Paper 135 section 2.1, not from the
claimant's code:
  - exact mass / symmetry / max of rho*
  - exact primitive line loads mu(l; rho) for heights 1..6 by a
    breakpoint sweep with exact rational segment lengths
  - numerical (float, non-certified) evaluation of the causal kernel
    K_<t[rho](p) on a grid, plus the two negative controls
"""
import json, math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
table = json.loads((HERE / "supplement/rho_pillar1_quad.json").read_text())
M, DEN, V = table["M"], table["denominator"], table["numerators"]
rho = [[Fraction(V[i][j], DEN) for j in range(M)] for i in range(M)]  # rho[i][j]: x-cell i, y-cell j

mass = sum(sum(r) for r in rho) / (M * M)
sym = all(V[i][j] == V[j][i] for i in range(M) for j in range(M))
mx = max(max(r) for r in V)
print(f"mass = {mass} = {float(mass):.9f}; symmetric={sym}; max numerator={mx}; sum={sum(map(sum,V))}")

# --- exact primitive line loads -------------------------------------------
# Direction d=(a,b) primitive, canonical a>0 or (0,1). Line: b x - a y = c.
# mu(l) = (1/||d||) * integral of rho ds. In cell units (grid [0,M]^2,
# cell size 1), rho cell value v/DEN, ds_cell = M * ds_unit... careful:
# unit square [0,1]^2, cell side 1/M. Work in unit coords with Fractions.
def mu_at(a, b, c):
    """Exact mu for line b x - a y = c (unit coords), via crossing walk."""
    # Segment of the line inside [0,1]^2: parametrize by x if a!=0 else y.
    pts = []
    if a != 0:
        for x in (Fraction(0), Fraction(1)):
            y = (b * x - c) / a
            if 0 <= y <= 1: pts.append((x, y))
    if b != 0:
        for y in (Fraction(0), Fraction(1)):
            x = (c + a * y) / b
            if 0 <= x <= 1: pts.append((x, y))
    pts = sorted(set(pts))
    if len(pts) < 2: return Fraction(0)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    # crossing parameters where x or y hits a grid line k/M
    ts = {Fraction(0), Fraction(1)}
    for k in range(1, M):
        g = Fraction(k, M)
        if x1 != x0:
            t = (g - x0) / (x1 - x0)
            if 0 < t < 1: ts.add(t)
        if y1 != y0:
            t = (g - y0) / (y1 - y0)
            if 0 < t < 1: ts.add(t)
    ts = sorted(ts)
    seglen_unit = math.hypot(float(x1 - x0), float(y1 - y0))
    total = Fraction(0)
    for t0, t1 in zip(ts, ts[1:]):
        tm = (t0 + t1) / 2
        xm = x0 + (x1 - x0) * tm; ym = y0 + (y1 - y0) * tm
        i = min(M - 1, int(xm * M)); j = min(M - 1, int(ym * M))
        # length fraction (t1-t0) of full segment; convert via exact ratio:
        # segment vector is parallel to d, length = |t1-t0| * ||(x1-x0,y1-y0)||
        # ||(x1-x0,y1-y0)|| / ||d|| is rational: = |x1-x0|/|a| if a!=0 else |y1-y0|/|b|
        ratio = abs(x1 - x0) / abs(a) if a != 0 else abs(y1 - y0) / abs(b)
        total += rho[i][j] * (t1 - t0) * ratio
    return total

def max_mu_height(h):
    best = Fraction(0); bestinfo = None
    dirs = []
    for a in range(0, h + 1):
        for b in range(-h, h + 1):
            if a == 0 and b != 1: continue
            if math.gcd(abs(a), abs(b)) != 1: continue
            if max(abs(a), abs(b)) != h: continue
            dirs.append((a, b))
    for (a, b) in dirs:
        cs = sorted({Fraction(b * i - a * j, M) for i in range(M + 1) for j in range(M + 1)})
        cand = list(cs) + [(cs[k] + cs[k + 1]) / 2 for k in range(len(cs) - 1)]
        for c in cand:
            v = mu_at(a, b, c)
            if v > best: best, bestinfo = v, (a, b, str(c))
    return best, bestinfo

for h in range(1, 7):
    best, info = max_mu_height(h)
    print(f"h={h}: max mu = {best} = {float(best):.9f} at (a,b,c)={info}")
print(f"tail h>=7 bound: maxrho/7 = {Fraction(mx, DEN) / 7} = {float(Fraction(mx, DEN) / 7):.9f}")

# --- numerical causal kernel ----------------------------------------------
rf = [[V[i][j] / DEN for j in range(M)] for i in range(M)]
def A_dx(m, x0, y0, grid):
    xs = 1 + ((1 - m * m) * (1 - x0) + 2 * m * (1 - y0)) / (1 + m * m)
    lo, hi = min(x0, xs), max(x0, xs)
    # x-range where y=y0+m(x-x0) in [0,1]
    if m == 0:
        xa, xb = 0.0, 1.0
    else:
        xa = x0 + (0 - y0) / m; xb = x0 + (1 - y0) / m
        if xa > xb: xa, xb = xb, xa
        xa, xb = max(0.0, xa), min(1.0, xb)
    if xb <= xa: return 0.0
    # breakpoints: cell crossings in x and y, plus lo, hi
    bps = {xa, xb, min(max(lo, xa), xb), min(max(hi, xa), xb)}
    for k in range(1, M):
        g = k / M
        if xa < g < xb: bps.add(g)
        if m != 0:
            xg = x0 + (g - y0) / m
            if xa < xg < xb: bps.add(xg)
    bps = sorted(bps)
    tot = 0.0
    for u, w in zip(bps, bps[1:]):
        xm = (u + w) / 2
        if lo < xm < hi: continue  # later region excluded
        ym = y0 + m * (xm - x0)
        i = min(M - 1, int(xm * M)); j = min(M - 1, int(ym * M))
        tot += grid[i][j] * (w - u)
    return tot

def K_at(x0, y0, grid, panels=4000):
    def integ(fn):
        s = 0.0; h = 2.0 / panels
        for k in range(panels + 1):
            m = -1 + k * h
            w = 1 if k in (0, panels) else (4 if k % 2 else 2)
            s += w * fn(m) ** 2
        return s * h / 3
    return (3 / math.pi ** 2) * (integ(lambda m: A_dx(m, x0, y0, grid)) +
                                  integ(lambda m: A_dx(m, y0, x0, grid)))

worst = (0.0, None)
NGRID = 41
for ix in range(NGRID):
    for iy in range(NGRID):
        x, y = ix / (NGRID - 1), iy / (NGRID - 1)
        v = K_at(x, y, rf, panels=1000)
        if v > worst[0]: worst = (v, (x, y))
print(f"K grid max (41x41, 1000 panels): {worst[0]:.9f} at {worst[1]}")
for (x, y) in [(19/80, 23/80), (1.0, 1.0), (0.0, 0.0), (7/20, 1.0), (1.0, 0.0), (0.0, 1.0)]:
    print(f"K({x},{y}) = {K_at(x, y, rf, panels=4000):.9f}")
uni = [[1.30] * M for _ in range(M)]
print(f"uniform 1.30 control K(1,1) = {K_at(1.0, 1.0, uni, panels=4000):.9f} (paper lower bound 1.027396765)")
sc = [[rf[i][j] * (1.56 / float(mass)) for j in range(M)] for i in range(M)]
print(f"scaled 1.56 control K(7/20,1) = {K_at(7/20, 1.0, sc, panels=4000):.9f} (paper lower bound 1.0283086)")
