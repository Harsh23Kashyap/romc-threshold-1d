# SOURCES

All accessed 2026-12-05.

- Paper: Gkolemis, Gutmann, Pesonen. "An Extendable Python Implementation of Robust Optimisation Monte Carlo." arXiv 2309.10612v1, https://arxiv.org/abs/2309.10612. PDF sha256 877cf8e6cb979622cb5a063f8651e8acd4989f56008e9e9e556142cfcc2f0edb (25 pages). LaTeX source bundle from https://arxiv.org/e-print/2309.10612 used for exact equations, code snippets, Table 1 and the figure PDFs. License: arXiv default distribution license; kept in private/paper only.
- Code: ELFI, https://github.com/elfi-dev/elfi, commit 065c0e49402902e2a46ed617e0844c0a8744c785 (heads of `dev` and `master` on the access date), BSD 3-clause. Shallow clone kept in the shared cache. Used for the ROMC code path (`elfi/methods/inference/romc.py`) and the MA2 model (`elfi/examples/ma2.py`).
- Package index: https://pypi.org/project/elfi/ (version 0.8.8, pure-Python wheel) and https://pypi.org/project/GPy/ (1.15.0, macOS arm64 wheels for CPython 3.11 to 3.14). Used for the install feasibility check.
- Candidate 2 metadata: arXiv 2305.00869, https://arxiv.org/abs/2305.00869, author list only.
- Background cited by the paper, not read here: Ikonomov and Gutmann 2019 (ROMC method and the 1D example); Meeds and Welling 2015 (OMC); Marin et al. 2012 (MA2 prior).
