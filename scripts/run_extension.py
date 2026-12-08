"""Sealed extension run: JS distance to the exact posterior at eps 0.75 and 0.25, paired by n1 seed."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import romc1d  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = list(range(1, 25))
EPS_LEVELS = (0.75, 0.25)
N1 = 500
OUT_DIR = os.path.join(PKG, "results", "extension")


def run(out_dir=OUT_DIR, seeds=EVAL_SEEDS, pkg=PKG):
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit(f"seal broken: {changed}")
    raw = os.path.join(out_dir, "per-seed.jsonl")
    with integrity.open_new(raw) as f:
        for seed in seeds:
            for eps in EPS_LEVELS:
                # a fresh fit per threshold: re-running estimate_regions on one fit keeps the earlier regions
                romc = romc1d.fit_romc(n1=N1, seed=seed, eps=eps)
                rec = {"seed": seed, "eps": eps, "n1": N1, **romc1d.region_metrics(romc, eps)}
                f.write(json.dumps(rec) + "\n")
                f.flush()
                integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"seed": seed, "eps": eps, "done": True})
    return raw


if __name__ == "__main__":
    print(run())
