# Private Mathematical Research Template

This repository is the permanently private parent for public, Palomar-ready
mathematical research repositories.

It deliberately is **not** a GitHub “Use this template” repository. GitHub
template inheritance would copy private agent instructions, skills, research
state, and methodology into the child’s public history. Instead, this parent
creates each child with a fresh Git history from the explicit `public/`
allowlist and then injects the private working layer as ignored local files.

## Create a public child

1. Copy `.research/PROJECT.example.json` to `.research/PROJECT.json`.
2. Fill every `TEMPLATE:` value in `.research/PROJECT.json`.
3. Run:

   ```text
   python tools/create_child.py --target C:\Code\<repository-name>
   ```

   On Windows, the generator rejects persistent child targets outside
   `C:\Code`. On other hosts, set `MATH_RESEARCH_ROOT` to enforce an equivalent
   direct-child repository root.

   Generation is intentionally uncommitted. Replace the project-specific
   research placeholder with the exact theorem statement when it is available,
   review the staged public surface, and create the first commit only after the
   relevance and privacy audits pass. For a deliberate placeholder-first child,
   add `--commit`; publishing additionally requires
   `--publish owner/repository`.

4. Review the staged-file audit printed by the tool.
5. To deliberately commit and push the project-specific placeholder
   immediately, add:

   ```text
   --commit --publish owner/repository
   ```

Publishing is opt-in because it creates an external public repository. The
tool requires GitHub CLI authentication and refuses to publish if any private
path is tracked.

## Template development

Create a repository-local virtual environment, install the pinned development
tools, and run the fail-fast parent verifier:

```text
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python tools\check_template.py
```

On Linux or macOS, use `.venv/bin/python` for the final two commands. The
editable install is configured with an explicit empty package set so Lean,
paper, data, and documentation directories are never treated as Python
packages.

The child’s first public commit contains only the Palomar/Lean project, paper,
reproducible scripts, standard repository metadata, and optional relevant
data. Every child also starts with an independently audited Mathlib candidate
facade and `MATHLIB_PORTING.md`; reusable upstream-oriented work is maintained
there rather than becoming entangled with the headline proof. Its local working
tree additionally contains ignored copies of:

- `AGENTS.md` and `PLANS.md`;
- `.agents/skills/`;
- `.research/` state, literature notes, method references, session guards, and
  feedback records.

## Private/public boundary

`distribution.json` is the authority. `tools/audit_distribution.py` checks the
parent export and every generated child. The following paths may never appear
in a child’s Git index or history:

- `.agents/`
- `.research/`
- `AGENTS.md`
- `PLANS.md`
- AI transcripts, internal handoffs, local literature files, and private
  template-feedback packets

`.gitignore` is defense in depth, not the primary boundary. The generator
constructs a fresh repository from an allowlist and audits the actual Git index
before making the first commit.

## Lifecycle

The public child starts with working GitHub CI and a clearly marked,
project-specific Challenge/Solution research placeholder. Research happens
against the ignored live-state records. When the headline theorems are proved,
the local Palomar release skill
updates the public Challenge/Solution, metadata, Comparator configuration,
paper, and citation surface, then runs the release gates.

Throughout research, project-independent Lean results live in the generated
`<Namespace>/Mathlib/` layer. Automated architecture checks keep that layer
free of project and third-party dependencies so its modules can be prepared for
Mathlib review without first untangling the completed proof.

Every generated child also receives
[`SIBLING_CAPABILITIES.md`](public/SIBLING_CAPABILITIES.md), a maintained index
of known child repositories, reviewed revisions, theorem status, and reusable
module families. It gives new projects a concrete place to look before
rebuilding infrastructure that has not reached Mathlib yet.

Palomar reviews an exact commit in a public GitHub repository. The private
parent remains private permanently; children may be public from their first
commit so GitHub CI is available throughout development.

## Sources incorporated

- Original Robin repository: live goal/obligation separation, proof graph,
  term registry, branch ledger, quantifier discipline, numerical truth gates,
  single-action checkpoints, and honest progress labels.
- Robin1984: narrow Lean imports, per-module documentation/provenance, exact
  dependency pins, complete builds, paper and citation artifacts, and mature
  Palomar release practice.
- Canonical PalomarTemplate revision
  `128a6c5ce5f48622e69927ccd639cbff401022e8`.
- PalomarPolicy revision
  `0f86ce126376c4a3af6a5a67364c0b3a492363ae`.

## Template learning

Children accumulate sanitized, repository-agnostic lessons in the ignored
`.research/TEMPLATE_FEEDBACK.jsonl`. The template-feedback skill exports a
reviewable packet. A human must approve the packet before it is applied or
sent to this private parent; no child research content is transmitted
automatically.
