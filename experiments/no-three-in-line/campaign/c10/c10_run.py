#!/usr/bin/env python3
"""C10 consolidated runner (GitHub Actions). Usage: c10_run.py <part>
Parts: tile, product, select, suppress. Writes results_<part>.json + set files."""
import json, math, random, sys, time
sys.path.insert(0, '.')
from core import *

part = sys.argv[1]
d = json.load(open('mcts122.json'))
B122 = [tuple(p) for p in d['set']]
assert verify(B122)

def pipeline(S, n, rng, swap_rounds=10):
    tri = count_triples(S)
    if len(S) > 1500:
        S2, dele = repair_batch(S, rng)
        S2, dele2 = repair_delete(S2, rng); dele += dele2
    else:
        S2, dele = repair_delete(S, rng)
    assert verify(S2)
    S3 = refill(S2, n, rng, passes=3, sample=60000)
    assert verify(S3)
    S4 = improve_swaps(S3, n, rng, rounds=swap_rounds)
    assert verify(S4)
    return dict(raw=len(S), raw_triples=tri, deleted=dele, after_repair=len(S2),
                after_refill=len(S3), final=len(S4), ratio=len(S4)/n), S4

def save(name, n, S):
    json.dump(dict(n=n, points=len(S), ratio=len(S)/n, set=[list(p) for p in S]), open(name, 'w'))

results = []

if part == 'tile':
    for k in [2, 3, 4]:
        rng = random.Random(k)
        S = []
        for ty in range(k):
            for tx in range(k):
                t = rng.randrange(8)
                for p in B122:
                    q = dihedral(p, 122, t)
                    S.append((q[0]+tx*122, q[1]+ty*122))
        n = k*122
        rec, S4 = pipeline(S, n, rng)
        rec.update(kind='tile', k=k, n=n, seam_len=2*(k-1)*n, del_per_seam=rec['deleted']/(2*(k-1)*n))
        results.append(rec); print(rec, flush=True); save(f'tile_k{k}.json', n, S4)
    for moat in [20, 40]:
        rng = random.Random(moat)
        stride = 122+moat; n = 2*stride-moat; S = []
        for ty in range(2):
            for tx in range(2):
                t = rng.randrange(8)
                for p in B122:
                    q = dihedral(p, 122, t)
                    S.append((q[0]+tx*stride, q[1]+ty*stride))
        rec, S4 = pipeline(S, n, rng)
        rec.update(kind='moat_tile', moat=moat, n=n)
        results.append(rec); print(rec, flush=True); save(f'moat{moat}.json', n, S4)

elif part == 'product':
    def parabola(s): return [(t, (t*t) % s) for t in range(s)]
    def hjsw(p):
        h = (p-1)//2; J = set(range(h+1, h+p+1)); pts = []
        for x in range(2*p):
            X = x % p
            if X == 0: continue
            Z = pow(X, -1, p)
            for y in range(2*p):
                if (y-h) % p == Z and not (x in J and y in J): pts.append((x, y))
        return pts, 2*p
    def product(C, cn, S, sn, rng):
        n = cn*sn; out = []
        for (cx, cy) in C:
            t = rng.randrange(8)
            for p in S:
                q = dihedral(p, sn, t)
                out.append((cx*sn+q[0], cy*sn+q[1]))
        return out, n
    for s in [7, 11, 13, 17]:
        rng = random.Random(s)
        S, n = product(B122, 122, parabola(s), s, rng)
        rec, S4 = pipeline(S, n, rng, swap_rounds=8)
        rec.update(kind='prod_MCTSxParabola', s=s, n=n, predicted=1.8115)
        results.append(rec); print(rec, flush=True); save(f'prod_par_s{s}.json', n, S4)
    rng = random.Random(31)
    S, n = product(parabola(31), 31, B122, 122, rng)
    rec, S4 = pipeline(S, n, rng, swap_rounds=6)
    rec.update(kind='prod_ParabolaxMCTS', n=n, predicted=1.8115)
    results.append(rec); print(rec, flush=True); save('prod_parxMCTS.json', n, S4)
    H, hn = hjsw(7)
    rng = random.Random(7)
    S, n = product(B122, 122, H, hn, rng)
    rec, S4 = pipeline(S, n, rng, swap_rounds=8)
    rec.update(kind='prod_MCTSxHJSW7', n=n, predicted=1.8115*len(H)/hn)
    results.append(rec); print(rec, flush=True); save('prod_hjsw7.json', n, S4)
    # iterated product: coarse MCTS x (parabola 7 x parabola 7 mini-product, repaired once)
    rng = random.Random(77)
    mini, mn = product(parabola(7), 7, parabola(7), 7, rng)
    mini2, _ = repair_delete(mini, rng)
    mini2 = refill(mini2, mn, rng, passes=2, sample=20000)
    assert verify(mini2)
    S, n = product(B122, 122, mini2, mn, rng)
    rec, S4 = pipeline(S, n, rng, swap_rounds=6)
    rec.update(kind='prod_MCTSxIterPar', n=n, mini_pts=len(mini2), mini_ratio=len(mini2)/mn,
               predicted=1.8115*len(mini2)/mn)
    results.append(rec); print(rec, flush=True); save('prod_iter.json', n, S4)

