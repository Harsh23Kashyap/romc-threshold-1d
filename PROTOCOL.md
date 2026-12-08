# PROTOCOL

## Status at registration

UNRUN; locally frozen. Registered 2026-12-05 before any evaluation seed was run. Seen before the seal: the baseline at n1 seed 21 and the development seeds 9001 to 9003 (results/exposure-ledger.md). The development slice found that calling `estimate_regions` a second time on one fit keeps the regions built at the first threshold (romc.py at commit 065c0e4 collects every problem whose `state["region"]` is set and never clears it), so the design was changed before the seal to one fresh fit per seed and threshold.

## Question

On the 1D example of arXiv 2309.10612v1, does lowering the ROMC threshold from the paper's eps = 0.75 to eps = 0.25 bring the ROMC posterior closer to the exact posterior at the paper's n1 = 500?

## Hypothesis

The ABC posterior that ROMC targets at threshold eps approaches the exact posterior as eps shrinks (analytic JS distance 0.0358 at eps 0.75 and 0.0128 at 0.25 on the evaluation grid). So the ROMC JS distance to the exact posterior is lower at eps 0.25 than at eps 0.75, paired by seed, unless the smaller number of kept regions at eps 0.25 adds more Monte Carlo error than the bias it removes.

## Data

No data files. The simulator, prior U(-2.5, 2.5) and observation y0 = 0 are from Section 3 of the paper, coded in src/romc1d.py. The exact posterior is N(0; f(theta), 1) times the prior; the ABC target at eps is Phi(sqrt(eps) - f(theta)) - Phi(-sqrt(eps) - f(theta)) times the prior. Both are normalised with a Riemann sum on 100001 points.

## Evaluation cohort

The n1 seeds 1 to 24 passed to `solve_problems`, fixed now. Development seeds 21 and 9001 to 9003 are excluded. The size comes from the discriminating-power check below.

## Methods

For each seed and each eps in (0.75, 0.25): a fresh `elfi.ROMC` fit with n1 = 500, gradient optimiser, `estimate_regions(eps_filter=eps)` with ELFI defaults otherwise (ELFI 0.8.8 from environment/uv.lock). We evaluate `eval_posterior` on the 50-point grid that `compute_divergence` uses (step 0.1 over [-2.5, 2.5]) and take the SciPy Jensen-Shannon distance to the exact posterior and to the analytic ABC target at the same eps. No sampling step is used, so the unforwarded seed in `ROMC.sample` does not affect any endpoint. Runner: scripts/run_extension.py (checks the seal, refuses to overwrite). Analysis: scripts/analyze.py.

## Control

eps = 0.75, the paper's setting, fitted on the same seeds with the same n1 and optimiser. It sees exactly the same simulator calls per seed, so the comparison is paired.

## Primary endpoint

Mean over the 24 seeds of the paired difference JS(eps 0.25) minus JS(eps 0.75), JS meaning the Jensen-Shannon distance to the exact posterior on the 50-point grid. Numerical target for "supported": mean below -0.005 with the 95% interval below zero.

## Analysis plan

- Independent unit: the n1 seed. No clustering; each seed is a separate set of 500 simulator seeds.
- Method: paired t interval at 95% on the 24 differences.
- Discriminating-power check (development slice, results/dev/power-check.json): JS at eps 0.75 on the 4 development seeds was 0.0276, 0.0220, 0.0163 and 0.0341 (mean 0.0250, SD 0.0076). Taking the paired-difference SD as at most sqrt(2) times that, 0.0108, the interval half-width is 0.0050 at 20 seeds and 0.0046 at 24 seeds, so 24 is the smallest cohort that clears the 0.005 precision floor. The paper's ordering (ROMC closer to the truth than the prior) is resolved at any cohort size: the gap is 0.169 against a seed SD of 0.0076.
- Minimum detectable effect: 0.005 in JS distance, set by the half-width above.
- Discordant-pair floor: "supported" also needs at least 18 of 24 seeds to improve and "reversed" at least 18 of 24 to worsen (ceil(0.75 n); 18 of 24 is the smallest count with a two-sided sign test p below 0.05). Otherwise the verdict is inconclusive.
- Equivalence margin for a tie: plus or minus 0.005.
- Verdicts: supported (mean below -0.005, interval below zero); reversed (interval above zero); tie (interval inside plus or minus 0.005); otherwise inconclusive.
- Mechanism check: for each eps, the count of seeds whose ROMC posterior is closer to the analytic ABC target than to the exact posterior. If ROMC follows its stated target, the count is at least 18 of 24 at both thresholds; on the baseline seed it was the reverse (0.0616 to the target against 0.0276 to the truth), and we report the counts as found.

## Secondary measures

Number of kept regions per eps, normalised and unnormalised posterior at 0, the JS divergence (the square of the distance), and wall time per fit.

## Costs

48 fits at about 60 s each, about 48 minutes of one CPU core, run through `prt heavy`. No network, no GPU, no paid service.

## Rerun tolerance

A clean rerun of the same seeds in a fresh venv from uv.lock must match every per-seed JS value to within 1e-6 absolute and every region count exactly. Timings are excluded.

## Failure handling

A fit that raises is recorded in per-seed.jsonl with its error and kept; the seed counts as missing and the analysis runs on the seeds with both thresholds. If more than 2 of 24 seeds are missing, the verdict is inconclusive. Any fix is an AMENDMENT-1.md with a new run directory; the first output is never edited.

## Validation scope

The validator recomputes the paired differences, interval and verdict from per-seed.jsonl and recomputes the exact and ABC densities independently of src/romc1d.py. It does not re-run ROMC. Only the 1D example is in scope; MA2 is out of scope because its settings are not stated in the paper.

## Unrun

- The sealed extension run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The analysis: `environment/.venv/bin/python scripts/analyze.py results/extension/per-seed.jsonl`
- The validator, the clean rerun, MA2 Table 1, and tracing the normalised-posterior discrepancy at 0 (0.3345 here against 0.289 reported).
