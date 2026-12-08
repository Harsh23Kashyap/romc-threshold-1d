# scripts

- `baseline.py`: the paper's 1D example at eps = 0.75 (writes `results/baseline/`).
- `dev_slice.py`: development seeds 9001 to 9003 only, not the evaluation cohort.
- `run_extension.py`: the sealed run, 24 seeds by 2 thresholds (writes `results/extension/`).
- `analyze.py`: primary endpoint, interval and verdict from `per-seed.jsonl`.
- `rerun_clean.py`: the clean rerun into `results/rerun/`.

`run_extension.py` and `analyze.py` are sealed in `results/freeze.json`; do not edit them.
