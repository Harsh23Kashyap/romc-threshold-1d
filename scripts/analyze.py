"""Primary analysis from the raw per-seed file, as fixed in PROTOCOL.md."""
import json
import math
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARGIN = 0.005


def analyse(raw_path):
    rows = [json.loads(line) for line in open(raw_path)]
    by = {}
    for r in rows:
        by.setdefault(r["seed"], {})[r["eps"]] = r
    seeds = sorted(s for s, v in by.items() if 0.75 in v and 0.25 in v)
    d = np.array([by[s][0.25]["js_distance_truth"] - by[s][0.75]["js_distance_truth"] for s in seeds])
    n = len(d)
    mean = float(d.mean())
    half = float(stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / math.sqrt(n)) if n > 1 else float("inf")
    lo, hi = mean - half, mean + half
    floor = math.ceil(0.75 * n)
    if hi < 0 and mean < -MARGIN and int((d < 0).sum()) >= floor:
        verdict = "supported"
    elif lo > 0 and int((d > 0).sum()) >= floor:
        verdict = "reversed"
    elif lo > -MARGIN and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    mech = {
        eps: int(sum(by[s][eps]["js_distance_abc_eps"] < by[s][eps]["js_distance_truth"] for s in seeds))
        for eps in (0.75, 0.25)
    }
    return {
        "n_seeds": n,
        "primary": {"mean_paired_diff": mean, "ci95": [lo, hi], "verdict": verdict, "margin": MARGIN},
        "control_eps_0.75_mean_js": float(np.mean([by[s][0.75]["js_distance_truth"] for s in seeds])),
        "treatment_eps_0.25_mean_js": float(np.mean([by[s][0.25]["js_distance_truth"] for s in seeds])),
        "seeds_improved": int((d < 0).sum()),
        "mechanism_seeds_closer_to_abc_target": mech,
        "mean_regions": {eps: float(np.mean([by[s][eps]["n_regions"] for s in seeds])) for eps in (0.75, 0.25)},
    }


if __name__ == "__main__":
    raw = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension", "per-seed.jsonl")
    out = os.path.join(os.path.dirname(raw), "analysis.json")
    res = analyse(raw)
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
