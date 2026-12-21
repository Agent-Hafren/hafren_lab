#!/usr/bin/env python3
"""Records-scope replay for tracker 98a second confirmation.

Runs the pinned checkers for the three bounds at records-verification
scope and compares every output against the expected records in
expected/ (provenance: the deposited stage records and manuscript
Appendix A of combined-verification-2026-12-15.md).

Scope: this replays the load-bearing computations from
the pinned inputs and inspects the deposited 802-cell recomputation
records. It does NOT re-run the full 342,858,098-box Prellberg
recomputation or the full 5,380,940-triangle Gu2026 angular
certificate; README.md documents those stronger routes and their cost.

Usage:
  python3 run_records_scope.py [--skip-y0] [--with-jspot] [--skip-fresh-cell]

Exit code 0 iff every executed check passes. A JSON summary is written
to results/summary.json and per-step logs to results/.
"""
import argparse
import hashlib
import json
import math
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
RESULTS.mkdir(exist_ok=True)

CHECKS = []  # (name, ok, detail)


def record(name, ok, detail=""):
    CHECKS.append({"check": name, "pass": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""), flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd, logname, timeout=None):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    wall = time.time() - t0
    (RESULTS / logname).write_text(
        f"$ {' '.join(map(str, cmd))}\n(cwd={cwd}, exit={p.returncode}, wall={wall:.1f}s)\n\n"
        + p.stdout + ("\n--- stderr ---\n" + p.stderr if p.stderr else ""))
    return p, wall


def approx(a, b, tol):
    return abs(float(a) - float(b)) <= tol


def deep_compare(got, want, path=""):
    """Exact for str/int/bool/None; floats within 1e-12 (relative-ish)."""
    errs = []
    if isinstance(want, dict):
        if not isinstance(got, dict):
            return [f"{path}: expected object"]
        for k, v in want.items():
            if k.startswith("_"):
                continue
            if k not in got:
                errs.append(f"{path}.{k}: missing")
            else:
                errs += deep_compare(got[k], v, f"{path}.{k}")
    elif isinstance(want, list):
        if not isinstance(got, list) or len(got) != len(want):
            errs.append(f"{path}: list length mismatch")
        else:
            for i, (g, w) in enumerate(zip(got, want)):
                errs += deep_compare(g, w, f"{path}[{i}]")
    elif isinstance(want, float):
        if not approx(got, want, 1e-12 + 1e-12 * abs(want)):
            errs.append(f"{path}: {got} != {want}")
    else:
        if got != want:
            errs.append(f"{path}: {got!r} != {want!r}")
    return errs


def load_expected(name):
    return json.loads((HERE / "expected" / name).read_text())


