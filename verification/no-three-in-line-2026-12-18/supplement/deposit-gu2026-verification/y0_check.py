"""REPAIR R3 -- Gu2026 angular spot-check Y0 (manuscript section C.2.4).

Supplies the corrected implementation behind the spot-check sentence
"Independent quadrature spot-checks, using exact tau-crossing splits, give a
maximum sampled value ... over 155 points, ratio ... to K_*", which the
deposited checker (deposit-gu2026-verification/independent_check.py,
SHA-256 cd9b552cc5270e384ac27e686ea5810365963cb2cedc3fc65fba522f20221dee)
does not reproduce: its Y0 uses eight midpoint subsegments per cell segment
and 12^2+60+20=224 sample points (rStation Finding 3, 2026-12-18).

Definitions (manuscript section C.1; Gu2026 PROOF.md section 4):
  k=96, U=10^5.  rho = h_ij/U on the open cell (i,i+1)x(j,j+1) in (kx,ky)
  coordinates, zero on cell boundaries.  tau is the affine interpolation of
  the nodal integers T_ij on the two triangles of each cell (cut along the
  lower-left to upper-right diagonal).
  Y_p^0(theta) = arc-length integral along the line through p with direction
  theta of rho * 1_{tau <= tau(p)}  (full chord, both sides of p).
  Sampled value I(p) = int_0^pi (Y_p^0)^2 dtheta, compared with
  K_* = 8422049967282687/(2560*10^12).  N(Y) = (3/pi^2) I(p) is also reported.
  I(p) values are floating-point point estimates with no certified error
  bound: corroboration tier only, never proof.  The enclosure itself is
  Als2026's integer certificate (angular96.txt) plus Gu2026's appendix lemma.

Algorithm implemented here (the described one):
  For fixed (p,theta) the chord is split at every breakpoint where it meets
  a cell boundary (X integer or Y integer in cell coordinates) or a clock
  triangle edge (the cell diagonals, X-Y integer).  On each resulting
  segment the density rho is constant and tau is affine in arc length, so
  the subsegment with tau <= tau(p) is obtained from the exact crossing
  fraction (tau(p)-tau0)/(tau1-tau0) of the endpoint values: no midpoint
  sampling anywhere.  In real arithmetic this gives Y_p^0(theta) exactly.
  What is exact vs quadrature, precisely:
   * Segment decomposition and crossing fractions: exact in real arithmetic.
     For rational directions and rational p they are computed in exact
     Fraction arithmetic by Y0_rational() below, which returns
     Y0 = sqrt(a^2+b^2) * (exact Fraction); the float implementation is
     cross-checked against it (agreement <= 1e-12 required, ~1e-15 observed).
   * Float Y0 (Y0_multi): the same decomposition in float64; rounding only.
   * The theta integral I(p): quadrature.  Panels are split at every kink
     angle -- every direction from p to a vertex of the arrangement formed
     by the grid lines, cell diagonals, and the level set tau=tau(p) (grid
     vertices and level-set crossings of triangle edges) -- so Y0^2 is
     smooth on each panel; 8-point Gauss-Legendre per panel.  Error is
     estimated (not certified) by split-panel and GL16 recomputation at the
     leading points.

155-point set: the original stage-D point list is NOT deposited anywhere
(searched: c3b-stage*.json, c3b-results.json, verdict, step path, supplement;
only n=155 and five top points survive), so it is unrecoverable as a list.
This checker defines a documented replacement set, pinned explicitly in the
output JSON:
  S155 = the 155 points (i/20,j/20), 1<=i,j<=19, with the largest clock
  values tau(p), ties broken lexicographically by (x,y).
  (Boundary tie: ranks 155/156 both have tau=1402027.2, at (0.4,0.6) and
  (0.6,0.4); the lexicographic rule includes (0.4,0.6).)  Late-clock points
  are the relevant spot-check targets because Y_p^0 grows with tau(p).
  The set contains all five stage-D top points, including the stage-D
  argmax (0.75,0.75).  Manuscript text must describe this set, not the
  original one.

Inputs (pinned, hash-checked at runtime):
  v96.dat      SHA-256 ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f
  angular96.txt SHA-256 634789bae66fb1c5b20808104fa7f43250bcee2a0db3c408c2441659d3086e3c
  (Alswek123/no-three-in-line-ordered-sweeps @ 6f3ba42d80ff699ed89c235f805bc44698fad0d1)

Usage:
  python3 y0_check.py [--v96 PATH] [--angular PATH] [--out PATH] [--grid361]
Default paths are ../c3b/als-repo/v96.dat and ../c3b/als-repo/angular96.txt
relative to this file.  Output JSON defaults to y0-results.json beside it.
Requires numpy for the panel integration; the exact margin arithmetic and
the rational cross-checks are stdlib-only and run regardless.
"""
import argparse, hashlib, json, math, os, sys, time
from fractions import Fraction as Q

