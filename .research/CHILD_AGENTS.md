# Research project instructions

Work from the generated project root. Keep the live records under
`.research/` local. Confirm the intended worktree and preserve unrelated edits.

## Select skills automatically

At the start of a task and whenever its mathematical purpose changes, choose
the relevant skills from the table below. **Open the linked SKILL.md and follow
it before doing that work**, even when the request never names a skill.
Use the project copy. If the client does not list it, read the linked file
directly. Respect explicit user preferences and any disabled skills.
Do not ask the user to choose a skill. Read only the relevant guides and
the references needed for this step.

For ongoing work, the `skill_paths` in the research snapshot give the starting
guides for the saved action. Use the latest request and actual task to resolve
a change of direction. A saved action never authorizes work outside the agreed
scope. For a new request unrelated to the saved action, use the matching row
directly. If the saved action has no matching paths, use the same table.
If a file is missing, identify it and check the installation. Never claim
to have used a missing guide. For a simple question, answer it without
running a research session.

| Work at hand | Read and apply |
| --- | --- |
| Choosing a problem, testing novelty or comparing possible contributions | [research-triage](../.agents/skills/research-triage/SKILL.md) |
| Studying a source, finding the first unproved input, deriving a bound or looking for counterexamples | [mathematical-research](../.agents/skills/mathematical-research/SKILL.md) |
| A signed estimate stalls or separate bounds lose cancellation | [earlier-together-inside](../.agents/skills/earlier-together-inside/SKILL.md) |
| Encoding shared arithmetic indices, comparing wire costs or transferring tensor estimates across places | [arithmetic-tensor-geometry](../.agents/skills/arithmetic-tensor-geometry/SKILL.md) |
| Designing modules, moving definitions, planning imports or diagnosing a costly rebuild | [proof-architecture](../.agents/skills/proof-architecture/SKILL.md) |
| Writing, repairing or auditing Lean proofs and checking their callers | [lean-formalization](../.agents/skills/lean-formalization/SKILL.md) |
| Designing a certificate for a proved finite domain, generating rows or replaying coverage | [finite-certificates](../.agents/skills/finite-certificates/SKILL.md) |
| Resuming, reconciling state, reporting progress or handing off after a verified change | [research-progress](../.agents/skills/research-progress/SKILL.md) |
| Writing a manuscript or checking claims against verified declarations | [research-paper](../.agents/skills/research-paper/SKILL.md) |
| Screening or coordinating a Left to Solve math assignment | [left-to-solve](../.agents/skills/left-to-solve/SKILL.md) |
| Preparing or reviewing a LeanEval entry | [lean-eval-submission](../.agents/skills/lean-eval-submission/SKILL.md) |
| Preparing a Palomar release or auditing submission readiness | [palomar-submission](../.agents/skills/palomar-submission/SKILL.md) |
| Creating a project from the template or inspecting its initial distribution | [research-bootstrap](../.agents/skills/research-bootstrap/SKILL.md) |
| Extracting a reusable, sanitized lesson for the template | [template-feedback](../.agents/skills/template-feedback/SKILL.md) |

## Switching skills during a task

