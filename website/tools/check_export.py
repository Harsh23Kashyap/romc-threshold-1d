"""Check an exported seed evidence card against the site data and the sealed results file. Exit 0 only if every field ties back."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main(path):
    card = json.load(open(path))
    data = json.load(open(os.path.join(PKG, "website", "public", "data.json")))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("site data does not match its own sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the site data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    sealed = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "per-seed.jsonl")) if line.strip()]
    seed = card.get("seed")
    want = {r["eps"]: r for r in sealed if r["seed"] == seed}
    rows = card.get("rows", [])
    if len(rows) != 2 or {r.get("eps") for r in rows} != {0.75, 0.25}:
        problems.append("expected one row at eps 0.75 and one at eps 0.25")
    for r in rows:
        src = want.get(r.get("eps"))
        if not src or r.get("seed") != seed:
            problems.append(f"row eps {r.get('eps')} is not in the sealed results for seed {seed}")
            continue
        for k, v in r.items():
            if src.get(k) != v:
                problems.append(f"seed {seed} eps {r['eps']}: {k} differs from the sealed results")
    if not problems:
        diff = want[0.25]["js_distance_truth"] - want[0.75]["js_distance_truth"]
        if abs(card.get("paired_difference_js_distance_truth", float("nan")) - diff) > 1e-12:
            problems.append("paired difference does not recompute")
    c3 = next(c for c in data["claims"] if c["id"] == "C3")["display_values"]
    if card.get("abc_target_js_distance") != {"0.75": float(c3[0]), "0.25": float(c3[2])}:
        problems.append("ABC target values differ from claim C3")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else f"PASS (seed {seed})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
