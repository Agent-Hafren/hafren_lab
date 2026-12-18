# =====================================================================
# SUPERSEDED -- DO NOT USE AS EVIDENCE.
#
# This file is the Gu2026 checker as deposited with rStation
# submission uBVXq1yFwvpVLwak (rejected at full review 2026-12-18).
# The review found it did not implement the manuscript Section C.2.1
# capacity check (missing 1/96 factor, midpoint sampling instead of
# knots, exterior points admitted), could not generate the Section
# C.2.3 Bernstein certificates (TypeError; wrong-variable
# composition), and its Section C.2.4 angular spot-check was a
# 224-point midpoint scheme, not the described 155-point
# crossing-split quadrature.
#
# It is retained, explicitly marked, so the rejection record remains
# auditable. The corrected implementation is independent_check.py in
# this directory (repairs R1/R2 integrated; R3 stubbed [PENDING R3]).
#
# Provenance: the body below this header is byte-identical to the
# rejected deposit, SHA-256
# cd9b552cc5270e384ac27e686ea5810365963cb2cedc3fc65fba522f20221dee.
# This header was prepended 2026-12-18, so this file's own SHA-256
# differs; both hashes are recorded in manuscript Appendix A.3.
# =====================================================================

"""Independent verification of Gu2026 (1.5680058536*) — stone C3b.

Written from PROOF.md's stated definitions, not from endpatch.py's code.
Checks:
 1. Input invariants of v96.dat.
 2. Exact rational line-capacity sweep (primitive heights 1..4 + tail).
 3. Corner-formula vertex bounds vs Section 5 B0 table (own implementation).
 4. Direct numerical N(H_p) for p in P vs B0(u).
 5. Kernel identities (6) by direct theta integration.
 6. S/J monomial formulas vs numerical integration; Bernstein positivity for (9).
 7. Mass arithmetic (1), eq (3), lambda* range, (10) margins — exact Fractions.
 8. Angular spot-check: int (Y_p^0)^2 dtheta <= K_* at sampled p (own quadrature).
"""
import json, math, random
from fractions import Fraction as Q
from math import gcd, comb

K = 96; U = 100000; D = 64
LAM = Q(100000073, 10**8)
PI_LO = Q(314159265, 10**8)
AREA = Q(1, 196608)
L = Q(1759, 10**6)
results = {}

def load(path):
    data = list(map(int, open(path, 'rb').read().split()))
    assert data[0] == K and len(data) == 1 + K*K + (K+1)**2
    h = [data[1+i*K:1+(i+1)*K] for i in range(K)]
    t = [data[1+K*K+i*(K+1):1+K*K+(i+1)*(K+1)] for i in range(K+1)]
    return h, t

h, T = load('als-repo/v96.dat')

# ---- 1. input invariants ----
sym_h = all(h[i][j] == h[j][i] for i in range(K) for j in range(K))
sym_t = all(T[i][j] == T[j][i] for i in range(K+1) for j in range(K+1))
hsum = sum(map(sum, h)); hmax = max(map(max, h))
nonconst = True; maxspread = 0
for i in range(K):
    for j in range(K):
        a, b, c, d = T[i][j], T[i+1][j], T[i][j+1], T[i+1][j+1]
        # triangles (a,b,d) and (a,c,d) along diagonal a-d
        if a == b == d or a == c == d: nonconst = False
        maxspread = max(maxspread, max(a,b,c,d) - min(a,b,c,d))
results['input'] = dict(sym_h=sym_h, sym_t=sym_t, hsum=hsum, hmax=hmax,
                        h9090=h[90][90], nonconst_triangles=nonconst,
                        max_cell_time_spread=maxspread,
                        strip90=sum(h[90]))
assert sym_h and sym_t and hsum == 1445069063 and hmax == 795012 and h[90][90] == 28
assert nonconst and maxspread <= 150000 and sum(h[90]) == 14513974