K = 96
U = 100000
V96_SHA = "ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f"
ANG_SHA = "634789bae66fb1c5b20808104fa7f43250bcee2a0db3c408c2441659d3086e3c"
KSTAR = Q(8422049967282687, 2560 * 10**12)
STAGE_D_TOP = [  # c3b-stageD.json "top": [value, x, y]
    (3.2853352331404, 0.55, 0.55),
    (3.285588774491451, 0.75, 0.75),
    (3.2854081056996725, 0.75, 0.45),
    (3.2854081056996725, 0.45, 0.75),
    (3.2854471866615307, 0.75, 0.55),
]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def load_v96(path):
    data = list(map(int, open(path, "rb").read().split()))
    assert data[0] == K and len(data) == 1 + K * K + (K + 1) ** 2, "v96.dat shape"
    h = [[data[1 + i * K + j] for j in range(K)] for i in range(K)]
    T = [[data[1 + K * K + i * (K + 1) + j] for j in range(K + 1)] for i in range(K + 1)]
    return h, T

# ---------------------------------------------------------------- margins
def margin_arithmetic(angular_path):
    """Exact verification of K_*, the acceptance threshold, the D=16 margin,
    eq. (3), and the angular counts, parsed from the archived angular96.txt."""
    lines = open(angular_path).read().splitlines()
    levels = []
    d16_lines = []
    cur = None
    for ln in lines:
        parts = ln.split()
        if len(parts) >= 6 and parts[0] == "D":
            cur = dict(D=int(parts[1]), N=int(parts[3]), count=int(parts[5]))
            if cur["D"] == 16:
                d16_lines.append(ln)
        elif parts and parts[0] == "accepted" and cur is not None:
            cur.update(accepted=int(parts[1]), max=int(parts[3]),
                       digest=parts[5], remaining=int(parts[7]))
            if cur["D"] == 16:
                d16_lines.append(ln)
            levels.append(cur); cur = None
    assert len(levels) == 6, f"expected 6 levels, got {len(levels)}"
    vals = {lv["D"]: Q(lv["max"], lv["N"] * 10**12) for lv in levels}
    vmax = max(vals.values())
    thr = Q(10**6, 303964)
    gap = thr - KSTAR
    lam = Q(100000073, 10**8); pilo = Q(314159265, 10**8)
    eq3 = 3 * lam * lam * KSTAR / (pilo * pilo)
    stated = Q(28073540878267091143835283146341,
               28073541343385664000000000000000)
    out = dict(
        angular96_sha256=sha256(angular_path),
        levels=[dict(D=lv["D"], N=lv["N"], count=lv["count"],
                     accepted=lv["accepted"], max=lv["max"],
                     remaining=lv["remaining"],
                     enclosed=str(vals[lv["D"]]),
                     enclosed_float=float(vals[lv["D"]]),
                     acceptance_303964V_lt_NQ3=bool(303964 * lv["max"] < lv["N"] * 10**18),
                     acceptance_margin_integer=lv["N"] * 10**18 - 303964 * lv["max"])
                for lv in levels],
        triangles_total=sum(lv["count"] for lv in levels),
        leaves_total=sum(lv["accepted"] for lv in levels),
        final_remaining=levels[-1]["remaining"],
        Kstar_fraction=str(KSTAR), Kstar_float=float(KSTAR),
        Kstar_is_D16_max=bool(vmax == KSTAR and vals[16] == KSTAR),
        D16_lines=d16_lines,
        threshold_fraction=str(thr), threshold_float=float(thr),
        absolute_gap_fraction=str(gap), absolute_gap_float=float(gap),
        relative_gap_fraction=str(gap / thr), relative_gap_float=float(gap / thr),
        eq3_computed=str(eq3), eq3_equals_stated=bool(eq3 == stated),
        eq3_below_1_minus_1e8_crossmult=bool(
            stated.numerator * 10**8 < stated.denominator * 99999999),
        one_minus_eq3_float=float(1 - stated),
    )
    assert out["triangles_total"] == 5380940 and out["leaves_total"] == 4625529
    assert out["final_remaining"] == 0 and out["Kstar_is_D16_max"]
    assert all(l["acceptance_303964V_lt_NQ3"] for l in out["levels"])
    assert out["eq3_equals_stated"] and out["eq3_below_1_minus_1e8_crossmult"]
    return out

# ------------------------------------------------- exact rational Y0 (stdlib)
def tau_rat(X, Y, Ti):
    i = min(int(X), K - 1); j = min(int(Y), K - 1)
    i = max(i, 0); j = max(j, 0)
    fx = X - i; fy = Y - j
    a, b, c, d = Ti[i][j], Ti[i + 1][j], Ti[i][j + 1], Ti[i + 1][j + 1]
    if fy <= fx:
        return a + (b - a) * fx + (d - b) * fy
    return a + (c - a) * fy + (d - c) * fx

