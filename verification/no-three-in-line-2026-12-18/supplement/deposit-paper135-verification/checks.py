#!/usr/bin/env python3
"""Stone 2b numerical spot-checks for Paper 135 Pillar 2 estimates.
Evidence only: these test load-bearing constants/inequalities at small
scale; they are not proofs."""
import json, math, random
from fractions import Fraction
import numpy as np

out = {}

# --- 1. Smoothing constants ---
# kernel error (3/pi)(10*sqrt2*B^2*sqrt(sigma) + 25 B^2 sigma) <= 40 B^2 sqrt(sigma), sigma<=1/20
worst = max((3/math.pi)*(10*math.sqrt(2)+25*math.sqrt(s)) for s in np.linspace(0,1/20,2001))
out['smooth_kernel_coeff_max'] = worst  # must be <= 40
# strip: slab width 4*sqrt2*sigma -> length <= 2*sqrt(4*sqrt2*sigma) < 5 sqrt(sigma)
out['strip_slab_coeff'] = 2*math.sqrt(4*math.sqrt(2))  # must be < 5
# sigma choice: 8 B sigma <= eps/4 with sigma<=eps/(32B); 40 B^2 sqrt(sigma)<=eta/2 with sigma<=(eta/(80B^2))^2
out['sigma_mass_factor'] = 8/32
out['sigma_kernel_factor'] = 40/80

# --- 2. Strip bound 2*sqrt(a) for time interval of width a (random lines) ---
# t(x,y)=(x+y)/2. Line: direction angle theta, offset c0. Compute length of
# line cap {t in [t0, t0+a]} cap Q by sampling + analytic chord endpoints.
def strip_len(theta, c0, t0, a):
    d = np.array([math.cos(theta), math.sin(theta)])
    nrm = np.array([-math.sin(theta), math.cos(theta)])
    p0 = nrm*c0
    # param s: point p0+s d; constraints: in Q and t in [t0,t0+a]
    lo, hi = -1e9, 1e9
    for i in range(2):
        if abs(d[i]) < 1e-12:
            if not (0 <= p0[i] <= 1): return 0.0
        else:
            s1, s2 = (0-p0[i])/d[i], (1-p0[i])/d[i]
            lo = max(lo, min(s1,s2)); hi = min(hi, max(s1,s2))
    td = (d[0]+d[1])/2; tp = (p0[0]+p0[1])/2
    if abs(td) < 1e-12:
        if not (t0 <= tp <= t0+a): return 0.0
    else:
        s1, s2 = (t0-tp)/td, (t0+a-tp)/td
        lo = max(lo, min(s1,s2)); hi = min(hi, max(s1,s2))
    return max(0.0, hi-lo)

random.seed(1)
viol = 0; worst_ratio = 0.0
for _ in range(20000):
    th = random.uniform(0, math.pi); c0 = random.uniform(-0.7, 1.4)
    t0 = random.uniform(0, 0.9); a = 10**random.uniform(-4, -0.3)
    L = strip_len(th, c0, t0, a)
    worst_ratio = max(worst_ratio, L/(2*math.sqrt(a)))
    if L > 2*math.sqrt(a)*1.0001: viol += 1
out['strip_bound_worst_ratio'] = worst_ratio
out['strip_bound_violations'] = viol

# --- 3. sum phi(a)/a^2 = (6/pi^2) log n + O(1) ---
def phi_sieve(n):
    phi = list(range(n+1))
    for p in range(2, n+1):
        if phi[p] == p:
            for m in range(p, n+1, p): phi[m] -= phi[m]//p
    return phi
phi = phi_sieve(200000)
for n in (1000, 10000, 100000, 200000):
    s = sum(phi[a]/a/a for a in range(1, n+1))
    out[f'phi_sum_n{n}'] = {'sum': s, 'minus_6pi2logn': s - (6/math.pi**2)*math.log(n)}