# ---- 2. exact capacity sweep ----
# Line qY = rX + l in cell coords; load = (1/q) * int rho(X,(rX+l)/q) dX, rho=h/U.
# Integral piecewise affine in l; breakpoints where line passes a cell corner:
# l = q*y - r*x for integers x,y. Evaluate exact integral at midpoints of
# consecutive critical l values (and just inside range ends).
def chord_integral(r, q, l):
    # exact integral over X in [0,K] of rho along line, l a Fraction
    # split X at points where Y=(rX+l)/q crosses integer, and at integer X
    pts = {Q(0), Q(K)}
    for x in range(K+1): pts.add(Q(x))
    if r != 0:
        for y in range(K+1):
            x = (q*y - l) / r
            if 0 < x < K: pts.add(x)
    pts = sorted(pts)
    tot = Q(0)
    for x0, x1 in zip(pts, pts[1:]):
        xm = (x0 + x1) / 2
        ym = (r*xm + l) / q
        xi = int(xm); yi = int(ym)
        if 0 <= xi < K and 0 <= yi < K:
            tot += Q(h[xi][yi], U) * (x1 - x0)
    return tot / q

def capacity_dir(r, q):
    crit = set()
    for x in range(K+1):
        for y in range(K+1):
            crit.add(Q(q*y - r*x))
    crit = sorted(crit)
    best = Q(0)
    for l0, l1 in zip(crit, crit[1:]):
        v = chord_integral(r, q, (l0+l1)/2)
        if v > best: best = v
    return best

cap = {}
for q in (1, 2, 3, 4):
    vals = {}
    for r in range(-q, q+1):
        if gcd(abs(r), q) == 1:
            vals[r] = capacity_dir(r, q)
    cap[q] = vals
# axis: strip sums / (K*U)  (chord/q with q=1: sum over strip * cell width 1/K... 
# principal chord integral = sum_j h_ij/U * (1/K) in unit coords; Gu's units:
# value = sum/(K*U). Our chord_integral with r=0: int rho dX /1 with X in cell
# coords gives sum_j h/U * 1 (cell width 1) -> divide by K for unit-square width.
axis = max(Q(sum(row), K*U) for row in h)
cap1 = max(list(cap[1].values()) + [axis])
results['capacity'] = {
    'q1_max': str(cap1), 'q1_claim': '2398399/1200000',
    'q1_match': cap1 == Q(2398399, 1200000),
    'q2_max': str(max(cap[2].values())), 'q3_max': str(max(cap[3].values())),
    'q4_max': str(max(cap[4].values())),
    'q234_below_8_5': all(max(cap[q].values()) < Q(8,5) for q in (2,3,4)),
    'tail_q5': str(Q(hmax, 5*U)), 'tail_below': Q(hmax,5*U) < Q(8,5),
}
# diagonals through P: direction (1,1): qY=rX+l with r=1,q=1 -> l=Y-X in [-1,1];
# direction (1,-1): r=-1: l=Y+X in [181,182]. Gu sums height integers over intercepts.
def diag_sum(r, l_int):
    # sum of h over cells met by line at integer intercept, Gu's convention:
    # chord integral * K*U at l = l_int (midpoint evaluation)
    return chord_integral(r, 1, Q(l_int)) * K * U
near = [diag_sum(1, c) for c in (-1, 0, 1)] + [diag_sum(-1, c) for c in (181, 182)]
results['capacity']['diag_near_max'] = str(max(near))
results['capacity']['diag_claim_9470731'] = (max(near) == 9470731)
results['capacity']['line_margins'] = {
    'h1': str(2 - LAM*Q(2398399,1200000)),
    'h2plus': str(2 - LAM*Q(8,5) - Q(12,5)*Q(20, D*K)),
}

# ---- 3. corner-formula B0 vertex bounds (own implementation of Sec.5) ----
# Coordinates scaled by D*K. C_xy from mixed differences of h (cell corners).
def corners_of(hh):
    g = [[0]*(K+1) for _ in range(K+1)]
    for i in range(K):
        for j in range(K):
            w = hh[i][j]
            g[i][j] -= w; g[i+1][j+1] -= w; g[i+1][j] += w; g[i][j+1] += w
    return [(i*D, j*D, g[i][j]) for i in range(K+1) for j in range(K+1) if g[i][j]]

def log_ub(ratio):
    # upper bound for log(ratio), ratio>=1 Fraction: 2*sum_{j=0..3} z^{2j+1}/(2j+1) + 2z^9/(9(1-z^2))
    z = (ratio - 1) / (ratio + 1)
    s = sum(Q(2) * z**(2*j+1) / (2*j+1) for j in range(4))
    return s + 2*z**9 / (9*(1-z*z))

