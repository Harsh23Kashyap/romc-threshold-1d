# ROMC threshold study on a 1D example

[Open the interactive study](https://harsh23kashyap.github.io/romc-threshold-1d/)

This package reproduces the 1D example with a tractable posterior from "An Extendable Python Implementation of Robust Optimisation Monte Carlo" (Gkolemis, Gutmann, Pesonen, arXiv 2309.10612v1) using ELFI 0.8.8, then tests one change: lowering the ROMC threshold from eps = 0.75 to eps = 0.25.

## Question

Does a lower threshold bring the ROMC posterior closer to the exact posterior, as it does for the analytic ABC posterior that ROMC targets?

## Finding

No. Across 24 of 24 seeds, the mean paired difference in Jensen-Shannon distance to the exact posterior, JS(eps 0.25) minus JS(eps 0.75), was +0.0562 (95% interval [0.0537, 0.0587]). 0 of 24 seeds improved, so the registered verdict is "reversed" and the hypothesis is not supported.

Control: at the paper's eps = 0.75 the mean JS distance was 0.0301; at eps = 0.25 it was 0.0863, over the same 24 seeds. The analytic ABC target is at 0.0358 from the exact posterior at eps 0.75 and 0.0128 at eps 0.25. The ROMC estimate was closer to that target than to the exact posterior in 0 of 24 seeds at each threshold.

The clean rerun did not match the registered 1e-6 rule: JS fields differed in 124 of 144 checks, by at most 0.000318. Region counts matched in 48 of 48 rows and the verdict was the same (primary endpoint 0.05616 against 0.05618).

## What was reproduced, extended and measured

- Reproduced: the paper's 1D example at n1 = 500, eps = 0.75, n2 = 50. 8 of 9 reported items fell within tolerance (19300 samples, JS distance 0.0276 against 0.035 reported, ESS ratio 0.839). The normalised posterior at 0 was 0.3345 against 0.289 reported, while the unnormalised value agreed (59.2 against 58.8). This is a difference in setup we have not traced.
- Extended: a sealed protocol (PROTOCOL.md) with 24 evaluation seeds and two thresholds, one fresh fit per seed and threshold, 48 fits in total.
- Measured: JS distance to the exact posterior and to the analytic ABC target, and the number of kept regions.
- The website shows the result, the control and one chart of the 24 seeds, with a seed inspector and a JSON export.

## Install and run

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest tests -q
```

The validators refuse to overwrite their first records (`results/extension-validation.json`, `results/rerun.json`). To rerun one, copy the package, delete that record in the copy, and run it there:

```
environment/.venv/bin/python validate/validate_extension.py
environment/.venv/bin/python validate/compare_rerun.py
```

`compare_rerun.py` exits 1 when the rerun does not match, which is the recorded outcome.

The sealed extension run takes about 24 minutes on one laptop:

```
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python scripts/analyze.py results/extension/per-seed.jsonl
```

The clean rerun is `scripts/rerun_clean.py`, which writes into `results/rerun/`.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

Set `SITE_BASE` to the path the host serves the site under before building.

## Evidence labels

- Primary result, control and mechanism check: actual local execution, checked by a separately implemented local validation (33 of 33 checks). The clean rerun did not match.
- Region counts: clean rerun (48 of 48 rows exact).
- Analytic ABC target distances: separately implemented local validation.
- MA2 Table 1: unrun, because its settings are not stated in the paper.
- Website: locally QA checked; awaiting deployment.

## Limits

- One example (1D), one sample size (n1 = 500), two thresholds, 24 seeds, ELFI defaults otherwise.
- JS distances use the 50-point grid from compute_divergence, not posterior samples.
- Why the estimate moves away from its ABC target at eps 0.25 is not traced; neither is the rerun difference in normalisation.
- Novelty was not searched.

## Licenses and credits

Our code is MIT (LICENSE). ELFI is BSD 3-Clause and installs from PyPI; no ELFI source is copied here. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

## Assistance and affiliation

Written with AI assistance and checked by the author. This is an independent study. It is not affiliated with or endorsed by the paper's authors, the ELFI developers or the University of Edinburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
