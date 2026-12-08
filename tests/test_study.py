import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import romc1d  # noqa: E402
import run_extension  # noqa: E402


def test_densities_integrate_to_one():
    x = np.linspace(romc1d.LEFT, romc1d.RIGHT, 20001)
    dx = x[1] - x[0]
    assert abs(romc1d.true_pdf(x).sum() * dx - 1) < 1e-3
    assert abs(romc1d.abc_pdf(0.75)(x).sum() * dx - 1) < 1e-3


def test_abc_target_approaches_truth_as_eps_shrinks():
    x = romc1d.grid_points()
    js = [romc1d.js_distance(romc1d.abc_pdf(e)(x), romc1d.true_pdf(x)) for e in (0.75, 0.25, 0.01)]
    assert js[0] > js[1] > js[2]


def test_grid_matches_compute_divergence():
    assert len(romc1d.grid_points(0.1)) == 50


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_extension.run(out_dir=str(tmp_path / "out"), seeds=[], pkg=str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    from prt import integrity
    (tmp_path / "a.txt").write_text("x")
    integrity.seal(str(tmp_path), ["a.txt"])
    out = tmp_path / "out"
    out.mkdir()
    (out / "per-seed.jsonl").write_text("")
    with pytest.raises(FileExistsError):
        run_extension.run(out_dir=str(out), seeds=[], pkg=str(tmp_path))


def _rows(diffs):
    rows = []
    for s, d in enumerate(diffs):
        base = {"n_regions": 10, "js_distance_abc_eps": 0.05}
        rows.append({"seed": s, "eps": 0.75, "js_distance_truth": 0.03, **base})
        rows.append({"seed": s, "eps": 0.25, "js_distance_truth": 0.03 + d, **base})
    return rows


@pytest.mark.parametrize("diffs,verdict", [
    ([-0.02, -0.021, -0.019, -0.02], "supported"),
    ([0.02, 0.021, 0.019, 0.02], "reversed"),
    ([0.0001, -0.0001, 0.0002, -0.0002], "tie"),
    ([0.03, -0.03, 0.02, -0.02], "inconclusive"),
])
def test_analysis_verdicts(tmp_path, diffs, verdict):
    p = tmp_path / "raw.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in _rows(diffs)) + "\n")
    assert analyze.analyse(str(p))["primary"]["verdict"] == verdict


def test_runner_fits_fresh_per_eps(tmp_path, monkeypatch):
    from prt import integrity
    (tmp_path / "a.txt").write_text("x")
    integrity.seal(str(tmp_path), ["a.txt"])
    calls = []
    monkeypatch.setattr(romc1d, "fit_romc", lambda n1, seed, eps: calls.append((seed, eps)) or object())
    monkeypatch.setattr(romc1d, "region_metrics", lambda romc, eps: {"js_distance_truth": 0.0})
    run_extension.run(out_dir=str(tmp_path / "out"), seeds=[1, 2], pkg=str(tmp_path))
    assert calls == [(1, 0.75), (1, 0.25), (2, 0.75), (2, 0.25)]
    assert len((tmp_path / "out" / "per-seed.jsonl").read_text().splitlines()) == 4