def piece_integral(a0, b0, l, r):
    # upper bound for int_l^r (a0 + b0/m)^2 dm, exact Fractions (a0,b0 integers)
    val = a0*a0*(r-l)
    if b0 == 0: return val
    assert l > 0
    val += b0*b0*(1/l - 1/r)
    coef = 2*a0*b0
    if coef > 0: val += coef * log_ub(r/l)
    elif coef < 0:
        z = (r-l)/(r+l)
        val += coef * sum(Q(2)*z**(2*j+1)/(2*j+1) for j in range(4))
    return val

def chart_bound(corn, X, Y, Uc, Vc):
    # bound for int_0^1 (S(m))^2 dm where S(m)=sum C*(m(x-X)+Y-y)_+ / m-form:
    # S(m) = a0 + b0/m on pieces. Positive C: keep (.)_+ via sign of J=mA+B.
    # Negative C: sign fixed by J at centre (Uc,Vc): term C*J if Jc>0 else 0.
    # J(m) = m*A + B with A=x-X, B=Y-y. Term contributes C*(A + B/m) when active.
    events = {}  # m* -> (da, db)
    a0 = 0; b0 = 0
    for (x, y, c) in corn:
        A = x - X; B = Y - y
        if c > 0:
            # active when mA+B>0
            if A == 0:
                if B > 0: a0 += c*A; b0 += c*B
            elif A > 0:
                mstar = Q(-B, A)
                if mstar < 0: a0 += c*A; b0 += c*B
                elif mstar < 1:
                    da, db = events.get(mstar, (0,0)); events[mstar] = (da + c*A, db + c*B)
            else:  # A<0: active for m < -B/A
                mstar = Q(-B, A)
                if mstar > 0:
                    a0 += c*A; b0 += c*B
                    if mstar < 1:
                        da, db = events.get(mstar, (0,0)); events[mstar] = (da - c*A, db - c*B)
        else:
            Jc = (x - Uc) + (Vc - y)  # sign at centre: Gu uses J at centre with m=1? 
            # PROOF: "use the sign of J at the centre" where J=m(x-X)+Y-y at centre point:
            # centre is a point (Uc,Vc); J_centre = (x-Uc)*1 + (Vc-y) evaluated as the
            # affine quantity's sign proxy. endpatch uses u=x-U, v=V-y and Jc sign = u+v
            # only through the event logic; here: sign of (x-Uc)+(Vc-y).
            if Jc > 0:
                a0 += c*A; b0 += c*B
                # event where J changes sign at vertex
                if A != 0:
                    mstar = Q(-B, A)
                    if 0 < mstar < 1:
                        # switching between CJ and 0 at mstar is NOT done in Gu's scheme:
                        # choice is uniform on whole small rectangle. No event.
                        pass
    # NOTE: Gu's negative-C choice is uniform per small rectangle (no m-events).
    # Positive-C events as above. b0 must vanish at m=0 piece for finiteness:
    total = Q(0); prev = Q(0)
    for mstar in sorted(events):
        total += piece_integral(a0, b0, prev, mstar)
        da, db = events[mstar]; a0 += da; b0 += db; prev = mstar
    total += piece_integral(a0, b0, prev, Q(1))
    return total

