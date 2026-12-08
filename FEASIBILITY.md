# FEASIBILITY

Checked 2026-12-05 on macOS arm64 (Darwin 25.6.0), CPU only.

## Tools and versions

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- elfi 0.8.8, GPy 1.13.2 (wheel GPy-1.13.2-cp312-cp312-macosx_10_9_universal2.whl), numpy 1.26.4, scipy 1.12.0, matplotlib 3.8.4, pytest 8.3.5. 81 packages resolved in total.
- Lockfile: environment/uv.lock, sha256 ad3981d2cbec4ebf307d34c0765dbe56be59a4bd0852eb2ae425c3b58ca3662a.

## Install commands actually used

```
cd environment
uv lock
uv sync --frozen
```

The first lock, without a GPy pin, chose GPy 1.9.9, which has no wheel for CPython 3.12 and failed to compile (missing longintrepr.h). Pinning gpy==1.13.2 and scipy==1.12.0 resolved to wheels only.

## Pinned inputs

- ELFI source read at commit 065c0e49402902e2a46ed617e0844c0a8744c785 (https://github.com/elfi-dev/elfi, BSD 3-clause); the run uses the PyPI wheel elfi 0.8.8 from the lock.
- No datasets: the simulator and both posteriors are defined in src/romc1d.py from Section 3 of arXiv 2309.10612v1.

## Preflight

- Baseline fit at the paper's settings: exit 0, 57.6 s to fit, 67.2 s in total (receipt results/baseline/receipt-baseline-1d.json.gz).
- A sealed run of 20 seeds at two thresholds reuses one `solve_problems` call per seed, so it costs about 20 times 60 s, about 20 minutes, under `prt heavy`.
- Runs are given a minimal environment (PATH, HOME, MPLBACKEND only), so no credentials reach them.
