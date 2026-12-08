# BASELINE_FIDELITY

Written 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

Section 3 of arXiv 2309.10612v1 (the code listings for the training, inference and evaluation parts of the 1D example), with Figure 3 for the posterior shape. Settings: prior U(-2.5, 2.5), one observation y0 = 0, n1 = 500 optimisation problems with seed 21, gradient-based optimiser, threshold eps = 0.75, n2 = 50 samples per region with seed 21. Printed results:

- number of samples: 19300 (so 386 of 500 regions kept)
- posterior mean -0.012, 2.5% quantile -1.985, 97.5% quantile 1.987
- E[theta^2] = 1.120 (printed as "Expected variance")
- unnormalised posterior at 0: 58.800; normalised posterior at 0: 0.289
- "Jensen-Shannon divergence": 0.035
- ESS 16196.214 of 19300 samples

The authors release no output files, logs or checkpoints for this example, so the baseline is a fresh run of the smallest setting that carries the claim, not a replay.

## Ours

- ELFI 0.8.8 from PyPI (the paper used 0.8.6), Python 3.12.13 (paper: 3.9), macOS arm64 (paper: Ubuntu 20.04), SciPy 1.12.0, NumPy 1.26.4, GPy 1.13.2.
- API drift handled: `estimate_regions(eps_filter=0.75)` in place of `eps=`; no histogram or plot calls.
- The ground-truth posterior is not printed in the paper. We write it from the stated model: likelihood N(0; f(theta), 1) with f(theta) = theta^4 for |theta| <= 0.5 and |theta| - c otherwise (c = 0.5 - 0.5^4), times the uniform prior, normalised by a Riemann sum on 100001 points over [-2.5, 2.5].
- `ROMC.sample` does not pass its seed on (romc.py line 1081 at commit 065c0e4), so the sample-based numbers (mean, quantiles, E[theta^2], ESS) change from run to run. The region-based numbers (sample count, posterior values, JS value) depend only on the n1 seed and the optimiser.
- We also record the squared JS value (the Jensen-Shannon divergence, since SciPy returns the distance) and the JS distance between the uniform prior and the truth as a reference point for the ordering.

## Tolerance

Stated before running:

- sample count: within 5% of 19300 (18335 to 20265), since optimiser output can shift across SciPy versions.
- JS value from `compute_divergence`: 0.025 to 0.045.
- normalised posterior at 0: 0.289 plus or minus 0.02; unnormalised posterior at 0: 58.8 plus or minus 5%.
- posterior mean: within 0.05 of -0.012; E[theta^2]: within 0.05 of 1.120; quantiles within 0.05 of the reported values; ESS over sample count within 0.05 of 0.839 (16196.214 / 19300).
- ordering: the ROMC JS distance to the truth must be below the prior's JS distance to the truth.

Any item outside its band is reported as a discrepancy, not tuned away.

## Verdict

Run 2026-12-05, label actual local execution, one run, exit 0 in 67.2 s (results/baseline/baseline-1d.json, receipt results/baseline/receipt-baseline-1d.json.gz).

| item | reported | ours | in tolerance |
|---|---|---|---|
| sample count | 19300 | 19300 (386 regions) | yes |
| JS value from compute_divergence | 0.035 | 0.0276 | yes |
| unnormalised posterior at 0 | 58.800 | 59.2 | yes |
| normalised posterior at 0 | 0.289 | 0.3345 | no |
| posterior mean | -0.012 | -0.0087 | yes |
| E[theta^2] | 1.120 | 1.113 | yes |
| 2.5% and 97.5% quantiles | -1.985, 1.987 | -1.996, 1.982 | yes |
| ESS over sample count | 0.839 | 0.839 (16193.4 of 19300) | yes |
| ordering: ROMC JS below prior JS | implied | 0.0276 below 0.1944 | yes |

Within tolerance on 8 of 9 items. Discrepancy: the normalised posterior at 0 is 0.3345 against 0.289, while the unnormalised value matches within 0.7%, so the difference sits in the partition-function estimate, not in the regions. Not traced at quick depth; reported, not tuned. The exact posterior at 0 from src/romc1d.py is 0.3046, and the analytic ABC posterior at eps = 0.75 gives 0.2845 at 0 and a JS distance of 0.0358 to the exact posterior. Those two analytic numbers are close to the paper's 0.289 and 0.035, which is a lead for later checking, not a finding.

The JS value is the Jensen-Shannon distance: 0.0276 is exactly what `compute_divergence` returned, and its square, the divergence, is 0.00076.

Decision: the baseline reproduces the paper's ordering and the region count exactly, so the extension proceeds on this pipeline.
