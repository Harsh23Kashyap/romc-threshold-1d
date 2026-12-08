# Substance

## What an expert learns

On the paper's 1D example at n1 = 500, lowering the ROMC threshold from 0.75 to 0.25 made the ELFI estimate worse in 24 of 24 seeds (mean JS distance 0.0301 to 0.0863), even though the analytic ABC target it aims at gets closer to the truth (0.0358 to 0.0128), and in 0 of 24 seeds was the estimate closer to that target than to the exact posterior.

## Strongest objection

The comparison grid has 50 points and the regions fall from 403.3 to 345.6 on average, so the reversal could come from how ELFI builds and normalises the region-based posterior at small eps rather than from ROMC itself. The clean rerun also did not match the 1e-6 rule (largest JS difference 0.000318), which points at run-to-run variation in that same normalisation. Neither cause is traced, and only one example and one n1 were run.

## Auditor verdict

Accept. All 9 claims trace to saved results that an independent validator recomputed (33 of 33 checks, 7 of 7 planted corruptions rejected). The result is narrow (one example, one n1, two thresholds) and the cause of the reversal is not traced, which the page and email both say. The clean rerun did not match the 1e-6 rule, but the verdict and region counts held, and every affected claim says so.
