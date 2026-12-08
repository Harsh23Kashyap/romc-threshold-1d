# validate

Neither script imports a module from this package.

- `validate_extension.py`: recomputes the primary result, counts, verdict and seal hashes from the raw outputs; writes `results/extension-validation.json`.
- `compare_rerun.py`: compares `results/rerun/per-seed.jsonl` with the first run; writes `results/rerun.json`.
