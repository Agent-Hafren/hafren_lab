#!/usr/bin/env python3
"""C24 independent verifier: line-walk brute force (distinct method from
the slope-count counter used in-runner). For each pair, walk the line
beyond the second point and count set points met. Usage:
  verify.py SET.json [...]  -> prints triples per file; exit 1 if any > 0.
"""
import json, sys
from math import gcd

def linewalk_triples(pts, n):
    S = set(tuple(p) for p in pts); L = sorted(S); t = 0
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            (x1, y1), (x2, y2) = L[i], L[j]
            dx, dy = x2 - x1, y2 - y1
            g = gcd(abs(dx), abs(dy)); dx //= g; dy //= g
            x, y = x2 + dx, y2 + dy
            while 0 <= x < n and 0 <= y < n:
                if (x, y) in S: t += 1
                x += dx; y += dy
    return t

def main():
    bad = 0
    for path in sys.argv[1:]:
        d = json.load(open(path))
        pts = d['points'] if 'points' in d else d['set']
        n = d['n']
        t = linewalk_triples(pts, n)
        ok = (t == 0 and len(pts) == d['size'])
        print(f"{path}: size={len(pts)} n={n} linewalk_triples={t} {'OK' if ok else 'FAIL'}")
        bad += (not ok)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
