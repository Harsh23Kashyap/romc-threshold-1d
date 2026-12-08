# Exposure ledger

Every look at data or outputs before the seal, so the sealed analysis can be judged against what was already seen.

| when | what was run | seeds used | what was seen |
|---|---|---|---|
| 2026-12-05 | scripts/baseline.py (paper settings) | n1 seed 21 | every number in results/baseline/baseline-1d.json, including JS to the ABC target 0.0616 against 0.0276 to the exact posterior at eps 0.75 |
| 2026-12-05 | analytic densities only, no ROMC | none | JS(ABC target, exact) 0.0358 at eps 0.75 and 0.0128 at eps 0.25 |
| 2026-12-05 | first dev-slice launch | none | nothing ran: the log directory did not exist, so the shell redirect failed before the job started |
| 2026-12-05 | second dev-slice launch | none | nothing ran: waited 11 min for a heavy slot under a 900 s timeout, stopped by me and relaunched with a longer timeout |
| 2026-12-05 | scripts/dev_slice.py, third launch, exit 0 | dev n1 seeds 9001, 9002, 9003 | results/dev/dev-slice.jsonl: JS to the exact posterior at eps 0.75 of 0.0220, 0.0163, 0.0341; the eps 0.25 rows are invalid (regions from the 0.75 build carried over, same region counts 402, 407, 389) |
