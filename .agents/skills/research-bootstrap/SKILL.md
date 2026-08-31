---
name: research-bootstrap
description: Initialize a public mathematical research child from the private template's standardized project description. Use for a new child, namespace/package setup, initial source intake, or validating the private/public export boundary; do not use for an already initialized proof session.
---

# Research Bootstrap

Read `.research/PROJECT.json`, `distribution.json` in the private parent when
available, and `.research/docs/RESEARCH_METHOD.md`.

Before creation, require every `TEMPLATE:` value in the project description to
be replaced. Check the Lean namespace and repository slug mechanically. Preserve
the user's exact problem statement, sources, exclusions, authors, and intended
public repository.

Create the child only through the parent's `tools/create_child.py`. Do not use
GitHub template inheritance or clone the parent's Git history. The generator
must copy the public allowlist, rename the Lean package/module, create a fresh
Git repository, inject `AGENTS.md`, `.agents/`, `.research/`, and `PLANS.md` as
ignored local files, and audit the real Git index.

After generation:

1. confirm every required private path exists locally;
2. confirm each is ignored and absent from `git ls-files`;
3. run the public fast checks and template-mode metadata validator;
4. report the initial HEAD and the one live obligation.

Publishing requires the user's explicit `--publish owner/repository` choice.
Never expose private template URLs, local paths, literature, or research state.