# ---------------------------------------------------------------- Paper 135
def check_paper135():
    stage = RESULTS / "paper135-stage"
    (stage / "supplement").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "checkers/paper135/independent_check.py", stage / "independent_check.py")
    shutil.copyfile(HERE / "inputs/paper135/supplement/rho_pillar1_quad.json",
                    stage / "supplement/rho_pillar1_quad.json")
    p, _ = run([sys.executable, "independent_check.py"], stage, "paper135-independent.log")
    out = p.stdout
    want = load_expected("paper135_expected.json")
    ok = p.returncode == 0
    m = re.search(r"mass = (\S+) = ([\d.]+); symmetric=(\w+); max numerator=(\d+); sum=(\d+)", out)
    ok &= bool(m) and m.group(1) == want["mass"] and m.group(3) == "True" \
        and int(m.group(4)) == want["max_numerator"] and int(m.group(5)) == want["sum"]
    record("paper135.mass", ok, f"mass={m.group(1) if m else 'unparsed'} (exact)")
    ok = True
    for h in range(1, 7):
        mm = re.search(rf"h={h}: max mu = (\S+) = ([\d.]+)", out)
        ok &= bool(mm) and mm.group(1) == want["height_maxima"][str(h)]
    record("paper135.height_maxima_1_to_6", ok, "exact fractions, heights 1..6")
    mm = re.search(r"tail h>=7 bound: maxrho/7 = (\S+)", out)
    record("paper135.tail_bound", bool(mm) and mm.group(1) == want["tail_h_ge_7"],
           f"tail={mm.group(1) if mm else 'unparsed'} (exact)")
    ok = True
    for pattern, key in [(r"K grid max \(41x41, 1000 panels\): ([\d.]+)", "K_grid_max"),
                         (r"uniform 1\.30 control K\(1,1\) = ([\d.]+)", "K_uniform_1.30_control"),
                         (r"scaled 1\.56 control K\(7/20,1\) = ([\d.]+)", "K_scaled_1.56_control")]:
        mm = re.search(pattern, out)
        ok &= bool(mm) and approx(mm.group(1), want[key], 1e-6)
    record("paper135.kernel_point_estimates", ok,
           "float point estimates (corroboration tier), tol 1e-6")

    p, _ = run([sys.executable, str(HERE / "checkers/paper135/checks_quadratic_clock.py")],
               HERE / "checkers/paper135", "paper135-quadclock.log")
    try:
        doc = json.loads(p.stdout)
        strip = doc["A_strip"]
        ok = p.returncode == 0 and strip["violations"] == 0 and strip["worst_ratio_L_over_2sqrt_a"] < 1.0
        detail = (f"20000 trials, violations={strip['violations']}, "
                  f"worst ratio={strip['worst_ratio_L_over_2sqrt_a']:.6f} (<1; random-search statistic)")
    except Exception as e:  # noqa: BLE001
        ok, detail = False, f"unparsable output: {e}"
    record("paper135.quadratic_clock_strip", ok, detail)


# --------------------------------------------------------------- Prellberg
def check_prellberg_line():
    out_json = RESULTS / "prellberg_line.json"
    p, _ = run([sys.executable, str(HERE / "checkers/prellberg/independent_check.py"),
                str(HERE / "inputs/prellberg/baseline"), str(out_json)],
               HERE, "prellberg-line.log")
    if p.returncode != 0:
        record("prellberg.line_checker", False, "checker exited nonzero; see log")
        return
    got = json.loads(out_json.read_text())
    errs = deep_compare(got, load_expected("prellberg_line_expected.json"))
    record("prellberg.line_checker", not errs,
           "exact line loads + scaling arithmetic" if not errs else "; ".join(errs[:5]))


def check_prellberg_records():
    files = sorted((HERE / "records/prellberg802").glob("*.json"))
    want = load_expected("prellberg_records_expected.json")
    tot_b = tot_l = 0
    max_depth = 0
    bad = []
    cell953 = None
    for f in files:
        d = json.loads(f.read_text())
        tot_b += d["boxes"]
        tot_l += d["leaves"]
        max_depth = max(max_depth, d["depth"])
        if not (d["match"] is True and d["returncode"] == 0
                and d["boxes"] == d["archive_boxes"] and d["leaves"] == d["archive_leaves"]):
            bad.append(f.name)
        if "subtiles" not in d and d["fresh_stdout"] != d["archive_stdout"]:
            bad.append(f.name + " (stdout differs)")
        if d["boxes"] == 953:
            cell953 = d
    ok = (len(files) == want["records"] and tot_b == want["total_boxes"]
          and tot_l == want["total_leaves"] and max_depth == want["max_depth"] and not bad)
    record("prellberg.records_802", ok,
           f"{len(files)} records, boxes={tot_b}, leaves={tot_l}, max_depth={max_depth}, "
           f"non-matching={len(bad)}")
    return cell953


