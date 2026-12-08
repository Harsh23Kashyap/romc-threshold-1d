"""Compare the clean rerun (results/rerun/) with the first run (results/extension/) by the PROTOCOL.md rerun rule.

Rule: every per-seed JS value within 1e-6 absolute, every region count exact, timings excluded.
Imports no package module. Writes results/rerun.json once and refuses to overwrite it.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = os.path.join(PKG, "results", "extension", "per-seed.jsonl")
RERUN = os.path.join(PKG, "results", "rerun", "per-seed.jsonl")
OUT = os.path.join(PKG, "results", "rerun.json")

KEYS = ("seed", "eps", "n1")
EXACT = ("n_regions",)
JS_FIELDS = ("js_distance_truth", "js_divergence_truth", "js_distance_abc_eps")
EXTRA = ("post_at_0", "unnorm_post_at_0")
TOL = 1e-6
COMMAND = (
    "cd ../../toolkit && python3 -m prt heavy -- "
    "/usr/bin/env -i HOME=/tmp/s244rerun PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
    "XDG_CACHE_HOME=/tmp/s244rerun/cache MPLCONFIGDIR=/tmp/s244rerun/mpl "
    "environment/.venv/bin/python -B scripts/rerun_clean.py"
)


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; the first rerun record is never edited")
    first, rerun = load(FIRST), load(RERUN)
    diffs, extra_diffs = [], []
    if len(first) != len(rerun):
        diffs.append({"field": "row_count", "first": len(first), "rerun": len(rerun)})
    for i, (a, b) in enumerate(zip(first, rerun)):
        for k in KEYS + EXACT:
            if a.get(k) != b.get(k):
                diffs.append({"row": i, "field": k, "first": a.get(k), "rerun": b.get(k)})
        for k in JS_FIELDS:
            if "error" in a or "error" in b or abs(a[k] - b[k]) > TOL:
                diffs.append({"row": i, "field": k, "first": a.get(k), "rerun": b.get(k)})
        for k in EXTRA:
            if abs(a[k] - b[k]) > TOL:
                extra_diffs.append({"row": i, "field": k, "first": a[k], "rerun": b[k]})
    max_abs = max((abs(a[k] - b[k]) for a, b in zip(first, rerun) for k in JS_FIELDS), default=None)
    rec = {
        "label": "clean rerun",
        "environment": "same locked venv from environment/uv.lock (no new build), env -i, PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONNOUSERSITE=1, fresh HOME, XDG_CACHE_HOME and MPLCONFIGDIR under /tmp/s244rerun",
        "commands": [COMMAND, "python3 validate/compare_rerun.py"],
        "compared": [f"per-seed.jsonl[*].{k}" for k in KEYS + EXACT + JS_FIELDS],
        "excluded_fields": ["timings"],
        "tolerances": {**{k: "exact" for k in KEYS + EXACT}, **{k: TOL for k in JS_FIELDS}},
        "rows": {"first": len(first), "rerun": len(rerun)},
        "max_abs_js_difference": max_abs,
        "also_checked_not_in_protocol_rule": {"fields": list(EXTRA), "tolerance": TOL, "differences": extra_diffs},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "rows": rec["rows"], "max_abs_js_difference": max_abs, "n_differences": len(diffs)}))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
