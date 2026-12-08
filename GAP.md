# GAP

## Demonstrated

The paper (arXiv 2309.10612v1) presents the ROMC implementation in ELFI and checks it on two simulators. On a 1D model with a tractable posterior (prior U(-2.5, 2.5), one observation y0 = 0, n1 = 500, eps = 0.75, n2 = 50) it prints a Jensen-Shannon value of 0.035 against the exact posterior and an ESS of 16196.214 of 19300 samples. On MA2 (T = 100, two parameters) Table 1 shows ROMC means and standard deviations within about 0.04 of a rejection ABC reference. Each check is one run at one threshold and one seed; no spread across seeds is reported.

## Reproducible here

The 1D example runs on this laptop in about 67 seconds per fit (one measured run, results/baseline/baseline-1d.json). The exact posterior is closed form, and so is the ABC posterior that a threshold eps targets: with the squared distance, the acceptance probability is Phi(sqrt(eps) - f(theta)) - Phi(-sqrt(eps) - f(theta)). MA2 settings (n1, n2, eps, the rejection sample size) are not stated, so Table 1 is not reproducible as specified.

## Weakness

1. The 1D accuracy claim rests on one seed and one threshold. The reader cannot tell how much of the 0.035 comes from the threshold eps (the ABC bias) and how much from finite n1 and the box approximation.
2. `compute_divergence` returns `scipy.spatial.distance.jensenshannon`, which is the Jensen-Shannon distance, while the listing prints it as a divergence. On our baseline run the distance is 0.0276 and the divergence 0.00076.
3. `ROMC.sample` drops its seed (romc.py line 1081 at commit 065c0e4), so the printed mean, quantiles and ESS cannot be repeated exactly.

## Prior work

Ikonomov and Gutmann (2019, AISTATS, "Robust Optimisation Monte Carlo") introduce ROMC and use this 1D model. Whether they report the error as a function of eps and across seeds was not checked at quick depth; the novelty check in IDEAS.md records this as not searched.

## Outcomes

- Useful: a paired, multi-seed estimate of how the JS distance to the exact posterior changes when eps drops from 0.75 to 0.25, with a confidence interval that excludes zero, plus a mechanism check that says whether the change follows the analytic ABC bias.
- Tie: the paired difference lies inside the equivalence margin of plus or minus 0.005 in JS distance.
- Failure: the runs do not finish, or the interval is wider than the margin on both sides (inconclusive).
