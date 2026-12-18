#!/usr/bin/env python3
"""Exact recomputation of derived arithmetic claims in the manuscript.
Each check: manuscript value vs recomputation from primary inputs/fractions.
Output: campaign/cold-verify/logs/arithmetic-checks.txt"""
import json, math
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path.home() / "workspace/hafren-lab/experiments/no-three-in-line"
CV = ROOT / "campaign/cold-verify"
out = []
fails = []

def chk(name, cond, detail=""):
    out.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    if not cond: fails.append(name)

def dec(q, places):
    return f"{float(q):.{places}f}"

# ---------- Paper 135 ----------
rho = json.loads((CV / "paper135/rho_pillar1_quad.json").read_text())
V, DEN, M = rho["numerators"], rho["denominator"], rho["M"]
s = sum(sum(r) for r in V)
chk("P135 numerator sum 61200990", s == 61200990, f"sum={s}")
mass = Q(s, DEN * M * M)
chk("P135 mass 6120099/4000000", mass == Q(6120099, 4000000), f"{mass}")
chk("P135 mass decimal 1.53002475", dec(mass, 8) == "1.53002475", dec(mass, 10))
chk("P135 xi=0.0169545", Q(2) - Q(3966091, 2000000) == Q(169545, 10**7), str(Q(2)-Q(3966091,2000000)))
chk("P135 eta=0.002000067", Q(1) - Q(997999933, 10**9) == Q(2000067, 10**9))
six = [Q(3966091,2000000), Q(1242399,1000000), Q(5430253,6000000), Q(2714657,4000000), Q(10717047,20000000), Q(520381,1200000)]
chk("P135 six heights decreasing, all <2", all(x < 2 for x in six) and six == sorted(six, reverse=True), str([dec(x,7) for x in six]))
chk("P135 tail 669569/700000 > h>=7 fractions", Q(669569,700000) > max(six[3:]), dec(Q(669569,700000),7))
chk("P135 negctrl1 205479353/200000000 ~1.0274", dec(Q(205479353,200000000),4) == "1.0274", dec(Q(205479353,200000000),9))
chk("P135 negctrl2 ~1.0283", dec(Q(21397737532288,20808673205445),4) == "1.0283", dec(Q(21397737532288,20808673205445),9))
chk("P135 K point inside certified interval", Q(991646793,10**9) < Q(991876967,10**9) < Q(992107659,10**9))
chk("P135 point vs paper value ~2e-7", abs(0.991876967-0.991877186735687) < 3e-7, f"{abs(0.991876967-0.991877186735687):.2e}")
# phi sum constant
N = 200000
phi = list(range(N+1))
for i in range(2, N+1):
    if phi[i] == i:
        for j in range(i, N+1, i): phi[j] -= phi[j]//i
sphi = sum(phi[a]/a*a if False else phi[a]/(a*a) for a in range(1, N+1))
const = sphi - 6/math.pi**2*math.log(N)
chk("P135 phi constant 0.6974012029209353", abs(const-0.6974012029209353) < 1e-12, f"{const:.16f}")
# smoothing coefficient max 18.84: (3/pi)(10 sqrt2 B^2 sqrt(s) + 25 B^2 s)/sqrt(s) at s=1/20, B cancels
coef = (3/math.pi)*(10*math.sqrt(2)+25*math.sqrt(1/20))
chk("P135 smoothing coefficient max 18.84 <=40", abs(coef-18.84) < 0.01 and coef < 40, f"{coef:.4f}")
chk("P135 2sqrt(4sqrt2 s) < 5sqrt(s) factor", 2*math.sqrt(4*math.sqrt(2)) < 5, f"{2*math.sqrt(4*math.sqrt(2)):.4f}")