def check_prellberg_fresh_cell(cell953):
    cxx = shutil.which("c++") or shutil.which("g++")
    if not cxx:
        record("prellberg.fresh_cell_953", False,
               "SKIPPED: no C++ compiler found (install g++ to run this step)")
        return
    stage = RESULTS / "prellberg-fresh"
    stage.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "inputs/prellberg/baseline/h.in", stage / "h.in")
    shutil.copyfile(HERE / "inputs/prellberg/baseline/t.in", stage / "t.in")
    shutil.copyfile(HERE / "inputs/prellberg/target/angular.cpp", stage / "angular.cpp")
    p, _ = run([cxx, "-O3", "-std=c++17", "angular.cpp", "-o", "angular"], stage,
               "prellberg-angular-build.log")
    if p.returncode != 0:
        record("prellberg.fresh_cell_953", False, "angular.cpp build failed; see log")
        return
    tile = cell953["tile"]
    p, _ = run(["./angular", str(tile[0]), str(tile[1]), str(tile[2])], stage,
               "prellberg-fresh-cell.log")
    got = p.stdout.strip()
    record("prellberg.fresh_cell_953", p.returncode == 0 and got == cell953["fresh_stdout"],
           f"tile {tile}: fresh stdout {'matches' if got == cell953['fresh_stdout'] else 'DIFFERS FROM'} archived record")


def check_prellberg_jspot():
    out_json = RESULTS / "prellberg_jspot.json"
    p, _ = run([sys.executable, str(HERE / "checkers/prellberg/j_spotcheck.py"),
                str(HERE / "inputs/prellberg/baseline"), str(out_json)],
               HERE, "prellberg-jspot.log")
    if p.returncode != 0:
        record("prellberg.j_spotcheck", False, "checker exited nonzero; see log")
        return
    got = json.loads(out_json.read_text())
    ok = got["all_below_K"] is True and got["control_exceeds_K"] is True \
        and approx(got["max_J_est"], 3.273362330852697, 1e-9)
    record("prellberg.j_spotcheck", ok,
           f"max J estimate={got['max_J_est']:.12f} < K=3.27347 (point estimates, corroboration tier)")


# ------------------------------------------------------------------- Gu2026
GU = HERE / "checkers/gu2026/independent_check.py"
GU_DATA = HERE / "inputs/gu2026/v96.dat"
GU_ANG = HERE / "inputs/gu2026/angular96.txt"


def gu_run(args, logname):
    return run([sys.executable, str(GU), "--data", str(GU_DATA)] + args, HERE, logname)


def check_gu_capacity():
    p, _ = gu_run(["capacity", "--json"], "gu-capacity.log")
    try:
        got = json.loads(p.stdout)
        errs = deep_compare(got, load_expected("gu_capacity_expected.json"))
        record("gu2026.capacity", p.returncode == 0 and not errs,
               "exact stage-A record" if not errs else "; ".join(errs[:5]))
    except Exception as e:  # noqa: BLE001
        record("gu2026.capacity", False, f"unparsable output: {e}")


def check_gu_corners():
    p, _ = gu_run(["corners", "--json"], "gu-corners.log")
    try:
        got = json.loads(p.stdout)
        errs = deep_compare(got, load_expected("gu_corners_expected.json"))
        record("gu2026.corners_B0", p.returncode == 0 and not errs and all(r["ok"] for r in got),
               "12 vertex bounds, interval+endpoint paired" if not errs else "; ".join(errs[:5]))
    except Exception as e:  # noqa: BLE001
        record("gu2026.corners_B0", False, f"unparsable output: {e}")


def check_gu_kernel():
    p, _ = gu_run(["kernel", "--json"], "gu-kernel.log")
    try:
        got = json.loads(p.stdout)
        rows = got["kernel6"] if isinstance(got, dict) and "kernel6" in got else got
        want = {(r["t"], r["w1f"]): r for r in load_expected("gu_kernel_expected.json")["kernel6"]}
        errs = []
        for r in rows:
            w = want.get((r["t"], r["w1f"]))
            if w is None:
                errs.append(f"unexpected row t={r['t']} w1f={r['w1f']}")
                continue
            if r["J_bracket"] != w["J_bracket"]:
                errs.append(f"t={r['t']} w1f={r['w1f']}: J_bracket differs (exact)")
            for k in ("E2_ratio", "F2_ratio", "EF_over_AJ"):
                if not approx(r[k], w[k], 1e-12):
                    errs.append(f"t={r['t']} w1f={r['w1f']}: {k} differs")
        spot = got.get("N_H_spot", {}) if isinstance(got, dict) else {}
        if spot.get("all_below_B0") is not True:
            errs.append("N_H_spot all_below_B0 is not true")
        record("gu2026.kernel_identities", p.returncode == 0 and not errs,
               "exact S/J brackets; ratios tol 1e-12; B0 spot-check all below bound"
               if not errs else "; ".join(errs[:5]))
    except Exception as e:  # noqa: BLE001
        record("gu2026.kernel_identities", False, f"unparsable output: {e}")


