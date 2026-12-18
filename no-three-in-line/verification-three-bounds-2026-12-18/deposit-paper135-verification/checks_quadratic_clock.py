#!/usr/bin/env python3
"""Paper 135 Pillar 2 re-audit checks under the paper's quadratic clock.

Supersedes the strip-dependent parts of checks.py / checks2.py, which
encoded a linear clock t=(x+y)/2. The paper defines (eq:clock, tex
line 73) t(x,y) = -(1-x)^2 - (1-y)^2. Every check below tests the
paper's own bounds as written, with governing text quoted in the
accompanying ledger re-audit (stone2b-ledger-reaudit-2026-12-15.md).

Checks:
  A. Strip bound: interval of width a meets any line in length <= 2 sqrt(a).
  B. Smoothing constants: slab 4 sqrt(2) sigma -> length < 5 sqrt(sigma);
     kernel coefficient <= 40 B^2 sqrt(sigma) for sigma <= 1/20.
  C. Hazard V_M model: step-vs-smooth A_alpha discrepancy decays like
     L/M + B/sqrt(M) (paper tex lines 361-365).
  D. Line-perturbation slab at width O(1/R_M): time-restricted integral
     difference O((L+B)/R_M + B/sqrt(R_M)) (tex line 365).
  E. ODE translation model: parallel-line load difference O(V_M)
     (tex line 424); subinterval arithmetic 2B sqrt(a+4/M) <= xi/(64 D0)
     (tex line 426).

Numerical results are falsification tests at small scale: evidence at
their level, never proof. The load-bearing verifications are the
analytic re-derivations in the ledger re-audit.
"""
import json
import math
import random

random.seed(20261215)
OUT = {}


def t_clock(x, y):
    return -(1 - x) ** 2 - (1 - y) ** 2


# ---------------------------------------------------------------- A
def strip_measure(p0, d, lo, hi):
    """Length of {s : p0 + s d in Q, lo <= t(p0+s d) <= hi}, d unit.

    t(p0 + s d) = -s^2 + B s + C with B = 2[(1-x0)dx + (1-y0)dy]
    (since g'' = -2 for unit d). Solve the quadratic inequalities
    analytically and clip to the chord inside Q.
    """
    x0, y0 = p0
    dx, dy = d
    # chord parameter range inside Q
    smin, smax = -1e18, 1e18
    for c, dc in ((x0, dx), (y0, dy)):
        if abs(dc) < 1e-15:
            if not (0.0 <= c <= 1.0):
                return 0.0
            continue
        s1 = (0.0 - c) / dc
        s2 = (1.0 - c) / dc
        smin = max(smin, min(s1, s2))
        smax = min(smax, max(s1, s2))
    if smax <= smin:
        return 0.0
    B = 2 * ((1 - x0) * dx + (1 - y0) * dy)
    C = t_clock(x0, y0)
    # -s^2 + B s + C >= lo  ->  s in [r1, r2];  <= hi -> outside (r3, r4)
    def roots(level):
        disc = B * B - 4 * (level - C)
        if disc < 0:
            return None
        r = math.sqrt(disc)
        return ((B - r) / 2, (B + r) / 2)

    total = 0.0
    rlo = roots(lo)
    if rlo is None:
        return 0.0  # t < lo everywhere on the line (max below lo)
    a1, a2 = max(rlo[0], smin), min(rlo[1], smax)
    if a2 <= a1:
        return 0.0
    rhi = roots(hi)
    if rhi is None:
        return a2 - a1  # t <= hi everywhere (max below hi)
    # remove (rhi[0], rhi[1]) where t > hi
    total += max(0.0, min(a2, rhi[0]) - a1)
    total += max(0.0, a2 - max(a1, rhi[1]))
    return total


worst = 0.0
viol = 0
for _ in range(20000):
    p0 = (random.random(), random.random())
    th = random.random() * math.pi
    d = (math.cos(th), math.sin(th))
    a = 10 ** random.uniform(-4, -0.3)
    c = random.uniform(-2, 0)
    L = strip_measure(p0, d, c - a / 2, c + a / 2)
    ratio = L / (2 * math.sqrt(a))
    worst = max(worst, ratio)
    if ratio > 1 + 1e-9:
        viol += 1
