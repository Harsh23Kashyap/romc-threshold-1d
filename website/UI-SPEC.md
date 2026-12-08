# UI spec: ROMC threshold study

## Audience and job

A reader who knows approximate Bayesian computation and wants to know two things in under a minute: does the ELFI implementation of Robust Optimisation Monte Carlo (ROMC) give the paper's 1D result on a fresh machine, and what happens to its posterior when the acceptance threshold is lowered. The job of the page is to show both halves with their denominators and let the reader check one seed end to end.

## Direction

- Product: an independent rerun of the paper's 1D ROMC example and one threshold test, with a seed inspector.
- Character: exact, nocturnal, patient.
- World: a pen plotter tracing optimisation runs on dark paper at night. ROMC solves one deterministic optimisation per nuisance seed and keeps a box around each optimum; the page borrows the plotter's single pen colour and its fine rules.
- Moment: the threshold-rung chart, the only place with colour.
- Signature: threshold rungs. Each seed is a rung from its eps 0.75 distance to its eps 0.25 distance; the analytic ABC target is a dashed amber rung beside them. The same dashed amber rule marks the target in the inspector and the export card.

## Type pairing

Iowan Old Style for headings (weight 400 to 500), Gill Sans for text, Menlo for figures with tabular numerals. All are system faces on macOS with serif, sans-serif and monospace fallbacks, so nothing is downloaded.

## Palette with contrast

One dark ramp tinted toward green-black ink (page #111b1b, panel #182525), text #e6ece9 (14.66 on page), muted #a7b6b1 (8.33), accent pen #1eadad (6.38 as text, 5.74 as a mark on the panel), other seed lines #6f817c (3.84, ui), ABC target amber #d9b46a (8.03, ui), focus ring #f2d48a (12.17). Every pair is declared in palette.json and checked by `prt contrast`. One dark scheme in both colour-scheme settings, because the chart is drawn for it.

## Spacing

4px grid: 8 inside groups, 16 between rows, 32 between sections, page edge 24 (16 on phones). Panels pad 20. One radius, 6px, on panels and controls.

## Layout archetype

Plotter-night split. First screen: the question, what the paper showed and how close our run came, then our threshold result with its control, beside the rung chart with one saved seed already selected. Below: the seed inspector (the one application view), then disclosures for the paper's method, our reproduction, our extension, methods and limits, evidence, and sources and licenses. Under 900px the split stacks.

## Signature visualisation

An SVG slope chart with two columns, eps 0.75 and eps 0.25. Vertical axis: Jensen-Shannon distance to the exact posterior. 24 grey rungs, one per seed, the selected seed in the accent pen, and the analytic ABC target as a dashed amber rung. It is the one measured chart on the page.

## Control states

Seed select (native select, 44px tall), previous and next buttons, a play button that steps through the 24 seeds once, a pause button, and the export button. Focus: 3px amber outline with 2px offset. Disabled: muted text, no outline change. Hover: panel step lighter, no scale.

## Motion

Only user-started playback: 24 steps at 700 ms, stops at the last seed, pauses when the tab is hidden, and the play control is hidden under reduced motion, where every seed is reachable from the select. No load animation.

## Copy tone

Plain, specific, numbers with denominators, sentence case, no exclamation marks. Each claim sits under a heading that names its own setting (the paper's setting eps 0.75, or the lower threshold eps 0.25). The baseline discrepancy at 0 sits in the reproduction section, framed as a difference in setup. No model-generated or scraped text is shown, so there is nothing to redact.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): ruled out glows, gradients, uppercase tracked labels and equal stat cards; one accent used on one series.
2. Edward Tufte's slopegraph form: chose the two-column rung chart over bars, since the result is a paired change per seed.
3. Pen plotter output on dark paper: set the single pen colour and the hairline rules.
4. The paper's own code listings: the inspector lists the same fields the listings print (regions kept, distance to the truth).