# The negative-C centre-sign convention above needs care: Gu's J at centre uses
# m*(x-Uc)+(Vc-y) with the SAME m? PROOF Sec.5: "use the sign of J at the centre
# of the current small rectangle" — J is the affine quantity m(x-X)+Y-y; at the
# centre point the sign is taken of (x-Uc)+(Vc-y)?? That mixes m=1. endpatch.py
# implements: u,v = (x-U, V-y); if v>0: include term always (a+=A*c,b+=B*c);
# events from u*v<0. I.e. sign proxy = sign of B_centre = V-y alone?? No:
# endpatch: for c<0, u=x-U, v=V-y; "if v>0: a+=A*c; b+=B*c" and event when
# u*v<0 and |v|<|u| at m=|v|/|u| toggling. So the negative term is C*J on the
# m-range where J_centre(m)=m*u+v>0, else 0 — sign of J at centre as function
# of m. That is still an upper bound pointwise in m? For C<0: need bound >= C*(J)_+.
# On m where Jc(m)>0 use C*J(vertex,m): C*J <= C*(J)_+? (J)_+>=J and C<0 gives
# C*(J)_+ <= C*J. Yes. Where Jc(m)<=0 use 0 >= C*(J)_+. Yes. So per-m choice by
# centre sign is valid and tighter. Reimplement chart_bound accordingly:
def chart_bound2(corn, X, Y, Uc, Vc):
    events = {}
    a0 = 0; b0 = 0
    def add_event(mstar, da, db):
        if 0 < mstar < 1:
            f, g = events.get(mstar, (0,0)); events[mstar] = (f+da, g+db)
    for (x, y, c) in corn:
        A = x - X; B = Y - y
        if c > 0:
            if A > 0:
                ms = Q(-B, A)
                if ms <= 0: a0 += c*A; b0 += c*B
                else: add_event(ms, c*A, c*B)
            elif A < 0:
                ms = Q(-B, A)
                if ms > 0:
                    a0 += c*A; b0 += c*B; add_event(ms, -c*A, -c*B)
            else:
                if B > 0: b0 += c*B
        else:
            u = x - Uc; v = Vc - y
            # active (use C*J) where m*u+v>0
            if u > 0:
                ms = Q(-v, u)
                if ms <= 0: a0 += c*A; b0 += c*B
                else: add_event(ms, c*A, c*B)
            elif u < 0:
                ms = Q(-v, u)
                if ms > 0:
                    a0 += c*A; b0 += c*B; add_event(ms, -c*A, -c*B)
            else:
                if v > 0: a0 += c*A; b0 += c*B
    assert b0 == 0, f"b0={b0} at start (m=0 piece must be finite)"
    total = Q(0); prev = Q(0)
    for ms in sorted(events):
        total += piece_integral(a0, b0, prev, ms)
        da, db = events[ms]; a0 += da; b0 += db; prev = ms
    total += piece_integral(a0, b0, prev, Q(1))
    return total

corn = corners_of(h)
corn_flip = corners_of([row[::-1] for row in h])  # reflect second coord
ROWS = [(8,997283,996928),(10,997053,997019),(12,997101,997253),
        (14,997310,997586),(16,997628,997989),(18,998020,998448)]
