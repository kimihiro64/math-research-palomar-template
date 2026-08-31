# Private template agent contract

This repository generates public mathematical research repositories while
keeping research methodology and AI working state private.

## First move

1. Validate `.research/PROJECT.json` if it exists; otherwise direct the user to
   copy `.research/PROJECT.example.json`.
2. Read `distribution.json` before changing export behavior.
3. When creating a child, run the distribution audit before and after Git
   staging. A failed denylist check is a hard stop.

## Distribution invariant

Never use GitHub template inheritance or clone this repository’s history into a
public child. A child is a new repository built from the `public/` allowlist.
Only after the public files are present may the ignored private layer be copied
into the working tree.

The following must never be tracked by a child:

- `AGENTS.md`, `PLANS.md`, `.agents/`, or `.research/`;
- internal plans, proof-state ledgers, AI instructions, handoffs, transcripts,
  local literature, or unsanitized template feedback;
- credentials, private remote URLs, local absolute paths, or user-specific
  configuration.

Do not trust `.gitignore` alone. Inspect `git ls-files` and the staged index and
reject every denylisted path before a first commit or push.

## Mathematical workflow

The private layer is authoritative for the live goal, obligation, terms,
branches, decisions, sources, and current action. The public Challenge/Solution
surface is authoritative only after Palomar activation.

- Preserve exact quantifiers and hypotheses.
- Before numerical work, record the theorem’s quantifier signature beside the
  evaluator’s domain.
- Numerics are evidence, never a universal proof unless a theorem has reduced
  the remainder to a bounded finite domain.
- Track one live obligation and one current action.
- Report `proved`, `evidence`, `bookkeeping`, and `open` separately.
- Never call a wrapper, refactor, restatement, generated format, or state update
  mathematical progress.

## Lean and Python

- Use the `proof-architecture` skill before substantial module design. Keep
  definitions and reusable helpers inward, independent proof branches isolated,
  and final composition outward so volatile changes have limited blast radius.
- No project-local `axiom`, `admit`, `native_decide`, bodyless `constant`, or
  `opaque` proof shortcuts.
- `sorry` is permitted only in the deliberate public Challenge sentinel; it is
  forbidden in solution/proof sources.
- Use narrow, sorted, nonredundant imports and focused modules.
- Public scripts must pass Ruff format/lint, strict MyPy, and Pytest.
- Core setup and audit scripts remain standard-library-only.

## Palomar claims

A green build or Comparator/NanoDa replay establishes only the recorded formal
relationship and axiom boundary. It does not establish source fidelity,
novelty, research significance, or expert review. Submission requires a public
GitHub commit identified by its full SHA and the current Palomar policy.

## Mistake prevention

For every substantive mistake, record a rule naming the trigger, required
preflight, prohibited action, and corrected action before resuming. If it
recurs, add a mechanical regression check. General rules belong here or in
`.research/docs/MISTAKE_PREVENTION.md`; project-specific rules belong in the
child’s ignored `CURRENT_WORK.json`.

For TOML values containing regexes or backslashes, parse the changed TOML before
running any consumer. Never place regex escapes such as `\.` in a double-quoted
TOML string without TOML-level escaping; use a literal single-quoted string or
verified doubled backslashes.

When exporting a child, enumerate regular files against the explicit allowlist
and generated-artifact exclude list. Never recursively copy the whole `public/`
tree or trust `.gitignore` to keep formatter, test, build, or document caches
out of the child.
All public size and content audits must use the audited export set or actual Git
index, never every file in the ambient working tree. Keep a regression with a
large ignored artifact so this boundary cannot silently widen again.

Multi-gate verification must be fail-fast. Use `python tools/check_template.py`
or inspect each exit code before launching the next command; never let a later
success mask an earlier lint, type, test, build, or audit failure.
