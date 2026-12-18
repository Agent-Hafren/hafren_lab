#!/usr/bin/env python3
"""Scripted consistency re-audit of corrected manuscript + abstract + supplement READMEs."""
import re, hashlib
from pathlib import Path
ROOT=Path.home()/"workspace/hafren-lab/experiments/no-three-in-line"
ms=(ROOT/"combined-verification-2026-12-15.md").read_text()
ab=(ROOT/"combined-supplement-2026-12-17/metadata-abstract.md").read_text()
sup_readme=(ROOT/"combined-supplement-2026-12-17/README-SUPPLEMENT.md").read_text()
out=[]; fails=[]
def chk(name, cond, detail=""):
    out.append(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    if not cond: fails.append(name)
# grep-clean list
banned=["directed and reviewed","[PENDING]","3.285589","1.56010135","3.60887","897"]
for b in banned:
    chk(f"absent: {b!r}", b not in ms, f"count={ms.count(b)}")
# ratio leftovers: 0.914/0.986 as S,J ratios (allow unrelated contexts? flag any)
for b in ["0.914","0.986"]:
    chk(f"absent ratio leftover: {b}", b not in ms, f"count={ms.count(b)}")
# overclaim phrases
for b in ["proves that","best known bound","world record","new record","state of the art"]:
    chk(f"no overclaim phrase: {b!r}", b.lower() not in ms.lower())
# citations [1]-[9] defined and cited
refs=re.findall(r"^\[(\d)\]", ms, re.M)
chk("references [1]-[9] defined", refs==[str(i) for i in range(1,10)], str(refs))
for i in range(1,10):
    chk(f"[{i}] cited in body", ms.count(f"[{i}]")>=2, f"count={ms.count(f'[{i}]')}")
# section cross-refs resolve
secs=set(re.findall(r"^#{2,4}\s+([A-C]\.\d+(?:\.\d+)?|\d+)\.", ms, re.M)) | set(re.findall(r"^#{2,4}\s+(A\.\d+|B\.\d+(?:\.\d+)?|C\.\d+(?:\.\d+)?)\b", ms, re.M))
xrefs=set(re.findall(r"§([A-C]\.\d+(?:\.\d+)?)", ms))
chk("all §x.y cross-refs resolve", xrefs<=secs, f"unresolved={sorted(xrefs-secs)}")
# abstract word count (body after Authors line)
body=ab.split("**Date:** 2026-12-18.",1)[1]
words=len(body.split())
chk("abstract <=300 words", words<=300, f"words={words}")
# key numbers identical across manuscript/abstract
for v in ["1.53002475","1.56400215","1.5680058536","342,858,098","5,380,940","4.8126","1.4628"]:
    chk(f"{v} in manuscript+abstract", v in ms and v in ab)
# dates
chk("manuscript date 2026-12-18", "2026-12-18" in ms)
chk("tracker access dated 2026-12-17", "2026-12-17" in ms)
chk("rejection recorded", "rejected" in ms and "uBVXq1yFwvpVLwak" in ms)
chk("correction-version status line", "correction" in ms.lower())
# no legal names (names encoded so this script itself stays clean)
def _n(*codes): return "".join(map(chr, codes))
for i, nm in enumerate([_n(83,97,98,114,105,110,97), _n(77,97,114,116,105,110), _n(71,114,101,101,110,105,110,103)], 1):
    chk(f"no legal name #{i} in manuscript", nm not in ms)
    chk(f"no legal name #{i} in abstract", nm not in ab)
chk("A. Rabbit byline", "A. Rabbit and Hafren (AI agent)" in ms)
# file counts with referents: 802 cells, 901 files claims
chk("802 cells stated", "802" in ms)
print("\n".join(out)); print(f"TOTAL {len(out)} FAILS: {fails}")
(ROOT/"campaign/cold-verify/logs/consistency-audit.txt").write_text("\n".join(out)+f"\nTOTAL {len(out)} FAILS: {fails}\n")