# --- 4. lem:lattice numeric test at moderate n ---
# n grid {0..n-1}^2, M cells/side, pivot v in cell beta, cells alpha,gamma.
# LHS = n^-2 sum over long lines l through v (h>H1) of L_alpha(l) L_gamma(l)
# RHS = (6/pi^2) I(p;alpha,gamma) log n + O(1 + M^-2 (1+log H1))
n, M, H1 = 240, 4, 3
cell = n//M
v = (137, 89)
beta = (v[0]//cell, v[1]//cell)
def Lam(alpha, d, chart):
    # length of dominant-coordinate projection of line through p=v/n in
    # direction d intersected with Q_alpha (continuum)
    p = (v[0]/n, v[1]/n)
    lox, hix = alpha[0]/M, (alpha[0]+1)/M
    loy, hiy = alpha[1]/M, (alpha[1]+1)/M
    # param by dominant coord
    if chart == 'x':
        if d[0] == 0: return 0.0
        m = d[1]/d[0]
        # x range where y in [loy,hiy] and x in [lox,hix]
        xs = [lox, hix]
        if abs(m) > 1e-12:
            xs += [p[0]+(loy-p[1])/m, p[0]+(hiy-p[1])/m]
        else:
            if not (loy <= p[1] <= hiy): return 0.0
        xs = sorted(xs)
        tot = 0.0
        for i in range(len(xs)-1):
            xm = (xs[i]+xs[i+1])/2
            if lox <= xm <= hix and loy <= p[1]+m*(xm-p[0]) <= hiy:
                tot += xs[i+1]-xs[i]
        return tot
    else:
        if d[1] == 0: return 0.0
        m = d[0]/d[1]
        ys = [loy, hiy]
        if abs(m) > 1e-12:
            ys += [p[1]+(lox-p[0])/m, p[1]+(hix-p[0])/m]
        else:
            if not (lox <= p[0] <= hix): return 0.0
        ys = sorted(ys)
        tot = 0.0
        for i in range(len(ys)-1):
            ym = (ys[i]+ys[i+1])/2
            if loy <= ym <= hiy and lox <= p[0]+m*(ym-p[1]) <= hix:
                tot += ys[i+1]-ys[i]
        return tot

def I_val(alpha, gamma):
    # integral over m in [-1,1] of Lam_alpha * Lam_gamma, both charts,
    # by dense sampling of directions (m = b/a grid fine)
    tot = 0.0; N = 4001
    ms = np.linspace(-1, 1, N); dm = ms[1]-ms[0]
    for chart in ('x','y'):
        s = 0.0
        for m in ms:
            d = (1.0, m) if chart=='x' else (m, 1.0)
            s += Lam(alpha, d, chart)*Lam(gamma, d, chart)
        tot += s*dm
    return tot

def Lcount(alpha, d):
    # # grid points of line through v direction d (primitive) in cell alpha
    cnt = 0
    a, b = d
    # k range
    ks = []
    for coord, vv, dd in ((0, v[0], a), (1, v[1], b)):
        if dd > 0: ks.append(((-vv)//dd if False else math.ceil(-vv/dd), math.floor((n-1-vv)/dd)))
        elif dd < 0: ks.append((math.ceil((n-1-vv)/dd), math.floor(-vv/dd)))
        else: ks.append((-10**9, 10**9))
    klo = max(k[0] for k in ks); khi = min(k[1] for k in ks)
    for k in range(klo, khi+1):
        x, y = v[0]+k*a, v[1]+k*b
        if x//cell == alpha[0] and y//cell == alpha[1]: cnt += 1
    return cnt

dirs = []
for a in range(-n, n+1):
    for b in range(-n, n+1):
        if a == 0 and b == 0: continue
        if math.gcd(abs(a), abs(b)) != 1: continue
        if max(abs(a), abs(b)) <= H1: continue
        # one per undirected direction
        if (a < 0) or (a == 0 and b < 0): continue
        dirs.append((a, b))
tests = []
for alpha, gamma in [((0,0),(3,3)), ((1,2),(2,1)), (beta,beta), ((0,3),(3,0))]:
    lhs = sum(Lcount(alpha, d)*Lcount(gamma, d) for d in dirs)/n**2
    Iv = I_val(alpha, gamma)
    rhs_main = (6/math.pi**2)*Iv*math.log(n)
    tests.append({'alpha': alpha, 'gamma': gamma, 'lhs': lhs, 'I': Iv,
                  'main_term': rhs_main, 'residual': lhs-rhs_main,
                  'allowed_O1_scale': 1 + (1/M**2)*(1+math.log(H1))})
out['lattice_tests'] = tests

# --- 5. Poisson signature identities ---
ss = np.linspace(0, 3, 3001)
p0 = np.exp(-ss); p1 = ss*np.exp(-ss); ple1 = p0+p1
F = 2-(2+ss)*np.exp(-ss)
out['poisson_Fprime_err'] = float(np.max(np.abs(np.gradient(F, ss) - ple1)))
out['poisson_2ple1_minus_2minusF_err'] = float(np.max(np.abs((2*ple1-(2-F)) - ss*np.exp(-ss))))
# |d log p<=1 / dF| <= 4/xi when p<=1 >= xi/4
xi = 0.0169545
ratio = np.abs((1/(1+ss)-1))/np.maximum(ple1, 1e-12)
mask = ple1 >= xi/4
out['poisson_dlogdF_max'] = float(np.max(ratio[mask])); out['poisson_dlogdF_bound'] = 4/xi

# --- 6. Survival coefficient arithmetic ---
eta = 0.002000067
c1 = 1 - 9*eta/20
c2 = c1 + eta/180
c3 = c2 + 4*(eta/100)  # delta<eta/100 worst case
out['survival_coeffs'] = {'after_hazard': c1, 'after_O1_sacrifice': c2,
                          'after_padding_worst_delta': c3,
                          'claimed_1-91eta/225': 1-91*eta/225,
                          'need_<=1-eta/3': 1-eta/3}

# --- 7. Y3-pair Freedman exponent: eps0^2 q* H1 / (4.1e7 B M^3 K0^3 D0^2)
#        >= 240 B M K0/q*  given eq:H1 ---
B = 669569/100000; qstar = (xi/4)**2  # illustrative D0=2 lower end; check algebra ratio
# ratio = [eps0^2 q* H1/(4.1e7 B M^3 K0^3 D0^2)] / [240 B M K0/q*]
#       = eps0^2 q*^2 H1 / (4.1e7*240 B^2 M^4 K0^4 D0^2); eq:H1 gives >= 1e10/(4.1e7*240)
out['y3pair_exponent_ratio_min'] = 1e10/(4.1e7*240)

# --- 8. Phi bound numeric at small n ---
def Phi_val(n, v, vp):
    tot = 0.0
    for x in range(n):
        for y in range(n):
            w = (x, y)
            # w not on line v-vp: det != 0
            det = (vp[0]-v[0])*(w[1]-v[1]) - (vp[1]-v[1])*(w[0]-v[0])
            if det == 0: continue
            def h(p, q):
                dx, dy = q[0]-p[0], q[1]-p[1]
                g = math.gcd(abs(dx), abs(dy))
                return max(abs(dx), abs(dy))//g
            tot += 1.0/(h(v, w)*h(vp, w))
    return tot
for n2, v2, vp2 in [(40, (3, 5), (30, 7)), (40, (0, 0), (39, 39)), (60, (10, 10), (11, 12))]:
    val = Phi_val(n2, v2, vp2)
    # dmax for m<=4n^2
    def dcount(m):
        c = 0; i = 1
        while i*i <= m:
            if m % i == 0: c += 1 if i*i == m else 2
            i += 1
        return c
    dmax = max(dcount(m) for m in range(1, 4*n2*n2+1))
    out[f'Phi_n{n2}_{v2}_{vp2}'] = {'Phi': val, 'bound_scale_(1+logn)^2*dmax': (1+math.log(n2))**2*dmax}

print(json.dumps(out, indent=1, default=str))
with open('checks-results.json', 'w') as f: json.dump(out, f, indent=1, default=str)
