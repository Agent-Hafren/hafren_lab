#!/usr/bin/env python3
"""C10 core: exact triple machinery, repair, refill, improvement."""
import math, random
from collections import defaultdict

def line_key(p, q):
    dx, dy = q[0]-p[0], q[1]-p[1]
    g = math.gcd(dx, dy); dx//=g; dy//=g
    if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
    # line: dy*x - dx*y = c
    c = dy*p[0] - dx*p[1]
    return (dx, dy, c)

def build_lines(S):
    """Return dict line_key -> list of point indices (only lines with >=2 pts)."""
    lines = defaultdict(list)
    S = list(S)
    for i in range(len(S)):
        for j in range(i+1, len(S)):
            lines[line_key(S[i], S[j])].append((i, j))
    # convert pair lists to point sets
    out = {}
    for k, pairs in lines.items():
        pts = set()
        for i, j in pairs: pts.add(i); pts.add(j)
        if len(pts) >= 3: out[k] = pts
    return out

def count_triples(S):
    S = list(S); total = 0
    for i, p in enumerate(S):
        slopes = {}
        for j, q in enumerate(S):
            if i == j: continue
            dx, dy = q[0]-p[0], q[1]-p[1]
            g = math.gcd(dx, dy); dx//=g; dy//=g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            slopes[(dx, dy)] = slopes.get((dx, dy), 0) + 1
        for k in slopes.values():
            if k >= 2: total += k*(k-1)//2
    return total // 3

def verify(S):
    return count_triples(S) == 0

def triples_list(S):
    S = list(S); out = []
    lines = build_lines(S)
    for pts in lines.values():
        pts = sorted(pts)
        for a in range(len(pts)):
            for b in range(a+1, len(pts)):
                for c in range(b+1, len(pts)):
                    out.append((pts[a], pts[b], pts[c]))
    return out

def repair_delete(S, rng=None, verbose=False):
    """Greedy deletion with incremental line maintenance.
    Lines built once; deleting a point updates only its lines.
    Per-point score = sum over its lines of C(m-1,2) (triples through it)."""
    S = [tuple(p) for p in S]
    n0 = len(S)
    alive = [True]*n0
    # line -> set of alive point indices; point -> set of line keys
    lines = defaultdict(set)
    pt_lines = defaultdict(set)
    for i in range(n0):
        for j in range(i+1, n0):
            k = line_key(S[i], S[j])
            lines[k].add(i); lines[k].add(j)
            pt_lines[i].add(k); pt_lines[j].add(k)
    def score(i):
        s = 0
        for k in pt_lines[i]:
            m = len(lines[k])
            if m >= 3: s += (m-1)*(m-2)//2
        return s
    scores = {i: score(i) for i in range(n0)}
    deleted = 0
    import heapq
    heap = [(-scores[i], i) for i in range(n0)]
    heapq.heapify(heap)
    while heap:
        negs, i = heapq.heappop(heap)
        if not alive[i]: continue
        if -negs != scores[i]: continue  # stale
        if scores[i] == 0: break
        # delete i; delta-update: on each of i's lines with m pts (before deletion),
        # every other point j on it loses (m-2) from its score
        alive[i] = False; deleted += 1
        for k in pt_lines[i]:
            m = len(lines[k])
            if m >= 3:
                delta = m - 2
                for j in lines[k]:
                    if j != i and alive[j]:
                        scores[j] -= delta
                        heapq.heappush(heap, (-scores[j], j))
            lines[k].discard(i)
        scores[i] = 0
    out = [S[i] for i in range(n0) if alive[i]]
    return out, deleted

def forbidden_cells(S, n):
    """Cells (x,y) in [0,n)^2 whose addition would create a triple, given valid S."""
    Sset = set(S); forb = set()
    S = list(S)
    for i in range(len(S)):
        for j in range(i+1, len(S)):
            dx, dy = S[j][0]-S[i][0], S[j][1]-S[i][1]
            g = math.gcd(dx, dy); dx//=g; dy//=g
            x, y = S[i][0]+dx, S[i][1]+dy
            while 0 <= x < n and 0 <= y < n:
                forb.add((x, y)); x += dx; y += dy
            x, y = S[i][0]-dx, S[i][1]-dy
            while 0 <= x < n and 0 <= y < n:
                forb.add((x, y)); x -= dx; y -= dy
    return forb - Sset

