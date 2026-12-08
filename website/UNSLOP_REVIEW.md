# Unslop review

Signs list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screens reviewed as images after the first full QA run: desktop home, tablet at 200% text, phone at 250% text (3 of 3 allowed).

## Audit of the first build

- Surfaces and color: no gradients, glows, blobs or glass. One accent (teal pen) on the selected seed, the headline figure and the export button; amber only on the ABC target rung and the matching dashed rule. Nothing to fix.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, figures in Menlo with tabular numerals. Found: the "Estimate is closer to" value was set in Menlo although it is words, which read as a code value. Fixed: that value now uses the text face.
- Icons: none used. Nothing to fix.
- Spacing: 4px grid, one panel padding (20), one radius (6). Nothing to fix.
- Copy: no greeting, no exclamation marks, no hype words; every change has its reference (eps 0.75 against eps 0.25). Nothing to fix.
- Components and chart: one chart, grey rungs with one highlighted series. Found: the "seed N" chart label overlapped the y-axis caption at the top of the chart on all three screens. Fixed: the seed name now sits beside its eps 0.75 value on the left of the selected rung.
- Landing and hero: a single question as the headline, one action link. Nothing to fix.
- Motion: only user-started, finite playback; hidden under reduced motion. Nothing to fix.
- Template look: the ramp is tinted green-black toward the plotter-at-night direction rather than a plain grey. Nothing to fix.

## Enlarged text

At 200% (tablet) and 250% (phone) the split stacks to one column, the control row wraps, and the label/value lists stack. Both screenshots read cleanly with no clipped or squeezed text; QA's overflow and narrow-column checks passed at both sizes.

## Result

2 signs found, 2 fixed, 0 left. QA rerun after the fixes: see qa/qa-report.json.
