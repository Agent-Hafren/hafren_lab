#!/usr/bin/env python3
"""Stone 2b check 2: the strip bound 'time interval of width a meets any
line in length <= 2 sqrt(a)' and its uses.

Finding to test: the bound as stated fails for near-diagonal lines
(direction (1,-1) has t constant). Check (a) exact counterexample,
(b) the repaired bounds actually needed:
  - ode translation: load discrepancy <= (B/h) * min(1, 8h/M) <= 8B/M
  - hazard VM: pointwise A-error can be O(B) on near-diagonal lines,
    but integrated against ||z-p||_inf^{-1} dz (angular measure) it is
    O(B log M / M) -> 0.
"""
import json, math
import numpy as np

out = {}

# (a) exact diagonal counterexample: line x+y=1 (t=1/2), interval [0.49,0.50]
# length inside Q is sqrt(2) > 2*sqrt(0.01)=0.2
out['diagonal_counterexample'] = {'length': math.sqrt(2), 'claimed_bound': 2*math.sqrt(0.01)}

# (b1) ode translation repaired bound: for primitive long direction (a,b),
# x-measure of line cap slab |t-t0|<=2/M is <= min(1, 8h/M) (x-chart).
# load discrepancy <= (B/h)*that. Verify numerically the x-measure bound.
def slab_xmeasure(a, b, t0, M):
    # line through (0.31,0.47) direction (a,b); x-chart if |a|>=|b|
    x0, y0 = 0.31, 0.47
    if abs(a) >= abs(b):
        # t(x) = (x + y0 + (b/a)(x-x0))/2 ; x-range in Q
        slope = (1 + b/a)/2
        # x range where y in [0,1]
        xs = [0.0, 1.0]
        if b != 0:
            xs += [x0 + (0-y0)*a/b, x0 + (1-y0)*a/b]
        xs = sorted(xs)
        tot = 0.0
        for i in range(len(xs)-1):
            xm = (xs[i]+xs[i+1])/2
            y = y0 + (b/a)*(xm-x0)
            if 0 <= xm <= 1 and 0 <= y <= 1:
                # sub-range where |t-t0|<=2/M
                t_at = lambda x: (x + y0 + (b/a)*(x-x0))/2
                lo, hi = xs[i], xs[i+1]
                if abs(slope) > 1e-15:
                    xa = x0 + (t0-2/M - (x0+y0)/2 + slope*x0 - slope*x0)/slope  # solve directly below
                    # solve t(x)=t0-2/M and t0+2/M
                    c = (y0 - (b/a)*x0)/2
                    xa = (t0-2/M-c)/slope; xb = (t0+2/M-c)/slope
                    lo = max(lo, min(xa, xb)); hi = min(hi, max(xa, xb))
                else:
                    if abs(t_at(xm)-t0) > 2/M: continue
                tot += max(0.0, hi-lo)
        return tot
    else:
        return None

worst = 0.0
for M in (8, 32, 128):
    for (a, b) in [(11,-10),(101,-100),(1000,-999),(5,3),(100,1),(37,-36),(64,-63)]:
        h = max(abs(a), abs(b))
        meas = slab_xmeasure(a, b, 0.4, M)
        bound = min(1.0, 8*h/M)
        worst = max(worst, meas/bound)
        out[f'slab_M{M}_dir{a}_{b}'] = {'xmeasure': meas, 'bound_min1_8hM': bound,
                                        'load_disc_over_B': meas/h, 'claimed_8overM': 8/M}
out['slab_bound_worst_ratio'] = worst

# (b2) hazard: pointwise A-error on near-diagonal line vs angular integral.
# Model: step density on MxM cells, density 1 on processed cells
# (center t <= t_alpha), smooth density 1{t<t_alpha}. Line through p=(0.5,0.5)
# direction (1,m). A-error(m) = |int_step dx - int_smooth dx| along chord.
def A_error(M, m, talpha=0.5):
    # chord: y = 0.5 + m(x-0.5), x in range where in Q
    xs = [0.0, 1.0]
    if abs(m) > 1e-12:
        xs += [0.5 + (0-0.5)/m, 0.5 + (1-0.5)/m]
    xs = sorted(xs)
    step = 0.0; smooth = 0.0
    N = 20000
    for i in range(len(xs)-1):
        lo, hi = xs[i], xs[i+1]
        if hi <= lo: continue
        xm = (lo+hi)/2; ym = 0.5 + m*(xm-0.5)
        if not (0 <= xm <= 1 and 0 <= ym <= 1): continue
        grid = np.linspace(lo, hi, N)
        yv = 0.5 + m*(grid-0.5)
        ci = np.minimum((grid*M).astype(int), M-1); cj = np.minimum((yv*M).astype(int), M-1)
        ct = ((ci+0.5)/M + (cj+0.5)/M)/2
        step += np.mean(ct <= talpha)*(hi-lo)
        smooth += np.mean((grid+yv)/2 < talpha)*(hi-lo)
    return abs(step-smooth)

for M in (16, 64, 256):
    errs = {}
    for m in (-1.0, -0.99, -0.9, -0.5, 0.0, 0.7):
        errs[str(m)] = A_error(M, m)
    # angular integral of error over m in [-1,1] (proxy for int err/||z-p|| dz)
    ms = np.linspace(-1, 1, 81)
    vals = [A_error(M, float(m)) for m in ms]
    ang = float(np.trapz(vals, ms))
    out[f'hazard_M{M}'] = {'pointwise_errors': errs, 'angular_integral': ang,
                           'BlogM_over_M': math.log(M)/M}
print(json.dumps(out, indent=1))
with open('checks2-results.json', 'w') as f: json.dump(out, f, indent=1)