elif part == 'select':
    def hjsw_carrier(p, cs):
        h = (p-1)//2; J = set(range(h+1, h+p+1)); pts = []
        for c in cs:
            for x in range(2*p):
                X = x % p
                if X == 0: continue
                Z = (c*pow(X, -1, p)) % p
                for y in range(2*p):
                    if (y-h) % p == Z and not (x in J and y in J): pts.append((x, y))
        return sorted(set(pts))
    def triples_among(pts):
        out = []
        for s in build_lines(pts).values():
            s = sorted(s)
            for a in range(len(s)):
                for b in range(a+1, len(s)):
                    for c in range(b+1, len(s)): out.append((s[a], s[b], s[c]))
        return out
    def anneal_select(pts, tris, seed_sel, rng, seconds=120):
        n = len(pts); inS = [False]*n
        for i in seed_sel: inS[i] = True
        pt_tris = [[] for _ in range(n)]
        for ti, (a, b, c) in enumerate(tris):
            pt_tris[a].append(ti); pt_tris[b].append(ti); pt_tris[c].append(ti)
        def tc(ti):
            a, b, c = tris[ti]; return inS[a]+inS[b]+inS[c]
        bad = sum(1 for ti in range(len(tris)) if tc(ti) == 3); size = sum(inS)
        cur = size - 3*bad; best = [i for i in range(n) if inS[i]]; bestsize = size if bad == 0 else 0
        t0 = time.time()
        while time.time()-t0 < seconds:
            T = max(0.05, 1.2*(1-(time.time()-t0)/seconds))
            i = rng.randrange(n); d_bad = 0
            for ti in pt_tris[i]:
                t = tc(ti)
                if not inS[i] and t == 2: d_bad += 1
                if inS[i] and t == 3: d_bad -= 1
            d_size = -1 if inS[i] else 1; dd = d_size - 3*d_bad
            if dd >= 0 or rng.random() < math.exp(dd/T):
                inS[i] = not inS[i]; bad += d_bad; size += d_size; cur += dd
                if bad == 0 and size > bestsize:
                    bestsize = size; best = [j for j in range(n) if inS[j]]
        return [pts[i] for i in best]
    for p in [61, 101, 151, 211]:
        for cs in [[1,2],[1,2,3],[1,2,3,4,5]]:
            pts = hjsw_carrier(p, cs); tris = triples_among(pts)
            seed_pts = set(hjsw_carrier(p, [1]))
            seed_sel = [i for i, q in enumerate(pts) if q in seed_pts]
            rng = random.Random(p*10+len(cs))
            sel = anneal_select(pts, tris, seed_sel, rng, seconds=150)
            assert verify(sel)
            # refill in full grid to see carrier-external potential
            sel2 = refill(sel, 2*p, rng, passes=2, sample=40000)
            assert verify(sel2)
            rec = dict(p=p, cs=cs, carrier=len(pts), triples=len(tris), hjsw=3*(p-1),
                       selected=len(sel), after_refill=len(sel2), grid=2*p,
                       ratio=len(sel)/(2*p), ratio_refill=len(sel2)/(2*p),
                       lifts=len(sel)/(p-1))
            results.append(rec); print(rec, flush=True); save(f'sel_p{p}_c{len(cs)}.json', 2*p, sel2)