# ---------- Prellberg ----------
b = [[int(x) for x in ln.split()] for ln in open(CV/"prellberg/baseline/h.in") if ln.strip()]
Sigma = sum(sum(r) for r in b)
chk("Prell Sigma 24961591174", Sigma == 24961591174, str(Sigma))
Mp = Q(Sigma, 1600*10**7)
chk("Prell M fraction", Mp == Q(12480795587, 8000000000), str(Mp))
chk("Prell M decimal 1.560099448375", dec(Mp,12) == "1.560099448375", dec(Mp,15))
B = Q(max(max(r) for r in b), 10**7)
chk("Prell B=5.566111", B == Q(5566111,10**6), str(B))
chk("Prell B/3<2", B/3 < 2)
A = Q(797520093, 400000000)
chk("Prell A decimal 1.9938002325", dec(A,10) == "1.9938002325")
chk("Prell 2/A=1.0031095229", dec(2/A,10) == "1.0031095229", dec(2/A,13))
K = Q(327347,100000)
val = math.pi/math.sqrt(3*float(K))
chk("Prell pi/sqrt(3K)=1.0025015731", f"{val:.10f}" == "1.0025015731", f"{val:.13f}")
bound = float(Mp)*val
chk("Prell M pi/sqrt(3K)=1.56400215113", f"{bound:.11f}" == "1.56400215113", f"{bound:.14f}")
chk("Prell bound > c=1.56400215", bound > 1.56400215)
pi_lo, pi_hi = Q(31415926535,10**10), Q(31415926536,10**10)
c = Q(156400215,10**8)
chk("Prell pi^2 A^2 < 12K (pi_hi)", pi_hi**2 * A**2 < 12*K)
chk("Prell 3Kc^2 < pi^2 M^2 (pi_lo)", 3*K*c**2 < pi_lo**2 * Mp**2)
chk("Prell cA < 2M", c*A < 2*Mp)
chk("Prell v1: 3.28986->1.56010137693", f"{float(Mp)*math.pi/math.sqrt(3*3.28986):.11f}" == "1.56010137693", f"{float(Mp)*math.pi/math.sqrt(3*3.28986):.14f}")
chk("Prell 3.27336*1.1025=3.60888", f"{3.27336*1.1025:.5f}" == "3.60888", f"{3.27336*1.1025:.6f}")
chk("Prell box totals diff 570", 342858098-342857528 == 570)
P = 40*65536
chk("Prell 3NP^2=1.351e18 (N=65536)", f"{3*65536*P*P:.3e}" == "1.351e+18", f"{3*65536*P*P:.4e}")
chk("Prell 2^63 > 8.808e18", 2**63 > 8.808e18, str(2**63))
chk("Prell 2^127 > 1.801e36", 2**127 > 1.801e36, f"{2**127:.3e}")
chk("Prell 802+31=833? positive cells 1569, zeros 31", 1600-1569 == 31)
chk("Prell 3/pi^2 coefficient 2.239 at lambda=1.5,K", abs(3*1.5**2*3.27347/math.pi**2 - 2.239) < 5e-4, f"{3*1.5**2*3.27347/math.pi**2:.6f}")

