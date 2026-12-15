---
name: research-bootstrap
description: Initialize a public mathematical research child from the research template's standardized project description. Use for a new child, namespace/package setup, initial source intake, or validating the private/public export boundary; do not use for an already initialized proof session.
---

# Research Bootstrap

Read `.research/PROJECT.json`, `distribution.json` in the template when
available, and `.research/docs/RESEARCH_METHOD.md`.

Use `.research/PROJECT.example.json` with top-level `sources` for research.
For a planned Palomar release use `.research/PROJECT.palomar.example.json`
with `palomar.sources`. Do not supply both. In a fresh clone the examples
are tracked and the filled `PROJECT.json` is local.

Before creation, require every `TEMPLATE:` value in the project description to
be replaced. Check the Lean namespace and repository slug mechanically. Preserve
the user's exact problem statement, sources, exclusions, authors, and intended
public repository.

Create the child only through the parent's `tools/create_child.py`. Do not use
GitHub template inheritance or clone the parent's Git history. The generator
must copy the public allowlist, rename the Lean package/module, create a fresh
Git repository, inject `AGENTS.md`, `.agents/`, `.research/`, and `PLANS.md` as
ignored local files, and audit the real Git index. On Windows the target must
be a direct child of `C:\Code`.

Generation is uncommitted by default. Before the first commit, replace or
confirm the project-specific research placeholder, scan the complete staged
Challenge/Solution and project modules for the generic arithmetic fixture, and
hard-fail if `n + n = 2 * n`, `twice`, `add_self_eq_two_mul`,
`main_result_proof`, or `assembled_main_result` remains. An exact theorem
statement is preferred; an explicitly temporary project-specific placeholder
is acceptable while research is open.

After generation:

1. confirm every required private path exists locally;
2. confirm each is ignored and absent from `git ls-files`;
3. run the public fast checks and template-mode metadata validator;
4. report whether a HEAD exists and the one live obligation; do not create HEAD
   merely to make the report easier.

Publishing requires the user's explicit `--commit --publish owner/repository`
choice after the initial-surface audit.
Never expose private URLs, local paths, literature, or research state.
