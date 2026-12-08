# Claims

Every sentence and number for the site or the email. Evidence paths are package-relative.

## C1
- Text: Lowering the ROMC threshold from eps = 0.75 to eps = 0.25 moved the ROMC posterior further from the exact posterior: mean paired JS distance difference +0.0562, 95% interval [0.0537, 0.0587], 24 seeds, 0 of 24 improved. The clean rerun did not match.
- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary, results/extension-validation.json, results/rerun-disposition.json
- Display values: 0.75, 0.25, +0.0562, 95%, 0.0537, 0.0587, 24, 0, 24

## C2
- Text: At eps = 0.75 the mean JS distance to the exact posterior was 0.0301; at eps = 0.25 it was 0.0863, over the same 24 seeds. The clean rerun did not match.
- Label: actual local execution
- Evidence: results/extension/analysis.json#/control_eps_0.75_mean_js, results/extension/analysis.json#/treatment_eps_0.25_mean_js, results/rerun-disposition.json
- Display values: 0.75, 0.0301, 0.25, 0.0863, 24

## C3
- Text: The analytic ABC target is at JS distance 0.0358 from the exact posterior at eps 0.75 and 0.0128 at eps 0.25.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json, PROTOCOL.md
- Display values: 0.0358, 0.75, 0.0128, 0.25

## C4
- Text: The ROMC posterior was closer to its analytic ABC target than to the exact posterior in 0 of 24 seeds at eps 0.75 and 0 of 24 at eps 0.25; the protocol expected at least 18 of 24. The clean rerun did not match.
- Label: actual local execution
- Evidence: results/extension/analysis.json#/mechanism_seeds_closer_to_abc_target, results/rerun-disposition.json
- Display values: 0, 24, 0.75, 0, 24, 0.25, 18, 24

## C5
- Text: Mean kept regions fell from 403.3 at eps 0.75 to 345.6 at eps 0.25; region counts matched exactly in 48 of 48 rerun rows.
- Label: clean rerun
- Evidence: results/extension/analysis.json#/mean_regions, results/rerun.json
- Display values: 403.3, 0.75, 345.6, 0.25, 48, 48

## C6
- Text: At the paper's settings our baseline was within tolerance on 8 of 9 items: 19300 samples, JS distance 0.0276 against 0.035 reported, ESS ratio 0.839.
- Label: actual local execution
- Evidence: results/baseline/baseline-1d.json, BASELINE_FIDELITY.md
- Display values: 8, 9, 19300, 0.0276, 0.035, 0.839

## C7
- Text: The normalised posterior at 0 was 0.3345 against 0.289 reported, while the unnormalised value agreed (59.2 against 58.8), a difference in setup we have not traced.
- Label: actual local execution
- Evidence: results/baseline/baseline-1d.json#/region/post_at_0, BASELINE_FIDELITY.md
- Display values: 0, 0.3345, 0.289, 59.2, 58.8

## C8
- Text: The clean rerun did not match: JS fields outside the 1e-6 rule in 124 of 144 checks, largest difference 0.000318; the primary endpoint was 0.05616 against 0.05618 and the verdict was the same.
- Label: clean rerun
- Evidence: results/rerun.json, results/rerun-disposition.json
- Display values: 1e-6, 124, 144, 0.000318, 0.05616, 0.05618

## C9
- Text: MA2 Table 1 is unrun because its settings are not stated in the paper.
- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 2, 1