def Y0_rational(px, py, a, b, hi, Ti):
    """Exact Y0 for rational p (Fractions, unit square) and integer direction
    (a,b).  Returns (exact Fraction S, float Y0) with
    Y0 = sqrt(a^2+b^2)/96 * S.  Breakpoints and tau-crossing fractions are
    exact Fractions; the only irrational factor is the arc-length sqrt."""
    X0 = px * K; Y0 = py * K
    tp = tau_rat(X0, Y0, Ti)
    lo, hi_ = Q(-10**6), Q(10**6)
    for C0, D_ in ((X0, a), (Y0, b)):
        if D_ != 0:
            t1 = (Q(0) - C0) / D_; t2 = (Q(K) - C0) / D_
            lo = max(lo, min(t1, t2)); hi_ = min(hi_, max(t1, t2))
    ts = {lo, hi_}
    if a != 0:
        for i in range(K + 1):
            t = (Q(i) - X0) / a
            if lo < t < hi_: ts.add(t)
    if b != 0:
        for j in range(K + 1):
            t = (Q(j) - Y0) / b
            if lo < t < hi_: ts.add(t)
    if a - b != 0:
        for m in range(-K, K + 1):
            t = (Q(m) - (X0 - Y0)) / (a - b)
            if lo < t < hi_: ts.add(t)
    ts = sorted(ts)
    tot = Q(0)
    for t0, t1 in zip(ts, ts[1:]):
        tm = (t0 + t1) / 2
        Xm = X0 + a * tm; Ym = Y0 + b * tm
        if not (0 < Xm < K and 0 < Ym < K):
            continue
        rho = Q(hi[int(Xm)][int(Ym)], U)
        tau0 = tau_rat(X0 + a * t0, Y0 + b * t0, Ti)
        tau1 = tau_rat(X0 + a * t1, Y0 + b * t1, Ti)
        if tau0 <= tp and tau1 <= tp:
            frac = Q(1)
        elif tau0 > tp and tau1 > tp:
            frac = Q(0)
        else:
            xc = (tp - tau0) / (tau1 - tau0)
            frac = xc if tau0 <= tp else 1 - xc
        tot += rho * frac * (t1 - t0)
    return tot, float(tot) * math.sqrt(a * a + b * b) / K

# ------------------------------------------------------------- numpy Y0/I
try:
    import numpy as np
    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

