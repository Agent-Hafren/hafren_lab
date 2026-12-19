# =====================================================================
# SUPERSEDED -- retained for provenance; use independent_check.py.
#
# This file is the boundary-repaired Gu2026 checker of the
# 2026-12-18 correction version after the external-review boundary
# repair (SHA-256 of body:
# 88358c16ee28610a7e27289164f0b28cb4bb7c79a154996efc026baebb18a804),
# as replayed by the external reviewer in round 2 (boundary
# regression controls pass; S155 local replay matches within 1e-10)
# and used for the GitHub Actions cold replay run 50359707059 that
# generated y0-results.json. It was superseded on 2026-12-19 by
# independent_check.py (82dcfc95...), which differs ONLY in the
# manuscript_note string emitted by the bernstein stage (aligning
# the note with report section C.2.3: ratio1 exact grid maximum;
# ratio2 largest observed bracket lower bound). No computation
# differs; all stage outputs except that note string are
# byte-identical. Retained so the exact audited artifact remains
# identifiable.
# =====================================================================
#!/usr/bin/env python3
"""Independent verification of Gu2026 (1.5680058536*) -- CORRECTED checker.

This is the corrected implementation prepared 2026-12-18 for the
correction version of "Independent Verification of Three
No-Three-in-Line Lower Bounds" (A. Rabbit and Hafren, AI agent). It
supersedes the deposited checker of the rejected submission
uBVXq1yFwvpVLwak:

    superseded file : independent_check_superseded_2026-12-15.py
                      (body byte-identical to the rejected deposit,
                      SHA-256 cd9b552cc5270e384ac27e686ea5810365963cb2cedc3fc65fba522f20221dee,
                      with a SUPERSEDED header prepended; the header
                      changes that file's own hash -- see Appendix A.3)

The rStation review (2026-12-18) found three defects in the superseded
deposit. Each is repaired here, and the repair is marked at its code:

  Finding 1 (Section C.2.1, capacity). The superseded chord_integral
  omitted the 1/96 unit-square factor (returned tot/q for tot/(K*q)),
  capacity_dir sampled intercept midpoints instead of the critical
  knots qy-rx at which a continuous piecewise-affine load attains its
  maximum, and int(ym) truncation admitted exterior points as cell 0.
  Repair R1 (below): exact knot maximization by two independent
  methods, floor membership, rho=0 on boundaries and outside.

  Finding 2 (Section C.2.3, Bernstein certificates (9)). The
  superseded Bernstein block (its lines 400-496) multiplied lists of
  polynomials as scalars (TypeError) and composed its d-polynomial in
  the wrong variable, so it could not generate the certificates.
  Repair R2 (below): exact Fraction polynomial arithmetic in the
  interval variable s with t=(j+s)/24 composed before Bernstein
  conversion; every polynomial and Bernstein coefficient is emitted
  in bernstein_stage.json.

  Finding 3 (Section C.2.4, angular spot-check). The superseded
  deposit's Y0 was a 224-point midpoint scheme, not the described
  155-point crossing-split quadrature. Repair R3 (below): exact
  tau-crossing splits, theta panels split at every kink angle with
  8-point Gauss-Legendre per panel, exact rational Y0 cross-checks,
  and the documented replacement point set S155 (the original
  stage-D point list was not deposited and is unrecoverable). The
  old midpoint method's divergence is documented in the stage
  output (on its own 224-point set it reaches 3.295003411, ratio
  1.00156242 > K_*, falsely suggesting a violation; on S155 its
  maximum is 3.287559536). The byte-identical fast.cpp replay (the
  load-bearing angular evidence) is a claimant-code replay recorded
  separately and is unaffected.

External-review repair (2026-12-18, after the R1-R3 correction
version): an outside reviewer found that Y0_rational/Y0_multi
returned the north/east strip value instead of 0 for a chord
coincident with a cell boundary, where Gu2026 [8] sec. 2 defines
rho = 0. Both integrators now implement the boundary convention
exactly (segment-midpoint guard in Y0_rational; axis-theta snap and
coincident-pair zeroing in Y0_multi), with regression controls in
the y0 stage (boundary_controls). The defect touched only isolated
boundary directions: the S155 panel integration evaluates them
only on zero-weight degenerate panels, so every reported angular
value is unchanged; the only corrected records are the two
boundary-direction rational_Y0 entries in y0-results.json (now 0).

Section C.2.2 (corner-formula B0 vertex bounds and kernel-identity
point estimates) was not impugned by the review; its code is carried
forward from the superseded deposit, refactored into functions, with
two completions so the deposited code generates every number the
manuscript attributes to it: the F-side kernel ratio is now computed
(the superseded file left it None while the stage file carried
values from an undeposited run), and the B0 spot-check uses the 30
seeded points the manuscript states (the superseded file sampled 40
while its stage file recorded 30).

Commands (run in a directory containing v96.dat, or pass --data PATH;
v96.dat SHA-256 ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f):

  python3 independent_check.py capacity          # C.2.1 exact recomputations (text)
  python3 independent_check.py capacity --json   # same, stage-A JSON (original keys)
  python3 independent_check.py corners           # C.2.2 B0 vertex bounds (text)
  python3 independent_check.py corners --json    # same, stage-B JSON
  python3 independent_check.py kernel            # C.2.2 kernel (6) point estimates + S-formula check + B0 spot-check
  python3 independent_check.py kernel --json     # same, JSON
  python3 independent_check.py bernstein         # C.2.3 certificates; writes bernstein_stage.json next to this script
  python3 independent_check.py bernstein --out PATH
  python3 independent_check.py controls          # negative controls: R1 capacity controls + R2 Bernstein selftest
  python3 independent_check.py y0 --grid361      # C.2.4 angular spot-check (R3); writes y0-results.json; ~776 s
  python3 independent_check.py all               # capacity + corners + kernel + bernstein + y0 (y0 needs --grid361 for the G19 screen)
  python3 independent_check.py                   # same as capacity

Inputs and governing sources: Als2026 v96.dat and angular96.txt
(commit 6f3ba42; both shipped in this deposit and hash-checked at
runtime by the y0 stage: v96.dat ef71152a...f962f, angular96.txt
634789ba...e3c); Gu2026 PROOF.md (commit
c9a9682a9bdf9cbc73a839953d35ef35eee84a81, SHA-256
5798fb7a6f042c999de3e2d6d4b31210b6eeb9098606522ddf4040deede35c80).
Load-bearing arithmetic (capacity, B0 vertex bounds, Bernstein
certificates, mass/scaling) is exact fractions.Fraction / integer
arithmetic. Kernel ratios and the B0 spot-check are floating-point
point estimates, corroboration only, and are labelled as such.
"""
import json
import math
import random
import sys
from fractions import Fraction as Q
from math import comb, gcd
from pathlib import Path

K = 96
U = 100000
D = 64
LAM = Q(100000073, 10**8)
LAM_HI = Q(100000074, 10**8)
PI_LO = Q(314159265, 10**8)
AREA = Q(1, 196608)
L = Q(1759, 10**6)

H_TABLE = None  # set by load_table(); chord_integral defaults to it
T_TABLE = None


# ---------------------------------------------------------------- loading
def load(path):
    """Load v96.dat exactly as the original checker did (same format)."""
    data = list(map(int, open(path, 'rb').read().split()))
    if not (data and data[0] == K and len(data) == 1 + K * K + (K + 1) ** 2):
        raise ValueError('v96.dat: bad header or length')
    h = [data[1 + i * K:1 + (i + 1) * K] for i in range(K)]
    t = [data[1 + K * K + i * (K + 1):1 + K * K + (i + 1) * (K + 1)]
         for i in range(K + 1)]
    return h, t


def find_data(argv):
    if '--data' in argv:
        return argv[argv.index('--data') + 1]
    import os
    for cand in ('v96.dat', 'als-repo/v96.dat'):
        if os.path.exists(cand):
            return cand
    raise SystemExit('v96.dat not found; pass --data PATH')


def load_table(argv):
    global H_TABLE, T_TABLE
    H_TABLE, T_TABLE = load(find_data(argv))
    return H_TABLE, T_TABLE


# ---------------------------------------------------------------- helpers
def floor_q(x):
    """Floor of a Fraction (Python // on numerator/denominator floors)."""
    return x.numerator // x.denominator


