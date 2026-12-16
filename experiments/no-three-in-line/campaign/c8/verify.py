"""Independent exact verifier: slope-count triples for JSON sets."""
import json, sys
from collections import defaultdict
from math import gcd

def verify(pts):
    S = list(pts); total = 0
    for i in range(len(S)):
        x0, y0 = S[i]; slopes = defaultdict(int)
        for j in range(len(S)):
            if j == i: continue
            dx, dy = S[j][0]-x0, S[j][1]-y0
            g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            slopes[(dx, dy)] += 1
        for c in slopes.values(): total += c*(c-1)//2
    return total//3

if __name__ == "__main__":
    for p in sys.argv[1:]:
        d = json.load(open(p)); pts = [tuple(q) for q in d["set"]]
        t = verify(pts)
        print(f"{p}: n={d['n']} points={len(pts)} ratio={len(pts)/d['n']:.4f} triples={t} {'OK' if t==0 else 'FAIL'}")
