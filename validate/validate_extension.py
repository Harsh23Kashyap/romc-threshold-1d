"""Independent validator for the extension run, built from PROTOCOL.md and Section 3 of arXiv 2309.10612v1.

Reads only raw outputs. Recomputes the primary endpoint, interval, verdict and every reported count,
and recomputes the exact and ABC densities without the package's own modules.
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy import stats
from scipy.spatial import distance

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "results/extension/per-seed.jsonl"
PROGRESS = "results/extension/progress.jsonl"
ANALYSIS = "results/extension/analysis.json"
FREEZE = "results/freeze.json"
OUT = "results/extension-validation.json"

SEEDS = list(range(1, 25))
EPS = (0.75, 0.25)
N1 = 500
MARGIN = 0.005
TOL = 1e-12
JS_MAX = math.sqrt(math.log(2))


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def f_theta(t):
    c = 0.5 - 0.5 ** 4
    t = np.asarray(t, dtype=float)
    return np.where(np.abs(t) <= 0.5, t ** 4, np.abs(t) - c)


def exact_unnorm(t):
    return stats.norm.pdf(0.0 - f_theta(t))


def abc_unnorm(t, eps):
    r = math.sqrt(eps)
    m = f_theta(t)
    return stats.norm.cdf(r - m) - stats.norm.cdf(-r - m)


def normalised(fn, grid):
    fine = np.linspace(-2.5, 2.5, 100001)
    z = np.sum(fn(fine)) * (fine[1] - fine[0])
    return fn(grid) / z


def analytic_checks():
    grid = np.linspace(-2.5, 2.5, int(round(5.0 / 0.1)))
    exact = normalised(exact_unnorm, grid)
    out = {}
    for eps, stated in ((0.75, 0.0358), (0.25, 0.0128)):
        js = float(distance.jensenshannon(normalised(lambda t: abc_unnorm(t, eps), grid), exact))
        out[eps] = (js, stated)
    return len(grid), out


def recompute(rows):
    by = {}
    for r in rows:
        by.setdefault(r["seed"], {})[r["eps"]] = r
    seeds = sorted(s for s, v in by.items() if all(e in v for e in EPS))
    d = np.array([by[s][0.25]["js_distance_truth"] - by[s][0.75]["js_distance_truth"] for s in seeds])
    n = len(d)
    mean = float(np.mean(d))
    sd = float(np.std(d, ddof=1))
    half = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    floor = math.ceil(0.75 * n)
    improved = int(np.sum(d < 0))
    worsened = int(np.sum(d > 0))
    if hi < 0 and mean < -MARGIN and improved >= floor:
        verdict = "supported"
    elif lo > 0 and worsened >= floor:
        verdict = "reversed"
    elif lo > -MARGIN and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {
        "n_seeds": n,
        "mean_paired_diff": mean,
        "ci95": [lo, hi],
        "verdict": verdict,
        "seeds_improved": improved,
        "seeds_worsened": worsened,
        "control_mean_js": float(np.mean([by[s][0.75]["js_distance_truth"] for s in seeds])),
        "treatment_mean_js": float(np.mean([by[s][0.25]["js_distance_truth"] for s in seeds])),
        "mechanism": {str(e): int(sum(by[s][e]["js_distance_abc_eps"] < by[s][e]["js_distance_truth"] for s in seeds)) for e in EPS},
        "mean_regions": {str(e): float(np.mean([by[s][e]["n_regions"] for s in seeds])) for e in EPS},
    }


def check_rows(rows, progress, analysis):
    """Return a list of (name, ok, detail); every check must hold for the rows to be accepted."""
    checks = []
    expected_order = [(s, e) for s in SEEDS for e in EPS]
    order = [(r.get("seed"), r.get("eps")) for r in rows]
    checks.append(("row count 48 = 24 seeds x 2 eps", len(rows) == 48, f"{len(rows)} rows"))
    checks.append(("seed and eps membership is exactly the cohort", sorted(order) == sorted(expected_order),
                   f"{len(set(order))} distinct (seed, eps) pairs"))
    checks.append(("row order matches the runner loop", order == expected_order, "seed ascending, eps 0.75 then 0.25"))
    prog = [(p.get("seed"), p.get("eps")) for p in progress if p.get("done")]
    checks.append(("progress log order matches the raw rows", prog == order, f"{len(prog)} progress rows"))
    checks.append(("n1 is 500 on every row", all(r.get("n1") == N1 for r in rows), ""))
    checks.append(("no row carries an error", all("error" not in r for r in rows), ""))
    div_err = max(abs(r["js_divergence_truth"] - r["js_distance_truth"] ** 2) for r in rows)
    checks.append(("JS divergence equals distance squared", div_err < TOL, f"max abs error {div_err:.3e}"))
    in_range = all(0 <= r[k] <= JS_MAX for r in rows for k in ("js_distance_truth", "js_distance_abc_eps"))
    checks.append(("JS distances in [0, sqrt(ln 2)]", in_range, ""))
    checks.append(("region counts are positive integers at most n1",
                   all(isinstance(r["n_regions"], int) and 0 < r["n_regions"] <= N1 for r in rows), ""))
    checks.append(("posterior at 0 is positive and finite",
                   all(math.isfinite(r["post_at_0"]) and r["post_at_0"] > 0 for r in rows), ""))
    rec = recompute(rows)
    p = analysis["primary"]
    pairs = [
        ("n_seeds", rec["n_seeds"], analysis["n_seeds"]),
        ("mean_paired_diff", rec["mean_paired_diff"], p["mean_paired_diff"]),
        ("ci95 low", rec["ci95"][0], p["ci95"][0]),
        ("ci95 high", rec["ci95"][1], p["ci95"][1]),
        ("control mean JS", rec["control_mean_js"], analysis["control_eps_0.75_mean_js"]),
        ("treatment mean JS", rec["treatment_mean_js"], analysis["treatment_eps_0.25_mean_js"]),
        ("seeds improved", rec["seeds_improved"], analysis["seeds_improved"]),
        ("mechanism count eps 0.75", rec["mechanism"]["0.75"], analysis["mechanism_seeds_closer_to_abc_target"]["0.75"]),
        ("mechanism count eps 0.25", rec["mechanism"]["0.25"], analysis["mechanism_seeds_closer_to_abc_target"]["0.25"]),
        ("mean regions eps 0.75", rec["mean_regions"]["0.75"], analysis["mean_regions"]["0.75"]),
        ("mean regions eps 0.25", rec["mean_regions"]["0.25"], analysis["mean_regions"]["0.25"]),
    ]
    for name, mine, theirs in pairs:
        checks.append((f"recomputed {name} matches analysis.json", abs(mine - theirs) <= 1e-12,
                       f"recomputed {mine}, reported {theirs}"))
    checks.append(("recomputed verdict matches analysis.json", rec["verdict"] == p["verdict"],
                   f"recomputed {rec['verdict']}, reported {p['verdict']}"))
    return checks, rec


def main():
    rows = read_jsonl(RAW)
    progress = read_jsonl(PROGRESS)
    with open(os.path.join(PKG, ANALYSIS)) as f:
        analysis = json.load(f)
    with open(os.path.join(PKG, FREEZE)) as f:
        freeze = json.load(f)

    checks, rec = check_rows(rows, progress, analysis)
    checks = [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks]

    for rel, want in freeze["files"].items():
        got = sha(rel)
        checks.append({"name": f"sealed file unchanged: {rel}", "ok": got == want, "detail": got})

    n_grid, analytic = analytic_checks()
    checks.append({"name": "evaluation grid has 50 points over [-2.5, 2.5]", "ok": n_grid == 50, "detail": str(n_grid)})
    for eps, (js, stated) in analytic.items():
        checks.append({"name": f"analytic JS(ABC target, exact) at eps {eps} matches PROTOCOL.md",
                       "ok": round(js, 4) == stated, "detail": f"recomputed {js:.6f}, stated {stated}"})

    def corrupted(mutate):
        r = copy.deepcopy(rows)
        pr = copy.deepcopy(progress)
        mutate(r, pr)
        try:
            cs, _ = check_rows(r, pr, analysis)
        except (KeyError, TypeError, ValueError, ZeroDivisionError) as e:
            return True, f"raised {type(e).__name__}"
        failed = [n for n, ok, _ in cs if not ok]
        return bool(failed), "; ".join(failed[:3])

    def reorder(r, pr):
        r[0], r[2] = r[2], r[0]

    def score_change(r, pr):
        r[5]["js_distance_truth"] += 0.01

    def score_change_consistent(r, pr):
        r[5]["js_distance_truth"] += 0.01
        r[5]["js_divergence_truth"] = r[5]["js_distance_truth"] ** 2

    def membership_drop(r, pr):
        del r[46:48]

    def membership_swap(r, pr):
        r[46]["seed"] = 25
        r[47]["seed"] = 25
        pr[46]["seed"] = 25
        pr[47]["seed"] = 25

    def label_flip(r, pr):
        r[0]["eps"], r[1]["eps"] = r[1]["eps"], r[0]["eps"]

    def region_change(r, pr):
        r[3]["n_regions"] += 1

    tests = []
    for name, fn in [
        ("reorder: swap the first two seeds' control rows", reorder),
        ("score change: +0.01 to one JS distance", score_change),
        ("score change kept self-consistent with its divergence", score_change_consistent),
        ("membership change: drop seed 24", membership_drop),
        ("membership change: seed 24 relabelled 25 in rows and progress", membership_swap),
        ("label flip: swap eps labels of seed 1", label_flip),
        ("region count change: +1 on one row", region_change),
    ]:
        rejected, why = corrupted(fn)
        tests.append({"name": name, "rejected": rejected, "detail": why})

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {rel: sha(rel) for rel in (RAW, PROGRESS, ANALYSIS, FREEZE)},
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["mean_paired_diff"], **rec},
        "scope": "recomputes from per-seed.jsonl; does not re-run ROMC (PROTOCOL.md, Validation scope)",
    }
    with open(os.path.join(PKG, OUT), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "unrejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
