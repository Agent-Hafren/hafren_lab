#!/usr/bin/env python3
"""Fetch the pinned claimant inputs for the second-confirmation replay packet.

Every file is downloaded from a pinned commit and verified against the
SHA-256 recorded in Appendix A of the verification manuscript
(combined-verification-2026-12-15.md). A hash mismatch aborts the fetch.

Usage:
  python3 fetch_inputs.py                 # download into ./inputs/
  python3 fetch_inputs.py --offline-dir D # copy from a local tree instead
                                          # (searched recursively by name,
                                          #  then hash-verified the same way)
"""
import argparse
import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (relative destination under inputs/, raw URL at pinned commit, SHA-256)
FILES = [
    (
        "paper135/supplement/rho_pillar1_quad.json",
        "https://raw.githubusercontent.com/dualverse-ai/no-three-in-line/"
        "53b516c93f73d6bdb3aa526f8ba5f0d11290e069/"
        "lower-bound-1.53002/supplement/rho_pillar1_quad.json",
        "c7106adae4110f2ece1adb999648d9f72863e17e2de9232a68ab2006b954ae49",
    ),
    (
        "paper135/supplement/verify_pillar1_quad.py",
        "https://raw.githubusercontent.com/dualverse-ai/no-three-in-line/"
        "53b516c93f73d6bdb3aa526f8ba5f0d11290e069/"
        "lower-bound-1.53002/supplement/verify_pillar1_quad.py",
        "ff386981ae8cd12a93845bb4e5b95e3b4834a576d51cb05333425f9c9360c46a",
    ),
    (
        "prellberg/baseline/h.in",
        "https://raw.githubusercontent.com/ThomasPrellberg/"
        "no-three-in-line-wavefront-certificate/"
        "924e1ab610bad0c7973f0f15dccd039c875fef42/baseline/h.in",
        "ab4cb6874e6927d74b2eacaf9d4de473fbfc25386b242f26f710cb60f94b0ec5",
    ),
    (
        "prellberg/baseline/t.in",
        "https://raw.githubusercontent.com/ThomasPrellberg/"
        "no-three-in-line-wavefront-certificate/"
        "924e1ab610bad0c7973f0f15dccd039c875fef42/baseline/t.in",
        "004c26edbf39ab8d4bfcc063c04a6f90ffcafb555085b24e48285ca9e8ec2df2",
    ),
    (
        "prellberg/target/angular.cpp",
        "https://raw.githubusercontent.com/ThomasPrellberg/"
        "no-three-in-line-wavefront-certificate/"
        "924e1ab610bad0c7973f0f15dccd039c875fef42/target/angular.cpp",
        "a7dcfdcdb57a48fd5c0bda43effdea5c778d625c64b08cc196c205619b0e356d",
    ),
    (
        "prellberg/target/check.py",
        "https://raw.githubusercontent.com/ThomasPrellberg/"
        "no-three-in-line-wavefront-certificate/"
        "924e1ab610bad0c7973f0f15dccd039c875fef42/target/check.py",
        "e696223b0739cb75d318a34275d76a860027b78bab9bbe5b49320fcc8b14bfb2",
    ),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline-dir", type=Path, default=None,
                    help="copy inputs from this local tree instead of downloading")
    args = ap.parse_args()

    offline_index = {}
    if args.offline_dir is not None:
        for p in args.offline_dir.rglob("*"):
            if p.is_file():
                offline_index.setdefault(p.name, []).append(p)

    failures = []
    for rel, url, want in FILES:
        dest = HERE / "inputs" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and sha256(dest) == want:
            print(f"OK (already present) inputs/{rel}")
            continue
        if args.offline_dir is not None:
            cands = offline_index.get(Path(rel).name, [])
            src = next((c for c in cands if sha256(c) == want), None)
            if src is None:
                failures.append(f"inputs/{rel}: no hash-matching copy under {args.offline_dir}")
                print(f"FAIL inputs/{rel}: not found offline with matching hash")
                continue
            shutil.copyfile(src, dest)
        else:
            print(f"fetch inputs/{rel}")
            req = urllib.request.Request(url, headers={"User-Agent": "second-confirmation-packet/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                dest.write_bytes(r.read())
        got = sha256(dest)
        if got != want:
            failures.append(f"inputs/{rel}: SHA-256 {got} != pinned {want}")
            print(f"FAIL inputs/{rel}: SHA-256 mismatch")
        else:
            print(f"OK inputs/{rel}  sha256={got[:16]}...")

    if failures:
        print("\nFETCH FAILED:")
        for f in failures:
            print(" -", f)
        return 1
    print("\nAll pinned inputs present and hash-verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