# tangent worst case: interval ending exactly at g_max on line x+y=1
L_tan = strip_measure((0.5, 0.5), (1 / math.sqrt(2), -1 / math.sqrt(2)), -0.51, -0.50)
OUT["A_strip"] = {
    "trials": 20000,
    "violations": viol,
    "worst_ratio_L_over_2sqrt_a": worst,
    "tangent_case_length": L_tan,
    "tangent_case_bound": 2 * math.sqrt(0.01),
}

# ---------------------------------------------------------------- B
ratio_slab = 2 * math.sqrt(4 * math.sqrt(2)) / 5  # length / (5 sqrt(sigma))
coeff = max(
    (3 / math.pi) * (10 * math.sqrt(2) + 25 * math.sqrt(s)) for s in (1 / 20, 1 / 100, 1e-4)
)
OUT["B_smoothing"] = {
    "slab_length_ratio_to_5sqrt_sigma": ratio_slab,
    "kernel_coefficient_max_sigma_le_1_20": coeff,
    "claimed_coefficient": 40,
    "grad_t_bound": 2 * math.sqrt(2),
    "t_change_per_translation_bound_in_sqrt_sigma_units": math.sqrt(2),
}

# ---------------------------------------------------------------- C
# Smooth model density with known Lipschitz constant, compactly
# supported in the interior (like varrho after smoothing).
B_DENS = 3.0


def rho_smooth(x, y):
    # smooth bump: product of raised cosines on [0.1, 0.9]^2
    def bump(u):
        if u < 0.1 or u > 0.9:
            return 0.0
        return 0.5 * (1 - math.cos(2 * math.pi * (u - 0.1) / 0.8))

    return B_DENS * bump(x) * bump(y)


# Lipschitz constant bound: |d/dx bump| <= pi/0.8, product rule:
L_RHO = B_DENS * (math.pi / 0.8) * 1.0 * math.sqrt(2)


def A_integral(p, z, M, mode, t_alpha):
    """Dominant-coordinate integral of density along line through p,z.

    mode 'smooth': rho_smooth * 1{t < t_alpha}
    mode 'step':   step density on M x M grid (value rho_smooth at cell
                   centre), included iff t(centre) <= t_alpha
    Integrates wrt dominant coordinate (x if |dx|>=|dy| else y),
    matching A_alpha's measure (||e||_inf ds).
    """
    px, py = p
    zx, zy = z
    dx, dy = zx - px, zy - py
    nrm = math.hypot(dx, dy)
    if nrm < 1e-12:
        return 0.0
    dx, dy = dx / nrm, dy / nrm
    # chord range
    smin, smax = -1e18, 1e18
    for c, dc in ((px, dx), (py, dy)):
        if abs(dc) < 1e-15:
            continue
        s1 = (0.0 - c) / dc
        s2 = (1.0 - c) / dc
        smin = max(smin, min(s1, s2))
        smax = min(smax, max(s1, s2))
    if smax <= smin:
        return 0.0
    dom = abs(dx) if abs(dx) >= abs(dy) else abs(dy)  # ||e||_inf
    N = 4000
    ds = (smax - smin) / N
    total = 0.0
    for i in range(N):
        s = smin + (i + 0.5) * ds
        x, y = px + s * dx, py + s * dy
        if mode == "smooth":
            v = rho_smooth(x, y) if t_clock(x, y) < t_alpha else 0.0
        else:
            ci = min(M - 1, int(x * M))
            cj = min(M - 1, int(y * M))
            cx, cy = (ci + 0.5) / M, (cj + 0.5) / M
            v = rho_smooth(cx, cy) if t_clock(cx, cy) <= t_alpha else 0.0
        total += v * dom * ds
    return total


C_rows = []
for M in (16, 32, 64, 128):
    worst_c = 0.0
    scale = L_RHO / M + 4 * B_DENS / math.sqrt(M)  # explicit V_M-scale
    for _ in range(60):
        p = (random.random(), random.random())
        z = (random.random(), random.random())
        t_alpha = random.uniform(-1.8, -0.05)
        diff = abs(
            A_integral(p, z, M, "step", t_alpha)
            - A_integral(p, z, M, "smooth", t_alpha)
        )
        worst_c = max(worst_c, diff / scale)
    C_rows.append({"M": M, "max_diff_over_VMscale": worst_c})
OUT["C_hazard_VM"] = {"L_rho_bound": L_RHO, "B": B_DENS, "rows": C_rows}

