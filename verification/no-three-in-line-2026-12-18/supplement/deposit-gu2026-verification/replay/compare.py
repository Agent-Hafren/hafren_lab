#!/usr/bin/env python3
"""Compare fresh replay output against Als2026 angular96.txt and Gu2026 replay96.log.

Equivalence: lines compared after stripping the trailing ' elapsed <seconds>'
field (timing is machine-dependent; all certificate fields must match exactly).
Also reports raw byte comparison and per-field acceptance margins.
"""
import re, sys
from fractions import Fraction as Q
from pathlib import Path

here = Path(__file__).resolve().parent
run = here / "replay-run.log"
als = here.parent / "als-repo" / "angular96.txt"
gu = here.parent / "gu-repo" / "no-three-in-line" / "replay96.log"

def norm(text):
    out = []
    for ln in text.splitlines():
        ln = ln.split(" elapsed ")[0].rstrip()
        if not ln.strip() or ln.startswith("resumed from checkpoint"):
            continue
        # drop duplicate mass / D-header lines from checkpoint relaunches
        if out and ln == out[-1] and (ln.startswith("mass ") or ln.startswith("D ") or ln.startswith("accepted ")):
            continue
        if ln.startswith("mass ") and any(x.startswith("mass ") for x in out):
            continue
        out.append(ln)
    return out

def main():
    run_t, als_t, gu_t = run.read_text(), als.read_text(), gu.read_text()
    rn, an, gn = norm(run_t), norm(als_t), norm(gu_t)
    print(f"lines: run={len(rn)} als={len(an)} gu={len(gn)}")
    print("normalized run == als:", rn == an)
    print("normalized run == gu :", rn == gn)
    print("raw bytes run == als :", run_t.encode() == als_t.encode())
    if rn != an:
        for i, (a, b) in enumerate(zip(rn, an)):
            if a != b:
                print(f"first diff line {i}:\n  run: {a}\n  als: {b}")
                break
        if len(rn) != len(an):
            print("line count differs")
    # acceptance margins per level: accepted iff v*303964 < N*10^18
    print("\nper-level margins (accepted max v: 1 - v*303964/(N*10^18)):")
    lines = rn
    for i in range(1, len(lines) - 1, 2):
        hdr = lines[i].split()
        D, N, count = int(hdr[1]), int(hdr[3]), int(hdr[5])
        m = re.fullmatch(r"accepted (\d+) max (\d+) digest (\d+) remaining (\d+)(?: worst (\d+) at (\d+) (\d+) ([01]))?", lines[i + 1])
        if not m:
            print(f"  D={D}: UNPARSED: {lines[i+1]}"); continue
        good, v, digest, left = map(int, m.groups()[:4])
        margin = 1 - Q(v * 303964, N * 10**18)
        print(f"  D={D} N={N} count={count} accepted={good} remaining={left} max={v} digest={digest} margin={float(margin):.6e} (exact {margin})")
    print("\nfinal line:", lines[-1] if lines else "<empty>")
    ok = (rn == an) and (rn == gn)
    print("RESULT:", "MATCH" if ok else "MISMATCH")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
