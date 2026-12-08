# IDEAS

## Candidates

1. Threshold sweep with seeds: measure the JS distance to the exact posterior at eps = 0.75 (paper) and eps = 0.25 over independent n1 seeds, paired by seed, and compare with the analytic ABC bias at each eps.
2. Seed spread of the printed sample statistics: rerun `sample` many times on one fit and report the spread of the mean and ESS, which the unforwarded seed makes non-repeatable.
3. Grid sensitivity of the evaluation: the JS value is taken on 50 grid points with step 0.1; recompute on finer grids to see how much of the number is grid error.
4. n1 sweep: JS distance at n1 = 100, 500, 2000 at the paper's eps, to separate Monte Carlo error from threshold bias.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Ikonomov and Gutmann (2019), "Robust Optimisation Monte Carlo", AISTATS, which introduces the method and the same 1D model.

## Chosen hypothesis

Candidate 1. Mechanism: with the squared Euclidean distance, ROMC at threshold eps approximates the ABC posterior whose likelihood is the probability that |f(theta) + u| is at most sqrt(eps). That ABC posterior moves toward the exact posterior as eps shrinks: its analytic JS distance to the exact posterior on the evaluation grid is 0.0358 at eps = 0.75 and 0.0128 at eps = 0.25. Smaller eps also keeps fewer regions, which raises Monte Carlo error at fixed n1 = 500.

Hypothesis: at n1 = 500, lowering eps from 0.75 to 0.25 lowers the JS distance between the ROMC posterior and the exact posterior, paired by seed.

Outcomes that can be told apart:
- supported: the mean paired difference (eps 0.25 minus eps 0.75) is below -0.005 with its 95% interval below zero;
- reversed: the interval lies above zero (fewer regions cost more than the bias saves);
- tie: the interval lies inside plus or minus 0.005;
- inconclusive: none of the above.

The mechanism check compares the ROMC posterior with the analytic ABC posterior at the same eps. If ROMC follows the ABC target, its JS distance to that target is smaller than its JS distance to the exact posterior. The baseline run (seed 21, eps = 0.75) showed the opposite: 0.0616 to the ABC target against 0.0276 to the exact posterior. The sealed run tests whether this holds across seeds.