def repair_batch(S, rng=None, frac=0.05):
    """Memory-light repair for large sets: per-point triple counts via slope
    grouping (O(N^2) time, O(N) memory), delete top-frac offenders per round."""
    S = [tuple(p) for p in S]; deleted = 0
    while True:
        counts = []
        total = 0
        for i, p in enumerate(S):
            slopes = {}
            for j, q in enumerate(S):
                if i == j: continue
                dx, dy = q[0]-p[0], q[1]-p[1]
                g = math.gcd(dx, dy); dx//=g; dy//=g
                if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
                slopes[(dx, dy)] = slopes.get((dx, dy), 0) + 1
            c = sum(k*(k-1)//2 for k in slopes.values() if k >= 2)
            counts.append(c); total += c
        if total == 0: break
        order = sorted(range(len(S)), key=lambda i: -counts[i])
        k = max(1, int(frac*len(S)))
        kill = set(order[:k])
        # only kill points actually in triples
        kill = {i for i in kill if counts[i] > 0}
        if not kill: break
        S = [p for i, p in enumerate(S) if i not in kill]
        deleted += len(kill)
    return S, deleted

def legal_add(c, S, Sset):
    if c in Sset: return False
    slopes = set()
    for p in S:
        dx, dy = p[0]-c[0], p[1]-c[1]
        g = math.gcd(dx, dy); dx//=g; dy//=g
        if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
        if (dx, dy) in slopes: return False
        slopes.add((dx, dy))
    return True

def refill(S, n, rng, passes=3, sample=None):
    """Greedily add legal points in random order. S must be valid.
    Direct slope check per cell. sample: cap cells tried per pass (random subset)."""
    S = [tuple(p) for p in S]; Sset = set(S)
    for _ in range(passes):
        if sample and n*n > sample:
            cells = [(rng.randrange(n), rng.randrange(n)) for _ in range(sample)]
        else:
            cells = [(x, y) for x in range(n) for y in range(n) if (x, y) not in Sset]
            rng.shuffle(cells)
        added = 0
        for c in cells:
            if legal_add(c, S, Sset):
                S.append(c); Sset.add(c); added += 1
        if added == 0: break
    return S

def improve_swaps(S, n, rng, rounds=200):
    """Try remove-1-add-2 swaps. S valid. Returns improved S."""
    S = [tuple(p) for p in S]
    for _ in range(rounds):
        Sset = set(S)
        improved = False
        cells = [(rng.randrange(n), rng.randrange(n)) for _ in range(25)]
        for c in cells:
            if c in Sset: continue
            # blockers: points p in S such that line through c,p contains another S point
            byslope = defaultdict(list)
            for p in S:
                dx, dy = p[0]-c[0], p[1]-c[1]
                g = math.gcd(dx, dy); dx//=g; dy//=g
                if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
                byslope[(dx, dy)].append(p)
            groups = [ps for ps in byslope.values() if len(ps) >= 2]
            if not groups: continue
            # c becomes legal only after removing all-but-one point from EVERY
            # slope group with >=2 points. Try two removal choices.
            for trial in range(2):
                removals = set()
                for ps in groups:
                    ps2 = list(ps); rng.shuffle(ps2)
                    removals.update(ps2[1:])  # keep one per group
                S2 = [p for p in S if p not in removals] + [c]
                if not legal_add(c, [p for p in S if p not in removals], set()):
                    continue
                S2 = refill(S2, n, rng, passes=1, sample=3000)
                if len(S2) > len(S):
                    S = S2; improved = True; break
            if improved: break
        if not improved: break
    return S

def dihedral(p, n, t):
    x, y = p; m = n-1
    return [(x,y),(m-y,x),(m-x,m-y),(y,m-x),(m-x,y),(x,m-y),(y,x),(m-y,m-x)][t]