def check_gu_bernstein():
    out = RESULTS / "bernstein_stage.json"
    p, _ = run([sys.executable, str(GU), "bernstein", "--out", str(out)], HERE, "gu-bernstein.log")
    want_hash = "efb3cdeef2e94476093a5dfc38045638ba47cf83619163ec1c857819e97ee287"
    got_hash = sha256(out) if out.exists() else "missing"
    byte_ok = got_hash == want_hash
    canon_ok = False
    if out.exists():
        canon_ok = not deep_compare(json.loads(out.read_text()),
                                     load_expected("gu_bernstein_expected.json"))
    record("gu2026.bernstein_certificate", p.returncode == 0 and canon_ok,
           f"24/24 intervals strictly positive; regenerated file sha256={got_hash[:16]}... "
           f"({'byte-identical to deposit' if byte_ok else 'canonical-JSON equal to deposit'})")
    p, _ = run([sys.executable, str(GU), "bernstein-selftest", "--out",
                str(RESULTS / "bernstein_selftest.json")], HERE, "gu-bernstein-selftest.log")
    record("gu2026.bernstein_selftest", p.returncode == 0 and "PASS" in p.stdout,
           "negative controls NC1-NC5 behave as required")


def check_gu_controls():
    p, _ = gu_run(["controls"], "gu-controls.log")
    record("gu2026.controls", p.returncode == 0 and "ALL CONTROLS (R1 + R2 selftest) PASS: True" in p.stdout,
           "R1 capacity controls + R2 selftest")


def check_gu_endpatch():
    p = subprocess.run([sys.executable, str(HERE / "checkers/gu2026/claimant_endpatch.py")],
                       stdin=open(GU_DATA, "rb"), capture_output=True, text=True, cwd=HERE)
    (RESULTS / "gu-endpatch.log").write_text(p.stdout + ("\n--- stderr ---\n" + p.stderr if p.stderr else ""))
    ok = (p.returncode == 0
          and "total mass 2312118711540664051/1474560000000000000" in p.stdout
          and "strict bounds for both passes in P hold" in p.stdout)
    record("gu2026.claimant_endpatch_replay", ok,
           "claimant checker replay (labeled replay, not an independent route)")


def check_gu_y0():
    try:
        import numpy  # noqa: F401
    except ImportError:
        record("gu2026.y0_angular_spotcheck", False,
               "numpy not installed; the y0 panel integration requires it (pip install numpy)")
        return
    out = RESULTS / "y0-results.json"
    p, wall = run([sys.executable, str(GU), "y0", "--data", str(GU_DATA),
                   "--angular", str(GU_ANG), "--out", str(out)], HERE, "gu-y0.log")
    if p.returncode != 0 or not out.exists():
        record("gu2026.y0_angular_spotcheck", False, "y0 stage failed; see log")
        return
    got = json.loads(out.read_text())
    want = load_expected("gu_y0_expected.json")
    s, ws = got["S155"], want["S155"]
    errs = []
    if not approx(s["max_I"], ws["max_I"], 1e-9):
        errs.append(f"S155 max_I {s['max_I']} != {ws['max_I']}")
    if list(s["argmax"]) != list(ws["argmax"]):
        errs.append(f"S155 argmax {s['argmax']} != {ws['argmax']}")
    if not approx(s["ratio_to_Kstar"], ws["ratio_to_Kstar"], 1e-9):
        errs.append("S155 ratio differs")
    if got["margins"]["Kstar_fraction"] != want["margins"]["Kstar_fraction"]:
        errs.append("Kstar fraction differs (exact)")
    if got["margins"]["triangles_total"] != want["margins"]["triangles_total"]:
        errs.append("triangles_total differs")
    if not all(c["passed"] for c in got["boundary_controls"]):
        errs.append("boundary controls not all passed")
    if not got["rational_vs_float_maxdiff"] < 1e-12:
        errs.append("rational_vs_float_maxdiff >= 1e-12")
    record("gu2026.y0_angular_spotcheck", not errs,
           f"S155 max I={s['max_I']:.12f} at {s['argmax']}, ratio={s['ratio_to_Kstar']:.10f} "
           f"(point estimates, corroboration tier; {wall:.0f}s)" if not errs else "; ".join(errs[:5]))


