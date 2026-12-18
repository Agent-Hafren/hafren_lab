#!/usr/bin/env python3
"""Stone 3 independent check: arithmetic + exact line-load sweep for Prellberg
1.56400215 certificate, written from Sweep.tex section 2 definitions."""
from fractions import Fraction
import json, math, sys

# usage: independent_check.py [repo_baseline_dir] [output_json]
REPO = sys.argv[1] if len(sys.argv) > 1 else "repo/baseline"
OUT = sys.argv[2] if len(sys.argv) > 2 else "independent_check_results.json"

def load(name):
    with open(f"{REPO}/{name}") as f:
        return [[int(x) for x in line.split()] for line in f if line.strip()]

b = load("h.in")   # 40x40, rows j upward? file rows: first row is j=0 per note indexing; verify symmetry anyway
c = load("t.in")
assert len(b) == 40 and all(len(r) == 40 for r in b), (len(b), [len(r) for r in b][:3])
assert len(c) == 41 and all(len(r) == 41 for r in c)

out = {}
# symmetry (transpose): note says both tables symmetric under interchange
out["b_symmetric"] = all(b[j][i] == b[i][j] for i in range(40) for j in range(40))
out["c_symmetric"] = all(c[j][i] == c[i][j] for i in range(41) for j in range(41))
out["b_nonneg"] = all(v >= 0 for r in b for v in r)
S = sum(sum(r) for r in b)
M = Fraction(S, 1600 * 10**7)
out["sum_b"] = S
out["M"] = str(M); out["M_float"] = float(M)
out["M_claim"] = str(Fraction(12480795587, 8000000000))
out["M_match"] = M == Fraction(12480795587, 8000000000)
B = Fraction(max(max(r) for r in b), 10**7)
out["B"] = str(B); out["B_float"] = float(B); out["B_over_3_lt_2"] = B / 3 < 2
pos = [(i, j) for j in range(40) for i in range(40) if b[j][i] > 0]
out["positive_cells"] = len(pos)
out["positive_up_to_transposition"] = len({(min(i, j), max(i, j)) for i, j in pos})
out["zero_cells"] = 1600 - len(pos)

# Line loads. H = b_ij/1e7 on open cell (i,j). Primitive direction d=(a,bd), a>=|bd|.
# (1,0): load = max_j (sum_i b_ij / 1e7) / 40  [integral over x of H dx]
rowmax = max(sum(r) for r in b)
A10 = Fraction(rowmax, 10**7 * 40)
out["A_(1,0)"] = str(A10); out["A_(1,0)_float"] = float(A10)

def load_ab(a, bd):
    """max over integer knots s of sum_ij H_ij * len_ij(s), len from note formula.
    s = 40*(a*y - bd*x); w = s - a*j + bd*i + max(bd,0);
    len = max(0, min(w, a, |bd|, a+|bd|-w)) / (40*a*|bd|)."""
    best = Fraction(0); best_s = None
    ab = abs(bd)
    for s in range(-40 * ab - 1, 40 * a + 2):
        tot = Fraction(0)
        for j in range(40):
            row = b[j]
            base = s - a * j + max(bd, 0)
            for i in range(40):
                bij = row[i]
                if bij == 0: continue
                w = base + bd * i
                m = min(w, a, ab, a + ab - w)
                if m > 0:
                    tot += Fraction(bij * m, 10**7 * 40 * a * ab)
        if tot > best:
            best = tot; best_s = s
    return best, best_s

results = {}
for (a, bd) in [(1, -1), (1, 1), (2, -1), (2, 1)]:
    val, s = load_ab(a, bd)
    results[f"({a},{bd})"] = {"value": str(val), "float": float(val), "s": s}
out["line_loads"] = results
A = max([A10] + [Fraction(v["value"]) for v in results.values()])
out["A_max"] = str(A); out["A_max_float"] = float(A)
out["A_claim"] = str(Fraction(797520093, 400000000))
out["A_match"] = A == Fraction(797520093, 400000000)
out["A_lt_2"] = A < 2

# Scaling arithmetic with pi bounds 3.1415926535 < pi < 3.1415926536
K = Fraction(327347, 100000)
pi_lo = Fraction(31415926535, 10**10); pi_hi = Fraction(31415926536, 10**10)
out["pi2A2_lt_12K"] = pi_hi**2 * A**2 < 12 * K   # sufficient: use pi upper bound
val_lo = float(M) * float(pi_lo) / math.sqrt(3 * float(K))
val = float(M) * math.pi / math.sqrt(3 * float(K))
out["bound_value_float"] = val
out["bound_value_pi_lo"] = val_lo
out["exceeds_1.56400215"] = val_lo > 1.56400215
# exact check 3Kc^2 < pi^2 M^2 for c=1.56400215 using pi_lo (sufficient)
cc = Fraction(156400215, 10**8)
out["exact_3Kc2_lt_pi2M2"] = 3 * K * cc**2 < pi_lo**2 * M**2
out["exact_cA_lt_2M"] = cc * A < 2 * M
# v1 comparison K=328986/100000 -> 1.56010135
K1 = Fraction(328986, 100000)
v1 = float(M) * math.pi / math.sqrt(3 * float(K1))
out["v1_value_float"] = v1
# angular factor vs line factor
out["two_over_A"] = float(2 / A); out["pi_over_sqrt3K"] = math.pi / math.sqrt(3 * float(K))

print(json.dumps(out, indent=2))
with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