elif part == 'suppress':
    def height(dx, dy):
        g = math.gcd(dx, dy); return max(abs(dx//g), abs(dy//g))
    def low_pairs(S, hmax=2):
        c = 0; S = list(S)
        for i in range(len(S)):
            for j in range(i+1, len(S)):
                if height(S[j][0]-S[i][0], S[j][1]-S[i][1]) <= hmax: c += 1
        return c
    def anneal(n, rng, seconds, forbid_dist=0, lam=0.0, hmax=2):
        S = refill([], n, rng, passes=1, sample=60000); Sset = set(S)
        if forbid_dist:  # strip initial short pairs so the constraint holds from the start
            keep = []
            for p in S:
                if all(max(abs(p[0]-q[0]), abs(p[1]-q[1])) > forbid_dist for q in keep): keep.append(p)
            S = keep; Sset = set(S)
        lp = [low_pairs(S, hmax)]
        def lp_delta(c, adding):
            d = sum(1 for p in S if height(p[0]-c[0], p[1]-c[1]) <= hmax)
            return d if adding else -d
        def legal(c):
            if c in Sset: return False
            slopes = set()
            for p in S:
                dx, dy = p[0]-c[0], p[1]-c[1]
                if forbid_dist and max(abs(dx), abs(dy)) <= forbid_dist: return False
                g = math.gcd(dx, dy); dx//=g; dy//=g
                if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
                if (dx, dy) in slopes: return False
                slopes.add((dx, dy))
            return True
        def obj(): return len(S) - lam*lp[0]
        cur = obj(); best = list(S); bestobj = cur; t0 = time.time()
        while time.time()-t0 < seconds:
            T = max(0.02, 0.6*(1-(time.time()-t0)/seconds)); mv = rng.random()
            if mv < 0.45:
                c = (rng.randrange(n), rng.randrange(n))
                if legal(c):
                    lp[0] += lp_delta(c, True); S.append(c); Sset.add(c); cur = obj()
            elif mv < 0.65 and S:
                i = rng.randrange(len(S)); p = S.pop(i); Sset.discard(p)
                dlp = lp_delta(p, False); lp[0] += dlp; new = obj()
                if new >= cur or rng.random() < math.exp((new-cur)/T): cur = new
                else: S.append(p); Sset.add(p); lp[0] -= dlp
            elif S:
                i = rng.randrange(len(S)); p = S.pop(i); Sset.discard(p)
                dlp = lp_delta(p, False); lp[0] += dlp; added = []
                for _ in range(40):
                    c = (rng.randrange(n), rng.randrange(n))
                    if legal(c):
                        lp[0] += lp_delta(c, True); S.append(c); Sset.add(c); added.append(c)
                        if len(added) == 2: break
                new = obj()
                if new >= cur or rng.random() < math.exp((new-cur)/T): cur = new
                else:
                    for c in added:
                        lp[0] += lp_delta(c, False); S.remove(c); Sset.discard(c)
                    S.append(p); Sset.add(p); lp[0] -= dlp
            if cur > bestobj: bestobj = cur; best = list(S)
        return best
    for n in [200, 400]:
        for cfg in [dict(forbid_dist=0, lam=0.0), dict(forbid_dist=1, lam=0.0),
                    dict(forbid_dist=2, lam=0.0), dict(forbid_dist=0, lam=0.05),
                    dict(forbid_dist=0, lam=0.2), dict(forbid_dist=1, lam=0.05),
                    dict(forbid_dist=3, lam=0.0)]:
            rng = random.Random(n*100+int(cfg['lam']*1000)+cfg['forbid_dist'])
            S = anneal(n, rng, seconds=180, **cfg)
            assert verify(S)
            rec = dict(n=n, **cfg, points=len(S), ratio=len(S)/n, low_pairs=low_pairs(S))
            results.append(rec); print(rec, flush=True)
            save(f"supp_n{n}_d{cfg['forbid_dist']}_l{cfg['lam']}.json", n, S)

elif part == 'minforb':
    def new_forbidden(c, S, n, Sset):
        forb = set()
        for p in S:
            dx, dy = p[0]-c[0], p[1]-c[1]; g = math.gcd(dx, dy); dx//=g; dy//=g
            x, y = c[0]+dx, c[1]+dy
            while 0 <= x < n and 0 <= y < n: forb.add((x, y)); x += dx; y += dy
            x, y = c[0]-dx, c[1]-dy
            while 0 <= x < n and 0 <= y < n: forb.add((x, y)); x -= dx; y -= dy
        return len(forb-Sset-{c})
    def greedy_sat(n, rng, sample=250):
        S = []; Sset = set()
        while True:
            cands = [(rng.randrange(n), rng.randrange(n)) for _ in range(sample)]
            legal = [c for c in cands if legal_add(c, S, Sset)]
            if not legal:
                cells = [(x, y) for x in range(n) for y in range(n) if (x, y) not in Sset]
                rng.shuffle(cells)
                legal = [c for c in cells[:6000] if legal_add(c, S, Sset)]
                if not legal: break
            c = min(legal, key=lambda c: new_forbidden(c, S, n, Sset))
            S.append(c); Sset.add(c)
        return S
    for n in [200, 400, 600]:
        for seed in [1, 2]:
            rng = random.Random(seed*1000+n)
            S = greedy_sat(n, rng)
            assert verify(S)
            S2 = improve_swaps(S, n, rng, rounds=30)
            assert verify(S2)
            rec = dict(n=n, seed=seed, greedy_pts=len(S), greedy_ratio=len(S)/n,
                       final=len(S2), ratio=len(S2)/n)
            results.append(rec); print(rec, flush=True); save(f'minforb_n{n}_s{seed}.json', n, S2)

json.dump(results, open(f'results_{part}.json', 'w'), indent=1)
print('DONE', part)
