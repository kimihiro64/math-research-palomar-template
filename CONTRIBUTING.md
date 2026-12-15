# Contributing

Use a small reproducible example to show why a proposed change helps. A good
research skill names the question it answers, the evidence it needs, an
example that works and a plausible case where the method fails. A good
generator change shows what appears in both the working tree and the index.

## Set up the checks

Use Git and Python 3.11 or later in the template checkout.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python tools/check_template.py
```

In Windows PowerShell use the equivalent commands.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python tools/check_template.py
```

The checks parse TOML, audit distribution, validate skill metadata and run
Ruff, strict mypy, both Python test suites and the skeleton's fast checks.
Install Ruby to include the metadata tests. The fast profile reports when
those tests are skipped. The optional `--full` profile also invokes the
pinned Lean build and linter. Check the compiler and dependency pins before
starting it. Comparator and independent replay are separate release checks.

## Change a guide or skill

- Put a skill in `.agents/skills/<name>/`. Match the folder to the name in
  `SKILL.md`. State a concrete trigger and boundary in the description.
  Provide `agents/openai.yaml` with an example prompt invoking the skill.
  Set `policy.allow_implicit_invocation` to `true` in that file. Keep longer
  derivations in linked `references/` files.
- Add the guide to the [skill index](README.md#choose-a-skill) and route the
  task from the [generated instructions](.research/CHILD_AGENTS.md).
  Link to `../.agents/skills/<name>/SKILL.md` from the starter instructions.
  The generator adjusts these paths when it installs the root `AGENTS.md`.
  Map the saved action in `ACTION_SKILLS` in
  [the state reader](.research/tools/research_state.py) and test the result
  in a generated project. Check a natural request, a change of task and a
  nearby request that should take a different path. Use offline fixtures
  for service interactions.
- For a mathematical claim, identify the statement, scope, primary source
  and which steps are your own deductions. For scripts, include a regression
  that exercises behavior and failure handling.

## Check a proof workflow

When adapting a project-specific skill, compare its instructions, references
and helper tools with the destination skills. Preserve the mathematical
decisions and examples. Leave local paths, account names, theorem-specific
constants and inherited work assignments behind. Prefer an existing command
when it already answers the same question.

Try a counterexample to the workflow. For instance, have a proof accept its
missing input as a new field, or stop a numeric search before a required
endpoint. A review should explain which assumption or cases remain. A green
build or a valid skill description cannot establish that judgment.

## Check distribution

Stage new skill and starter files before running the generated-project tests.
The generator uses the template index to select local starter paths. Verify
the staged list and keep unrelated local material out of it.

Start with [the example project](README.md#try-a-project). Inspect
`git ls-files`, `git diff --cached --name-status` and `git check-ignore` in
the generated project. Its public history starts empty. The private skills
and records must be available locally and absent from the index. Run the
distribution audit from the template against the same target.

This repository is public. Never attach research logs, credentials, lease
identifiers, private URLs, local paths, unpublished results or raw agent
transcripts. A [feedback packet](.research/docs/TEMPLATE_EVOLUTION.md)
requires human review before sharing. Generation and testing do not require
publishing a project or contacting a problem desk.

## Licensing contributions

Submit only material you are authorized to contribute under the
[Apache License 2.0](LICENSE). Identify any third-party material and its
terms. For copied or adapted code, text, figures or data, provide the
original source and revision, describe what changed, and retain applicable
license texts, copyright notices and attribution. If permission to
redistribute is unclear, cite or link to the source and leave the material
out of the contribution.

## Origins and scope

The workflow draws on the Robin projects' separation of goals, obligations
and evidence, and on the Lean architecture and release practices of
[Robin1984](https://github.com/kimihiro64/Robin1984).
The inherited release scaffold recorded PalomarTemplate revision
`128a6c5ce5f48622e69927ccd639cbff401022e8` and PalomarPolicy revision
`0f86ce126376c4a3af6a5a67364c0b3a492363ae`.
Refresh the relevant policies before any release. The [project licensing
guide](public/LICENSING.md) describes the generated project's defaults.
