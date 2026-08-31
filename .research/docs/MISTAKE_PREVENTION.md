# Mistake-prevention records

Each rule must contain:

- **Trigger** — the observable condition that activates the rule.
- **Required preflight check** — a concrete check performed before action.
- **Prohibited action** — the exact unsafe or invalid behavior.
- **Corrected action** — what to do instead.

If a failure class recurs, add a mechanical regression fixture or hard stop.
Recording a rule is governance, not mathematical progress.

## Public distribution boundary

- **Trigger:** Creating or staging a public child from the private template.
- **Required preflight check:** Compare the copied tree and actual Git index
  against `distribution.json`'s allowlist and denylist.
- **Prohibited action:** Never inherit the private parent history or rely on
  `.gitignore` to hide a file already tracked.
- **Corrected action:** Create a fresh repository from `public/`, inject private
  files as ignored local files, and refuse commit/push on any denylist hit.

## Quantified numerical experiments

- **Trigger:** Testing a theorem with a universal, existentially chosen, or
  hypothetical parameter.
- **Required preflight check:** Put the theorem quantifier signature and the
  exact evaluator domain side by side.
- **Prohibited action:** Do not substitute one fixed candidate for an arbitrary
  parameter or omit admitted families without a proved tail bound.
- **Corrected action:** Search for a uniform witness rule or verify only a
  theorem-proved finite remainder; label the result evidence until formalized.
