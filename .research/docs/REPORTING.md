# Progress and handoff reporting

Use four categories and keep them separate:

- `proved`: exact Lean declarations and the build/audit that established them;
- `evidence`: numerical or paper calculations, domain, worst case, and limits;
- `bookkeeping`: definitions, refactors, state updates, scripts, and packaging;
- `open`: the exact remaining theorem, inequality, source question, or error.

Every checkpoint records the branch, HEAD, dirty paths, session id, live
obligation, last verified module, proof-graph delta, failed routes, and single
next action. Never imply the final problem is solved unless every completion
requirement in `GOAL.json` is verified.