if HAVE_NUMPY:
    def tau_pts(X, Y, Tf):
        i = np.clip(np.floor(X).astype(int), 0, K - 1)
        j = np.clip(np.floor(Y).astype(int), 0, K - 1)
        fx = X - i; fy = Y - j
        base = i * (K + 1) + j
        a = Tf[base]; b = Tf[base + K + 1]; c = Tf[base + 1]; d = Tf[base + K + 2]
        return np.where(fy <= fx, a + (b - a) * fx + (d - b) * fy,
                        a + (c - a) * fy + (d - c) * fx)

    def _next_cross(s, C, D):
        """s-value of the next integer level of C in direction D (inf if D=0)."""
        k = np.where(D > 0, np.floor(C + 1e-12) + 1.0,
                     np.ceil(C - 1e-12) - 1.0)
        return s + np.divide(k - C, D, out=np.full_like(s, np.inf), where=(D != 0))

    def Y0_multi(pxs, pys, ths, Tf, hf, chunk=262144):
        """Exact-split Y0 for arrays of (p,theta) pairs (float64 DDA over the
        three breakpoint families X, Y, X-Y integer).  Chunked over pairs."""
        pxs = np.asarray(pxs, float); pys = np.asarray(pys, float)
        ths = np.asarray(ths, float)
        out = np.empty_like(ths)
        for c0 in range(0, len(ths), chunk):
            sl = slice(c0, min(c0 + chunk, len(ths)))
            th = ths[sl]
            X0 = pxs[sl] * K; Y0 = pys[sl] * K
            DX = np.cos(th) * K; DY = np.sin(th) * K
            tp = tau_pts(X0, Y0, Tf)
            smin = np.full_like(th, -1e30); smax = np.full_like(th, 1e30)
            for D_, C0 in ((DX, X0), (DY, Y0)):
                s1 = np.divide(0.0 - C0, D_, out=np.full_like(th, -1e30), where=(D_ != 0))
                s2 = np.divide(K - C0, D_, out=np.full_like(th, 1e30), where=(D_ != 0))
                smin = np.maximum(smin, np.minimum(s1, s2))
                smax = np.minimum(smax, np.maximum(s1, s2))
            s = smin.copy()
            X = X0 + DX * s; Y = Y0 + DY * s
            tau_cur = tau_pts(X, Y, Tf)
            total = np.zeros_like(th)
            for _ in range(700):
                active = s < smax - 1e-15
                if not active.any():
                    break
                sn = np.minimum(np.minimum(_next_cross(s, X, DX),
                                           _next_cross(s, Y, DY)),
                                _next_cross(s, X - Y, DX - DY))
                sn = np.minimum(sn, smax)
                sn = np.where(active, sn, s)
                stall = active & (sn <= s + 1e-15)
                if stall.any():
                    sn[stall] = np.minimum(s[stall] + 1e-12, smax[stall])
                Xn = X0 + DX * sn; Yn = Y0 + DY * sn
                tau_nxt = tau_pts(Xn, Yn, Tf)
                Xm = (X + Xn) / 2; Ym = (Y + Yn) / 2
                ci = np.clip(np.floor(Xm).astype(int), 0, K - 1)
                cj = np.clip(np.floor(Ym).astype(int), 0, K - 1)
                rho = hf[ci * K + cj]
                t0 = tau_cur; t1 = tau_nxt
                frac = np.where((t0 <= tp) & (t1 <= tp), 1.0, 0.0)
                cross = ((t0 <= tp) != (t1 <= tp)) & active
                if cross.any():
                    xc = (tp[cross] - t0[cross]) / (t1[cross] - t0[cross])
                    frac[cross] = np.where(t0[cross] <= tp[cross], xc, 1.0 - xc)
                total = np.where(active, total + rho * frac * (sn - s), total)
                s = sn; X = Xn; Y = Yn; tau_cur = tau_nxt
            out[sl] = total
        return out

    def kink_angles(px, py, Tf):
        """Panel boundaries: directions from p to grid vertices and to
        level-set crossings tau=tau(p) of triangle edges (horizontal,
        vertical, diagonal).  Returns sorted angles in [0,pi] with endpoints."""
        X0 = px * K; Y0 = py * K
        tp = float(tau_pts(np.array([X0]), np.array([Y0]), Tf)[0])
        T = Tf.reshape(K + 1, K + 1)
        angs = []
        ii, jj = np.meshgrid(np.arange(K + 1), np.arange(K + 1), indexing="ij")
        vx = (ii - X0).ravel(); vy = (jj - Y0).ravel()
        m = (vx != 0) | (vy != 0)
        angs.append(np.mod(np.arctan2(vy[m], vx[m]), math.pi))
        pts = []
        def add_edges(A, B, PA, PB):
            st = (PA - tp) * (PB - tp) < 0
            if st.any():
                f = ((tp - PA[st]) / (PB[st] - PA[st]))[:, None]
                pts.append(A[st] + f * (B[st] - A[st]))
        I, J = np.meshgrid(np.arange(K), np.arange(K + 1), indexing="ij")
        A = np.stack([I, J], -1).reshape(-1, 2).astype(float)
        add_edges(A, A + [1., 0.], T[I, J].ravel(), T[I + 1, J].ravel())
        I, J = np.meshgrid(np.arange(K + 1), np.arange(K), indexing="ij")
        A = np.stack([I, J], -1).reshape(-1, 2).astype(float)
        add_edges(A, A + [0., 1.], T[I, J].ravel(), T[I, J + 1].ravel())
        I, J = np.meshgrid(np.arange(K), np.arange(K), indexing="ij")
        A = np.stack([I, J], -1).reshape(-1, 2).astype(float)
        add_edges(A, A + [1., 1.], T[I, J].ravel(), T[I + 1, J + 1].ravel())
        if pts:
            P = np.concatenate(pts)
            vx = P[:, 0] - X0; vy = P[:, 1] - Y0
            m = (np.abs(vx) > 1e-14) | (np.abs(vy) > 1e-14)
            angs.append(np.mod(np.arctan2(vy[m], vx[m]), math.pi))
        a = np.sort(np.concatenate(angs))
        a = a[np.concatenate([[True], np.diff(a) > 1e-12])]
        return np.concatenate([[0.0], a, [math.pi]])

    GL8X, GL8W = np.polynomial.legendre.leggauss(8)
    GL16X, GL16W = np.polynomial.legendre.leggauss(16)

    def I_panel_multi(points, Tf, hf, glx=GL8X, glw=GL8W, split=False):
        """I(p) for a list of points via kink-panel Gauss-Legendre.
        All (p,node) pairs are batched through Y0_multi."""
        pxs, pys, ths, wts, owner = [], [], [], [], []
        npanels = []
        for idx, (px, py) in enumerate(points):
            panels = kink_angles(px, py, Tf)
            if split:
                mid = (panels[:-1] + panels[1:]) / 2
                panels = np.sort(np.concatenate([panels, mid]))
            npanels.append(len(panels) - 1)
            lo = panels[:-1]; hi = panels[1:]
            mid = (lo + hi) / 2; half = (hi - lo) / 2
            nodes = (mid[:, None] + half[:, None] * glx[None, :]).ravel()
            w = np.repeat(half, len(glx)) * np.tile(glw, len(lo))
            pxs.append(np.full(len(nodes), px)); pys.append(np.full(len(nodes), py))
            ths.append(nodes); wts.append(w)
            owner.append(np.full(len(nodes), idx))
        pxs = np.concatenate(pxs); pys = np.concatenate(pys)
        ths = np.concatenate(ths); wts = np.concatenate(wts)
        owner = np.concatenate(owner)
        v = Y0_multi(pxs, pys, ths, Tf, hf)
        vals = np.bincount(owner, weights=wts * v * v, minlength=len(points))
        return vals, npanels

    def I_midpoint(points, Tf, hf, N=2880):
        th = (np.arange(N) + 0.5) * math.pi / N
        pxs = np.repeat([p[0] for p in points], N)
        pys = np.repeat([p[1] for p in points], N)
        ths = np.tile(th, len(points))
        v = Y0_multi(pxs, pys, ths, Tf, hf)
        return (v.reshape(len(points), N) ** 2).mean(axis=1) * math.pi

    # ---- old deposited midpoint Y0, vectorized replica (negative control)
    def Y0_old_multi(pxs, pys, ths, Tf, hf, chunk=32768):
        """Faithful vectorization of the deposited Y0: breakpoints at cell
        boundaries only (X,Y integer), 8 midpoint subsegments per segment,
        tau tested at subsegment midpoints, density from subsegment midpoint
        cell.  Validated against a pure-Python transcription in the tests."""
        pxs = np.asarray(pxs, float); pys = np.asarray(pys, float)
        ths = np.asarray(ths, float)
        out = np.empty_like(ths)
        for c0 in range(0, len(ths), chunk):
            sl = slice(c0, min(c0 + chunk, len(ths)))
            th = ths[sl]
            X0 = pxs[sl] * K; Y0 = pys[sl] * K
            DX = np.cos(th) * K; DY = np.sin(th) * K
            tp = tau_pts(X0, Y0, Tf)
            smin = np.full_like(th, -1e30); smax = np.full_like(th, 1e30)
            for D_, C0 in ((DX, X0), (DY, Y0)):
                s1 = np.divide(0.0 - C0, D_, out=np.full_like(th, -1e30), where=(D_ != 0))
                s2 = np.divide(K - C0, D_, out=np.full_like(th, 1e30), where=(D_ != 0))
                smin = np.maximum(smin, np.minimum(s1, s2))
                smax = np.minimum(smax, np.maximum(s1, s2))
            s = smin.copy()
            X = X0 + DX * s; Y = Y0 + DY * s
            total = np.zeros_like(th)
            for _ in range(400):
                active = s < smax - 1e-15
                if not active.any():
                    break
                sn = np.minimum(_next_cross(s, X, DX), _next_cross(s, Y, DY))
                sn = np.minimum(sn, smax)
                sn = np.where(active, sn, s)
                stall = active & (sn <= s + 1e-15)
                if stall.any():
                    sn[stall] = np.minimum(s[stall] + 1e-12, smax[stall])
                # 8 midpoint subsegments of [s,sn]
                fr = (np.arange(8) + 0.5) / 8.0
                smid = s[:, None] + (sn - s)[:, None] * fr[None, :]
                Xs = X0[:, None] + DX[:, None] * smid
                Ys = Y0[:, None] + DY[:, None] * smid
                taus = tau_pts(Xs.ravel(), Ys.ravel(), Tf).reshape(Xs.shape)
                ci = np.clip(np.floor(Xs).astype(int), 0, K - 1)
                cj = np.clip(np.floor(Ys).astype(int), 0, K - 1)
                rho = hf[ci * K + cj]
                seglen = (sn - s) / 8.0
                contrib = np.where(taus <= tp[:, None], rho, 0.0).sum(axis=1) * seglen
                total = np.where(active, total + contrib, total)
                s = sn; X = X0 + DX * s; Y = Y0 + DY * s
            out[sl] = total
        return out

    def I_old(points, Tf, hf, nang=360):
        th = np.arange(nang) * math.pi / nang  # deposited: left endpoints
        pxs = np.repeat([p[0] for p in points], nang)
        pys = np.repeat([p[1] for p in points], nang)
        ths = np.tile(th, len(points))
        v = Y0_old_multi(pxs, pys, ths, Tf, hf)
        return (v.reshape(len(points), nang) ** 2).mean(axis=1) * math.pi

    def Y0_brute(px, py, theta, Tf, hf, ds=2e-7):
        dx, dy = math.cos(theta), math.sin(theta)
        tp = float(tau_pts(np.array([px * K]), np.array([py * K]), Tf)[0])
        lo, hi_ = -1.5, 1.5
        for D_, C0 in ((dx, px), (dy, py)):
            if D_ != 0:
                t1, t2 = (0.0 - C0) / D_, (1.0 - C0) / D_
                lo = max(lo, min(t1, t2)); hi_ = min(hi_, max(t1, t2))
        s = np.arange(lo, hi_, ds)
        X = (px + s * dx) * K; Y = (py + s * dy) * K
        inside = (X > 0) & (X < K) & (Y > 0) & (Y < K)
        X = X[inside]; Y = Y[inside]
        ci = np.clip(np.floor(X).astype(int), 0, K - 1)
        cj = np.clip(np.floor(Y).astype(int), 0, K - 1)
        rho = hf[ci * K + cj]
        tau = tau_pts(X, Y, Tf)
        return float(np.sum(rho[tau <= tp]) * ds)