# ---------------------------------------------------------------- D
D_rows = []
for M in (64, 256, 1024):
    R = math.ceil(math.sqrt(M))
    scale = (L_RHO + B_DENS) / R + B_DENS / math.sqrt(R)
    worst_d = 0.0
    for _ in range(40):
        z = (random.random(), random.random())
        p = (random.random(), random.random())
        # perturb p by <= sqrt(2)/(2M) (centre replacement scale)
        delta = math.sqrt(2) / (2 * M)
        ang = random.random() * 2 * math.pi
        p2 = (p[0] + delta * math.cos(ang), p[1] + delta * math.sin(ang))
        if not (0 <= p2[0] <= 1 and 0 <= p2[1] <= 1):
            continue
        t_alpha = random.uniform(-1.8, -0.05)
        diff = abs(
            A_integral(p, z, M, "smooth", t_alpha)
            - A_integral(p2, z, M, "smooth", t_alpha)
        )
        worst_d = max(worst_d, diff / scale)
    D_rows.append({"M": M, "R_M": R, "max_diff_over_scale": worst_d})
OUT["D_perturbation"] = {"rows": D_rows}

# ---------------------------------------------------------------- E
def load_R(p0, d, M, T):
    """Primitive-load proxy: (1/||dvec||) int rho_step,processed ds.

    d is a primitive integer direction; processed region = cells with
    t(centre) <= T. Returns (1/||d||_2) * arclength integral.
    """
    nrm = math.hypot(d[0], d[1])
    e = (d[0] / nrm, d[1] / nrm)
    x0, y0 = p0
    smin, smax = -1e18, 1e18
    for c, dc in ((x0, e[0]), (y0, e[1])):
        if abs(dc) < 1e-15:
            continue
        s1 = (0.0 - c) / dc
        s2 = (1.0 - c) / dc
        smin = max(smin, min(s1, s2))
        smax = min(smax, max(s1, s2))
    if smax <= smin:
        return 0.0
    N = 6000
    ds = (smax - smin) / N
    total = 0.0
    for i in range(N):
        s = smin + (i + 0.5) * ds
        x, y = x0 + s * e[0], y0 + s * e[1]
        ci = min(M - 1, int(x * M))
        cj = min(M - 1, int(y * M))
        cx, cy = (ci + 0.5) / M, (cj + 0.5) / M
        if t_clock(cx, cy) <= T:
            total += rho_smooth(cx, cy) * ds
    return total / nrm


E_rows = []
for M in (32, 64, 128):
    scale = L_RHO / M + 4 * B_DENS / math.sqrt(M)
    worst_e = 0.0
    for _ in range(40):
        d = random.choice([(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (3, -2), (5, 3)])
        p0 = (random.random(), random.random())
        # parallel shift <= 2 sqrt(2)/M perpendicular
        nrm = math.hypot(d[0], d[1])
        perp = (-d[1] / nrm, d[0] / nrm)
        sh = random.uniform(-1, 1) * 2 * math.sqrt(2) / M
        p1 = (p0[0] + sh * perp[0], p0[1] + sh * perp[1])
        if not (0 <= p1[0] <= 1 and 0 <= p1[1] <= 1):
            continue
        T = random.uniform(-1.8, -0.05)
        diff = abs(load_R(p0, d, M, T) - load_R(p1, d, M, T))
        worst_e = max(worst_e, diff / scale)
    E_rows.append({"M": M, "max_diff_over_VMscale": worst_e})

# subinterval arithmetic (exact)
xi, Bd, D0 = 0.0169545, 6.69569, 40  # illustrative; chain is symbolic
a = (xi / (256 * Bd * D0)) ** 2
OUT["E_ode"] = {
    "translation_rows": E_rows,
    "subinterval": {
        "two_B_sqrt_a_over_xi_over_64D0": (2 * Bd * math.sqrt(a)) / (xi / (64 * D0)),
        "M_threshold_for_2Bsqrt_a4M_le_xi64D0": 4 / (3 * a),
        "note": "2B sqrt(a) = xi/(128 D0); 2B sqrt(a+4/M) <= xi/(64 D0) iff M >= 4/(3a)",
    },
    "cell_variation_bound_t_on_cell": "2/M (|grad t| components <= 2, centre-to-corner <= 1/(2M) each)",
}

print(json.dumps(OUT, indent=2))
with open("checks-quadratic-clock-results.json", "w") as f:
    json.dump(OUT, f, indent=2)
