"""Development slice for the discriminating-power check: dev seeds only, never evaluation seeds."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import romc1d  # noqa: E402

OUT = os.path.join(PKG, "results", "dev", "dev-slice.jsonl")
DEV_SEEDS = [9001, 9002, 9003]


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        for seed in DEV_SEEDS:
            import elfi
            romc = elfi.ROMC(romc1d.build_model(), bounds=[(romc1d.LEFT, romc1d.RIGHT)], parallelize=False)
            romc.solve_problems(n1=500, seed=seed, use_bo=False)
            for eps in (0.75, 0.25):
                romc.estimate_regions(eps_filter=eps)
                rec = {"seed": seed, "eps": eps, **romc1d.region_metrics(romc, eps)}
                f.write(json.dumps(rec) + "\n")
                f.flush()
                print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
