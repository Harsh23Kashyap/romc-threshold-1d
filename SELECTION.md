# SELECTION

Quick depth (speed first). Two candidates shortlisted; the first passed the feasibility gate, so the second was not gated. Checked 2026-12-05.

Chosen paper: An Extendable Python Implementation of Robust Optimisation Monte Carlo (arXiv 2309.10612v1).

## Candidate 1: An Extendable Python Implementation of Robust Optimisation Monte Carlo

- Venue and year: arXiv preprint, v1 dated 2023-09-19 (Journal of Statistical Software template; the arXiv comment says it is based on the MSc thesis arXiv:2011.03977). No journal version checked.
- Authors: Vasilis Gkolemis (ATHENA RC), Michael Gutmann (University of Edinburgh), Henri Pesonen (University of Oslo). Gutmann is author 2 of 3, affiliation taken from the arXiv LaTeX source `\author` block, ORCID 0000-0002-5329-9910, which matches his official contact page.
- Open access: https://arxiv.org/abs/2309.10612 (PDF and LaTeX source bundle downloaded).
- Code: ELFI, https://github.com/elfi-dev/elfi at commit 065c0e49402902e2a46ed617e0844c0a8744c785; ROMC lives in `elfi/methods/inference/romc.py` (2115 lines). License: BSD 3-clause (LICENSE file read: "Copyright (c) 2016-2017, ELFI Developers and their Assignees"). On PyPI as `elfi` 0.8.8, a pure-Python wheel.
- Data: none needed. Both experiments use simulators defined in the paper: a 1D toy model with a tractable posterior (Section 3.2, from Ikonomov and Gutmann 2019) and the MA2 time-series model shipped in `elfi/examples/ma2.py`.

### Feasibility gate

- Authorship: pass (verified in the arXiv source and against his ORCID).
- Access: pass (arXiv PDF and source are public).
- Artifact: pass (BSD-3 code on GitHub and PyPI).
- Data: pass (simulated, closed-form ground truth for the 1D example).
- Compute fit: pass, estimated. The 1D example solves n1 = 500 one-dimensional optimisation problems and draws n2 = 50 samples per region; the MA2 example has 2 parameters and T = 100. Both are CPU-only. Estimated well under 15 minutes per run on a laptop; not yet measured. Dependencies are wheels: GPy 1.15.0 publishes macOS arm64 wheels for CPython 3.11 to 3.14, the repository's requirements.txt pins matplotlib below 3.9 (wheel availability for that pin on CPython 3.12 not yet checked). No compile-from-source step expected.
- Scale: pass. The paper's own scale fits; no reduction needed.
- Avoided: the paper's parallel speed-up figure (Figure 7) is a wall-clock timing study and is out of scope.

### Substance scores

- Scientific value: 18 of 30. A software paper; the result is that the implementation matches a known posterior (Jensen-Shannon value 0.035 on the 1D example) and agrees with rejection ABC on MA2 (Table 1).
- Centrality: 15 of 25. Gutmann is the middle author; ROMC itself comes from his group's line of work on optimisation Monte Carlo (Ikonomov and Gutmann 2019).
- Headroom: 16 of 20. Code reading already found checkable points: `compute_divergence` calls `scipy.spatial.distance.jensenshannon`, which returns the Jensen-Shannon distance (square root of the divergence), on a 50-point grid; `ROMC.sample` accepts a seed but passes `seed=None` to the posterior sampler; the paper's snippets use `eps=` and `theta_hist`, while the current API uses `eps_filter` and `distance_hist`.
- Scale invariance: 14 of 15. Runs at the paper's own sizes.
- Application and fit: 9 of 10. Simulation-based inference is a topic named on his opportunities page.
- Total: 72 of 100.

## Candidate 2: Estimating the Density Ratio between Distributions with High Discrepancy using Multinomial Logistic Regression

- Venue and year: Transactions on Machine Learning Research, 2023; arXiv 2305.00869.
- Authors (arXiv listing): Akash Srivastava, Seungwook Han, Kai Xu, Benjamin Rhodes, Michael U. Gutmann (author 5 of 5). Affiliations not checked.
- Code, data and license: not checked.
- Feasibility gate: not run, because candidate 1 passed first, as the quick-depth rule asks.
- Substance scores: not scored.

## Why the winner won

Candidate 1 passed every gate item with pip-installable BSD-3 code, no external data, and a primary experiment (the 1D example with a closed-form posterior) that matches the field hint of a small likelihood-free inference experiment with known ground truth. Candidate 2 was not needed.