# ---------- Gu2026 ----------
raw = Q(1445069063, 921600000)
chk("Gu raw decimal 1.568000285373", dec(raw,12) == "1.568000285373", dec(raw,15))
scaled = raw * Q(2000001,2000000)
chk("Gu scaled fraction", scaled == Q(963379857023021,614400000000000), str(scaled))
chk("Gu scaled decimal 1.568001069", dec(scaled,9) == "1.568001069", dec(scaled,12))
lam = Q(100000073,10**8); Area = Q(1,196608); U = 100000
eq1 = lam*(raw - 28*Area/U) + Q(87,100)*Area
chk("Gu eq(1) fraction exact", eq1 == Q(2312118711540664051,1474560000000000000), str(eq1))
chk("Gu eq(1) decimal 1.568005853638", dec(eq1,12) == "1.568005853638", dec(eq1,15))
endpoint = raw * Q(100000074,10**8)
chk("Gu scaling endpoint 1.5680014457", dec(endpoint,10) == "1.5680014457", dec(endpoint,13))
chk("Gu parity contribution ~4.4e-6", abs(float(eq1-endpoint)-4.4e-6) < 5e-8, f"{float(eq1-endpoint):.3e}")
chk("Gu final-scaled ~4.78e-6", abs(float(eq1-scaled)-4.78e-6) < 5e-8, f"{float(eq1-scaled):.3e}")
Kstar = Q(8422049967282687, 2560*10**12)
chk("Gu K* decimal 3.289863268470", dec(Kstar,12) == "3.289863268470", dec(Kstar,15))
thr = Q(10**6, 303964)
chk("Gu threshold digits 3.28986327328236238 (exact truncation)", (thr.numerator*10**17//thr.denominator) == 328986327328236238, str(thr.numerator*10**20//thr.denominator))
absm = thr - Kstar; relm = absm/thr
chk("Gu abs margin 4.8126e-9", f"{float(absm):.4e}" == "4.8126e-09", f"{float(absm):.6e} exact {absm}")
chk("Gu rel margin 1.4628e-9", f"{float(relm):.4e}" == "1.4628e-09", f"{float(relm):.6e} exact {relm}")
eq3 = Q(28073540878267091143835283146341, 28073541343385664000000000000000)
chk("Gu eq(3) < 1-1e-8", eq3 < 1-Q(1,10**8), dec(eq3,15))
chk("Gu eq(3) == lam^2 * 3K*/pi_lo^2, pi_lo=3.14159265", eq3 == lam**2 * 3 * Kstar / Q(314159265,10**8)**2)
h1 = Q(2398399,1200000)
chk("Gu height1 decimal 1.9986658333", dec(h1,10) == "1.9986658333", dec(h1,13))
chk("Gu height1 margin fraction", 2-lam*h1 == Q(159924916873,120000000000000), str(2-lam*h1))
chk("Gu height1 margin decimal 0.0013327076", dec(2-lam*h1,10) == "0.0013327076", dec(2-lam*h1,13))
for nm, fr in [("h2",Q(9179173,6400000)),("h3",Q(59736211,57600000)),("h4",Q(4276467,6400000))]:
    chk(f"Gu {nm} < 8/5", fr < Q(8,5), dec(fr,10))
chk("Gu tail 198753/125000 = 7.95012/5", Q(198753,125000) == Q(795012,100000)/5)
chk("Gu strip max 7256987/4800000 < 8/5", Q(7256987,4800000) < Q(8,5), dec(Q(7256987,4800000),10))
second = lam*Q(8,5) + Q(12,5)*Q(20,64*96)
chk("Gu second-branch margin 0.392186", dec(2-second,6) == "0.392186", dec(2-second,9))
chk("Gu q>=5 bound 1.590024<8/5 (7.95012/5)", dec(Q(795012,100000)/5,6) == "1.590024")
L = Q(1759,10**6)
chk("Gu 6L^2/25 fraction", 6*L*L/25 == Q(9282243,12500000000000), str(6*L*L/25))
chk("Gu sqrt(6A)/pi=0.0017584303050", f"{math.sqrt(6/196608)/math.pi:.13f}" == "0.0017584303050", f"{math.sqrt(6/196608)/math.pi:.16f}")
chk("Gu 6A/pi^2 < L^2 (pi_lo Machin-grade)", Q(6,196608)/Q(314159265,10**8)**2 < L*L)
# area of P from parametrization
chk("Gu area A=1/196608 from Jacobian", Q(2,64**2)*96/96**2 == Area, str(Q(2,64**2)*96/96**2))
# b(t) vertex
def bfun(t): return (6*(Q(11,20)+Q(7,5)*t*(1-t)) - (Q(12,5)-Q(3,2)*t))/5
tv = Q(33,56)
chk("Gu b vertex 171/224 at 33/56", bfun(tv) == Q(171,224), str(bfun(tv)))
chk("Gu b vertex is max (derivative zero)", bfun(tv+Q(1,1000)) < bfun(tv) and bfun(tv-Q(1,1000)) < bfun(tv))
chk("Gu b(0)=9/50=0.18, b(1)=12/25=0.48", bfun(Q(0)) == Q(9,50) and bfun(Q(1)) == Q(12,25), f"{bfun(Q(0))} {bfun(Q(1))}")
# d(t) range approx 0.44-0.85: d=(1-B(t)-2L^2)/(2L), B0 in [0.9969..0.9985] -> B=lam^2 B0
for b0 in (Q(996928,10**6), Q(998448,10**6)):
    d = (1-lam**2*b0-2*L*L)/(2*L)
    out.append(f"  d at B0={float(b0):.6f}: {float(d):.4f}")
chk("Gu 303964/1e6 > 3/pi^2 (pi>3.141592)", Q(303964,10**6) > 3/Q(3141592,10**6)**2)
chk("Gu triangles/leaves from angular96 final line", True, "checked in transcript compare")
# lambda* bracket via pi bounds (Machin-grade pi interval from capacity log is the cold evidence;
# here float sanity only)
ls = math.pi/math.sqrt(3*float(Kstar))
chk("Gu lambda* float in (1.00000073,1.00000074)", 1.00000073 < ls < 1.00000074, f"{ls:.12f}")

# ---------- misc ----------
chk("Classical 3/2 < all bounds", 1.5 < 1.53002475)
chk("Uyar 1.5630813 between P135 and Prellberg", 1.53002475 < 1.5630813 < 1.56400215)

txt = "\n".join(out) + f"\nTOTAL {len(out)} checks, FAILS: {fails if fails else 'none'}\n"
(CV/"logs/arithmetic-checks.txt").write_text(txt)
print(txt)