# ------------------------------------------------------ old Y0 pure python
def Y0_old_pure(px, py, theta, hl, Tl):
    """Direct transcription of the deposited Y0 (independent_check.py),
    used only to validate the vectorized replica."""
    def tau_at(x, y):
        i = min(int(x), K - 1); j = min(int(y), K - 1)
        fx, fy = x - i, y - j
        a, b, c, d = Tl[i][j], Tl[i + 1][j], Tl[i][j + 1], Tl[i + 1][j + 1]
        if fy <= fx:
            return a + (b - a) * fx + (d - b) * fy
        return a + (c - a) * fy + (d - c) * fx
    tp = tau_at(px * K, py * K)
    dx, dy = math.cos(theta), math.sin(theta)
    ts = [-2.0, 2.0]
    for k in range(K + 1):
        if abs(dx) > 1e-12: ts.append((k / K - px) / dx)
        if abs(dy) > 1e-12: ts.append((k / K - py) / dy)
    ts = sorted(set(ts)); tot = 0.0
    for s0, s1 in zip(ts, ts[1:]):
        sm = (s0 + s1) / 2; x, y = px + sm * dx, py + sm * dy
        if not (0 <= x < 1 and 0 <= y < 1):
            continue
        for q in range(8):
            sa = s0 + (s1 - s0) * q / 8; sb = s0 + (s1 - s0) * (q + 1) / 8
            smm = (sa + sb) / 2; xx, yy = px + smm * dx, py + smm * dy
            if 0 <= xx < 1 and 0 <= yy < 1 and tau_at(xx * K, yy * K) <= tp:
                tot += hl[int(xx * K)][int(yy * K)] / U * (sb - sa)
    return tot

