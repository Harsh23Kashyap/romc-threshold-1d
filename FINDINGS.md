# Findings

Paper: Gkolemis, Gutmann, Pesonen, "An Extendable Python Implementation of Robust Optimisation Monte Carlo", arXiv 2309.10612v1. Code: ELFI 0.8.8 at commit 065c0e49402902e2a46ed617e0844c0a8744c785. Scope: the 1D example with a tractable posterior, n1 = 500.

## Primary result

Lowering the ROMC threshold from the paper's eps = 0.75 to eps = 0.25 moved the ROMC posterior further from the exact posterior, not closer. The mean paired difference in Jensen-Shannon distance, JS(eps 0.25) minus JS(eps 0.75), was +0.0562 over 24 of 24 seeds, with a 95% interval of [0.0537, 0.0587]. 0 of 24 seeds improved. Under the registered protocol this is the verdict "reversed". The hypothesis needed a mean below -0.005 with the interval below zero, so it is not supported. Label: actual local execution, checked by a separately implemented local validation (33 of 33 checks). The clean rerun did not match (see below).

## Control beside it

At the paper's setting, eps = 0.75, the mean JS distance to the exact posterior was 0.0301 over 24 seeds. At eps = 0.25 it was 0.0863 over the same 24 seeds. For reference, the analytic ABC posterior that ROMC targets is at JS distance 0.0358 from the exact posterior at eps 0.75 and 0.0128 at eps 0.25. Lowering eps brings the target closer to the truth, but the ROMC estimate moved the other way. The clean rerun did not match.

## Mechanism check

For each threshold we counted the seeds where the ROMC posterior was closer to the analytic ABC target than to the exact posterior. The count was 0 of 24 at eps 0.75 and 0 of 24 at eps 0.25. If ROMC tracked its stated target, the protocol expected at least 18 of 24 at both thresholds. The mean number of kept regions fell from 403.3 at eps 0.75 to 345.6 at eps 0.25. We have not traced why the estimate moves away from both the truth and its ABC target at the lower threshold. The clean rerun did not match.

## Baseline

Our run at the paper's settings (n1 seed 21) fell within tolerance on 8 of 9 reported items: 19300 samples (386 regions), JS distance 0.0276 against 0.035 reported, and an ESS ratio of 0.839. The one item outside tolerance is the normalised posterior at 0: 0.3345 here against 0.289 reported. The unnormalised value, 59.2 against 58.8, agrees, so the difference sits in the normalisation step and not in the regions. We read this as a difference in setup (library versions, optimiser output) that we have not traced, not as an error in the paper.

## What failed

- The clean rerun did not match. In a fresh environment from the same lockfile, all 48 of 48 fits exited 0 and region counts matched exactly in 48 of 48 rows. But JS fields fell outside the registered 1e-6 rule in 124 of 144 field checks, with a largest absolute difference of 0.000318. The normalised posterior at 0 differed in 29 of 48 rows while the unnormalised value matched in 48 of 48. On the rerun rows the primary endpoint is 0.05616 against 0.05618 in the first run, and 0 of 24 seeds improved in both runs, so the verdict is the same. The rerun was not retried.
- During development, a second estimate_regions call on one fit kept the regions from the first threshold. The design was changed before the seal to one fresh fit per seed and threshold. The development rows at eps 0.25 are invalid and recorded as such.

## Limits

- One example (1D), one sample size (n1 = 500), two thresholds, 24 seeds, ELFI defaults otherwise.
- JS distances are computed on the 50-point grid that compute_divergence uses, not on posterior samples.
- The rerun non-match points at run-to-run variation inside ELFI's normalisation. The source is not traced.
- Novelty was not searched at this depth.

## Unrun

- MA2 Table 1, because its settings are not stated in the paper.
- Tracing the normalised posterior discrepancy at 0 (0.3345 against 0.289).
- Tracing why ROMC moves away from its ABC target at eps 0.25.