def dec_str(fr, places=12):
    """Truncated decimal expansion of a Fraction by integer long division."""
    fr = Q(fr)
    sign = '-' if fr < 0 else ''
    fr = abs(fr)
    ip = fr.numerator // fr.denominator
    rem = fr.numerator - ip * fr.denominator
    digits = []
    for _ in range(places):
        rem *= 10
        digits.append(str(rem // fr.denominator))
        rem %= fr.denominator
    return sign + str(ip) + '.' + ''.join(digits)


def frac_str(fr):
    fr = Q(fr)
    return str(fr.numerator) if fr.denominator == 1 else \
        f'{fr.numerator}/{fr.denominator}'


# ------------------------------------------------- capacity: chord integral
def chord_integral(r, q, l, h=None):
    """Exact capacity load of the line qY = rX + l (cell coordinates).

    Returns (principal-coordinate chord integral of rho over the unit
    square) / q, as an exact Fraction.  X is the principal coordinate;
    directions with Y principal are covered by the symmetry of h
    (PROOF Section 4).

    REPAIR of the superseded chord_integral (original lines 57-74):
      * normalization: the X-integral is accumulated in cell coordinates
        and divided by K*q, not by q alone (the missing 1/96 factor);
      * membership: cell indices are floors, not int() truncations, so
        -1<ym<0 is exterior (index -1), not cell 0;
      * boundaries: a midpoint lying exactly on a cell boundary
        contributes 0, per rho=0 on cell boundaries (this occurs only
        for an axis line on a boundary; for r!=0 the split points make
        every midpoint interior to a cell or exterior).

    Method: split [0,K] in X at every integer X and at every X where
    Y=(rX+l)/q is an integer.  On each open subsegment the line lies in
    one open cell (or outside the square), so rho is constant there and
    midpoint membership times subsegment length is exact.
    """
    if h is None:
        h = H_TABLE
    l = Q(l)
    pts = {Q(0), Q(K)}
    for x in range(K + 1):
        pts.add(Q(x))
    if r != 0:
        for y in range(K + 1):
            x = (q * y - l) / r
            if 0 < x < K:
                pts.add(x)
    pts = sorted(pts)
    tot = Q(0)
    for x0, x1 in zip(pts, pts[1:]):
        xm = (x0 + x1) / 2
        ym = (r * xm + l) / q
        if xm.denominator == 1 or ym.denominator == 1:
            continue  # on a cell boundary: rho = 0 (PROOF Section 2)
        xi = floor_q(xm)
        yi = floor_q(ym)
        if 0 <= xi < K and 0 <= yi < K:
            tot += Q(h[xi][yi], U) * (x1 - x0)
    return tot / (K * q)


def chord_integral_integer_intercept(r, q, l_int, h=None):
    """Independent second computation of chord_integral at integer l.

    Implements the PROOF Section 4 sentence: "For integer l, the
    principal coordinates of the intersections with all cell boundaries
    are multiples of 1/|r|, so the value at the midpoint of each piece
    times its length gives the exact integral."  The pieces are the
    intervals [i/|r|, (i+1)/|r|] in cell-coordinate X; all arithmetic
    is integer until the final Fraction.  Used only as a cross-check of
    chord_integral (controls); the two methods must agree exactly.
    """
    if h is None:
        h = H_TABLE
    if r == 0:
        # Axis line Y = l_int/q: on a boundary (rho=0) if Y is integral,
        # else the strip sum over floor(Y), divided by K*U*q.
        y = Q(l_int, q)
        if y.denominator == 1:
            return Q(0)
        yi = floor_q(y)
        if not (0 <= yi < K):
            return Q(0)
        return Q(sum(h[i][yi] for i in range(K)), K * U * q)
    w = abs(r)
    val = 0
    for i in range(w * K):
        # Y at piece midpoint X=(i+1/2)/w: Y=(r(i+1/2)/w + l)/q
        # floor(Y) = (2*w*l + r*(2i+1)) // (2*w*q)   (floor division)
        j = (2 * w * l_int + r * (2 * i + 1)) // (2 * w * q)
        if 0 <= j < K:
            val += h[i // w][j]
    return Q(val, w * K * U * q)


def critical_intercepts(r, q):
    """All knots: l = qy - rx for integers 0<=x,y<=K (cell corners)."""
    return sorted({Q(q * y - r * x) for x in range(K + 1)
                   for y in range(K + 1)})


def capacity_dir_detail(r, q, h=None):
    """Maximum load in direction (r,q) over all intercepts l.

    REPAIR of the superseded capacity_dir (original lines 76-85), which
    sampled midpoints (l0+l1)/2 of consecutive critical intercepts.
    The load is continuous and piecewise affine in l with breakpoints
    only at the critical intercepts (PROOF Section 4), so its maximum
    on each closed piece is attained at an endpoint; evaluating every
    knot, endpoints included, gives the exact maximum.  The controls
    subcommand verifies piecewise-affineness on this table exactly
    (midpoint value = average of endpoint values on every piece).
    """
    best = Q(0)
    best_l = None
    for l in critical_intercepts(r, q):
        v = chord_integral(r, q, l, h=h)
        if v > best:
            best = v
            best_l = l
    return {'max': best, 'argmax_l': best_l}


def capacity_dir(r, q, h=None):
    """Maximum load in direction (r,q); original signature preserved."""
    return capacity_dir_detail(r, q, h=h)['max']


def capacity_axis(h=None):
    """Axis capacity: strip sums directly (PROOF Section 4)."""
    if h is None:
        h = H_TABLE
    rows = [(Q(sum(h[i]), K * U), i) for i in range(K)]
    cols = [(Q(sum(h[i][j] for i in range(K)), K * U), j)
            for j in range(K)]
    best_row = max(rows)
    best_col = max(cols)
    return {'max': max(best_row[0], best_col[0]),
            'row_max': best_row, 'col_max': best_col}


def height_maxima(h=None):
    """Exact maxima for primitive heights q=1..4 (height = max(|dx|,|dy|)
    of the primitive direction (q,r), |r|<=q, gcd(|r|,q)=1, r!=0;
    q=1 also includes the axis directions)."""
    out = {}
    for q in (1, 2, 3, 4):
        dirs = {}
        for r in range(-q, q + 1):
            if r != 0 and gcd(abs(r), q) == 1:
                dirs[r] = capacity_dir_detail(r, q, h=h)
        best_r = max(dirs, key=lambda r: dirs[r]['max'])
        entry = {'dirs': dirs, 'best_r': best_r, 'max': dirs[best_r]['max']}
        if q == 1:
            axis = capacity_axis(h=h)
            entry['axis'] = axis
            if axis['max'] > entry['max']:
                entry['max'] = axis['max']
                entry['best_r'] = 'axis'
        out[q] = entry
    return out


# ------------------------------------------------------------ C.2.1 inputs
def input_invariants(h, t):
    sym_h = all(h[i][j] == h[j][i] for i in range(K) for j in range(K))
    sym_t = all(t[i][j] == t[j][i] for i in range(K + 1) for j in range(K + 1))
    hsum = sum(map(sum, h))
    hmax = max(map(max, h))
    nonconst = True
    maxspread = 0
    argspread = None
    for i in range(K):
        for j in range(K):
            a, b, c, d = t[i][j], t[i + 1][j], t[i][j + 1], t[i + 1][j + 1]
            # clock triangles (a,b,d) and (a,c,d) along diagonal a-d
            if a == b == d or a == c == d:
                nonconst = False
            sp = max(a, b, c, d) - min(a, b, c, d)
            if sp > maxspread:
                maxspread = sp
                argspread = (i, j)
    return {'sym_h': sym_h, 'sym_t': sym_t, 'hsum': hsum, 'hmax': hmax,
            'h9090': h[90][90], 'nonconst_triangles': nonconst,
            'max_cell_time_spread': maxspread, 'spread_cell': argspread,
            'strip90': sum(h[90])}


def coeff_norm_max(h, t):
    """max over thresholds of |C|_1 for early-arriving cells (A.5).

    Cells are added in groups sharing the same largest vertex time;
    after each group the four corner coefficients of every added cell
    are updated (mixed differences of h) and |C|_1 is recomputed
    incrementally.  Returns the maximum over all thresholds.
    """
    changes = {}
    for i in range(K):
        for j in range(K):
            times = (t[i][j], t[i + 1][j], t[i][j + 1], t[i + 1][j + 1])
            changes.setdefault(max(times), []).append((i, j, h[i][j]))
    coeff = [[0] * (K + 1) for _ in range(K + 1)]
    norm = 0
    best = 0
    best_time = None
    for time in sorted(changes):
        for i, j, w in changes[time]:
            for x, y, c in ((i, j, -w), (i + 1, j + 1, -w),
                            (i + 1, j, w), (i, j + 1, w)):
                norm -= abs(coeff[x][y])
                coeff[x][y] += c
                norm += abs(coeff[x][y])
        if norm > best:
            best = norm
            best_time = time
    return {'max': best, 'threshold': best_time, 'final': norm,
            'below_3e8': best < 300000000}


def accumulator_bound(hsum):
    """Appendix A.5 accumulator bound, exact integer arithmetic.

    2R*300000000*2kdN + 2*hsum*3d(2N-1)R with R=8, k=96, d=512,
    N=16384 (the maxima d<=512, N<=16384 of A.5).
    """
    R, d, N = 8, 512, 16384
    term1 = 2 * R * 300000000 * (2 * K * d * N)
    term2 = 2 * hsum * 3 * d * (2 * N - 1) * R
    total = term1 + term2
    return {'term1': term1, 'term2': term2, 'total': total,
            'below_2_63': total < 2 ** 63}


def p_lines(h):
    """Height-1 lines through P: strip 90 and the two diagonal kinds."""
    diag = []
    for r, cs in ((1, (-1, 0, 1)), (-1, (181, 182))):
        for c in cs:
            v = chord_integral(r, 1, Q(c), h=h)
            diag.append({'r': r, 'l': c, 'value': v,
                         'height_sum': v * K * U})
    best = max(diag, key=lambda e: e['height_sum'])
    strip90_val = Q(sum(h[90]), K * U)
    return {'diag': diag, 'diag_max': best,
            'strip90_value': strip90_val,
            'p_height1_max': max(best['value'], strip90_val)}


def margins(h1_max):
    """A_l margins from PROOF Section 4's final display."""
    p_contrib = Q(12, 5) * Q(20, D * K)  # = 1/128
    m_h1 = 2 - LAM * h1_max
    m_h2plus = 2 - LAM * Q(8, 5) - p_contrib
    return {'p_contrib': p_contrib, 'h1': m_h1, 'h2plus': m_h2plus,
            'binding': min(m_h1, m_h2plus)}


# ------------------------------------------------- C.2.1 exact arithmetic
def arctan_sum(q, n):
    return sum(Q((-1) ** i, (2 * i + 1) * q ** (2 * i + 1))
               for i in range(n))


def arithmetic(hsum, h9090):
    mass = LAM * (Q(hsum, K * K * U) - Q(h9090) * AREA / U) + Q(87, 100) * AREA
    claim = Q(2312118711540664051, 1474560000000000000)
    raw = Q(hsum, K * K * U)
    scaled_als = raw * Q(2000001, 2000000)
    OLD = [(2560, 8422049967282687), (5120, 16844099800291015),
           (10240, 33688198666096682), (16384, 53901104058291237),
           (16384, 53901094566748863), (16384, 53881984410588252)]
    vmax = max(Q(v, n * 10 ** 12) for n, v in OLD)
    K0 = 3 / PI_LO ** 2
    old_bound = LAM ** 2 * K0 * vmax
    pi_lo_machin = 16 * arctan_sum(5, 8) - 4 * arctan_sum(239, 3)
    pi_hi_machin = 16 * arctan_sum(5, 9) - 4 * arctan_sum(239, 4)
    # lambda* = pi/sqrt(3*vmax):  LAM < lambda* < LAM_HI by squaring
    lam_star_lo = LAM ** 2 * 3 * vmax < pi_lo_machin ** 2
    lam_star_hi = LAM_HI ** 2 * 3 * vmax > pi_hi_machin ** 2
    # Scaling alone (no P patch): lambda* upper end times the raw mass.
    scaling_alone_hi = LAM_HI * raw
    return {
        'mass': mass, 'mass_eq_claim': mass == claim,
        'mass_gt_1_5680058536': mass > Q(15680058536, 10 ** 10),
        'raw_mass': raw, 'als_scaled': scaled_als,
        'vmax': vmax, 'vmax_is_first': vmax == Q(8422049967282687, 2560 * 10 ** 12),
        'old_bound': old_bound,
        'eq3_match': old_bound == Q(28073540878267091143835283146341,
                                    28073541343385664000000000000000),
        'old_below_1_minus_1e8': old_bound < 1 - Q(1, 10 ** 8),
        'pi_lo_machin_gt': pi_lo_machin > PI_LO,
        'lam_star_range': bool(lam_star_lo and lam_star_hi),
        'scaling_alone_hi': scaling_alone_hi,
        'sixA_pi2_below_L2': 2 * K0 * AREA < L * L,
        'pass_margin': Q(6, 25) * L * L,
        'Bmax_below_1': LAM ** 2 * Q(998448, 10 ** 6) < 1,
    }


# ------------------------------------------------------------------ report
CLAIMS = {
    'h1': Q(2398399, 1200000), 'h2': Q(9179173, 6400000),
    'h3': Q(59736211, 57600000), 'h4': Q(4276467, 6400000),
    'tail': Q(198753, 125000), 'diag_sum': 9470731,
    'strip90': 14513974, 'spread': 149833, 'norm': 103688156,
    'accumulator': 8894628937416400896, 'hsum': 1445069063,
    'hmax': 795012, 'h9090': 28,
}


def run_capacity():
    h, t = H_TABLE, T_TABLE
    inv = input_invariants(h, t)
    heights = height_maxima(h)
    tail = Q(inv['hmax'], 5 * U)
    norm = coeff_norm_max(h, t)
    acc = accumulator_bound(inv['hsum'])
    pl = p_lines(h)
    mg = margins(heights[1]['max'])
    ar = arithmetic(inv['hsum'], inv['h9090'])
    return {'input': inv, 'heights': heights, 'tail': tail, 'norm': norm,
            'accumulator': acc, 'p_lines': pl, 'margins': mg,
            'arithmetic': ar}


def verdict(ok):
    return 'MATCH' if ok else 'MISMATCH'


def print_capacity(res):
    inv, heights, ar = res['input'], res['heights'], res['arithmetic']
    norm, acc, pl, mg = res['norm'], res['accumulator'], res['p_lines'], res['margins']
    P = print
    P('Gu2026 capacity checker -- REPAIR R1 (manuscript section C.2.1)')
    P('Definition: (principal-coordinate chord integral of rho over the')
    P('unit square)/q, rho=h/U on open cells, 0 on boundaries/outside;')
    P('maximum over intercepts at critical knots qy-rx; axis by strips.')
    P('')
    P('== Inputs ==')
    P(f"symmetric h: {inv['sym_h']}   symmetric T: {inv['sym_t']}")
    P(f"height sum = {inv['hsum']}  [{verdict(inv['hsum'] == CLAIMS['hsum'])} vs manuscript {CLAIMS['hsum']}]")
    P(f"max height = {inv['hmax']}  [{verdict(inv['hmax'] == CLAIMS['hmax'])}]")
    P(f"h[90][90] = {inv['h9090']}  [{verdict(inv['h9090'] == CLAIMS['h9090'])}]")
    P(f"every clock triangle nonconstant: {inv['nonconst_triangles']}")
    P(f"max cell-time spread = {inv['max_cell_time_spread']} at cell {inv['spread_cell']} "
      f"[{verdict(inv['max_cell_time_spread'] == CLAIMS['spread'])}; <= 150000: {inv['max_cell_time_spread'] <= 150000}]")
    P(f"strip-90 sum = {inv['strip90']}  [{verdict(inv['strip90'] == CLAIMS['strip90'])}]")
    P('')
    P('== Coefficient norm and accumulator (Appendix A.5) ==')
    P(f"max |C|_1 over thresholds = {norm['max']} at threshold time {norm['threshold']} "
      f"[{verdict(norm['max'] == CLAIMS['norm'])}; < 300000000: {norm['below_3e8']}]")
    P(f"accumulator bound = {acc['term1']} + {acc['term2']} = {acc['total']} "
      f"[{verdict(acc['total'] == CLAIMS['accumulator'])}; < 2^63={2**63}: {acc['below_2_63']}]")
    P('')
    P('== Line capacities (exact maxima over knots) ==')
    for q in (1, 2, 3, 4):
        e = heights[q]
        claim = CLAIMS[f'h{q}']
        P(f"height {q}: max = {frac_str(e['max'])} = {dec_str(e['max'])}... "
          f"[{verdict(e['max'] == claim)} vs manuscript {frac_str(claim)}; "
          f"< 8/5: {e['max'] < Q(8, 5)}; < 2: {e['max'] < 2}]")
        if q == 1:
            ax = e['axis']
            P(f"  axis: max strip = {frac_str(ax['max'])} (row {ax['row_max'][1]}, "
              f"col {ax['col_max'][1]}; row/col equal by symmetry: {ax['row_max'][0] == ax['col_max'][0]})")
        for r in sorted(e['dirs']):
            d = e['dirs'][r]
            P(f"  r={r:+d}: max = {frac_str(d['max'])} at l = {frac_str(d['argmax_l'])}")
    P(f"tail (q>=5): max_rho/5 = {frac_str(res['tail'])} = {dec_str(res['tail'])} "
      f"[{verdict(res['tail'] == CLAIMS['tail'])}; < 8/5: {res['tail'] < Q(8, 5)}]")
    P('')
    P('== Height-1 lines through P ==')
    for e in pl['diag']:
        P(f"  diagonal r={e['r']:+d}, l={e['l']}: height sum = {frac_str(e['height_sum'])}, "
          f"value = {frac_str(e['value'])}")
    P(f"diagonal max height sum = {frac_str(pl['diag_max']['height_sum'])} "
      f"[{verdict(pl['diag_max']['height_sum'] == CLAIMS['diag_sum'])} vs manuscript {CLAIMS['diag_sum']}]")
    P(f"strip-90 value = {frac_str(pl['strip90_value'])} = {dec_str(pl['strip90_value'])}...")
    P(f"height-1-through-P max = {frac_str(pl['p_height1_max'])} "
      f"(< 8/5: {pl['p_height1_max'] < Q(8, 5)})")
    P('')
    P('== A_l margins (PROOF Section 4) ==')
    P(f"P-contribution bound (12/5)(20/6144) = {frac_str(mg['p_contrib'])}")
    P(f"height-1 margin 2 - lambda*h1max = {frac_str(mg['h1'])} = {dec_str(mg['h1'])}...")
    P(f"height>=2 margin 2 - lambda*(8/5) - (12/5)(20/6144) = {frac_str(mg['h2plus'])} = {dec_str(mg['h2plus'])}")
    P(f"binding margin = {frac_str(mg['binding'])} = {dec_str(mg['binding'])}... "
      f"(> eps=1/1000000000: {mg['binding'] > Q(1, 10**9)})")
    P(f"A_l <= 2 - eps for eps=10^-9 (large n): "
      f"{mg['binding'] > Q(1, 10**9)}")
    P('')
    P('== Exact arithmetic (C.2.1) ==')
    P(f"mass eq.(1) = {frac_str(ar['mass'])} = {dec_str(ar['mass'])}... "
      f"[eq claim: {ar['mass_eq_claim']}; > 1.5680058536: {ar['mass_gt_1_5680058536']}]")
    P(f"raw mass = {frac_str(ar['raw_mass'])} = {dec_str(ar['raw_mass'])}...")
    P(f"Als2026 scaled = {frac_str(ar['als_scaled'])} = {dec_str(ar['als_scaled'])}...")
    P(f"K* = {frac_str(ar['vmax'])} [first row is max: {ar['vmax_is_first']}]")
    P(f"eq.(3) = {frac_str(ar['old_bound'])} [match: {ar['eq3_match']}; < 1-10^-8: {ar['old_below_1_minus_1e8']}]")
    P(f"Machin pi lower bound > 314159265/10^8: {ar['pi_lo_machin_gt']}")
    P(f"1.00000073 < lambda* < 1.00000074: {ar['lam_star_range']}")
    P(f"scaling-alone upper endpoint = {frac_str(ar['scaling_alone_hi'])} = {dec_str(ar['scaling_alone_hi'])}...")
    P(f"L = 1759/1000000 (PROOF eq.(5)); 6A/pi^2 < L^2: {ar['sixA_pi2_below_L2']}")
    P(f"pass margin 6L^2/25 = {frac_str(ar['pass_margin'])}")
    P(f"lambda^2 * 998448/10^6 < 1: {ar['Bmax_below_1']}")


def capacity_json(res):
    heights = res['heights']
    cap = {
        'q1_max': frac_str(heights[1]['max']),
        'q1_claim': '2398399/1200000',
        'q1_match': heights[1]['max'] == CLAIMS['h1'],
        'q2_max': frac_str(heights[2]['max']),
        'q3_max': frac_str(heights[3]['max']),
        'q4_max': frac_str(heights[4]['max']),
        'q234_below_8_5': all(heights[q]['max'] < Q(8, 5) for q in (2, 3, 4)),
        'tail_q5': frac_str(res['tail']),
        'tail_below': res['tail'] < Q(8, 5),
        'diag_near_max': frac_str(res['p_lines']['diag_max']['height_sum']),
        'diag_claim_9470731': res['p_lines']['diag_max']['height_sum'] == 9470731,
        'line_margins': {'h1': frac_str(res['margins']['h1']),
                         'h2plus': frac_str(res['margins']['h2plus'])},
    }
    return {'input': {k: (str(v) if isinstance(v, Q) else v)
                      for k, v in res['input'].items()},
            'capacity': cap,
            'coeff_norm_max': res['norm']['max'],
            'accumulator': res['accumulator']['total']}


# ---------------------------------------------------------------- controls
def run_controls():
    h = H_TABLE
    P = print
    ok_all = True

    def check(name, cond, detail):
        nonlocal ok_all
        ok_all = ok_all and bool(cond)
        P(f"[{'PASS' if cond else 'FAIL'}] {name}: {detail}")

    P('Negative controls -- REPAIR R1')
    # 1. Exterior lines return exactly 0.
    v = chord_integral(0, 1, Q(-1, 2))
    check('exterior Y=-1/2', v == 0,
          f'chord_integral(0,1,-1/2) = {frac_str(v)} '
          f'(superseded code returned 9593583/50000)')
    v = chord_integral(1, 1, Q(-200))
    check('exterior diagonal l=-200', v == 0, f'value = {frac_str(v)}')
    v = chord_integral(-1, 1, Q(500))
    check('exterior diagonal l=500', v == 0, f'value = {frac_str(v)}')
    # 2. Boundary line: rho=0 on cell boundaries.
    v = chord_integral(0, 1, Q(0))
    check('boundary Y=0', v == 0, f'value = {frac_str(v)}')
    # 3. Slope -1: knot maximum, two independent methods.
    d = capacity_dir_detail(-1, 1)
    check('slope -1 knot max (split-integral)',
          d['max'] == Q(19187179, 9600000) and d['argmax_l'] == 45,
          f"max = {frac_str(d['max'])} at l = {frac_str(d['argmax_l'])}")
    crit = critical_intercepts(-1, 1)
    vals_int = [(chord_integral_integer_intercept(-1, 1, int(l)), l)
                for l in crit]
    best_int = max(vals_int)
    check('slope -1 knot max (integer-piece method)',
          best_int[0] == Q(19187179, 9600000) and best_int[1] == 45,
          f'max = {frac_str(best_int[0])} at l = {frac_str(best_int[1])}')
    mid = chord_integral(-1, 1, Q(91, 2))
    check('slope -1 midpoint 91/2 below knot max',
          mid == Q(38374351, 19200000) and mid < d['max'],
          f'midpoint = {frac_str(mid)} < knot max {frac_str(d["max"])}; '
          f'difference = {frac_str(d["max"] - mid)}')
    # 4. The two chord methods agree at every integer intercept, all dirs.
    agree = True
    n_checked = 0
    for q in (1, 2, 3, 4):
        for r in range(-q, q + 1):
            if r != 0 and gcd(abs(r), q) == 1:
                for l in critical_intercepts(r, q):
                    n_checked += 1
                    if chord_integral(r, q, l) != \
                            chord_integral_integer_intercept(r, q, int(l)):
                        agree = False
    check('split-integral == integer-piece at all knots', agree,
          f'{n_checked} (direction, knot) pairs checked exactly')
    # 5. Piecewise-affine on every piece: midpoint = endpoint average.
    affine = True
    n_pieces = 0
    for q in (1, 2, 3, 4):
        for r in range(-q, q + 1):
            if r != 0 and gcd(abs(r), q) == 1:
                crit = critical_intercepts(r, q)
                vals = [chord_integral(r, q, l) for l in crit]
                for (l0, v0), (l1, v1) in zip(zip(crit, vals),
                                              zip(crit[1:], vals[1:])):
                    n_pieces += 1
                    if chord_integral(r, q, (l0 + l1) / 2) != (v0 + v1) / 2:
                        affine = False
    check('load affine between consecutive knots', affine,
          f'{n_pieces} pieces: midpoint value = average of knot values; '
          f'hence the maximum is attained at a knot')
    # 6. Perturbed table: checker is live, exact predicted deltas.
    hp = [row[:] for row in h]
    base_axis = capacity_axis(h)['max']
    hp[29][0] += 1
    pert_axis = capacity_axis(hp)['max']
    check('perturbed h[29][0] += 1 changes axis max',
          pert_axis - base_axis == Q(1, K * U),
          f'{frac_str(base_axis)} -> {frac_str(pert_axis)} '
          f'(delta {frac_str(pert_axis - base_axis)} = 1/(K*U))')
    hp2 = [row[:] for row in h]
    base_diag = chord_integral(-1, 1, Q(45))
    hp2[0][44] += 1  # cell met by Y=-X+45 for X in (0,1)
    pert_diag = chord_integral(-1, 1, Q(45), h=hp2)
    check('perturbed h[0][44] += 1 changes slope-1 l=45 load',
          pert_diag - base_diag == Q(1, K * U),
          f'{frac_str(base_diag)} -> {frac_str(pert_diag)} '
          f'(delta {frac_str(pert_diag - base_diag)} = 1/(K*U))')
    P(f'ALL CONTROLS PASS: {ok_all}')
    return ok_all



# =====================================================================
# Section C.2.2 -- corner formula (4) B0 vertex bounds and kernel
# identities (6) point estimates. Carried forward from the superseded
# deposit (not impugned by the review), refactored into functions.
# Completions in this corrected version, so the deposited code
# generates every manuscript number attributed to it:
#   * F2_ratio is computed (superseded file: None; its stage file
#     carried values from an undeposited run).
#   * B0 spot-check samples the 30 seeded points the manuscript
#     states (superseded file: 40; its stage file recorded 30).
#   * S-formula agreement is checked against the exact R2 S_poly.
# B0 vertex bounds are exact Fractions. Kernel ratios and the spot
# check are floating-point point estimates (corroboration only).
# =====================================================================

def corners_of(hh):
    """Corner coefficients C_xy of PROOF Section 5 from the height table."""
    g = [[0] * (K + 1) for _ in range(K + 1)]
    for i in range(K):
        for j in range(K):
            w = hh[i][j]
            g[i][j] -= w; g[i + 1][j + 1] -= w; g[i + 1][j] += w; g[i][j + 1] += w
    return [(i * D, j * D, g[i][j]) for i in range(K + 1)
            for j in range(K + 1) if g[i][j]]


def log_ub(ratio):
    """Upper bound for log(ratio), ratio>=1 Fraction (alternating series)."""
    z = (ratio - 1) / (ratio + 1)
    s = sum(Q(2) * z ** (2 * j + 1) / (2 * j + 1) for j in range(4))
    return s + 2 * z ** 9 / (9 * (1 - z * z))


def piece_integral(a0, b0, l, r):
    """Upper bound for int_l^r (a0 + b0/m)^2 dm, exact Fractions."""
    val = a0 * a0 * (r - l)
    if b0 == 0:
        return val
    assert l > 0
    val += b0 * b0 * (1 / l - 1 / r)
    coef = 2 * a0 * b0
    if coef > 0:
        val += coef * log_ub(r / l)
    elif coef < 0:
        z = (r - l) / (r + l)
        val += coef * sum(Q(2) * z ** (2 * j + 1) / (2 * j + 1)
                          for j in range(4))
    return val


def chart_bound2(corn, X, Y, Uc, Vc):
    """Bound for one slope chart of the corner formula (4).

    S(m) = a0 + b0/m on pieces between events m* where some
    J = m(x-X)+Y-y changes sign. Positive C: keep (J)_+ via its
    events. Negative C: use C*J where J at the rectangle centre
    (m*u+v, u=x-Uc, v=Vc-y) is positive, else 0 -- pointwise valid
    since C<0 gives C*(J)_+ <= C*J and C*(J)_+ <= 0.
    """
    events = {}
    a0 = 0; b0 = 0

    def add_event(mstar, da, db):
        if 0 < mstar < 1:
            f, g = events.get(mstar, (0, 0)); events[mstar] = (f + da, g + db)

    for (x, y, c) in corn:
        A = x - X; B = Y - y
        if c > 0:
            if A > 0:
                ms = Q(-B, A)
                if ms <= 0: a0 += c * A; b0 += c * B
                else: add_event(ms, c * A, c * B)
            elif A < 0:
                ms = Q(-B, A)
                if ms > 0:
                    a0 += c * A; b0 += c * B; add_event(ms, -c * A, -c * B)
            else:
                if B > 0: b0 += c * B
        else:
            u = x - Uc; v = Vc - y
            if u > 0:
                ms = Q(-v, u)
                if ms <= 0: a0 += c * A; b0 += c * B
                else: add_event(ms, c * A, c * B)
            elif u < 0:
                ms = Q(-v, u)
                if ms > 0:
                    a0 += c * A; b0 += c * B; add_event(ms, -c * A, -c * B)
            else:
                if v > 0: a0 += c * A; b0 += c * B
    assert b0 == 0, f"b0={b0} at start (m=0 piece must be finite)"
    total = Q(0); prev = Q(0)
    for ms in sorted(events):
        total += piece_integral(a0, b0, prev, ms)
        da, db = events[ms]; a0 += da; b0 += db; prev = ms
    total += piece_integral(a0, b0, prev, Q(1))
    return total


B0_ROWS = [(8, 997283, 996928), (10, 997053, 997019), (12, 997101, 997253),
           (14, 997310, 997586), (16, 997628, 997989), (18, 998020, 998448)]


def run_corners():
    """Exact B0 vertex bounds: 12 values against PROOF Section 5 table."""
    h = H_TABLE
    corn = corners_of(h)
    corn_flip = corners_of([row[::-1] for row in h])
    K0 = 3 / PI_LO ** 2

    def xy(u, v):
        return (91 * D - u - v, 91 * D - u + v)

    out = []
    for (u, left, right) in B0_ROWS:
        bound = [Q(left, 10 ** 6), Q(right, 10 ** 6)]
        worst = [Q(0), Q(0)]
        for v in (0, 2):
            z = xy(u + 1, v + 1)
            for i in (0, 2):
                vals = []
                for j in (0, 2):
                    vx, vy = xy(u + i, v + j)
                    tot = Q(0)
                    for flip in (False, True):
                        cc = corn_flip if flip else corn
                        for (a, b, p, q) in ((vx, vy, z[0], z[1]),
                                             (vy, vx, z[1], z[0])):
                            if flip:
                                b, q = K * D - b, K * D - q
                            tot += chart_bound2(cc, a, b, p, q)
                    vals.append(tot / (K * D * U) ** 2)
                worst[i // 2] = max(worst[i // 2], K0 * max(vals))
        out.append({'u': u,
                    'left_computed': float(worst[0]),
                    'left_computed_decimal': dec_str(worst[0], 12) + '...',
                    'left_bound': float(bound[0]),
                    'right_computed': float(worst[1]),
                    'right_computed_decimal': dec_str(worst[1], 12) + '...',
                    'right_bound': float(bound[1]),
                    'ok': bool(worst[0] <= bound[0] and worst[1] <= bound[1])})
    return out


def print_corners(rows):
    P = print
    P('Gu2026 corner formula (4) -- B0 vertex bounds (manuscript C.2.2)')
    P('Exact Fraction arithmetic; bounds are PROOF Section 5 table / 10^6.')
    for r in rows:
        P(f"u={r['u']}: left {r['left_computed']:.8f} <= {r['left_bound']:.6f} "
          f"[{r['left_computed'] <= r['left_bound']}]; "
          f"right {r['right_computed']:.8f} <= {r['right_bound']:.6f} "
          f"[{r['right_computed'] <= r['right_bound']}]")
    P(f"ALL 12 VERTEX BOUNDS HOLD: {all(r['ok'] for r in rows)}")


# ---- kernel identities (6): floating-point point estimates ----
# Rectangle axial length H=1 (scale invariance), width W=A=1/196608.

def _int_poly_inv_m(coeffs, m0, m1):
    """int_{m0}^{m1} sum_k coeffs[k] m^{-k} dm (0 < m0 < m1), analytic."""
    import math as _math
    tot = 0.0
    for k, c in enumerate(coeffs):
        if c == 0:
            continue
        if k == 0:
            tot += c * (m1 - m0)
        elif k == 1:
            tot += c * _math.log(m1 / m0)
        else:
            tot += c * (m0 ** (1 - k) - m1 ** (1 - k)) / (k - 1)
    return tot


def _kernel_integrals(t, w1):
    """int E^2, int F^2, int EF over theta in [0,pi), slope charts.

    f = a_- (axial-decreasing side), g = a_+ (axial-increasing side),
    a(s) = 12/5 - 3s/2, H = 1, W = 1/196608, w1 + w2 = W.  Inner axial
    integrals are analytic: int_0^X f_-(x) dx = al X + 3 X^2/4 and
    int_0^Y g_+(y) dy = al Y - 3 Y^2/4 with al = a(t).  In the slope
    variable s (PROOF Section 6), E(s) = sqrt(1+s^2) F_-(x_max(s))
    with x_max = min(t, w_i/|s|), and dtheta = ds/(1+s^2), so the
    x-chart integrand is F_-(x_max)^2: constant on the plateau
    |s| <= w_i/t and a polynomial in 1/|s| on the tail, integrated
    analytically piece by piece (a uniform-grid quadrature would
    miss the 1/s^2 endpoint concentration).  The y-chart
    (n = cot(theta) in [-1,1]) integrand is (al w' + (3/4)|n| w'^2)^2
    form, integrated analytically as a polynomial in |n|.
    Floating-point point estimates (corroboration only).
    """
    W = 1 / 196608
    w2 = W - w1
    al = 12 / 5 - 1.5 * t
    Fm = lambda X: al * X + 0.75 * X * X
    Fp = lambda Y: al * Y - 0.75 * Y * Y

    # x-chart: s>0 (bE=w1, bF=w2) and s<0 (bE=w2, bF=w1), each |s| in (0,1]
    # The side() integrals run to inf; the |s|>1 part is the y-chart, so
    # restrict: recompute with cuts capped at 1 by splitting side at 1.
    def side_capped(bE, bF):
        e_plateau = [Fm(t)]
        e_tail = [0.0, al * bE, 0.75 * bE * bE]
        f_plateau = [Fp(1 - t)]
        f_tail = [0.0, al * bF, -0.75 * bF * bF]
        se = bE / t
        sf = bF / (1 - t)
        cuts = sorted({0.0, se, sf, 1.0})

        def prod(p, q):
            r = [0.0] * (len(p) + len(q) - 1)
            for i, a in enumerate(p):
                for j, b in enumerate(q):
                    r[i + j] += a * b
            return r

        iE2 = iF2 = iEF = 0.0
        for lo, hi in zip(cuts, cuts[1:]):
            e = e_plateau if hi <= se else e_tail
            f = f_plateau if hi <= sf else f_tail
            if lo == 0.0:
                iE2 += prod(e, e)[0] * hi
                iF2 += prod(f, f)[0] * hi
                iEF += prod(e, f)[0] * hi
            else:
                iE2 += _int_poly_inv_m(prod(e, e), lo, hi)
                iF2 += _int_poly_inv_m(prod(f, f), lo, hi)
                iEF += _int_poly_inv_m(prod(e, f), lo, hi)
        return iE2, iF2, iEF

    iE2 = iF2 = iEF = 0.0
    for bE, bF in ((w1, w2), (w2, w1)):
        a, b, c = side_capped(bE, bF)
        iE2 += a; iF2 += b; iEF += c
    # y-chart: n in [-1,1]; E(n) = (al wE + 0.75 |n| wE^2) after the
    # sqrt(1+n^2) cancellation, wE = w1 (n>0) or w2 (n<0); F likewise.
    for sgn in (1, -1):
        wE = w1 if sgn > 0 else w2
        wF = w2 if sgn > 0 else w1
        # int_0^1 (al w + 0.75 n w^2)^2 dn and cross term, analytic
        iE2 += (al * wE) ** 2 + (al * wE) * (0.75 * wE * wE) + (0.75 * wE * wE) ** 2 / 3
        iF2 += (al * wF) ** 2 - (al * wF) * (0.75 * wF * wF) + (0.75 * wF * wF) ** 2 / 3
        iEF += ((al * wE) * (al * wF)
                + 0.5 * ((al * wE) * (-0.75 * wF * wF)
                         + (0.75 * wE * wE) * (al * wF))
                + (0.75 * wE * wE) * (-0.75 * wF * wF) / 3)
    return iE2, iF2, iEF


def _S_num(f, t):
    """S(f_-,t) numeric: int_0^t f(t-x)/x * int_0^x f(t-z) dz dx."""
    n = 2000; tot = 0.0
    for i in range(n):
        x = t * (i + 0.5) / n
        inner = sum(f(t - x * (k + 0.5) / 200) for k in range(200)) * x / 200
        tot += f(t - x) * inner / x * t / n if x > 0 else 0
    return tot


def _J_bracket_aa(t):
    """Exact bracket [J_lo, J_hi] for J(a_-, a_+) at scalar t in (0,1).

    Same monomial decomposition as PROOF Section 7 / R2: with f the
    long-side function on [0,M] and g the short-side function on
    [0,m], J = R + C log(M/m), R and C exact Fractions, C >= 0;
    log bracketed by log_below/log_above.  Returns (J_lo, J_hi).
    """
    t = Q(t)
    am = _shift_scalar(A_POLY, t, -1)
    ap = _shift_scalar(A_POLY, t, +1)
    if t <= Q(1, 2):
        f, g, m, M = ap, am, t, 1 - t
    else:
        f, g, m, M = am, ap, 1 - t, t
    R, C = Q(0), Q(0)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            R += a * b * m ** (i + j + 1) * (Q(1, i + 1) + Q(1, j + 1)) / (i + j + 1)
            if i > 0:
                R += a * b * m ** (j + 1) * (M ** i - m ** i) / (i * (j + 1))
            else:
                C += a * b * m ** (j + 1) / (j + 1)
    ratio = M / m
    return R + C * log_below(ratio), R + C * log_above(ratio)


def run_kernel():
    """Kernel (6) point estimates, S-formula check, B0 spot-check."""
    A = 1 / 196608; W = A
    a_f = lambda t: 12 / 5 - 1.5 * t
    kern = []
    for t in (0.2, 0.5, 0.8):
        tq = Q(t).limit_denominator(10)
        s_minus = float(peval(S_poly(shift_coeffs(A_POLY, (tq,), -1), (tq,)), Q(0)))
        s_plus = float(peval(S_poly(shift_coeffs(A_POLY, (tq,), +1), (1 - tq,)), Q(0)))
        j_lo, j_hi = _J_bracket_aa(tq)
        j_val = float((j_lo + j_hi) / 2)
        for w1frac in (0.5, 0.25):
            iE2, iF2, iEF = _kernel_integrals(t, w1frac * W)
            kern.append(dict(
                t=t, w1f=w1frac,
                E2_ratio=iE2 / (2 * A * s_minus),
                F2_ratio=iF2 / (2 * A * s_plus),
                EF_over_AJ=iEF / (A * j_val),
                EF_over_AJ_bracket=[iEF / (A * float(j_hi)),
                                    iEF / (A * float(j_lo))],
                J_bracket=[frac_str(j_lo), frac_str(j_hi)]))
    # S monomial formula (exact, R2 S_poly) vs numerical integration
    s_formula = []
    for t in (Q(3, 10), Q(7, 10)):
        f_minus = shift_coeffs(A_POLY, (t,), -1)
        exact = peval(S_poly(f_minus, (t,)), Q(0))
        numeric = _S_num(a_f, float(t))
        s_formula.append(dict(t=float(t), numeric=numeric,
                              formula=float(exact),
                              formula_exact=frac_str(exact),
                              rel=abs(numeric - float(exact)) / float(exact)))
    # B0 spot-check: 30 seeded points in P, N(H_p) point estimates
    hf = [[H_TABLE[i][j] / U for j in range(K)] for i in range(K)]

    def chord_H(px, py, theta):
        dx, dy = math.cos(theta), math.sin(theta)
        ts = [-2.0, 2.0]
        for k in range(K + 1):
            if abs(dx) > 1e-12: ts.append((k / K - px) / dx)
            if abs(dy) > 1e-12: ts.append((k / K - py) / dy)
        ts = sorted(set(ts))
        tot = 0.0
        for s0, s1 in zip(ts, ts[1:]):
            sm = (s0 + s1) / 2
            x, y = px + sm * dx, py + sm * dy
            if 0 <= x < 1 and 0 <= y < 1:
                tot += hf[int(x * K)][int(y * K)] * (s1 - s0)
        return tot

    def N_of_H(px, py, nang=720):
        s = 0.0
        for i in range(nang):
            v = chord_H(px, py, math.pi * i / nang)
            s += v * v
        return 3 / math.pi ** 2 * s * math.pi / nang

    def B0_of_u(u):
        for (uu, l, r) in B0_ROWS:
            if uu <= u <= uu + 2:
                return (l + (r - l) * (u - uu) / 2) / 1e6
        return None

    random.seed(20261215)
    samples = []
    for _ in range(30):
        u = random.uniform(8.01, 19.99); v = random.uniform(-3.99, 3.99)
        X = 91 - (u + v) / D; Y = 91 - (u - v) / D
        val = N_of_H(X / K, Y / K)
        samples.append((u, v, val, B0_of_u(u)))
    spot = dict(max_ratio=max(s[2] / s[3] for s in samples),
                max_val=max(s[2] for s in samples),
                all_below_B0=all(s[2] <= s[3] for s in samples),
                n=len(samples), seed=20261215)
    return {'kernel6': kern, 'S_formula': s_formula, 'N_H_spot': spot,
            'note': 'floating-point point estimates; corroboration only'}


def print_kernel(res):
    P = print
    P('Gu2026 kernel identities (6) -- point estimates (manuscript C.2.2)')
    for r in res['kernel6']:
        P(f"t={r['t']} w1f={r['w1f']}: E2/(2AS)={r['E2_ratio']:.6f} "
          f"F2/(2AS)={r['F2_ratio']:.6f} EF/(AJ)={r['EF_over_AJ']:.6f}")
    for r in res['S_formula']:
        P(f"S formula t={r['t']}: numeric={r['numeric']:.10f} "
          f"exact={r['formula']:.10f} rel={r['rel']:.3e}")
    s = res['N_H_spot']
    P(f"B0 spot-check: n={s['n']} seed={s['seed']} "
      f"max_ratio={s['max_ratio']:.6f} all_below_B0={s['all_below_B0']}")
    P('Point estimates only; no certified error bound.')



# =====================================================================
# Section C.2.3 -- Bernstein certificates (9). REPAIR R2: replaces
# lines 400-496 of the superseded deposit (see header, Finding 2).
# =====================================================================

LAM = Q(100000073, 10**8)
L = Q(1759, 10**6)
AREA = Q(1, 196608)
# (u0, left, right): B0(u) = (left + (right-left)*(u-u0)/2) / 10^6 on [u0, u0+2]
ROWS = [(8, 997283, 996928), (10, 997053, 997019), (12, 997101, 997253),
        (14, 997310, 997586), (16, 997628, 997989), (18, 998020, 998448)]

A_POLY = (Q(12, 5), Q(-3, 2))                    # a(t)
C_POLY = (Q(11, 20), Q(7, 5), Q(-7, 5))          # c(t)


# --------------------------------------------------------------------------
# Polynomial arithmetic. A polynomial in s is a tuple of Fractions
# (increasing degree), trimmed of trailing zeros; the zero polynomial
# is (0,). A "coefficient list" (for f_-, g_+) is a list of such
# polynomials indexed by displacement power. All entry points validate
# types and reject floats, strings, and wrongly nested sequences with
# a clear TypeError instead of producing a silent wrong answer.
# --------------------------------------------------------------------------

def _is_seq(x):
    return isinstance(x, (list, tuple))


def as_fraction(x, name):
    """Coerce an exact scalar (Fraction or int) or raise TypeError."""
    if isinstance(x, bool) or not isinstance(x, (Q, int)):
        raise TypeError(
            f"{name}: expected an exact Fraction/int scalar, got "
            f"{type(x).__name__} ({x!r}); floats and sequences are not "
            f"accepted in certificates")
    return Q(x)


def as_poly(x, name="polynomial"):
    """Coerce a flat coefficient sequence (or scalar) to a trimmed poly."""
    if isinstance(x, (Q, int)) and not isinstance(x, bool):
        return (Q(x),)
    if not _is_seq(x):
        raise TypeError(
            f"{name}: expected a flat sequence of Fraction coefficients, "
            f"got {type(x).__name__} ({x!r})")
    coeffs = []
    for i, c in enumerate(x):
        if _is_seq(c):
            raise TypeError(
                f"{name}: coefficient {i} is a nested sequence ({c!r}); "
                f"a polynomial must be a flat sequence of Fractions. "
                f"(A list of polynomials is a coefficient list -- pass it "
                f"to S_poly/Jplus_poly, not as a single polynomial.)")
        coeffs.append(as_fraction(c, f"{name}[{i}]"))
    if not coeffs:
        raise TypeError(f"{name}: empty coefficient sequence")
    return _trim(tuple(coeffs))


def as_poly_coeffs(f, name="coefficient list"):
    """Coerce a coefficient list: each entry a polynomial in s.

    Accepts the OLD deposited shape (a list of lists of Fractions, as
    returned by the old ``poly_shift``) by interpreting each inner list
    as a polynomial -- exact handling, no silent misread. Scalars are
    promoted to constant polynomials. Doubly nested entries raise
    TypeError.
    """
    if not _is_seq(f):
        raise TypeError(
            f"{name}: expected a sequence of polynomials, got "
            f"{type(f).__name__} ({f!r})")
    out = []
    for i, entry in enumerate(f):
        out.append(as_poly(entry, f"{name}[{i}]"))
    if not out:
        raise TypeError(f"{name}: empty coefficient list")
    return out


def _trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return tuple(p)


def padd(p, q, sign=1):
    p, q = as_poly(p, "padd left"), as_poly(q, "padd right")
    n = max(len(p), len(q))
    r = [Q(0)] * n
    for i in range(len(p)):
        r[i] += p[i]
    for i in range(len(q)):
        r[i] += sign * q[i]
    return _trim(tuple(r))


def pmul(p, q):
    p, q = as_poly(p, "pmul left"), as_poly(q, "pmul right")
    r = [Q(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] += a * b
    return _trim(tuple(r))


def pscale(p, c):
    c = as_fraction(c, "pscale factor")
    return _trim(tuple(a * c for a in as_poly(p, "pscale polynomial")))


def ppow(p, n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise TypeError(f"ppow: exponent must be a nonnegative int, got {n!r}")
    r = (Q(1),)
    for _ in range(n):
        r = pmul(r, p)
    return r


def peval(p, x):
    """Exact evaluation by Horner's rule at a Fraction point."""
    x = as_fraction(x, "peval point")
    acc = Q(0)
    for c in reversed(as_poly(p, "peval polynomial")):
        acc = acc * x + c
    return acc


def shift_coeffs(f, t, sgn):
    """Coefficients (in r) of f(t + sgn*r); each is a polynomial in s.

    f is a polynomial in t (flat Fraction coefficients), t a polynomial
    in s, sgn in {+1,-1}. Returns [c_0(s), c_1(s), ...] with
    c_j = sum_{i>=j} f_i C(i,j) sgn^j t^{i-j}.
    """
    f = as_poly(f, "shift_coeffs f")
    t = as_poly(t, "shift_coeffs t")
    if sgn not in (1, -1):
        raise TypeError(f"shift_coeffs: sgn must be +1 or -1, got {sgn!r}")
    out = []
    for j in range(len(f)):
        acc = (Q(0),)
        for i in range(j, len(f)):
            acc = padd(acc, pscale(ppow(t, i - j), f[i] * comb(i, j) * sgn**j))
        out.append(acc)
    return out


def S_poly(f, T):
    """S(f,T) = sum_{i,j} f_i f_j T^{i+j+1} / ((j+1)(i+j+1)).

    f is a coefficient list (polynomials in s), T a polynomial in s.
    The old nested-list shape is accepted exactly (see as_poly_coeffs).
    """
    f = as_poly_coeffs(f, "S_poly f")
    T = as_poly(T, "S_poly T")
    tot = (Q(0),)
    for i, a in enumerate(f):
        for j, b in enumerate(f):
            term = pmul(pmul(a, b), ppow(T, i + j + 1))
            tot = padd(tot, pscale(term, Q(1, (j + 1) * (i + j + 1))))
    return tot


def log_below(r):
    """Rational lower bound for log(r), r >= 1 (series partial sum)."""
    r = as_fraction(r, "log_below r")
    if r < 1:
        raise ValueError(f"log_below: r must be >= 1, got {r}")
    z = (r - 1) / (r + 1)
    return 2 * sum(z**i / i for i in range(1, 32, 2))


def log_above(r):
    """Rational upper bound for log(r), r >= 1 (partial sum + remainder)."""
    r = as_fraction(r, "log_above r")
    if r < 1:
        raise ValueError(f"log_above: r must be >= 1, got {r}")
    z = (r - 1) / (r + 1)
    return log_below(r) + 2 * z**33 / (33 * (1 - z * z))


def Jplus_poly(f, g, m, M, eta):
    """Polynomial upper bound J^+ for J(f_long, g_short).

    f: long-side coefficient list, g: short-side coefficient list,
    m, M: short/long interval-length polynomials in s, eta >= 1 the
    tangent point (M/m at the interval midpoint). See module docstring
    for the monomial formula and the tangent/log replacement.
    """
    f = as_poly_coeffs(f, "Jplus_poly f (long side)")
    g = as_poly_coeffs(g, "Jplus_poly g (short side)")
    m = as_poly(m, "Jplus_poly m")
    M = as_poly(M, "Jplus_poly M")
    eta = as_fraction(eta, "Jplus_poly eta")
    if eta < 1:
        raise ValueError(f"Jplus_poly: eta must be >= 1, got {eta}")
    log_term = padd(pscale(m, log_above(eta) - 1), pscale(M, Q(1, 1) / eta))
    tot = (Q(0),)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            coef = (Q(1, i + 1) + Q(1, j + 1)) / (i + j + 1)
            term = pscale(ppow(m, i + j + 1), coef)
            if i > 0:
                diff = padd(ppow(M, i), ppow(m, i), -1)
                term = padd(term, pscale(pmul(ppow(m, j + 1), diff),
                                         Q(1, i * (j + 1))))
            else:
                term = padd(term, pscale(pmul(ppow(m, j), log_term),
                                         Q(1, j + 1)))
            tot = padd(tot, pmul(pmul(a, b), term))
    return tot


def bernstein_coeffs(p):
    """Bernstein coefficients of p on [0,1] at its true degree n."""
    p = as_poly(p, "bernstein_coeffs p")
    n = len(p) - 1
    return [sum(p[i] * Q(comb(k, i), comb(n, i)) for i in range(k + 1))
            for k in range(n + 1)]


def check_positive(p, label):
    """Strict Bernstein positivity certificate for p on [0,1]."""
    coeffs = bernstein_coeffs(p)
    kmin = min(range(len(coeffs)), key=lambda k: coeffs[k])
    return {
        "label": label,
        "degree": len(coeffs) - 1,
        "bernstein_coeffs": coeffs,
        "min_coeff": coeffs[kmin],
        "argmin_k": kmin,
        "max_coeff": max(coeffs),
        "strictly_positive": coeffs[kmin] > 0,
    }


def decimal_str(q, places=18):
    """Rounded decimal rendering of a Fraction by integer arithmetic.

    Display only; never used in a check. Rounds half away from zero at
    the requested number of decimal places.
    """
    q = as_fraction(q, "decimal_str q")
    sign = "-" if q < 0 else ""
    num, den = abs(q.numerator), q.denominator
    scale = 10**places
    scaled, rem = divmod(num * scale, den)
    if 2 * rem >= den:
        scaled += 1
    whole, frac = divmod(scaled, scale)
    return f"{sign}{whole}.{frac:0{places}d}"


def frac_json(q):
    q = as_fraction(q, "frac_json q")
    return {"fraction": str(q), "decimal": decimal_str(q)}


def poly_json(p):
    return [str(c) for c in as_poly(p, "poly_json p")]


def cert_json(cert):
    return {
        "degree": cert["degree"],
        "bernstein_coeffs": [str(c) for c in cert["bernstein_coeffs"]],
        "min_coeff": frac_json(cert["min_coeff"]),
        "argmin_k": cert["argmin_k"],
        "max_coeff": frac_json(cert["max_coeff"]),
        "strictly_positive": cert["strictly_positive"],
    }


# --------------------------------------------------------------------------
# Construction of the interval polynomials (all in s, t = (j+s)/24).
# --------------------------------------------------------------------------

B_POLY = pscale(padd(pscale(C_POLY, 6), A_POLY, -1), Q(1, 5))  # b(t)


def build_interval(j):
    if not isinstance(j, int) or not 0 <= j <= 23:
        raise ValueError(f"build_interval: j must be in 0..23, got {j!r}")
    t_poly = (Q(j, 24), Q(1, 24))                      # t(s) = (j+s)/24
    u0, left, right = ROWS[5 - j // 4]
    # x = (u - u0)/2 with u = 20 - 12t; B0 = (left + (right-left) x)/10^6
    x_poly = pscale(padd((Q(20 - u0),), pscale(t_poly, 12), -1), Q(1, 2))
    base = pscale(padd((Q(left),), pscale(x_poly, right - left)), Q(1, 10**6))
    d_poly = pscale(padd(padd((Q(1),), pscale(base, LAM**2), -1),
                         (2 * L * L,), -1), Q(1, 1) / (2 * L))
    d2 = pmul(d_poly, d_poly)
    c_minus = shift_coeffs(C_POLY, t_poly, -1)
    a_plus = shift_coeffs(A_POLY, t_poly, +1)
    a_minus = shift_coeffs(A_POLY, t_poly, -1)
    one_minus_t = padd((Q(1),), t_poly, -1)
    h = min(2 * j + 1, 47 - 2 * j)
    eta = Q(48 - h, h)
    if j < 12:
        # t < 1/2: long side is a_+ on [0,1-t], short side c_- on [0,t]
        m_poly, M_poly = t_poly, one_minus_t
        jplus = Jplus_poly(a_plus, c_minus, m_poly, M_poly, eta)
        long_side = "a_+ (M=1-t), short side c_- (m=t)"
    else:
        m_poly, M_poly = one_minus_t, t_poly
        jplus = Jplus_poly(c_minus, a_plus, m_poly, M_poly, eta)
        long_side = "c_- (M=t), short side a_+ (m=1-t)"
    s_a_minus = S_poly(a_minus, t_poly)
    s_c_minus = S_poly(c_minus, t_poly)
    s_a_plus = S_poly(a_plus, one_minus_t)
    ineq1 = padd(d2, pscale(s_a_minus, Q(1, 4)), -1)
    ineq2 = padd(padd(padd(d2, s_c_minus, -1),
                      pscale(s_a_plus, Q(1, 36)), -1),
                 pscale(jplus, Q(1, 6)), -1)
    b_s = shift_coeffs(B_POLY, t_poly, +1)[0]
    return {
        "j": j, "t_poly": t_poly, "row": (u0, left, right),
        "x_poly": x_poly, "base": base, "d": d_poly, "d2": d2,
        "c_minus": c_minus, "a_plus": a_plus, "a_minus": a_minus,
        "one_minus_t": one_minus_t, "h": h, "eta": eta,
        "m_poly": m_poly, "M_poly": M_poly, "long_side": long_side,
        "S_a_minus": s_a_minus, "S_c_minus": s_c_minus,
        "S_a_plus": s_a_plus, "Jplus": jplus,
        "ineq1": ineq1, "ineq2": ineq2, "b": b_s,
        "four_fifths_minus_b": padd((Q(4, 5),), b_s, -1),
    }


# --------------------------------------------------------------------------
# L facts with a Machin enclosure of pi.
# pi = 16 arctan(1/5) - 4 arctan(1/239); the alternating series partial
# sums bracket arctan(1/q): S_n overestimates for odd n, underestimates
# for even n. Hence 16*S_8(5) - 4*S_3(239) < pi < 16*S_9(5) - 4*S_4(239).
# --------------------------------------------------------------------------

def _arctan_sum(q, n):
    return sum(Q((-1)**i, (2 * i + 1) * q**(2 * i + 1)) for i in range(n))


def pi_enclosure():
    lo = 16 * _arctan_sum(5, 8) - 4 * _arctan_sum(239, 3)
    hi = 16 * _arctan_sum(5, 9) - 4 * _arctan_sum(239, 4)
    return lo, hi


def l_facts():
    pi_lo, pi_hi = pi_enclosure()
    six_a_over_pilo2 = 6 * AREA / pi_lo**2
    six_a_over_pihi2 = 6 * AREA / pi_hi**2
    return {
        "L": L, "L2": L * L, "A": AREA,
        "six_L2_over_25": 6 * L * L / 25,
        "one_minus_six_L2_over_25": 1 - 6 * L * L / 25,
        "pi_lo": pi_lo, "pi_hi": pi_hi,
        "pi_lo_gt_314159265_over_1e8": pi_lo > Q(314159265, 10**8),
        "six_A_over_pi_lo2": six_a_over_pilo2,
        "six_A_over_pi_hi2": six_a_over_pihi2,
        "L2_minus_six_A_over_pi_lo2": L * L - six_a_over_pilo2,
        "six_A_over_pi2_below_L2": six_a_over_pilo2 < L * L,
        "pass": bool(pi_lo > Q(314159265, 10**8)
                     and six_a_over_pilo2 < L * L
                     and 6 * L * L / 25 == Q(9282243, 12500000000000)),
    }


# --------------------------------------------------------------------------
# Independent exact cross-checks (corroboration; certificates above are
# the load-bearing evidence).
# --------------------------------------------------------------------------

def _shift_scalar(f, t, sgn):
    """Scalar shift coefficients at a Fraction t (independent route)."""
    f = as_poly(f, "_shift_scalar f")
    t = as_fraction(t, "_shift_scalar t")
    return [sum(f[i] * comb(i, j) * sgn**j * t**(i - j)
                for i in range(j, len(f))) for j in range(len(f))]


def _S_via_antiderivative(f_coeffs_scalar, T):
    """S by explicit polynomial integration, distinct from closed form.

    Builds P(x) = f_-(x) * (1/x) * int_0^x f_-(z) dz coefficient by
    coefficient (convolution), then integrates termwise to T.
    """
    f = [as_fraction(c, "_S_via_antiderivative coeff")
         for c in f_coeffs_scalar]
    T = as_fraction(T, "_S_via_antiderivative T")
    # (1/x) int_0^x f = sum_j f_j x^j/(j+1); P = f * that (convolution)
    g = [f[j] / (j + 1) for j in range(len(f))]
    P = [Q(0)] * (2 * len(f) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            P[i + j] += a * b
    return sum(P[k] * T**(k + 1) / (k + 1) for k in range(len(P)))


def _J_bracket_scalar(t):
    """Exact bracket [J_lo, J_hi] for J(c_-,a_+) at scalar t in (0,1).

    J = R + C log(M/m) with R, C exact Fractions and C >= 0; log is
    bracketed by log_below/log_above. Returns (J_lo, J_hi, C, R).
    """
    t = as_fraction(t, "_J_bracket_scalar t")
    if not 0 < t < 1:
        raise ValueError(f"_J_bracket_scalar: t must be in (0,1), got {t}")
    cm = _shift_scalar(C_POLY, t, -1)
    ap = _shift_scalar(A_POLY, t, +1)
    if t <= Q(1, 2):
        f, g, m, M = ap, cm, t, 1 - t
    else:
        f, g, m, M = cm, ap, 1 - t, t
    R, C = Q(0), Q(0)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            R += a * b * m**(i + j + 1) * (Q(1, i + 1) + Q(1, j + 1)) / (i + j + 1)
            if i > 0:
                R += a * b * m**(j + 1) * (M**i - m**i) / (i * (j + 1))
            else:
                C += a * b * m**(j + 1) / (j + 1)
    ratio = M / m
    return R + C * log_below(ratio), R + C * log_above(ratio), C, R


def _d_scalar(t):
    t = as_fraction(t, "_d_scalar t")
    u = 20 - 12 * t
    for (u0, left, right) in ROWS:
        if u0 <= u <= u0 + 2:
            b0 = (left + (right - left) * (u - u0) / 2) / 10**6
            return (1 - LAM**2 * b0 - 2 * L * L) / (2 * L)
    raise ValueError(f"_d_scalar: t={t} outside [0,1]")


def cross_checks(intervals):
    """Exact rational sampling + independent S/J routes. Returns dict."""
    sample_points = [Q(0), Q(1, 4), Q(1, 2), Q(3, 4), Q(1)]
    sampling = []
    sampling_ok = True
    for iv in intervals:
        j = iv["j"]
        certs = {name: check_positive(iv[key], name) for name, key in
                 [("d", "d"), ("ineq1", "ineq1"), ("ineq2", "ineq2"),
                  ("b", "b"), ("four_fifths_minus_b", "four_fifths_minus_b")]}
        row = {"j": j, "samples": {}}
        for s in sample_points:
            vals = {}
            for name, key in [("d", "d"), ("ineq1", "ineq1"),
                              ("ineq2", "ineq2"), ("b", "b"),
                              ("four_fifths_minus_b", "four_fifths_minus_b")]:
                v = peval(iv[key], s)
                vals[name] = v
                # Bernstein convex-hull bound: min B_k <= p(s) <= max B_k
                if not (certs[name]["min_coeff"] <= v <= certs[name]["max_coeff"]):
                    sampling_ok = False
                if not v > 0:
                    sampling_ok = False
            row["samples"][str(s)] = vals
        # Independent S route at the midpoint s=1/2 (t=(2j+1)/48).
        tmid = Q(2 * j + 1, 48)
        s_route = {}
        for label, coeffs_poly, T_poly, f_poly, sgn, T_scalar in [
                ("S_a_minus", iv["a_minus"], iv["t_poly"], A_POLY, -1, tmid),
                ("S_c_minus", iv["c_minus"], iv["t_poly"], C_POLY, -1, tmid),
                ("S_a_plus", iv["a_plus"], iv["one_minus_t"], A_POLY, +1, 1 - tmid)]:
            via_poly = peval(S_poly(coeffs_poly, T_poly), Q(1, 2))
            via_integral = _S_via_antiderivative(
                _shift_scalar(f_poly, tmid, sgn), T_scalar)
            s_route[label] = {"via_polynomial_route": via_poly,
                              "via_antiderivative_route": via_integral,
                              "agree_exactly": via_poly == via_integral}
            sampling_ok = sampling_ok and via_poly == via_integral
        row["S_independent_route_at_midpoint"] = s_route
        # J bracket at the midpoint: M = eta*m there, so J^+(mid) must
        # equal R + C*log_above(eta) exactly, and bracket J from above.
        j_lo, j_hi, C, R = _J_bracket_scalar(tmid)
        m_mid = peval(iv["m_poly"], Q(1, 2))
        M_mid = peval(iv["M_poly"], Q(1, 2))
        jplus_mid = peval(iv["Jplus"], Q(1, 2))
        j_ok = bool(M_mid == iv["eta"] * m_mid and C >= 0
                    and jplus_mid == j_hi and j_lo <= j_hi)
        sampling_ok = sampling_ok and j_ok
        row["J_bracket_at_midpoint"] = {
            "t": tmid, "J_lo": j_lo, "J_hi": j_hi, "C_log_coeff": C,
            "Jplus_at_midpoint": jplus_mid,
            "M_equals_eta_times_m": M_mid == iv["eta"] * m_mid,
            "Jplus_equals_J_hi": jplus_mid == j_hi, "ok": j_ok}
        sampling.append(row)
    # True-value ratio sampling (manuscript point estimates, exact here):
    # ratio1 = (S(a_-,t)/4)/d(t)^2, ratio2 = (S(c_-)+S(a_+)/36+J/6)/d^2
    # bracketed via the J bracket. Grid t=k/240 plus endpoints.
    ratio_rows = []
    max_r1, max_r1_t = Q(-1), None
    max_r2lo, max_r2lo_t = Q(-1), None
    max_r2hi, max_r2hi_t = Q(-1), None
    for k in range(0, 241):
        t = Q(k, 240)
        d = _d_scalar(t)
        d2 = d * d
        s_am = _S_via_antiderivative(_shift_scalar(A_POLY, t, -1), t)
        r1 = s_am / 4 / d2
        s_cm = _S_via_antiderivative(_shift_scalar(C_POLY, t, -1), t)
        s_ap = _S_via_antiderivative(_shift_scalar(A_POLY, t, +1), 1 - t)
        if k in (0, 240):
            j_lo = j_hi = Q(0)  # J integrates over a degenerate interval
        else:
            j_lo, j_hi, _, _ = _J_bracket_scalar(t)
        base = s_cm + s_ap / 36
        r2lo, r2hi = (base + j_lo / 6) / d2, (base + j_hi / 6) / d2
        ratio_rows.append({"t": t, "ratio1": r1, "ratio2_lo": r2lo,
                           "ratio2_hi": r2hi})
        if r1 > max_r1:
            max_r1, max_r1_t = r1, t
        if r2lo > max_r2lo:
            max_r2lo, max_r2lo_t = r2lo, t
        if r2hi > max_r2hi:
            max_r2hi, max_r2hi_t = r2hi, t
    return {
        "sampling_ok": sampling_ok,
        "per_interval": sampling,
        "ratio_sampling": {
            "grid": "t=k/240, k=0..240 (J=0 at endpoints)",
            "max_ratio1": max_r1, "max_ratio1_at_t": max_r1_t,
            "max_ratio2_lo": max_r2lo, "max_ratio2_lo_at_t": max_r2lo_t,
            "max_ratio2_hi": max_r2hi, "max_ratio2_hi_at_t": max_r2hi_t,
            "all_sampled_below_1": bool(max_r1 < 1 and max_r2hi < 1),
        },
    }


# --------------------------------------------------------------------------
# Main certificate run.
# --------------------------------------------------------------------------

def run_certificates():
    intervals = [build_interval(j) for j in range(24)]
    lf = l_facts()
    # Global a, c positivity (needed for the J^+ sign argument).
    a_cert = check_positive(A_POLY, "a(t) on [0,1]")
    c_cert = check_positive(C_POLY, "c(t) on [0,1]")
    # b(t) globally: per-interval Bernstein (below) plus exact vertex.
    # b(t) = 9/50 + 99t/50 - 42t^2/25 is concave; vertex at t* = 33/56,
    # max 171/224; min on [0,1] at an endpoint: min(b(0),b(1)) = 9/50.
    t_star = -B_POLY[1] / (2 * B_POLY[2])
    b_max = peval(B_POLY, t_star)
    b_min_global = min(peval(B_POLY, Q(0)), peval(B_POLY, Q(1)))
    b_global_ok = bool(B_POLY[2] < 0 and b_min_global > 0
                       and b_max < Q(4, 5))
    interval_records = []
    all_pos = True
    global_min = {}
    cert_ratio_bounds = {"ineq1": [], "ineq2": []}
    for iv in intervals:
        certs = {}
        for name, key in [("d", "d"), ("ineq1", "ineq1"), ("ineq2", "ineq2"),
                          ("b", "b"),
                          ("four_fifths_minus_b", "four_fifths_minus_b")]:
            certs[name] = check_positive(iv[key], f"{name} j={iv['j']}")
            all_pos = all_pos and certs[name]["strictly_positive"]
            cur = global_min.get(name)
            if cur is None or certs[name]["min_coeff"] < cur["min_coeff"]:
                global_min[name] = {"min_coeff": certs[name]["min_coeff"],
                                    "j": iv["j"],
                                    "k": certs[name]["argmin_k"]}
        # Certificate-implied true-ratio bounds on this interval:
        # ratio = 1 - ineq(s)/d(s)^2 <= 1 - minB(ineq)/maxB(d)^2,
        # using minB(ineq) <= ineq(s) and d(s) <= maxB(d); for ineq2 the
        # true ratio uses J <= J^+, so it is <= the J^+ ratio bounded here.
        dmax = certs["d"]["max_coeff"]
        for name in ("ineq1", "ineq2"):
            bound = 1 - certs[name]["min_coeff"] / (dmax * dmax)
            cert_ratio_bounds[name].append(
                {"j": iv["j"], "bound": bound})
        interval_records.append({
            "j": iv["j"],
            "t_interval": [str(Q(iv["j"], 24)), str(Q(iv["j"] + 1, 24))],
            "row_u0_left_right": list(iv["row"]),
            "h": iv["h"], "eta": str(iv["eta"]),
            "long_side": iv["long_side"],
            "t_poly_coeffs": poly_json(iv["t_poly"]),
            "base_B_coeffs": poly_json(iv["base"]),
            "d_coeffs": poly_json(iv["d"]),
            "d_certificate": cert_json(certs["d"]),
            "S_a_minus_coeffs": poly_json(iv["S_a_minus"]),
            "S_c_minus_coeffs": poly_json(iv["S_c_minus"]),
            "S_a_plus_coeffs": poly_json(iv["S_a_plus"]),
            "Jplus_coeffs": poly_json(iv["Jplus"]),
            "ineq1_coeffs": poly_json(iv["ineq1"]),
            "ineq1_certificate": cert_json(certs["ineq1"]),
            "ineq2_coeffs": poly_json(iv["ineq2"]),
            "ineq2_certificate": cert_json(certs["ineq2"]),
            "b_coeffs_in_s": poly_json(iv["b"]),
            "b_certificate": cert_json(certs["b"]),
            "four_fifths_minus_b_certificate":
                cert_json(certs["four_fifths_minus_b"]),
            "sampled_values_exact": {
                str(s): {"d": str(peval(iv["d"], s)),
                         "ineq1": str(peval(iv["ineq1"], s)),
                         "ineq2": str(peval(iv["ineq2"], s))}
                for s in (Q(0), Q(1, 2), Q(1))},
        })
    cc = cross_checks(intervals)
    max_cert_bound = {
        name: max(rows, key=lambda r: r["bound"])
        for name, rows in cert_ratio_bounds.items()}
    passed = bool(all_pos and lf["pass"] and a_cert["strictly_positive"]
                  and c_cert["strictly_positive"] and b_global_ok
                  and cc["sampling_ok"]
                  and cc["ratio_sampling"]["all_sampled_below_1"]
                  and all(max_cert_bound[n]["bound"] < 1
                          for n in ("ineq1", "ineq2")))
    doc = {
        "title": "Gu2026 Bernstein certificates (9) -- REPAIR R2 stage output (merged checker)",
        "generated_by": "python3 independent_check.py bernstein",
        "arithmetic": "exact fractions.Fraction throughout; decimals are "
                      "display renderings by integer long division",
        "governing_source": "Gu2026 PROOF.md Sections 5-7, commit "
                            "c9a9682a9bdf9cbc73a839953d35ef35eee84a81",
        "definitions": {
            "a(t)": "12/5 - 3t/2", "c(t)": "11/20 + 7t(1-t)/5",
            "b(t)": "(6c(t)-a(t))/5 = 9/50 + 99t/50 - 42t^2/25",
            "lambda": str(LAM), "L": str(L), "A": str(AREA),
            "B(t)": "lambda^2 * B0(20-12t), B0 piecewise affine (ROWS)",
            "d(t)": "(1 - B(t) - 2L^2)/(2L)",
            "intervals": "j=0..23, t=(j+s)/24, s in [0,1]",
            "bernstein": "B_k = sum_{i<=k} p_i C(k,i)/C(n,i), n=true degree",
            "eta": "(48-h)/h, h=min(2j+1,47-2j) (= M/m at midpoint)",
        },
        "L_facts": {
            "L": frac_json(lf["L"]), "L2": frac_json(lf["L2"]),
            "A": frac_json(lf["A"]),
            "six_L2_over_25": frac_json(lf["six_L2_over_25"]),
            "six_L2_over_25_equals_9282243_over_12500000000000":
                lf["six_L2_over_25"] == Q(9282243, 12500000000000),
            "one_minus_six_L2_over_25":
                frac_json(lf["one_minus_six_L2_over_25"]),
            "pi_enclosure_machin": {
                "method": "pi=16 arctan(1/5)-4 arctan(1/239); "
                          "lo=16 S_8(5)-4 S_3(239), hi=16 S_9(5)-4 S_4(239) "
                          "(alternating-series brackets)",
                "pi_lo": frac_json(lf["pi_lo"]),
                "pi_hi": frac_json(lf["pi_hi"]),
                "pi_lo_gt_314159265_over_1e8":
                    lf["pi_lo_gt_314159265_over_1e8"]},
            "six_A_over_pi_lo2": frac_json(lf["six_A_over_pi_lo2"]),
            "six_A_over_pi_hi2": frac_json(lf["six_A_over_pi_hi2"]),
            "L2_minus_six_A_over_pi_lo2":
                frac_json(lf["L2_minus_six_A_over_pi_lo2"]),
            "six_A_over_pi2_below_L2": lf["six_A_over_pi2_below_L2"],
            "note": "pi>pi_lo gives 6A/pi^2 < 6A/pi_lo^2 < L^2; "
                    "equivalently sqrt(6A)/pi < L=1759/10^6",
            "pass": lf["pass"],
        },
        "global_polynomials": {
            "a_coeffs": poly_json(A_POLY), "a_certificate": cert_json(a_cert),
            "c_coeffs": poly_json(C_POLY), "c_certificate": cert_json(c_cert),
            "b_coeffs": poly_json(B_POLY),
            "b_exact_vertex": {
                "method": "concave quadratic: min at endpoints, max at vertex",
                "t_star": frac_json(t_star), "b_max": frac_json(b_max),
                "b_min_on_[0,1]": frac_json(b_min_global),
                "four_fifths_minus_b_max": frac_json(Q(4, 5) - b_max),
                "zero_lt_b_lt_four_fifths": b_global_ok},
        },
        "intervals": interval_records,
        "summary": {
            "all_24_intervals_strictly_positive": all_pos,
            "global_minima": {
                name: {"min_coeff": frac_json(v["min_coeff"]),
                       "j": v["j"], "k": v["k"]}
                for name, v in global_min.items()},
            "manuscript_C2_3_comparison": {
                "d_claim_0.439": "exact min rounds to 0.439 (3 dp)",
                "ineq1_claim_0.0437": "exact min rounds to 0.0437 (4 dp)",
                "ineq2_claim_0.00458_j23":
                    "exact min at j=23 rounds to 0.00458 (5 dp)",
                "b_claim": "0<b<4/5 holds (vertex + per-interval Bernstein)",
            },
            "certificate_implied_ratio_bounds": {
                name: {"max_bound": frac_json(max_cert_bound[name]["bound"]),
                       "at_j": max_cert_bound[name]["j"],
                       "method": "1 - minB(ineq)/maxB(d)^2 per interval; "
                                 "true J<=J^+ for ineq2"}
                for name in ("ineq1", "ineq2")},
            "ratio_sampling_exact": {
                "grid": cc["ratio_sampling"]["grid"],
                "max_ratio1": frac_json(cc["ratio_sampling"]["max_ratio1"]),
                "max_ratio1_at_t": str(cc["ratio_sampling"]["max_ratio1_at_t"]),
                "max_ratio2_lo": frac_json(cc["ratio_sampling"]["max_ratio2_lo"]),
                "max_ratio2_lo_at_t":
                    str(cc["ratio_sampling"]["max_ratio2_lo_at_t"]),
                "max_ratio2_hi": frac_json(cc["ratio_sampling"]["max_ratio2_hi"]),
                "max_ratio2_hi_at_t":
                    str(cc["ratio_sampling"]["max_ratio2_hi_at_t"]),
                "all_sampled_below_1":
                    cc["ratio_sampling"]["all_sampled_below_1"],
                "manuscript_note": "manuscript ratios 0.914/0.986 match "
                    "sampling to t=99/100 only; sampled maxima on [0,1] "
                    "are larger (see report) but <1",
            },
            "cross_checks_sampling_ok": cc["sampling_ok"],
            "pass": passed,
        },
    }
    return doc, passed


# --------------------------------------------------------------------------
# Negative controls (--selftest).
# --------------------------------------------------------------------------

def _old_poly_shift(f, t0, sgn):
    """Deposited poly_shift, reproduced verbatim in logic (returns
    list of lists). Used only to demonstrate the old failure mode."""
    out = []
    for j in range(len(f)):
        acc = [Q(0)]
        for i in range(j, len(f)):
            tp = [Q(1)]
            for _ in range(i - j):
                # old poly_mul on flat lists
                r = [Q(0)] * (len(tp) + len(t0) - 1)
                for a_i, a in enumerate(tp):
                    for b_i, b in enumerate(t0):
                        r[a_i + b_i] += a * b
                tp = r
            coef = f[i] * comb(i, j) * sgn**j
            term = [c * coef for c in tp]
            r = list(acc) + [Q(0)] * max(0, len(term) - len(acc))
            for i2, b in enumerate(term):
                r[i2] += b
            acc = r
        out.append(acc)
    return out


def _old_S_poly(f, T):
    """Deposited S_poly logic: multiplies coefficient entries as scalars.
    Raises TypeError on the nested-list shape, as in the deposit."""
    tot = [Q(0)]
    for i, a in enumerate(f):
        for j, b in enumerate(f):
            coef = a * b / ((j + 1) * (i + j + 1))  # crashes on lists
            tp = [Q(1)]
            for _ in range(i + j + 1):
                r = [Q(0)] * (len(tp) + len(T) - 1)
                for a_i, av in enumerate(tp):
                    for b_i, bv in enumerate(T):
                        r[a_i + b_i] += av * bv
                tp = r
            term = [c * coef for c in tp]
            r = list(tot) + [Q(0)] * max(0, len(term) - len(tot))
            for i2, bv in enumerate(term):
                r[i2] += bv
            tot = r
    return tot


def run_selftest():
    controls = []

    def record(name, ok, detail):
        controls.append({"control": name, "behaved_as_required": bool(ok),
                         "detail": detail})

    intervals = [build_interval(j) for j in range(24)]

    # NC1: perturb ineq2 at j=23 (thinnest) to break positivity.
    # Subtracting delta from p_0 shifts every Bernstein coeff by -delta.
    cert23 = check_positive(intervals[23]["ineq2"], "ineq2 j=23")
    delta = cert23["min_coeff"] + Q(1, 10**6)
    perturbed = padd(intervals[23]["ineq2"], (-delta,))
    bad = check_positive(perturbed, "perturbed ineq2 j=23")
    record("NC1 perturb ineq2 j=23 constant term by -(min+1e-6)",
           (not bad["strictly_positive"])
           and bad["min_coeff"] == Q(-1, 10**6),
           f"delta={delta}; perturbed min_coeff={bad['min_coeff']} "
           f"(expected -1/1000000); checker reports failure: "
           f"{not bad['strictly_positive']}")

    # NC2: perturb b upward to break 0<b<4/5 on the tightest interval.
    bcerts = [(j, check_positive(intervals[j]["four_fifths_minus_b"],
                                  f"4/5-b j={j}")) for j in range(24)]
    j_tight, tight = min(bcerts, key=lambda kv: kv[1]["min_coeff"])
    delta_b = tight["min_coeff"] + Q(1, 10**6)
    perturbed_b = padd(intervals[j_tight]["four_fifths_minus_b"], (-delta_b,))
    bad_b = check_positive(perturbed_b, "perturbed 4/5-b")
    record(f"NC2 perturb 4/5-b at tightest interval j={j_tight}",
           (not bad_b["strictly_positive"])
           and bad_b["min_coeff"] == Q(-1, 10**6),
           f"tightest min={tight['min_coeff']} at j={j_tight}; "
           f"perturbed min={bad_b['min_coeff']}; checker reports failure")

    # NC3: old nested-list shape -- old code crashes, new code handles
    # it exactly and agrees with the direct construction.
    t0 = [Q(0), Q(1, 24)]
    old_f = _old_poly_shift(list(C_POLY), t0, -1)
    old_crashed, old_msg = False, ""
    try:
        _old_S_poly(old_f, t0)
    except TypeError as e:
        old_crashed, old_msg = True, f"TypeError: {e}"
    new_val = S_poly(old_f, tuple(t0))  # graceful exact handling
    direct_val = S_poly(shift_coeffs(C_POLY, tuple(t0), -1), tuple(t0))
    record("NC3 old nested-list input shape",
           old_crashed and new_val == direct_val,
           f"old S_poly on old poly_shift output: {old_msg}; "
           f"new S_poly accepts the same nested lists exactly and "
           f"agrees with direct construction: {new_val == direct_val}")

    # NC4: doubly nested / float inputs raise clear TypeErrors.
    msgs = []
    for label, thunk in [
            ("doubly nested", lambda: S_poly([[[Q(1)]]], (Q(1),))),
            ("float coefficient", lambda: S_poly([[0.5]], (Q(1),))),
            ("float polynomial", lambda: bernstein_coeffs([0.5, Q(1)])),
            ("eta<1", lambda: Jplus_poly([(Q(1),)], [(Q(1),)],
                                          (Q(1),), (Q(1),), Q(1, 2)))]:
        try:
            thunk()
            msgs.append(f"{label}: NO ERROR (bad)")
        except (TypeError, ValueError) as e:
            msgs.append(f"{label}: {type(e).__name__}: {e}")
    record("NC4 malformed inputs rejected loudly",
           all("NO ERROR" not in m for m in msgs), "; ".join(msgs))

    # NC5: sampling cross-checks (Bernstein hull + independent routes).
    cc = cross_checks(intervals)
    record("NC5 exact sampling vs Bernstein certificates",
           cc["sampling_ok"] and cc["ratio_sampling"]["all_sampled_below_1"],
           f"sampling_ok={cc['sampling_ok']}; sampled max ratio1="
           f"{decimal_str(cc['ratio_sampling']['max_ratio1'], 6)} at "
           f"t={cc['ratio_sampling']['max_ratio1_at_t']}; ratio2 bracket "
           f"max hi={decimal_str(cc['ratio_sampling']['max_ratio2_hi'], 6)} "
           f"at t={cc['ratio_sampling']['max_ratio2_hi_at_t']}")

    ok_all = all(c["behaved_as_required"] for c in controls)
    doc = {"title": "REPAIR R2 negative controls",
           "generated_by": "python3 independent_check.py bernstein-selftest",
           "controls": controls, "all_behaved_as_required": ok_all}
    return doc, ok_all



# =====================================================================
# Section C.2.4 -- angular spot-check Y0. REPAIR R3 (integrated
# 2026-12-18; standalone source campaign/repair-r3/y0_check.py,
# SHA-256 94728f1b3983c72648ea269a7cbac083bdefd52db999d95d364100abf42f3a5f).
# Replaces the [PENDING R3] stub of the part-1 integration and the
# superseded deposit's section 8 angular code (224-point midpoint
# scheme; divergence documented in y0-results.json and
# SUPERSEDED-2026-12-18.md).  Exact tau-crossing splits; theta
# panels split at every kink angle, 8-point Gauss-Legendre per
# panel.  I(p) values are floating-point point estimates,
# corroboration only.  The 155-point set is the documented S155
# (largest tau(p) on the 0.05 lattice, lexicographic tie-break);
# the original stage-D point list was not deposited and is
# unrecoverable.  Requires numpy for panel integration (margins
# and rational cross-checks are stdlib-only).
# =====================================================================

import hashlib
import os
import time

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
    exact Fractions; the only irrational factor is the arc-length sqrt.

    Boundary convention (Gu2026 [8] sec. 2): rho = 0 on all cell
    boundaries.  A segment midpoint lies exactly on a grid line only when
    the chord coincides with that boundary over the segment (every
    transversal crossing is a breakpoint), so such segments contribute 0
    and are skipped below.  External-review repair, 2026-12-18."""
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
        if Xm.denominator == 1 or Ym.denominator == 1:
            continue  # midpoint on a cell boundary: rho = 0 there ([8] sec. 2)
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
        three breakpoint families X, Y, X-Y integer).  Chunked over pairs.

        Boundary convention (Gu2026 [8] sec. 2): rho = 0 on all cell
        boundaries, so a chord coincident with a boundary (axis-aligned
        direction, p on the corresponding grid line) has Y0 = 0.  Axis
        thetas are snapped mod pi (float cos(pi/2) != 0) and coincident
        pairs return 0.  External-review repair, 2026-12-18."""
        pxs = np.asarray(pxs, float); pys = np.asarray(pys, float)
        ths = np.asarray(ths, float)
        out = np.empty_like(ths)
        for c0 in range(0, len(ths), chunk):
            sl = slice(c0, min(c0 + chunk, len(ths)))
            th = ths[sl]
            X0 = pxs[sl] * K; Y0 = pys[sl] * K
            DX = np.cos(th) * K; DY = np.sin(th) * K
            thm = np.mod(th, math.pi)
            axis_h = thm == 0.0
            axis_v = thm == math.pi / 2
            DX = np.where(axis_h, float(K), np.where(axis_v, 0.0, DX))
            DY = np.where(axis_h, 0.0, np.where(axis_v, float(K), DY))
            coincident = ((DY == 0.0) & (Y0 == np.floor(Y0))) | \
                         ((DX == 0.0) & (X0 == np.floor(X0)))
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
            out[sl] = np.where(coincident, 0.0, total)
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

def run_y0_stage(v96_path, angular_path, out_path, grid361):
    """R3 angular spot-check stage (manuscript C.2.4).

    Inputs are hash-checked at runtime against the pinned SHA-256
    values (v96.dat ef71152a..., angular96.txt 634789ba...).  Writes
    the results JSON to out_path and returns 0 on success.  The
    documented cold-run command is:
        python3 independent_check.py y0 --grid361
    (776 s on the repair VM; S155 panel integration dominates).
    """
    class _Args:  # minimal stand-in for the standalone argparse namespace
        pass
    args = _Args()
    args.v96 = str(v96_path)
    args.angular = str(angular_path)
    args.out = str(out_path)
    args.grid361 = grid361
    t_start = time.time()
    results = dict(
        checker="independent_check.py y0 (repair R3, integrated; standalone source campaign/repair-r3/y0_check.py SHA-256 94728f1b3983c72648ea269a7cbac083bdefd52db999d95d364100abf42f3a5f)",
        command="python3 independent_check.py y0" + (" --grid361" if grid361 else ""),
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

    # boundary-convention controls (external review, 2026-12-18): rho = 0
    # on cell boundaries ([8] sec. 2), so boundary-coincident chords have
    # Y0 = 0 exactly; the vertex-threading diagonal must stay at its
    # governing diagonal-cell value (fix must not overreach to diagonals).
    bnd = []
    for (a, b) in [(1, 0), (0, 1)]:
        S, yr = Y0_rational(Q(3, 4), Q(3, 4), a, b, hi, Ti)
        th = math.atan2(b, a) % math.pi
        yf = float(Y0_multi([0.75], [0.75], [th], Tf, hf)[0])
        bnd.append(dict(case=f"boundary direction ({a},{b}) at (0.75,0.75)",
                        rational_exact_fraction=str(S), rational_Y0=yr,
                        float_Y0=yf, expected=0.0,
                        passed=bool(S == 0 and yr == 0.0 and yf == 0.0)))
    Sd, yd = Y0_rational(Q(3, 4), Q(3, 4), 1, 1, hi, Ti)
    ydf = float(Y0_multi([0.75], [0.75], [math.pi / 4], Tf, hf)[0])
    bnd.append(dict(case="diagonal (1,1) at (0.75,0.75) through vertices",
                    rational_exact_fraction=str(Sd), rational_Y0=yd,
                    float_Y0=ydf, expected_exact_fraction="834739/10000",
                    passed=bool(Sd == Q(834739, 10000)
                                and abs(ydf - yd) < 1e-12)))
    results["boundary_controls"] = bnd
    assert all(c["passed"] for c in bnd), bnd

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
    return 0


def find_y0_inputs(argv):
    """Locate v96.dat and angular96.txt for the y0 stage.

    Search order: explicit --data/--angular paths; the directory
    containing this script (the deposit ships both inputs); the
    current directory; campaign/c3b/als-repo relative to the lab
    layout.  Both files are hash-checked at runtime in run_y0_stage.
    """
    here = Path(__file__).resolve().parent
    v96 = None
    ang = None
    if '--data' in argv:
        v96 = Path(argv[argv.index('--data') + 1])
    if '--angular' in argv:
        ang = Path(argv[argv.index('--angular') + 1])
    if v96 is None:
        for cand in (here / 'v96.dat', Path('v96.dat'),
                     here / '..' / '..' / 'campaign' / 'c3b' / 'als-repo' / 'v96.dat',
                     here / 'als-repo' / 'v96.dat'):
            if cand.exists():
                v96 = cand
                break
    if ang is None:
        for cand in (here / 'angular96.txt', Path('angular96.txt'),
                     here / '..' / '..' / 'campaign' / 'c3b' / 'als-repo' / 'angular96.txt',
                     here / 'als-repo' / 'angular96.txt'):
            if cand.exists():
                ang = cand
                break
    if v96 is None or ang is None:
        raise SystemExit('y0 inputs not found; pass --data PATH (v96.dat) '
                         'and --angular PATH (angular96.txt)')
    return v96, ang


def run_y0(argv, out_path=None):
    """Section C.2.4 angular spot-check (repair R3, integrated)."""
    v96, ang = find_y0_inputs(argv)
    out = out_path or (Path(__file__).resolve().parent / 'y0-results.json')
    return run_y0_stage(v96, ang, out, '--grid361' in argv)


# =====================================================================
# Stage-A JSON (original c3b-stageA.json key names preserved)
# =====================================================================

def stageA_json(res):
    """Flat stage-A record with the original deposited key names."""
    inv, heights, ar = res['input'], res['heights'], res['arithmetic']
    norm, acc, pl, mg = (res['norm'], res['accumulator'],
                         res['p_lines'], res['margins'])
    return {
        'hsum': inv['hsum'], 'hmax': inv['hmax'], 'h9090': inv['h9090'],
        'sym_h': inv['sym_h'], 'sym_t': inv['sym_t'],
        'nonconst': inv['nonconst_triangles'],
        'spread': inv['max_cell_time_spread'], 'strip90': inv['strip90'],
        'coeff_norm_max': norm['max'], 'norm_below_3e8': norm['below_3e8'],
        'overflow_bound_ok': acc['below_2_63'],
        'q1_max': frac_str(heights[1]['max']),
        'q1_match': heights[1]['max'] == CLAIMS['h1'],
        'q2_max': frac_str(heights[2]['max']),
        'q3_max': frac_str(heights[3]['max']),
        'q4_max': frac_str(heights[4]['max']),
        'q234_below': all(heights[q]['max'] < Q(8, 5) for q in (2, 3, 4)),
        'tail': frac_str(res['tail']),
        'diag_max': frac_str(pl['diag_max']['height_sum']),
        'diag_match': pl['diag_max']['height_sum'] == CLAIMS['diag_sum'],
        'margin_h1': frac_str(mg['h1']), 'margin_h2': frac_str(mg['h2plus']),
        'mass_eq': ar['mass_eq_claim'],
        'mass_float': float(ar['mass']),
        'mass_gt': ar['mass_gt_1_5680058536'],
        'vmax_first': ar['vmax_is_first'],
        'old_bound': frac_str(ar['old_bound']),
        'old_ok': ar['old_below_1_minus_1e8'],
        'eq3_match': ar['eq3_match'],
        'pi_lo_ok': ar['pi_lo_machin_gt'],
        'lamstar_range': ar['lam_star_range'],
        'sixA_below_L2': ar['sixA_pi2_below_L2'],
        'pass_margin': frac_str(ar['pass_margin']),
        'Bmax_ok': ar['Bmax_below_1'],
        'scaling_alone': float(ar['scaling_alone_hi']),
        # additions in the corrected version (exact forms):
        'p_height1_max': frac_str(pl['p_height1_max']),
        'p_contrib': frac_str(mg['p_contrib']),
        'accumulator': acc['total'],
        'mass_exact': frac_str(ar['mass']),
        'raw_mass_exact': frac_str(ar['raw_mass']),
        'als_scaled_exact': frac_str(ar['als_scaled']),
        'scaling_alone_exact': frac_str(ar['scaling_alone_hi']),
        '_generated_by': 'python3 independent_check.py capacity --json '
                         '(corrected checker, repair R1)',
    }


# =====================================================================
# Main
# =====================================================================

def _bernstein_run(out_path):
    doc, passed = run_certificates()
    out_path.write_text(json.dumps(doc, indent=1) + "\n")
    gm = doc["summary"]["global_minima"]
    print("Gu2026 Bernstein certificates (9) -- REPAIR R2 (manuscript C.2.3)")
    print(f"  all 24 intervals strictly positive: "
          f"{doc['summary']['all_24_intervals_strictly_positive']}")
    for name in ("d", "ineq1", "ineq2", "b", "four_fifths_minus_b"):
        v = gm[name]
        print(f"  min {name}: {v['min_coeff']['decimal']} "
              f"(j={v['j']}, k={v['k']})  = {v['min_coeff']['fraction']}")
    print(f"  L facts pass: {doc['L_facts']['pass']} "
          f"(6L^2/25 = {doc['L_facts']['six_L2_over_25']['fraction']})")
    print(f"  certificate-implied ratio bounds: "
          f"ineq1 <= {doc['summary']['certificate_implied_ratio_bounds']['ineq1']['max_bound']['decimal']}, "
          f"ineq2 <= {doc['summary']['certificate_implied_ratio_bounds']['ineq2']['max_bound']['decimal']}")
    print(f"{'PASS' if passed else 'FAIL'}; wrote {out_path}")
    return 0 if passed else 1


def main(argv):
    rest = argv[1:]
    data_argv = list(argv)
    if '--data' in rest:
        i = rest.index('--data')
        rest = rest[:i] + rest[i + 2:]
    out_path = None
    if '--out' in rest:
        i = rest.index('--out')
        out_path = Path(rest[i + 1])
        rest = rest[:i] + rest[i + 2:]
    args = [a for a in rest if not a.startswith('--')]
    cmd = args[0] if args else 'capacity'
    here = Path(__file__).resolve().parent
    if cmd == 'y0':
        return run_y0(data_argv, out_path)
    if cmd == 'bernstein':
        return _bernstein_run(out_path or here / 'bernstein_stage.json')
    if cmd == 'bernstein-selftest':
        doc, ok = run_selftest()
        out = out_path or here / 'bernstein_selftest.json'
        out.write_text(json.dumps(doc, indent=1) + "\n")
        for c in doc["controls"]:
            print(f"[{'OK' if c['behaved_as_required'] else 'FAIL'}] "
                  f"{c['control']}: {c['detail']}")
        print(f"bernstein selftest {'PASS' if ok else 'FAIL'}; wrote {out}")
        return 0 if ok else 1
    load_table(data_argv)
    if cmd == 'capacity':
        res = run_capacity()
        if '--json' in argv:
            print(json.dumps(stageA_json(res), indent=1, default=str))
        else:
            print_capacity(res)
        return 0
    if cmd == 'corners':
        rows = run_corners()
        if '--json' in argv:
            print(json.dumps(rows, indent=1, default=str))
        else:
            print_corners(rows)
        return 0 if all(r['ok'] for r in rows) else 1
    if cmd == 'kernel':
        res = run_kernel()
        if '--json' in argv:
            print(json.dumps(res, indent=1, default=str))
        else:
            print_kernel(res)
        return 0
    if cmd == 'controls':
        ok = run_controls()
        print('')
        doc, ok2 = run_selftest()
        for c in doc["controls"]:
            print(f"[{'OK' if c['behaved_as_required'] else 'FAIL'}] "
                  f"{c['control']}: {c['detail']}")
        print(f"ALL CONTROLS (R1 + R2 selftest) PASS: {bool(ok and ok2)}")
        return 0 if (ok and ok2) else 1
    if cmd == 'all':
        res = run_capacity(); print_capacity(res); print('')
        rows = run_corners(); print_corners(rows); print('')
        kres = run_kernel(); print_kernel(kres); print('')
        rc = _bernstein_run(out_path or here / 'bernstein_stage.json')
        print('')
        rc2 = run_y0(data_argv, None)
        return rc or rc2
    raise SystemExit(f'unknown command {cmd!r}; use '
                     'capacity|corners|kernel|bernstein|controls|y0|all')


if __name__ == '__main__':
    sys.exit(main(sys.argv))
