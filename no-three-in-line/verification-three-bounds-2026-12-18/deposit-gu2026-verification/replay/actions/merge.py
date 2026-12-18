#!/usr/bin/env python3
"""Level merge for the Gu2026 angular-certificate shard replay.

Replicates fast.cpp's per-level bookkeeping exactly (main loop):
  digest: h = h*1000003 + v (mod 2^64), over jobs in order
  accepted iff v*303964 < N*10^18
  next jobs for a rejected (x,y,u): (2x,2y,u), (2x+1,2y+1,u),
      (2x+1-u,2y+u,0), (2x+1-u,2y+u,1)
Modes:
  genjobs D N outfile          initial job list for level D (k=96)
  merge jobsfile scoresdir transcript_out nextjobs_out state_out
      state file: JSON {"tot":..,"leaf":..} in/out (tot/leaf before this level)
"""
import json, sys
from pathlib import Path

K = 96

def genjobs(D, N, out):
    jobs = []
    for x in range(K * D):
        for y in range(x, K * D):
            if x < y:
                jobs.append((x, y, 0))
            jobs.append((x, y, 1))
    with open(out, "w") as f:
        f.write(f"{D} {N} {len(jobs)}\n")
        for x, y, u in jobs:
            f.write(f"{x} {y} {u}\n")
    print(f"genjobs D={D} N={N} count={len(jobs)}")

def read_jobs(path):
    lines = Path(path).read_text().splitlines()
    D, N, count = map(int, lines[0].split())
    jobs = [tuple(map(int, ln.split())) for ln in lines[1:] if ln.strip()]
    assert len(jobs) == count, f"jobs count {len(jobs)} != {count}"
    return D, N, jobs

def read_scores(scoresdir, D, count):
    scores = [None] * count
    files = sorted(Path(scoresdir).rglob("scores-*.txt"))
    assert files, f"no score files under {scoresdir}"
    for fp in files:
        toks = fp.read_text().split()
        it = iter(range(len(toks)))
        i = 0
        assert toks[0] == "SCORES" and int(toks[1]) == D and int(toks[2]) == count, f"bad header {fp}"
        i = 3
        while i < len(toks):
            assert toks[i] == "CHUNK", f"bad chunk tag {fp} at {i}"
            cs, ce = int(toks[i + 1]), int(toks[i + 2]); i += 3
            for j in range(cs, ce):
                assert scores[j] is None, f"duplicate score j={j} ({fp})"
                scores[j] = int(toks[i]); i += 1
    missing = [j for j, v in enumerate(scores) if v is None]
    assert not missing, f"missing scores: {len(missing)} (first {missing[:5]})"
    return scores

def merge(jobsfile, scoresdir, transcript_out, nextjobs_out, state_path):
    D, N, jobs = read_jobs(jobsfile)
    scores = read_scores(scoresdir, D, len(jobs))
    state = json.loads(Path(state_path).read_text()) if Path(state_path).exists() else {"tot": 0, "leaf": 0}
    h = 0; mx = 0; worst = 0; nok = 0; bad = None; nxt = []
    for (x, y, u), v in zip(jobs, scores):
        assert v >= 0
        h = (h * 1000003 + v) % (1 << 64)
        if v * 303964 < N * 10**18:
            mx = max(mx, v); nok += 1
        else:
            if v > worst:
                worst = v; bad = (x, y, u)
            nxt.append((2 * x, 2 * y, u)); nxt.append((2 * x + 1, 2 * y + 1, u))
            for a in (0, 1):
                nxt.append((2 * x + 1 - u, 2 * y + u, a))
    state["tot"] += len(jobs); state["leaf"] += nok
    lines = [f"D {D} N {N} count {len(jobs)}"]
    acc = f"accepted {nok} max {mx} digest {h} remaining {len(jobs) - nok}"
    if worst:
        acc += f" worst {worst} at {bad[0]} {bad[1]} {bad[2]}"
    lines.append(acc)
    if not nxt:
        lines.append(f"PASS triangles {state['tot']} leaves {state['leaf']}")
    Path(transcript_out).write_text("\n".join(lines) + "\n")
    D2, N2 = 2 * D, min(16384, 2 * N)
    with open(nextjobs_out, "w") as f:
        f.write(f"{D2} {N2} {len(nxt)}\n")
        for x, y, u in nxt:
            f.write(f"{x} {y} {u}\n")
    Path(state_path).write_text(json.dumps(state))
    print("\n".join(lines))

if __name__ == "__main__":
    if sys.argv[1] == "genjobs":
        genjobs(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    else:
        sys.exit("usage: merge.py genjobs D N out | merge jobs scoresdir transcript nextjobs state")
