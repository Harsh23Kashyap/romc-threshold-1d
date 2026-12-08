"""Baseline: the paper's 1D example at its own settings (n1 = 500, seed 21, eps = 0.75, n2 = 50)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import romc1d  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline", "baseline-1d.json")


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    t0 = time.time()
    romc = romc1d.fit_romc(n1=500, seed=21, eps=0.75)
    fit_s = time.time() - t0
    rec = {"settings": {"n1": 500, "seed": 21, "eps_filter": 0.75, "n2": 50}}
    rec["region"] = romc1d.region_metrics(romc, eps=0.75)
    rec["region"]["js_returned_by_compute_divergence"] = float(
        romc.compute_divergence(lambda x: romc1d.true_pdf(x), distance="Jensen-Shannon"))
    x = romc1d.grid_points()
    prior = np.full_like(x, 1.0 / (romc1d.RIGHT - romc1d.LEFT))
    rec["region"]["js_distance_prior_vs_truth"] = romc1d.js_distance(prior, romc1d.true_pdf(x))

    romc.sample(n2=50, seed=21)
    w = romc.result.weights
    s = np.squeeze(romc.result.samples_array)
    order = np.argsort(s)
    cw = np.cumsum(w[order]) / np.sum(w)
    rec["samples"] = {
        "n_samples": int(len(w)),
        "mean": float(romc.compute_expectation(lambda t: np.squeeze(t))),
        "e_theta_sq": float(romc.compute_expectation(lambda t: np.squeeze(t) ** 2)),
        "q025": float(s[order][np.searchsorted(cw, 0.025)]),
        "q975": float(s[order][np.searchsorted(cw, 0.975)]),
        "ess": float(romc.compute_ess()),
        "note": "ROMC.sample does not forward its seed, so these values are not reproducible run to run",
    }
    rec["seconds_fit"] = round(fit_s, 2)
    rec["seconds_total"] = round(time.time() - t0, 2)
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