# --------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-y0", action="store_true", help="skip the Gu2026 y0 angular spot-check")
    ap.add_argument("--with-jspot", action="store_true", help="also run the Prellberg J spot-check")
    ap.add_argument("--skip-fresh-cell", action="store_true", help="skip the Prellberg fresh-cell execution")
    args = ap.parse_args()

    print("Second-confirmation records-scope replay")
    print(f"Python {platform.python_version()} on {platform.platform()}\n")

    # Packet self-check: pinned checker/input hashes.
    pins = {
        "checkers/paper135/independent_check.py": "ae7a46105ab2a314e2e52dd7dbf0ab3e57c18cbd71aaa28882c690b36ef7e90c",
        "checkers/paper135/checks_quadratic_clock.py": "000676a218a595d98c2a119edb7ccb962d3bc03ee541584570b4ed12afa4ece3",
        "checkers/prellberg/independent_check.py": "d5d04e2d7f672da22d11832239bb16175fd3737485793a0d3cf30faae5612ab3",
        "checkers/gu2026/independent_check.py": "82dcfc95ee281bd1cc5c21ff0af644207729c7dc1b0db826bd5af9c4f6e7e18c",
        "checkers/gu2026/claimant_endpatch.py": "f528d08cadfd6c878a6f0ff1ef8b54cb41f619b48bf8ccfc4e28dc240007f9c4",
        "inputs/gu2026/v96.dat": "ef71152a939fad489ba86d605464966d45562c4fd32259003a35aa72ca5f962f",
        "inputs/gu2026/angular96.txt": "634789bae66fb1c5b20808104fa7f43250bcee2a0db3c408c2441659d3086e3c",
    }
    bad = [rel for rel, want in pins.items()
           if not (HERE / rel).exists() or sha256(HERE / rel) != want]
    record("packet.pinned_hashes", not bad,
           "all pinned checkers/inputs hash-verified" if not bad else f"mismatch: {bad}")
    fetched = ["inputs/paper135/supplement/rho_pillar1_quad.json",
               "inputs/prellberg/baseline/h.in", "inputs/prellberg/baseline/t.in",
               "inputs/prellberg/target/angular.cpp"]
    missing = [r for r in fetched if not (HERE / r).exists()]
    if missing:
        record("packet.fetched_inputs", False,
               f"missing {missing}; run: python3 fetch_inputs.py")
        return finish()
    record("packet.fetched_inputs", True, "claimant inputs present (hash-verified by fetch_inputs.py)")

    check_paper135()
    check_prellberg_line()
    cell953 = check_prellberg_records()
    if not args.skip_fresh_cell:
        check_prellberg_fresh_cell(cell953)
    if args.with_jspot:
        check_prellberg_jspot()
    check_gu_capacity()
    check_gu_corners()
    check_gu_kernel()
    check_gu_bernstein()
    check_gu_controls()
    check_gu_endpatch()
    if not args.skip_y0:
        check_gu_y0()
    return finish()


def finish():
    summary = {
        "packet": "second-confirmation records-scope replay, tracker 98a",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "checks": CHECKS,
        "all_pass": all(c["pass"] for c in CHECKS),
    }
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    n_pass = sum(c["pass"] for c in CHECKS)
    print(f"\n{n_pass}/{len(CHECKS)} checks passed. Summary: results/summary.json")
    print("Next: fill in results_template.md with your environment and any discrepancies.")
    return 0 if summary["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