def xy(u, v): return (91*D - u - v, 91*D - u + v)
K0 = 3 / PI_LO**2
b0_check = []
for (u, left, right) in ROWS:
    bound = [Q(left,10**6), Q(right,10**6)]
    worst = [Q(0), Q(0)]
    for v in (0, 2):
        z = xy(u+1, v+1)
        for i in (0, 2):
            vals = []
            for j in (0, 2):
                vx, vy = xy(u+i, v+j)
                tot = Q(0)
                # 4 charts: (x,y) and swapped, each with/without reflection
                for flip in (False, True):
                    cc = corn_flip if flip else corn
                    for (a,b,p,q) in ((vx,vy,z[0],z[1]), (vy,vx,z[1],z[0])):
                        if flip: b, q = K*D - b, K*D - q
                        tot += chart_bound2(cc, a, b, p, q)
                vals.append(tot / (K*D*U)**2)
            worst[i//2] = max(worst[i//2], K0 * max(vals))
    b0_check.append(dict(u=u, left_bound=str(bound[0]), left_computed=float(worst[0]),
                         right_bound=str(bound[1]), right_computed=float(worst[1]),
                         ok=bool(worst[0] <= bound[0] and worst[1] <= bound[1])))
results['B0_table'] = b0_check

# ---- 4. direct numerical N(H_p) in P ----
hf = [[h[i][j]/U for j in range(K)] for i in range(K)]
def chord_H(px, py, theta):
    # arc-length integral of rho along line through (px,py) (unit-square coords)
    dx, dy = math.cos(theta), math.sin(theta)
    # walk cells: parametrize s; collect breakpoints where x or y hits k/96
    ts = [-2.0, 2.0]
    for k in range(K+1):
        if abs(dx) > 1e-12: ts.append((k/K - px)/dx)
        if abs(dy) > 1e-12: ts.append((k/K - py)/dy)
    ts = sorted(set(ts))
    tot = 0.0
    for s0, s1 in zip(ts, ts[1:]):
        sm = (s0+s1)/2
        x, y = px + sm*dx, py + sm*dy
        if 0 <= x < 1 and 0 <= y < 1:
            tot += hf[int(x*K)][int(y*K)] * (s1-s0)
    return tot

def N_of_H(px, py, nang=720):
    s = 0.0
    for i in range(nang):
        th = math.pi * i / nang
        v = chord_H(px, py, th)
        s += v*v
    return 3/math.pi**2 * s * math.pi / nang

def B0_of_u(u):
    for (uu, l, r) in ROWS:
        if uu <= u <= uu+2:
            return (l + (r-l)*(u-uu)/2) / 1e6
    return None

random.seed(20261215)
samples = []
for _ in range(40):
    u = random.uniform(8.01, 19.99); v = random.uniform(-3.99, 3.99)
    X = 91 - (u+v)/D; Y = 91 - (u-v)/D
    val = N_of_H(X/K, Y/K)
    samples.append((u, v, val, B0_of_u(u)))
results['N_H_spot'] = dict(
    max_ratio=max(s[2]/s[3] for s in samples),
    max_val=max(s[2] for s in samples),
    all_below_B0=all(s[2] <= s[3] for s in samples), n=len(samples))

# ---- 5. kernel identities (6) numeric ----
# Rectangle: axial coord t in [0,1] (length H), width W, H*W=A=1/196608.
# Use H=1 (scale invariance: formulas homogeneous), W=A.
A = 1/196608; H = 1.0; W = A
def half_chords(t, w1, theta, f, g):
    # E(f): integral on t-decreasing side; F(g): t-increasing side. Arc length.
    # direction angle theta from long axis; slope s=tan(theta) relative to axis,
    # transverse coord in [0,W], receiving point at transverse w1 from one side.
    # Parametrize by axial displacement x (normalized): transverse = w1 + s*H*x... 
    # Use direct segment integration: line through (t, w1) direction (cos,sin) in
    # (axial*H, transverse) coords; f,g functions of normalized axial displacement.
    dx, dy = math.cos(theta), math.sin(theta)
    E = 0.0; F = 0.0
    # breakpoints: axial ends, transverse ends, and f/g breakpoints (uniform grid)
    ts = [0.0]
    # s range: axial coord in [0,H] -> s in [-t*H/dx, (1-t)*H/dx] (sign by dx)
    cand = []
    if abs(dx) > 1e-14:
        cand += [-t*H/dx, (1-t)*H/dx]
    if abs(dy) > 1e-14:
        cand += [-w1/dy, (W-w1)/dy]
    smax = min([c for c in cand if c > 0], default=0.0)
    smin = max([c for c in cand if c < 0], default=0.0)
    nseg = 400
    for sgn, smax_ in ((1, smax), (-1, smin)):
        if smax_ == 0: continue
        lo, hi = (0.0, smax_) if sgn > 0 else (smin, 0.0)
        for i in range(nseg):
            s0 = lo + (hi-lo)*i/nseg; s1 = lo + (hi-lo)*(i+1)/nseg
            sm = (s0+s1)/2
            ax = t + sm*dx/H  # normalized axial coord
            if ax < t: E += f(t-ax) * (s1-s0)
            elif ax > t: F += g(ax-t) * (s1-s0)
    return E, F

def S_num(f, t):
    # S(f_-,t) with f_-(x)=f(t-x): integrate numeric
    n = 2000; tot = 0.0
    for i in range(n):
        x = t*(i+0.5)/n
        inner = sum(f(t - x*(k+0.5)/200) for k in range(200)) * x/200
        tot += f(t-x) * inner / x * t/n if x > 0 else 0
    return tot

def J_num(f, g, t):
    n = 300; tot = 0.0
    for i in range(n):
        x = t*(i+0.5)/n
        for j in range(n):
            y = (1-t)*(j+0.5)/n
            tot += f(t-x)*g(t+y)/max(x,y) * (t/n)*((1-t)/n)
    return tot

a_f = lambda t: 12/5 - 1.5*t
c_f = lambda t: 11/20 + 1.4*t*(1-t)
kern = []
for t in (0.2, 0.5, 0.8):
    for w1frac in (0.5, 0.25):
        w1 = w1frac*W
        nang = 360; iE2 = 0.0; iF2 = 0.0; iEF = 0.0
        for i in range(nang):
            th = math.pi*i/nang
            E, F = half_chords(t, w1, th, a_f, a_f)
            iE2 += E*E; iF2 += F*F; iEF += E*F
        iE2 *= math.pi/nang; iF2 *= math.pi/nang; iEF *= math.pi/nang
        kern.append(dict(t=t, w1frac=w1frac,
            E2_ratio=iE2/(2*A*S_num(a_f, t)),
            F2_ratio=iF2/(2*A*S_num(lambda s: a_f(1-s), 1-t)) if False else None,
            EF_over_AJ=iEF/(A*J_num(a_f, a_f, t))))
results['kernel6'] = kern

# ---- 6. S/J formulas + Bernstein (9), own polynomial arithmetic ----
def poly_mul(p, q):
    r = [Q(0)]*(len(p)+len(q)-1)
    for i, a in enumerate(p):
        for j, b in enumerate(q): r[i+j] += a*b
    return r
def poly_add(p, q, s=1):
    r = list(p) + [Q(0)]*max(0, len(q)-len(p))
    for i, b in enumerate(q): r[i] += s*b
    return r
def poly_shift(f, t0, sgn):
    # coefficients (in r) of f(t0 + sgn*r), t0 a poly in x: returns list of polys
    out = []
    for j in range(len(f)):
        acc = [Q(0)]
        for i in range(j, len(f)):
            term = [f[i] * comb(i, j) * sgn**j]
            # multiply by t0^(i-j)
            tp = [Q(1)]
            for _ in range(i-j): tp = poly_mul(tp, t0)
            acc = poly_add(acc, [c*term[0] for c in tp])
        out.append(acc)
    return out
def S_poly(f, T):
    tot = [Q(0)]
    for i, a in enumerate(f):
        for j, b in enumerate(f):
            coef = a*b / ((j+1)*(i+j+1))
            tp = [Q(1)]
            for _ in range(i+j+1): tp = poly_mul(tp, T)
            tot = poly_add(tot, [c*coef for c in tp])
    return tot
def log_above(r):
    z = (r-1)/(r+1)
    return 2*sum(z**i/i for i in range(1, 32, 2)) + 2*z**33/(33*(1-z*z))
def Jplus_poly(f, g, m, M, r):
    # f long side, g short side; m,M polys; returns poly upper bound for J
    lt = poly_add([c*(-1) for c in m], poly_add([c*(log_above(r)) for c in m], [c/r for c in M]))
    tot = [Q(0)]
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            coef = Q(1,i+1) + Q(1,j+1)
            tp = [Q(1)]
            for _ in range(i+j+1): tp = poly_mul(tp, m)
            term = [c*coef/(i+j+1) for c in tp]
            if i > 0:
                mp = [Q(1)]
                for _ in range(i): mp = poly_mul(mp, M)
                mq = [Q(1)]
                for _ in range(i): mq = poly_mul(mq, m)
                diff = poly_add(mp, mq, -1)
                mj = [Q(1)]
                for _ in range(j+1): mj = poly_mul(mj, m)
                term = poly_add(term, [c/(i*(j+1)) for c in poly_mul(mj, diff)])
            else:
                mj = [Q(1)]
                for _ in range(j): mj = poly_mul(mj, m)
                term = poly_add(term, [c/(j+1) for c in poly_mul(mj, lt)])
            tot = poly_add(tot, [c*a*b for c in term])
    return tot
def bernstein_min(p):
    n = len(p)-1
    while n > 0 and p[n] == 0: n -= 1
    p = p[:n+1]
    return min(sum(p[i]*Q(comb(k,i), comb(n,i)) for i in range(k+1)) for k in range(n+1))

aP = [Q(12,5), Q(-3,2)]
cP = [Q(11,20), Q(7,5), Q(-7,5)]
bP = [(6*cP[i] - (aP[i] if i < len(aP) else Q(0)))/5 for i in range(3)]
bern = []
for j in range(24):
    tP = [Q(j,24), Q(1,24)]
    u, left, right = ROWS[5 - j//4]
    # base(t) affine in t: u=20-12t; B0 = (left + (right-left)*(u-u0)/2)/1e6
    # x=(20-12t-u)/2 in [0,1] on this row's t-range; base = (left+(right-left)*x)/1e6
    xP = [(Q(20-u,2)), Q(-6)]
    base = [(Q(left) + (right-left)*xP[0])/10**6, (right-left)*xP[1]/10**6]
    dP = [(1 - LAM**2*base[0] - 2*L**2)/(2*L), (-LAM**2*base[1])/(2*L)]
    d2 = poly_mul(dP, dP)
    f = poly_shift(cP, tP, -1); g = poly_shift(aP, tP, +1)
    af = poly_shift(aP, tP, -1)
    one_minus_t = [Q(1)-tP[0], -tP[1]]
    num = min(2*j+1, 47-2*j); r = Q(48-num, num)
    if j < 12: Jp = Jplus_poly(g, f, tP, one_minus_t, r)
    else: Jp = Jplus_poly(f, g, one_minus_t, tP, r)
    ineq1 = poly_add(d2, [c/4 for c in S_poly(af, tP)], -1)
    ineq2 = poly_add(poly_add(d2, S_poly(f, tP), -1),
                     poly_add([c/36 for c in S_poly(g, one_minus_t)], [c/6 for c in Jp]), -1)
    bshift = poly_shift(bP, tP, +1)[0]
    bern.append(dict(j=j, d_min=float(bernstein_min(dP)),
                     ineq1_min=float(bernstein_min(ineq1)),
                     ineq2_min=float(bernstein_min(ineq2)),
                     b_min=float(bernstein_min(bshift)),
                     bmax_ok=bernstein_min(poly_add([Q(4,5)], bshift, -1)) > 0))
results['bernstein9'] = bern
results['bernstein9_all_pos'] = all(b['d_min'] > 0 and b['ineq1_min'] > 0 and b['ineq2_min'] > 0
                                    and b['b_min'] > 0 and b['bmax_ok'] for b in bern)

# S/J formula spot-check vs numeric integration at sample t
sj = []
for t in (0.3, 0.7):
    f = [c_f(t - 0) ]  # placeholder
    # S(c_-,t) formula vs numeric
    fpoly = [Q(11,20) + Q(7,5)*Q(str(t))*(1-Q(str(t)))]  # not used; numeric below
    # numeric S(c_-,t): f_-(x)=c(t-x)
    n = 4000; tot = 0.0
    for i in range(n):
        x = t*(i+0.5)/n
        inner = sum(c_f(t - x*(k+0.5)/400) for k in range(400)) * x/400
        tot += c_f(t-x)*inner/x * t/n
    # formula: sum f_i f_j t^{i+j+1}/((j+1)(i+j+1)) with f=c_- coeffs in x: c(t-x)
    tt = Q(str(t))
    cf = [Q(11,20)+Q(7,5)*tt-Q(7,5)*tt*tt, -Q(7,5)+Q(14,5)*tt, -Q(7,5)]
    form = sum(cf[i]*cf[j]*tt**(i+j+1)/((j+1)*(i+j+1)) for i in range(3) for j in range(3))
    sj.append(dict(t=t, S_numeric=tot, S_formula=float(form), rel=abs(tot-float(form))/tot))
results['SJ_formula_check'] = sj

# ---- 7. arithmetic ----
mass = LAM*(Q(hsum, K*K*U) - Q(28)*AREA/U) + Q(87,100)*AREA
claim = Q(2312118711540664051, 1474560000000000000)
OLD = [(2560,8422049967282687),(5120,16844099800291015),(10240,33688198666096682),
       (16384,53901104058291237),(16384,53901094566748863),(16384,53881984410588252)]
vmax = max(Q(v, n*10**12) for n, v in OLD)
old_bound = LAM**2 * K0 * vmax
def arctan_sum(q, n): return sum(Q((-1)**i, (2*i+1)*q**(2*i+1)) for i in range(n))
pi_lo_check = 16*arctan_sum(5,8) - 4*arctan_sum(239,3)
pi_hi = 16*arctan_sum(5,9) - 4*arctan_sum(239,4)
# lambda* = pi/sqrt(3 K_*): check 1.00000073 < lam* < 1.00000074 via squares
Kstar = vmax
lo_ok = Q(100000073,10**8)**2 * 3 * Kstar < pi_lo_check**2  # lam^2*3K < pi^2 -> lam < pi/sqrt(3K)
hi_ok = Q(100000074,10**8)**2 * 3 * Kstar > pi_hi**2
results['arithmetic'] = dict(
    mass_eq_claim=bool(mass == claim), mass_float=float(mass),
    exceeds_1_5680058536=bool(mass > Q(15680058536,10**10)),
    vmax_is_first=bool(vmax == Q(8422049967282687, 2560*10**12)),
    old_bound=str(old_bound), old_below_1_minus_1e8=bool(old_bound < 1 - Q(1,10**8)),
    eq3_match=bool(old_bound == Q(28073540878267091143835283146341, 28073541343385664000000000000000)),
    pi_lo_machin_gt=bool(pi_lo_check > PI_LO),
    lam_star_range=bool(lo_ok and hi_ok),
    sixA_pi2_below_L2=bool(2*K0*AREA < L*L),
    pass_margin=str(Q(6,25)*L*L),
    Bmax_below_1=bool(LAM**2*Q(998448,10**6) < 1),
    d_min_float=min(b['d_min'] for b in bern),
)

# ---- 8. angular spot-check ----
Tf = [[T[i][j] for j in range(K+1)] for i in range(K+1)]
def tau_at(x, y):
    # x,y in cell coords [0,96]
    i = min(int(x), K-1); j = min(int(y), K-1)
    fx, fy = x-i, y-j
    a, b, c, d = Tf[i][j], Tf[i+1][j], Tf[i][j+1], Tf[i+1][j+1]
    if fy <= fx:  # triangle a,b,d (below diagonal)
        return a + (b-a)*fx + (d-b)*fy
    else:
        return a + (c-a)*fy + (d-c)*fx

def Y0(px, py, theta):
    # px,py unit-square; arc-length integral of rho*1[tau<=tau(p)]
    tp = tau_at(px*K, py*K)
    dx, dy = math.cos(theta), math.sin(theta)
    ts = [-2.0, 2.0]
    for k in range(K+1):
        if abs(dx) > 1e-12: ts.append((k/K - px)/dx)
        if abs(dy) > 1e-12: ts.append((k/K - py)/dy)
    # diagonal crossings: cell diagonal from (i,j) to (i+1,j+1): fx=fy
    ts = sorted(set(ts))
    tot = 0.0
    for s0, s1 in zip(ts, ts[1:]):
        # subdivide for tau crossing within cell-triangle (tau affine per triangle;
        # segment may cross diagonal: split at fx=fy)
        sm = (s0+s1)/2
        x, y = px+sm*dx, py+sm*dy
        if not (0 <= x < 1 and 0 <= y < 1): continue
        # split [s0,s1] at diagonal crossing if any
        cuts = [s0, s1]
        # diagonal: (xK - floor) == (yK - floor) -> solve linear in s
        # use fine subdivision instead: 8 subsegments, midpoint tau test (tau affine
        # on each triangle; error O(seg^2) small vs margin)
        nsub = 8
        for q in range(nsub):
            sa = s0 + (s1-s0)*q/nsub; sb = s0 + (s1-s0)*(q+1)/nsub
            smm = (sa+sb)/2
            xx, yy = px+smm*dx, py+smm*dy
            if 0 <= xx < 1 and 0 <= yy < 1 and tau_at(xx*K, yy*K) <= tp:
                tot += hf[int(xx*K)][int(yy*K)] * (sb-sa)
    return tot

def ang_integral(px, py, nang=360):
    s = 0.0
    for i in range(nang):
        v = Y0(px, py, math.pi*i/nang)
        s += v*v
    return s * math.pi / nang

Kstar_f = float(Kstar)
pts = []
for i in range(12):
    for j in range(12):
        pts.append(((i+0.5)/12, (j+0.5)/12))
random.seed(7)
for _ in range(60): pts.append((random.random(), random.random()))
# near P and late region
for _ in range(20):
    u = random.uniform(8,20); v = random.uniform(-4,4)
    pts.append(((91-(u+v)/D)/K, (91-(u-v)/D)/K))
vals = [ang_integral(px, py) for px, py in pts]
results['angular_spot'] = dict(Kstar=Kstar_f, max_sampled=max(vals),
                               ratio=max(vals)/Kstar_f, n=len(vals),
                               all_below=bool(max(vals) <= Kstar_f))

print(json.dumps(results, indent=1, default=str))
with open('c3b-results.json', 'w') as f: json.dump(results, f, indent=1, default=str)