def s155_points(Tf):
    """Documented replacement 155-point set (see module docstring)."""
    pts = []
    for i in range(1, 20):
        for j in range(1, 20):
            x, y = i / 20, j / 20
            tau = float(tau_pts(np.array([x * K]), np.array([y * K]), Tf)[0])
            pts.append((tau, x, y))
    pts.sort(key=lambda t: (-t[0], t[1], t[2]))
    chosen = pts[:155]
    boundary = dict(rank155=dict(tau=chosen[-1][0], x=chosen[-1][1], y=chosen[-1][2]),
                    rank156=dict(tau=pts[155][0], x=pts[155][1], y=pts[155][2]))
    return [(x, y) for _, x, y in chosen], boundary

def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--v96", default=os.path.join(here, "..", "c3b", "als-repo", "v96.dat"))
    ap.add_argument("--angular", default=os.path.join(here, "..", "c3b", "als-repo", "angular96.txt"))
    ap.add_argument("--out", default=os.path.join(here, "y0-results.json"))
    ap.add_argument("--grid361", action="store_true",
                    help="also screen the full 0.05 lattice (361 points)")
    args = ap.parse_args()
    t_start = time.time()
    results = dict(
        checker="campaign/repair-r3/y0_check.py",
        command="python3 " + " ".join(sys.argv),
        python=sys.version, numpy=(np.__version__ if HAVE_NUMPY else None),
        tier="point estimates, corroboration only; no certified error bound",
    )
    assert sha256(args.v96) == V96_SHA, "v96.dat hash mismatch"
    assert sha256(args.angular) == ANG_SHA, "angular96.txt hash mismatch"
    hi, Ti = load_v96(args.v96)
    hsum = sum(map(sum, hi))
    assert hsum == 1445069063 and max(map(max, hi)) == 795012 and hi[90][90] == 28
    assert all(hi[i][j] == hi[j][i] for i in range(K) for j in range(K))
    assert all(Ti[i][j] == Ti[j][i] for i in range(K + 1) for j in range(K + 1))
    results["inputs"] = dict(v96_sha256=V96_SHA, angular96_sha256=ANG_SHA,
                             hsum=hsum, hmax=795012, h9090=28)
    results["margins"] = margin_arithmetic(args.angular)

    # rational cross-check (stdlib; float comparison needs numpy Y0)
    rat_tests = [(Q(3,4),Q(3,4),1,0),(Q(3,4),Q(3,4),0,1),(Q(3,4),Q(3,4),1,1),
                 (Q(3,4),Q(3,4),2,1),(Q(3,4),Q(3,4),3,-2),(Q(3,4),Q(3,4),5,3),
                 (Q(11,20),Q(11,20),2,3),(Q(11,20),Q(11,20),-1,4),
                 (Q(3,4),Q(9,20),4,1),(Q(1,2),Q(1,2),3,2),(Q(1,2),Q(1,2),1,-3)]
    rat_out = []
    for px, py, a, b in rat_tests:
        S, yrat = Y0_rational(px, py, a, b, hi, Ti)
        rat_out.append(dict(p=[float(px), float(py)], direction=[a, b],
                            exact_fraction=str(S), Y0_rational=yrat))
    results["rational_Y0"] = rat_out
    if not HAVE_NUMPY:
        results["error"] = "numpy not available; panel integration not run"
        json.dump(results, open(args.out, "w"), indent=1)
        print("numpy required for panel integration; margins+rational written")
        return

    Tf = np.array(Ti, float).ravel()
    hf = (np.array(hi, float) / U).ravel()
    # float vs rational
    maxdiff = 0.0
    for (px, py, a, b), rec in zip(rat_tests, rat_out):
        th = math.atan2(b, a) % math.pi
        yf = float(Y0_multi([float(px)], [float(py)], [th], Tf, hf)[0])
        rec["Y0_float"] = yf; rec["diff"] = yf - rec["Y0_rational"]
        maxdiff = max(maxdiff, abs(rec["diff"]))
    results["rational_vs_float_maxdiff"] = maxdiff
    assert maxdiff < 1e-12, maxdiff

    # brute-force fine sampling at 3 points
    brute = []
    for (px, py) in [(0.75, 0.75), (0.55, 0.55), (0.5, 0.5)]:
        for th in [0.3, 1.0, 2.2]:
            yb = Y0_brute(px, py, th, Tf, hf)
            ye = float(Y0_multi([px], [py], [th], Tf, hf)[0])
            brute.append(dict(p=[px, py], theta=th, brute=yb, exact_split=ye,
                              diff=yb - ye))
    results["brute_force"] = dict(ds=2e-7, tolerance=1e-5, cases=brute,
                                  max_abs_diff=max(abs(c["diff"]) for c in brute))
    assert results["brute_force"]["max_abs_diff"] < 1e-5

    # S155 main computation
    points, boundary = s155_points(Tf)
    assert len(points) == 155
    results["point_set"] = dict(
        definition="155 points (i/20,j/20), 1<=i,j<=19, largest tau(p), "
                   "ties lexicographic by (x,y); original stage-D list not deposited",
        boundary_tie=boundary, points=[list(p) for p in points])
    vals, npanels = I_panel_multi(points, Tf, hf)
    mid = I_midpoint(points, Tf, hf)
    order = np.argsort(-vals)
    imax = int(order[0])
    pmax = points[imax]
    # error estimate at leading points: split panels + GL16
    lead = [points[int(i)] for i in order[:5]]
    v_split, _ = I_panel_multi(lead, Tf, hf, split=True)
    v_gl16, _ = I_panel_multi(lead, Tf, hf, glx=GL16X, glw=GL16W)
    err_est = float(max(abs(v_split - vals[order[:5]]).max(),
                        abs(v_gl16 - vals[order[:5]]).max()))
    results["S155"] = dict(
        I_values=[float(v) for v in vals],
        midpoint2880_values=[float(v) for v in mid],
        panels_per_point=npanels,
        max_I=float(vals[imax]), argmax=list(pmax),
        ratio_to_Kstar=float(vals[imax] / float(KSTAR)),
        N_at_argmax=float(3 / math.pi**2 * vals[imax]),
        top10=[dict(p=list(points[int(i)]), I=float(vals[int(i)]),
                    ratio=float(vals[int(i)] / float(KSTAR))) for i in order[:10]],
        quadrature_error_estimate_leading5=err_est,
        split_panel_values_leading5=[float(v) for v in v_split],
        gl16_values_leading5=[float(v) for v in v_gl16],
    )
    # stage-D top5 comparison
    sd_pts = [(x, y) for _, x, y in STAGE_D_TOP]
    sd_vals, _ = I_panel_multi(sd_pts, Tf, hf)
    results["stageD_top5_comparison"] = [
        dict(p=[x, y], stageD_value=v0, panel_value=float(v1), diff=float(v1 - v0))
        for (v0, x, y), v1 in zip(STAGE_D_TOP, sd_vals)]

    # negative control 1: old midpoint Y0
    # validate vectorized replica against pure transcription
    valdiffs = []
    for (px, py) in [(0.75, 0.75), (0.55, 0.55)]:
        for th in [0.3, 1.0, 2.2]:
            yp = Y0_old_pure(px, py, th, hi, Ti)
            yv = float(Y0_old_multi([px], [py], [th], Tf, hf)[0])
            valdiffs.append(abs(yp - yv))
    old_vals = I_old(points, Tf, hf)
    oi = int(np.argmax(old_vals))
    # old method on its own deposited 224-point set
    import random as _random
    old_pts = [((i + 0.5) / 12, (j + 0.5) / 12) for i in range(12) for j in range(12)]
    _random.seed(7)
    for _ in range(60):
        old_pts.append((_random.random(), _random.random()))
    for _ in range(20):
        u = _random.uniform(8, 20); v = _random.uniform(-4, 4)
        old_pts.append(((91 - (u + v) / 64) / K, (91 - (u - v) / 64) / K))
    old224 = I_old(old_pts, Tf, hf)
    o224 = int(np.argmax(old224))
    results["negative_control_old_midpoint"] = dict(
        replica_validation_maxdiff=max(valdiffs),
        on_S155=dict(max_I=float(old_vals[oi]), argmax=list(points[oi]),
                     ratio=float(old_vals[oi] / float(KSTAR)),
                     max_abs_diff_vs_exact=float(np.abs(old_vals - vals).max()),
                     at_S155_argmax=dict(old=float(old_vals[imax]),
                                         exact=float(vals[imax]),
                                         diff=float(old_vals[imax] - vals[imax]))),
        on_own_224=dict(n=len(old_pts), max_I=float(old224[o224]),
                        argmax=list(old_pts[o224]),
                        ratio=float(old224[o224] / float(KSTAR))),
    )
    # negative control 2: perturb one tau entry at a time (checker is live).
    # T[48][48] is tau(0.5,0.5) itself: +1000 moves I(0.5,0.5) strongly.
    # It does not move I at the S155 argmax (0.75,0.75): every triangle
    # touching node (48,48) has tau far below tau(0.75,0.75) even after
    # +1000, so the indicator there is unchanged -- a locality check.
    # T[72][72] is tau(0.75,0.75): +1000 moves I at the argmax directly.
    i5050 = points.index((0.5, 0.5))
    T2 = np.array(Ti, float); T2[48][48] += 1000.0
    Tf2 = T2.ravel()
    pert_pts, _ = I_panel_multi([(0.5, 0.5), pmax], Tf2, hf)
    pert_mid = I_midpoint(points, Tf2, hf)
    porder = np.argsort(-pert_mid)[:3]
    pert_ref, _ = I_panel_multi([points[int(i)] for i in porder], Tf2, hf)
    pi_ = int(porder[int(np.argmax(pert_ref))])
    T3 = np.array(Ti, float); T3[48][48] += 1.0
    pert1, _ = I_panel_multi([(0.5, 0.5)], T3.ravel(), hf)
    T4 = np.array(Ti, float); T4[72][72] += 1000.0
    pert72, _ = I_panel_multi([pmax], T4.ravel(), hf)
    tp_argmax = float(tau_pts(np.array([pmax[0] * K]), np.array([pmax[1] * K]), Tf)[0])
    local_max = max(Ti[i][j] for i in range(47, 50) for j in range(47, 50))
    results["negative_control_tau_perturbation"] = dict(
        T4848=dict(base_value=int(Ti[48][48]),
                   plus1000=dict(I_at_0505=float(pert_pts[0]),
                                 movement_at_0505=float(pert_pts[0] - vals[i5050]),
                                 I_at_argmax=float(pert_pts[1]),
                                 movement_at_argmax=float(pert_pts[1] - vals[imax]),
                                 S155_max_panel_refined=float(pert_ref.max()),
                                 S155_argmax=list(points[pi_]),
                                 S155_max_movement=float(pert_ref.max() - vals[imax])),
                   plus1=dict(I_at_0505=float(pert1[0]),
                              movement_at_0505=float(pert1[0] - vals[i5050])),
                   locality=dict(max_T_on_3x3_nodes_around_48_48=int(local_max),
                                 tau_at_argmax=tp_argmax,
                                 margin=tp_argmax - (local_max + 1000))),
        T7272=dict(base_value=int(Ti[72][72]),
                   plus1000=dict(I_at_argmax=float(pert72[0]),
                                 movement_at_argmax=float(pert72[0] - vals[imax]))),
    )
    if args.grid361:
        grid = [(i / 20, j / 20) for i in range(1, 20) for j in range(1, 20)]
        gmid = I_midpoint(grid, Tf, hf)
        gorder = np.argsort(-gmid)
        lead12 = [grid[int(i)] for i in gorder[:12]]
        gpanel, _ = I_panel_multi(lead12, Tf, hf)
        gi = int(np.argmax(gpanel))
        g10 = [(i / 20, j / 20) for i in range(1, 20, 2) for j in range(1, 20, 2)]
        g10mid = I_midpoint(g10, Tf, hf)
        g10order = np.argsort(-g10mid)
        g10lead = [g10[int(i)] for i in g10order[:6]]
        g10panel, _ = I_panel_multi(g10lead, Tf, hf)
        results["grid361_screen"] = dict(
            midpoint_top12=[dict(p=list(grid[int(i)]), I_midpoint=float(gmid[int(i)]))
                            for i in gorder[:12]],
            panel_leading12=[dict(p=list(p), I=float(v)) for p, v in zip(lead12, gpanel)],
            panel_max=dict(p=list(lead12[gi]), I=float(gpanel[gi])),
            G10_panel_leading=[dict(p=list(p), I=float(v)) for p, v in zip(g10lead, g10panel)],
        )
    results["runtime_seconds"] = time.time() - t_start
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    s = results["S155"]
    print(f"S155 max I = {s['max_I']:.12f} at {s['argmax']}  ratio = {s['ratio_to_Kstar']:.10f}")
    print(f"quadrature error estimate (leading 5) = {err_est:.3e}")
    print(f"old midpoint on S155: max = {old_vals[oi]:.9f} at {points[oi]}; "
          f"max |old-exact| = {np.abs(old_vals-vals).max():.3e}")
    pc = results['negative_control_tau_perturbation']
    print(f"tau perturbation T[48][48]+1000: I(0.5,0.5) movement = "
          f"{pc['T4848']['plus1000']['movement_at_0505']:+.3e}; "
          f"T[72][72]+1000: I(argmax) movement = "
          f"{pc['T7272']['plus1000']['movement_at_argmax']:+.3e}")
    print(f"wrote {args.out}  ({results['runtime_seconds']:.0f}s)")

if __name__ == "__main__":
    main()
