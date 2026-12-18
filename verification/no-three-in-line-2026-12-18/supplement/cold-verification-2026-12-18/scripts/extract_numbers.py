#!/usr/bin/env python3
"""Extract every numeric token from the manuscript with section+line context.
Output: manuscript-numbers.tsv (value, count, sections, first line) and
manuscript-numbers-full.tsv (one row per occurrence)."""
import re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path.home() / "workspace/hafren-lab/experiments/no-three-in-line"
ms = (ROOT / "combined-verification-2026-12-15.md").read_text()
lines = ms.splitlines()

# section tracking
sec = "front"
occ = []  # (value, section, lineno, context)
NUM = re.compile(r"(?<![A-Za-z0-9_.])(\d[\d,]*(?:\.\d+)?(?:[eE][+-]?\d+)?|\d+/\d+)(?![A-Za-z0-9_])")
for i, ln in enumerate(lines, 1):
    m = re.match(r"^#{2,4}\s+(.*)", ln)
    if m:
        sec = m.group(1).strip()[:60]
    # skip hash lines' hex (64-hex) - record separately
    for mm in NUM.finditer(ln):
        v = mm.group(1)
        if len(v) >= 20 and re.fullmatch(r"\d+", v):
            pass  # big integers are claims (e.g. mass fractions numerators)
        occ.append((v, sec, i, ln.strip()[:160]))

byv = defaultdict(list)
for v, s, i, c in occ:
    byv[v].append((s, i))

out = ROOT / "campaign/cold-verify/manuscript-numbers.tsv"
with out.open("w") as f:
    f.write("value\tcount\tsections\tfirst_line\n")
    for v in sorted(byv, key=lambda x: byv[x][0][1]):
        secs = ";".join(sorted({s for s, _ in byv[v]}))
        f.write(f"{v}\t{len(byv[v])}\t{secs}\t{byv[v][0][1]}\n")

full = ROOT / "campaign/cold-verify/manuscript-numbers-full.tsv"
with full.open("w") as f:
    f.write("value\tsection\tline\tcontext\n")
    for v, s, i, c in occ:
        f.write(f"{v}\t{s}\t{i}\t{c}\n")

# hashes / ids
hashes = sorted(set(re.findall(r"\b[0-9a-f]{64}\b", ms)))
ids = sorted(set(re.findall(r"\b[0-9a-f]{40}\b", ms)))
print(f"occurrences: {len(occ)} distinct values: {len(byv)}")
print(f"64-hex hashes in manuscript: {len(hashes)}")
print(f"40-hex (commit-like) in manuscript: {len(ids)}")
for h in hashes: print("H64", h)
for h in ids: print("H40", h)