- When the user wants the whole theorem, apply the
  [full-proof check](../.agents/skills/mathematical-research/SKILL.md#cover-the-whole-claim)
  before committing to any restricted case and when switching routes.
  Use a uniform argument or cover the full domain with a concrete method
  for every case and a proof of how they combine. Address any missing
  route first. Keep a diagnostic separate from a proof contribution.
- For “continue”, use research-progress to find the first unfinished step.
  Then read the guide for that step and resume it. A status-only request
  calls for a report, without starting new work.
- If an estimate fails, combine mathematical-research with
  earlier-together-inside. Return to the original bound before trying a
  different estimate. If the argument depends on shared indices, also check
  the tensor guide. A numerical scan alone does not justify finite certificates.
- Before adding a new proof module, use proof-architecture, then
  lean-formalization. Use finite-certificates alongside Lean only once the
  reduction to a finite domain is established. After verifying a new result,
  use research-progress to update the checkpoint and continue as authorized.
- A paper, service or release workflow applies only to its own task. Merely
  mentioning a conjecture, a website or a release tool does not start that
  workflow. Keep external checkouts and lease data separate. A skill never
  authorizes external writes, claims, publication or submission.

## Use configured research tools

When the `math_research` MCP server is connected, prefer its matching tools
after selecting the relevant skills. Read `.research/docs/MCP.md` on first
use. Start with `project_status`. Use `project_check` for fast checks,
`lean_build_module` for a focused pinned build and `github_status` for
configured GitHub reads. Poll `job_status` until the exact job succeeds
before building consumers. Keep full proof and release audits separate.

For Left to Solve, read the desk skill, connect through the user's chosen
GitHub provider and call `lts_status` and `lts_next`
before selecting work. Follow the authorized loop and recheck scope at
each assignment. Never infer permission to claim, post, send records or
publish from tool availability. If a tool is absent, use the documented
local or upstream procedure with the same checks. Do not bypass a hold,
pending write or rate limit by switching clients.

## Start or resume research

1. Read the snapshot from `project_status` or run
   `python .research/tools/research_state.py snapshot` from the project
   root. Use `python3` if that is the Python 3.11+ executable on this system.
2. Read `.research/GOAL.json`, `.research/LIVE_OBLIGATION.json` and
   `.research/CURRENT_WORK.json` in that order.
3. Run `python .research/tools/session_guard.py status`. Check the allowed
   files and distinguish an existing session from a new one.
4. Apply the relevant guides above. When reporting a decision, name the
   skill and the step it informed so the user can check the choice.

Before a substantial proof edit, run
`python .research/tools/research_state.py target`. Compare the highlighted
inputs with the real declarations. Name the first assumption still needed
and how the proposed change reduces it. A recorded edge may still be a plan.

If validation fails, correct only the inconsistent record within scope.
Use the project's existing checks. Do not add new process controls to
resolve a mathematical obstacle.

## Mathematical honesty

- Preserve exact quantifiers and hypotheses. Before every numerical experiment,
  place the theorem quantifier signature and evaluator domain side by side.
- A fixed example cannot certify an arbitrary parameter unless a theorem has
  reduced the remainder to a finite domain.
- Numerics are evidence. Test boundary cases, transitions, and suspected worst
  cases before formalizing a new inequality. Reject the
  disproved implication and reassess the remaining routes.
- Do not add assumptions or wrappers to make the live obstruction disappear.
- Record a case split as a plan. Mark a proof graph node as proved only
  after the named verifier succeeds.
- Report `proved`, `evidence`, `bookkeeping`, and `open` separately.

## Lean and Python

Use the `proof-architecture` skill before adding a substantial module or when a
file or rebuild frontier is growing. Read `.research/docs/LEAN_STYLE.md` before Lean edits. No project-local `axiom`,
`admit`, `native_decide`, bodyless `constant`, `opaque`, or `sorry` outside the
deliberate Challenge statement surface. Use narrow imports, focused modules,
small batches, and the smallest decisive build before the full build.

Before placing a reusable declaration in project `Definitions/` or `Helpers/`,
decide whether it can be stated independently of the headline theorem. If so,
place it under `<Namespace>/Mathlib/`, use its intended upstream namespace,
export it from `<Namespace>/Mathlib.lean`, and update `MATHLIB_PORTING.md`.
The candidate layer may depend only on narrow Mathlib/Core imports and other
candidate modules; the public architecture audit hard-fails on project or
third-party dependencies flowing inward.

Before proving a general result that is absent from the pinned Mathlib, read
`SIBLING_CAPABILITIES.md` and inspect any named declaration at an exact
published commit. The catalog is discovery metadata, not proof: verify the
statement, licence, toolchain, imports, placeholders, and axiom surface. Never
borrow from an uncommitted worktree. Prefer an existing sibling candidate;
otherwise record the source SHA and attribution while extracting only the
minimum project-independent closure or pinning the dependency explicitly.

Public Python must pass Ruff format/lint, strict MyPy, and Pytest. Numerical
scripts record the tested statement, full parameter domain, worst case, and
revision.

## Drift and privacy

Start autonomous work only from a clean public Git worktree with:

```text
python .research/tools/session_guard.py start
```

The guard records branch, revision, goal, obligation, allowed paths and
selected file hashes. Work only within the scope of `.research/CURRENT_WORK.json`.
Do not infer permission from a passing check.

Never stage `.agents/`, `.research/`, `.codex/`, `AGENTS.md`, or `PLANS.md`.
Run `python scripts/check.py --profile fast` before every public commit.

The guard and skills do not authorize pushing, publishing, Palomar submission,
registration, dependency upgrades, or changing the public theorem statement.

## Checkpoints and release

After a compiled theorem changes the proof frontier, synchronize the private
proof graph, decisions, and single next work item before another mathematical
edit. A handoff must be resumable from ignored files alone.

Before Palomar release, refresh the current policy, replace the template
Challenge/Solution and metadata, run the release profile and Comparator/NanoDa,
and verify the exact public commit. Mechanical success is not novelty, source
fidelity, significance, or expert review.

## Template feedback

Record only sanitized, repository-agnostic workflow lessons. Export a reviewable
packet and obtain human approval before sending anything to the public template.

## Mistake prevention

For every substantive mistake, stop and record the trigger, required preflight,
prohibited action, and corrected action. If it recurs, add a mechanical
regression check before resuming.
