---
name: research-triage
description: "Use to choose an open problem, compare proposed research directions, check novelty, or decide if a technique transfers. Use before committing to a route, not for routine proof repair."
---

# Research Triage

Name the user's success criterion first. Settling a whole problem, improving
a record, finding a useful intermediate result and formalizing a known proof
are distinct objectives. If the user fixed a target, preserve it. Assess
routes to that target without silently changing the question.

For a full solution, apply the [full-proof check](../mathematical-research/SKILL.md#cover-the-whole-claim)
before recommending a route. A method that covers one infinite family
needs a concrete argument for the remaining inputs. If that is missing,
investigate the gap before committing to the family. Respect a request
that explicitly targets only a special case or a reduction.

## Establish the baseline

- Find the original statement, its current status and the strongest primary
  results. Check recent preprints, corrections, project results and public
  formalizations. Record versions, dates, theorem numbers and links. A
  registry or search result helps locate a source. Read the proof where
  a dependency or a reduction matters.
- Write the quantifiers, admissible inputs, exceptions, constants and
  effectivity side by side. Check for a change of normalization, fixed versus
  growing parameters, infinitely many sizes versus every large size, and
  conclusions that assume a conjecture. Look for stronger theorems that
  imply the proposed claim by specialization.
- Separate the strongest known comparison from what the project permits.
  For an independent route, trace each proposed input to its underlying
  dependencies. Exclude a consequence of a disallowed hypothesis even when
  restated as an apparently weaker bound. Keep comparisons visible.

## Decide what the work would contribute

For original research, require a supported answer to each question.

| Question | Evidence to record |
| --- | --- |
| What is new? | The exact improvement over the closest theorem or a genuinely different argument, and what might already imply it. |
| Why is it interesting? | A specific phenomenon, unresolved case or mechanism the proof would explain. |
| What can use it? | A named application and an explicit implication that removes a current obstruction. |

If one answer is unknown, identify the smallest literature or derivation
check that would settle it. Keep the candidate provisional. A formalization
can be valuable on its own. Describe the new checked coverage separately
from any claim of new mathematics.

## Test transfer before investing

Extract the mechanism from the source proof. Write down the object it acts
on, preserved operations, key inequality, parameter choices, error terms
and where the conclusion uses them. Map each to the proposed setting.
Prioritize the first missing implication. For example, a bound along a
sequence of sizes needs a coverage or interpolation argument to become a
uniform bound. Recompute the exponent after any padding.

Compare candidates by the remaining work for the **same** objective. Name
the hardest missing input, plausible construction, falsification test, full
range and finite remainder. Reusable code reduces implementation effort.
It says little about an unproved inequality. Allow ties and avoid invented
probabilities. For a step toward a larger problem, show the exact arrow to
that problem and which other hypotheses remain.

Return a recommendation with source links, closest prior result, proposed
difference, first decisive test and a condition for changing course. Preserve
rejected routes with the specific reason. Reopen one when new evidence or a
changed construction addresses that reason.
