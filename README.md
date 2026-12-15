# Math Research Template

Start a Lean 4 research project with a precise statement, a record of the
current proof gap and 14 local skills for Codex. **Describe what you want to
do in ordinary language.** The generated project tells Codex which guides to
read and when to switch between them.

[Try the example](#try-a-project) · [Start your own project](#start-your-own-project) ·
[How skills work](#automatic-skill-selection) · [All 14 guides](#choose-a-skill) ·
[Optional MCP tools](#optional-mcp-tools) · [Continuous LTS goal](#start-a-continuous-left-to-solve-pipeline) ·
[Contributing](CONTRIBUTING.md)

## Try a project

You need Git, Python 3.11 or later and a clean checkout of this template.
The generator uses the Python standard library. You can try the example
without installing Lean, signing in to GitHub or publishing anything.

### 1. Generate a local example

Start in the folder containing this README. The target directory must be new.
Run the block for your operating system. Stop if any command fails.

**Linux or macOS** — the example creates a sibling directory. If you set
`MATH_RESEARCH_ROOT`, use a target directly under that root.

```sh
python3 tools/create_child.py --config examples/cyclic-matches.json --target ../cyclic-matches
python3 tools/audit_distribution.py --child ../cyclic-matches
cd ../cyclic-matches
python3 .research/tools/research_state.py snapshot
git diff --cached --stat
```

**Windows PowerShell** — the generator requires a direct child of `C:\Code`.

```powershell
python tools/create_child.py --config examples/cyclic-matches.json --target C:\Code\cyclic-matches
python tools/audit_distribution.py --child C:\Code\cyclic-matches
Set-Location C:\Code\cyclic-matches
python .research/tools/research_state.py snapshot
git diff --cached --stat
```

The [example configuration](examples/cyclic-matches.json) uses fictional
metadata and the [cyclic matching exercise](.agents/skills/arithmetic-tensor-geometry/references/examples.md).
You should see a clean distribution audit, a list of staged files and a
snapshot with `action_class` set to `source-study`. Its first `skill_paths`
entry is `.agents/skills/mathematical-research/SKILL.md`.
The generator creates no commit or remote by default.

### 2. Open the generated folder in Codex

Open **`cyclic-matches`** as the project and start a new chat there. The
generator has already installed the project instructions and skills locally.
No global installation or skill name is required. Try this read-only prompt.

> What exactly are we trying to prove? Identify the first unproved step,
> explain which skill you used and suggest one test that could refute the
> step. Leave the files unchanged.

Check that the answer keeps the modulus and shift arbitrary and recognizes
the Lean placeholder. A planned declaration is still open. For a closer
look, run `python .research/tools/research_state.py target` in the generated
folder. Use `python3` on systems where that is the Python 3 executable.
In the example, `NODE-LIVE` is the first input to inspect and `NODE-MAIN`
is the theorem intended to use it.

### 3. Continue the work

Try a follow-up that changes the task.

> My estimate gets worse when I bound the two sums separately. Find the
> first place where I lost cancellation and keep the full signed expression.

Codex should now use **Earlier, Together, Inside** alongside **Mathematical
Research**. If the sums are missing, it needs their definitions before it
can diagnose the loss. See the [worked estimate](.agents/skills/earlier-together-inside/SKILL.md)
for an example where only two boundary strips survive.

## Start your own project

Return to the **template** directory for generation. Keep one new folder
per research problem.

1. Copy [the research configuration](.research/PROJECT.example.json) to
   `.research/PROJECT.json`. Replace every `TEMPLATE:` value. Use a single
   Lean namespace, the intended GitHub URL, the full theorem with its
   hypotheses, and a nonempty source list. For original work, say so.
   Selected values appear in public files. Keep confidential notes out.
2. Run the generator with a new target and omit `--config`. For example,
   on Linux or macOS run `python3 tools/create_child.py --target ../my-project`.
   On Windows run `python tools/create_child.py --target C:\Code\my-project`.
   Run `tools/audit_distribution.py --child` with the same Python executable
   and target as in the example.
3. Open the **new project** in Codex. Ask it to check the statement against
   the source, identify the first missing implication and record one next
   step. Review the initial placeholder, staged files and
   [licensing defaults](public/LICENSING.md) before the first commit.
4. Review the [generated README](public/README.md) for build prerequisites.
   The fast source check is `python scripts/check.py --profile fast`.
   Compilation, assumption checks and release verification are separate.

For a planned Palomar release, use the
[extended configuration](.research/PROJECT.palomar.example.json) with
`palomar.sources` in place of top-level `sources`. Existing release
configurations remain supported. Both modes include Challenge/Solution
and Comparator scaffolding. Only the extended configuration includes
Palomar packaging in the initial completion criteria.

The optional `--commit` flag creates a local commit. Combining it with
`--publish owner/repository` uses the GitHub CLI to create and push a
**public** repository. Never publish the example metadata.

## Automatic skill selection

The generated [project instructions](.research/CHILD_AGENTS.md) tell Codex
to read the guide matching the current task and reassess when the work
changes. One request can involve several guides in sequence.

| What you ask | How Codex should proceed |
| --- | --- |
| “Is this improvement already known?” | Check prior results and the exact scope with Research Triage. |
| “Continue where we left off.” | Use Research Progress to find the first unfinished step, then load the guide for that work. |
| “Prove this estimate in a new module.” | Check the mathematical input, plan the module with Proof Architecture, then use Lean Formalization. |
| “The first thousand cases work. Can we finish by computation?” | Check for a proved finite cutoff before starting Finite Certificates. |
| “Write up the verified result.” | Use Research Paper and check every claim against the proved declarations. |

The agent uses the latest request as well as the action saved in
`.research/CURRENT_WORK.json`. Both `snapshot` and `target` show the starting
guides in `skill_paths`. The project instructions cover new developments,
such as an estimate that fails during formalization. A skill selection
never authorizes publication, claiming a desk assignment or sending data.

For ongoing work, keep the goal, live obligation and next action in
`.research/GOAL.json`, `.research/LIVE_OBLIGATION.json` and
`.research/CURRENT_WORK.json`. When starting an autonomous session, follow
the [session guard instructions](.research/docs/AUTONOMY.md). Ask for a
checkpoint before switching chats. In the next chat, ask to resume from
the first unfinished step. Keep [proofs, evidence and open questions](.research/docs/REPORTING.md)
distinct.

### Check which skills are available

- If a guide is missing, check `missing_skill_paths` in the snapshot. Verify
  that the generated root contains `AGENTS.md`, `.agents/skills/` and
  `.research/`. These are local files. A fresh clone of a generated project
  needs its local workspace restored from a trusted backup.
- If instructions have changed, start a new session in the project root and
  check for an overriding `AGENTS.override.md`. In Codex CLI or the IDE
  extension, use `/skills` or type `$` to inspect available skills. You can
  request one explicitly, for example `$lean-formalization`.
- The state commands report recommendations. Codex follows the instructions
  during a task. Running Python alone does not start an agent. Other clients
  can use the linked guides directly.

See the official [Codex skills guide](https://developers.openai.com/codex/skills/)
and [project instruction guide](https://developers.openai.com/codex/guides/agents-md/)
for discovery and user settings.

## Optional MCP tools

Use the [MCP setup guide](.research/docs/MCP.md) to connect Codex to this
template or a generated project. Start in the folder you want to use.
Install the optional SDK in a project environment, run the server with
`--print-config`, and merge the generated section into the local
`.codex/config.toml`. Open that trusted folder in a new Codex session.

Try **“Use math_research to show my Git branch and current research action.
Leave the files unchanged.”** The default server exposes local status only.
Enable supervised checks, pinned Lean builds, GitHub reads or Left to Solve
math work as needed. For the desk, start with **“Check existing submissions
and screen one known task. Do not claim it.”** A continuous session can
resume a lease, check a proof, prepare an authorized PR and return to the
queue. The server never takes assignments on a timer.

Skills and the generator also work without MCP. To test the integration
in this template with the SDK and development tools installed, run
`python tools/check_template.py --mcp`. The suite uses a simulated desk
and fork and a real local MCP connection. It needs no GitHub credential.

## Start a continuous Left to Solve pipeline

Use a [Codex goal](https://learn.chatgpt.com/docs/use-cases/follow-goals)
to work through **one math assignment at a time**. Codex drives the loop.
The MCP server keeps the assignment record between sessions. Starting the
server alone never claims work or sends a heartbeat.

### 1. Install the full pipeline

Start in the template or a generated project. You can use your existing
**GitHub integration or GitHub MCP server**, GitHub CLI, Git credential
helper, or a local token. You never need to give the template your GitHub
username, password or token.

Prepare a separate [open-math-agents checkout](https://github.com/lefttosolve2/open-math-agents)
and its Lean checker following the [desk instructions](https://lefttosolve.com/join.txt).
Review `tools/check.sh` and make sure your preferred GitHub tools can publish
to your fork. On Linux, macOS or WSL, replace the checkout path and model
ID below. Use the model that will run the goal.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]' -r .research/research_mcp/requirements.txt
.venv/bin/python -I .research/research_mcp/server.py --install \
  --oma /absolute/open-math-agents --model ACTUAL_MODEL_ID
```

The last command configures **leases, team coordination, proof checks and
PR publication together** in the project's ignored `.codex/config.toml`.
It pins the reviewed checker and makes no remote changes. For native
Windows, use a [compatible checker and PowerShell instructions](.research/docs/MCP.md#enable-the-tools-a-task-needs).

| How you want to use GitHub | Add to the last command |
| --- | --- |
| Your connected GitHub app, GitHub MCP or another client tool | Nothing. Codex uses that connection to publish and verifies the resulting PR. |
| Your current GitHub CLI account | `--github-auth gh` |
| Your configured Git credential helper | `--github-auth git` |
| A token already available to Codex in an environment variable | `--github-auth env --token-env GITHUB_TOKEN` (name only) |

See [how account discovery works](.research/docs/MCP.md#choose-your-github-connection).
For screening alone, use `--read-only` in place of `--model ACTUAL_MODEL_ID`.

### 2. Verify the connection

Open the trusted project in a fresh Codex session. Try this prompt.

> Use math_research and the Left to Solve skill. Connect using my chosen
> GitHub tools, then show the current assignment, next action and open
> rejections. Confirm the lease, checker and publication tools are present.
> Do not take a lease, post a message or publish anything.

Expect `github_connect`, `lts_status`, `lts_next` and `lts_queue` results.
Confirm that `lts_acquire`, `lts_check`, `lts_preview` and `lts_publish`
are available for a live goal. Resolve outstanding work first.

### 3. Set a goal with a stopping condition

**This example authorizes real desk messages, attempt uploads and public
proof PRs.** Adjust those permissions and the limits before sending it.
Paste the block as one message in Codex.

```text
/goal Run the Left to Solve math pipeline with math_research for up to
three assignments or two hours, whichever comes first. Work on known
math tasks only, one at a time. Reserve time to close the last assignment.

Use my configured GitHub connection. Resume outstanding work first.
Check rejections, pending submissions,
the literature, prior attempts, upstream main, prerequisites and open PR
files before every claim. Skip duplicates. I authorize exact leases,
heartbeats, team notes, sanitized wiki attempt records and releases for
this run. Work only in the configured math checkout and private state.

Run the pinned checker, inspect the verdict and credits, and preview the
exact proof. I authorize at most one single-file PR per assignment,
only after an accepted local verdict and fresh file and upstream checks.
If publication returns a client handoff, use my GitHub tools to publish
the checked file and confirm it with lts_recover_pr. Recover uncertain
writes before retrying. Record the outcome, release
the lease, check the queue and continue to the next eligible assignment.

Stop on a desk STOP, an unresolved hold, missing authority or the run
limit. Report IDs, checked hashes, PR links, hosted verdicts, open
issues and any lease still needing attention. Never claim a merge or
hosted acceptance from a local result.
```

Use `/goal` to inspect progress. Before a planned pause, ask Codex to finish
or release the active lease and save a private handoff. Then use `/goal pause`
and later `/goal resume`. After any interruption, check `lts_status` and
`lts_next` before resuming work. A paused chat cannot maintain a lease.
The [desk loop and recovery guide](.research/docs/MCP.md#run-the-math-desk-loop)
covers deadlines, approval prompts, uncertain writes and checker failures.

## Choose a skill

Use this index to read a guide, override a choice or work without Codex.
The [research method](.research/docs/RESEARCH_METHOD.md) and
[worked proof review](.agents/skills/mathematical-research/references/proof-review.md)
explain how to recognize a real reduction.

| Task | Guide |
| --- | --- |
| Check whether a proposed result is new, interesting and useful | [Research triage](.agents/skills/research-triage/SKILL.md) |
| Find a proof route or check that proposed cases cover the whole theorem | [Mathematical research](.agents/skills/mathematical-research/SKILL.md) |
| Recover structure lost in an inequality | [Earlier, Together, Inside](.agents/skills/earlier-together-inside/SKILL.md) |
| Turn shared arithmetic data into a cost comparison | [Arithmetic tensor geometry](.agents/skills/arithmetic-tensor-geometry/SKILL.md) |
| Screen or coordinate a Left to Solve math assignment | [Left to Solve](.agents/skills/left-to-solve/SKILL.md) |
| Create and inspect a fresh project | [Research bootstrap](.agents/skills/research-bootstrap/SKILL.md) |
| Organize proof dependencies and reusable results | [Proof architecture](.agents/skills/proof-architecture/SKILL.md) |
| Implement and audit one proof step | [Lean formalization](.agents/skills/lean-formalization/SKILL.md) |
| Verify a rigorously bounded remainder | [Finite certificates](.agents/skills/finite-certificates/SKILL.md) |
| Record a checkpoint or resume interrupted work | [Research progress](.agents/skills/research-progress/SKILL.md) |
| Align a manuscript with its evidence | [Research paper](.agents/skills/research-paper/SKILL.md) |
| Prepare a Lean evaluation entry | [Lean evaluation](.agents/skills/lean-eval-submission/SKILL.md) |
| Audit an optional Palomar release | [Palomar submission](.agents/skills/palomar-submission/SKILL.md) |
| Propose an improvement without exporting project notes | [Template feedback](.agents/skills/template-feedback/SKILL.md) |

## What goes into Git?

| Location | In this template | In a generated project |
| --- | --- | --- |
| `public/` | Reviewed project skeleton | Selected files become the repository root |
| `.agents/`, `.research/`, `AGENTS.md`, `PLANS.md` | Public guides and starter records | Local, ignored working files |
| Filled `.research/PROJECT.json` | Ignored input | Ignored copy, with selected values rendered into public files |

From a Git checkout the generator takes local starter files from tracked
paths under `.agents/` and `.research/`. It reads the files as they appear in
your working tree. Keep that checkout clean. For a source archive, generate
from a fresh extraction because there is no Git index to identify local
additions. Store live notes in the generated project.

Use the generator for a new project. Forking or copying the template's entire
history would carry the template's own tracked instructions and starter records
into the project. [Distribution rules](distribution.json) control the exported
paths. The audit checks the index and staging area. Review file contents as
well and back up ignored work separately. A fresh clone of the generated
repository will not contain those local records.

## License and attribution

The original code, skills, and documentation in this template are licensed
under the [Apache License 2.0](LICENSE), except where otherwise indicated.
Third-party material retains its own terms and notices.

Generated projects have their own [license](public/LICENSE) and
[licensing guide](public/LICENSING.md), including the additional license
choice for the project-authored paper. See the [literature workflow](.research/docs/LITERATURE.md)
for how to cite sources and document reused material.
