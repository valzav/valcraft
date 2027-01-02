# Valcraft

Valcraft keeps a project's specification in its repository, written in Vard, and changes the specification alongside the code. Agents read it to learn what the project must do, and who decides when it is unclear. Valcraft is in early development: expect changes between releases.

| Skill | What it does |
| --- | --- |
| `charter` | Creates and maintains `docs/charter/`: who decides, what the project is for, and the decisions made so far. |
| `spec` | Writes a project's first Vard specification, the root and optionally its modules, as a reviewed pull request. With the modules, it writes the first journeys from the project's journey maps. |
| `propose` | Prepares a change specification for new behavior on a feature branch and has it reviewed. On request it writes journeys, the ordered steps of an actor toward one outcome, from the project's customer journey maps, and the model runs them. A change of interface files carries the plan of the journeys before and after it. |
| `apply` | Implements an approved change specification, or work that needs none, up to a final pull request. A person who starts it approves the change. Foreman starts it only on an approval record that Foreman wrote, or for a plan item of direct work. |
| `foreman` | Works through the plan of the newest phase, `docs/product/phase-<n>/plan.md`, one accepted item at a time: starts `propose` and `apply` in Herdr panes, Herdr 2 terminals, or T3 Code threads, or `apply` alone for an item of direct work, asks the owner what the charter does not answer, approves where the charter lets it, and hands each final pull request to the owner. It never merges. |
| `status` | Prints a table of where each item of that plan stands: its status, what goes on with it now, its pull requests, and the items it depends on. A program computes it from the plan, the items' branches, and the forge, and changes nothing. On request it builds the same as an HTML page, with progress and a plain account of what is done, and publishes the page as an artifact where the session can. |
| `temper` | After the owner merged a final pull request, reads its lessons: what the owner corrected, what a review blocked, what a final run failed on, and which rule of a skill could not be followed. Offers each one as a line of the project's instructions for agents, a line of the rules that only the author of a change specification reads, a decision record, a task for a check, or an issue for the Valcraft skills. The owner picks, and the result is one pull request that the owner merges. |
| `audit` | Reads every text that is written for agents, and the `>` lines of the Vard specification, and sorts each claim: the code already states it, Vard notation can state it, a check can enforce it, or it needs judgment and stays. Then compares the specification with the code, and shows where the project does not use what Vard can verify or generate. Two programs compute the list of the text and the table of what the project uses of Vard. The result is a report with a route for each finding, and it changes nothing. |
| `msw` | Applies the MSW Kernel to one Markdown document in place: deletes each claim that the document's contract does not need, and each limit that has no authority. |
| `hone` | Audits or refines a prompt, an agent's instructions, or a skill against the prompting guides of Anthropic and OpenAI. |
| `distill` | Reduces a prompt or a skill to its essence without changing the source: a summary of what it does, a leaner copy, or a comparison of two. |

`msw`, `hone`, and `distill` work on the prompts and documents of any project, and need neither Vard nor a charter. `audit` needs no charter, and its first pass needs no Vard.

## Liquid software

Valcraft builds on the concept of liquid software. When agents write and rewrite code at almost no cost, the code stops being the lasting part of a project. It becomes liquid: any part of it can be written again. What must last is the solid part around it: what the project must do, who decides, and the checks that show that the code does it. Without a solid part, an agent that is free to rewrite code is also free to drift from what the owner wanted, and to pass checks that it chose itself.

Valcraft tries to build that solid part, and to keep it small enough for a person to read:

- **The specification is solid.** The root and the modules, written in Vard, say what the project must do. The code is free where they are silent. Nobody revises the contract while the code is written: a contract that does not fit goes back to `propose`.
- **Authority is solid.** The charter says who decides each kind of question, and records the decisions. An agent consults it before it asks the owner. The owner merges the final pull request, unless the charter delegates the merge.
- **The checks are set before the code.** The root sets the minimum of the final set of checks. For a change with a change specification, `propose` writes the final set there before any code, and a fresh reviewer reads it when the change edits the root or a module. Work that needs no change specification adds to the root's minimum what the task needs, and its report names it. The report of `apply` cites a run result for each claim that it calls verified.
- **Review goes to the solid part.** The bet is that a specification is much smaller than the code that realizes it, so careful review is affordable there. Where a project builds a harness, `vard verify` compares the code with the model.
- **Prose moves into structure.** `temper` offers the qualifying lessons of merged work to the owner as proposed rules or as tasks for checks, and `audit` shows which prose for agents could become Vard notation or a check.

The code is liquid only up to the merge: every change of it reaches the default branch through a pull request, and Valcraft deploys nothing.

## A project's files

A project that Valcraft works on holds these files. Its code stays wherever the project keeps it.

```text
<project>/
├── AGENTS.md                    the instructions for agents
├── vard.toml                     its [project] table finds the root and the modules
├── specs/                       the Vard specification
│   ├── <project>.vard            the root
│   └── <area>.vard               a module, which reaches the root through `as`
├── docs/
│   ├── agents/
│   │   └── specification.md     optional: what earlier work taught the author of a change specification
│   ├── charter/                 who decides, and what is wanted
│   │   ├── README.md            the index of the charter
│   │   ├── authority.md         who decides each domain: the one required document
│   │   ├── purpose.md           optional, as are principles.md, sources.md, and market.md
│   │   └── decisions/
│   │       └── <date>-<slug>.md one decision of an authority
│   └── product/                 the product documents, which the owner writes
│       ├── brief.md
│       ├── bet.md
│       ├── journeys/<name>.md   a customer journey map
│       └── phase-<n>/
│           ├── prd.md
│           ├── launch.md
│           └── plan.md          the queue of work of the phase
├── changes/
│   ├── <name>/                  a change in progress
│   ├── archive/<date>-<name>/   a finished change
│   └── lessons.md               the ledger of temper
└── .valcraft/                   the skills' working files, ignored by git
```

- `docs/charter/authority.md` comes first. Until it is `stable` on the default branch, `spec`, `propose`, and `apply` do not start, and no other document of the charter can be accepted. [The charter's document form](plugins/valcraft/skills/charter/references/document-form.md) lists the other documents.
- `spec` adds the `[project]` table to `vard.toml`. The table names the root and the patterns that find the modules, so `specs/` is one choice and not a rule. The eval fixture [evals/fixtures/crm/specification/](evals/fixtures/crm/specification/) uses it.
- `charter`, `propose`, `apply`, `temper`, and Foreman write nothing under `docs/product/`. A pull request that changes a file there is the owner's to merge.
- An item of a plan names the functions that it builds by number. A rule of the root names the file of stories that holds them, such as the `prd.md` of each phase folder, and the skills find a function only there. A pull request that changes that file is the owner's to merge too.
- `status` and Foreman read the plan of the newest phase from the default branch of origin: the greatest `<n>` whose folder there holds a `plan.md`. A plan that exists only in a checkout does not count. When the default branch of origin holds no plan, `status` stops with an error, and Foreman finds no item to work on.
- A change folder `changes/<name>/` holds:
  - `change.md`, `edits.patch`, and `answers.md`, which `propose` writes: the change specification, its exact edits to the root and the modules, and each point that the charter decided;
  - `reviews/review-<n>.md`, the files of the specification review;
  - `approval.md`, the record of who approved the change, which Foreman or `apply` writes;
  - `progress.md`, `stop.md`, and `reports/<task-id>.md`, which `apply` and its task sessions write.
- `apply` moves a finished change to `changes/archive/<date>-<name>/` and adds `summary.md` there. The archive is history, and it binds nothing.
- `temper` adds one entry to `changes/lessons.md` for each pull request that it processes. It also offers lines for `AGENTS.md`, or for `CLAUDE.md` when the project has only that. A lesson that only the author of a change specification can use goes to `docs/agents/specification.md`, which `propose` reads and its reviewer does not get.
- `charter` adds `.valcraft/` to `.gitignore` in the pull request that adds `docs/charter/authority.md`, unless git already ignores the folder. Foreman keeps the owner's answers there, and the id of the checkout that its claims name, and runs only in a project whose git ignores the folder.

## Requirements

- [Vard](https://github.com/valzav/vard), which `charter`, `msw`, `hone`, and `distill` do not need. Vard needs Python 3.13 or later, and the skills run it with [uv](https://docs.astral.sh/uv/). The root of a project says which of two ways the project runs it:
  - from a pin in the project's own dependencies, which `spec` can add: `uv run vard`;
  - from a checkout of `valzav/vard` on `main`, where no other session works, which the environment variable `VARD` names: `uv run --project "$VARD" vard`. This is also the way when the root says neither.
- `git` and the GitHub CLI `gh`.
- Python 3.9 or later, for the programs of `status`, `audit`, and `foreman`. The program of `audit` that reads `vard.toml` runs on the Python of the Vard checkout.
- The [OpenAI Codex CLI](https://github.com/openai/codex), because `propose` and `apply` run their reviews with `codex exec`.
- Optionally [Herdr](https://github.com/herdrdev/herdr): inside a Herdr pane, `propose` runs each review in a pane of its own. `foreman` runs only in Claude Code, inside Herdr, in a Herdr 2 terminal, or in a T3 Code thread, and in a project whose `.gitignore` holds `.valcraft/`.
- Optionally Herdr 2, whose core is [herdr-core](https://github.com/herdrdev/herdr-core): in a terminal of a Herdr 2 space, `foreman` starts its workers as terminals of the core with `hc`, shown as tabs of the same space. They run the skills from the plugin root that `foreman` runs, and outlive its terminal.
- Optionally [T3 Code](https://github.com/pingdotgg/t3code): in a thread of a T3 Code project, `foreman` starts its workers as threads of the same project. The workers run the installed Valcraft plugin, with the project's default model in T3 Code.

## Install

Valcraft is one plugin, `valcraft`, for Claude Code and OpenAI Codex. A skill is invoked as `/valcraft:<skill>` in Claude Code and `$valcraft:<skill>` in Codex.

From a clone, run the install script. It needs `jq`.

```bash
sh scripts/install.sh
```

The script installs Valcraft in each of the two CLIs that is on `PATH`, or updates it where it is installed. Run it again to update. At the end it prints the commit each CLI has, and warns when the two differ. `--dry-run` prints the commands without running them.

To install by hand instead:

Claude Code:

```bash
claude plugin marketplace add valzav/valcraft
claude plugin install valcraft@valcraft
```

Codex:

```bash
codex plugin marketplace add valzav/valcraft
codex plugin add valcraft@valcraft
```

To install a specific release in Codex, add `--ref v<version>` to the `marketplace add` command. The marketplace then stays on that release when it is upgraded. To follow `main` again, remove the marketplace and add it without `--ref`:

```bash
codex plugin marketplace remove valcraft
codex plugin marketplace add valzav/valcraft
codex plugin add valcraft@valcraft
```

Do not also link the skill folders into a project's `.claude/skills/`: a project then sees two copies of each skill.

### From Valcraft v1

Valcraft v1 is archived at [valzav/valcraft-v1](https://github.com/valzav/valcraft-v1). It had this repository's name and the same plugin name, so the two cannot be installed side by side. The skills of this plugin are different.

In Claude Code, an installed v1 does not update to this plugin. Claude Code reports that the GitHub address may belong to somebody else, because this is a new repository under the old name. Remove the marketplace, which also uninstalls v1, and add it again:

```bash
claude plugin marketplace remove valcraft
claude plugin marketplace add valzav/valcraft
claude plugin install valcraft@valcraft
```

In Codex, an update replaces an installed v1 with this plugin.

To stay on v1 in either CLI, remove the marketplace `valcraft`, add `valzav/valcraft-v1` in its place, and install `valcraft@valcraft` again.

## Update

Run `sh scripts/install.sh`, or update by hand.

Claude Code:

```bash
claude plugin marketplace update valcraft
claude plugin update valcraft@valcraft
```

Codex:

```bash
codex plugin marketplace upgrade valcraft
codex plugin add valcraft@valcraft
```

An installation is a cached copy. Edits in a local clone do not reach it until you update.

## Foreman's claims

Two Foremen can work on one project, in two checkouts on one machine or on two machines. Each checkout has an id of its own, in `.valcraft/foreman/holder`. An item's claim is the ref `refs/valcraft/claims/<change name>` on origin, such as `refs/valcraft/claims/ph-1-03`. Origin holds one claim for an item at a time, and a claim that `claim.py` wrote names one id. Before every step on a plan item, a Foreman runs `claim.py take` for the item, and it takes the step only when the program says that its checkout holds the claim.

- A claim is no branch and no tag, and a `git fetch` with the settings of a new clone does not bring it. Its commit's message holds the holder's host name and the path of its checkout, which everyone who can read the repository can read.
- A claim stands for the whole item, until the item is built. Only the owner's word in a Foreman's session lets another checkout take a claim over or release it. A Foreman that runs unattended passes over an item that another checkout holds, and says so.
- A take-over changes the claim, stops nothing, and tells the earlier Foreman nothing. That Foreman's next `claim.py take` for the item gives `refused` while the other checkout's claim stands. A step that it has begun goes on, and so does a worker that it started. So before you say "take over", make sure that the earlier Foreman and its workers for the item no longer run. Otherwise two workers can be on the item.
- Two Foreman sessions in one checkout have one id, so the claim does not keep them apart. Neither does it keep apart a checkout and a copy of it that includes `.valcraft/foreman/holder`.
- A checkout that loses that file gets a new id. Its Foreman then passes over each item while the old id holds its claim. The owner can have that claim taken over or released.
- The checkout needs permission to write refs under `refs/valcraft/claims/` on origin.
- When `claim.py` gives `unreachable` for a take, Foreman takes no step on any item, tells the owner the item and the error, and waits. The program gives that result when origin does not answer, when git fails, and when origin refuses the write of the claim twice and shows the same claim as before after each refusal. A take whose reading of origin shows another checkout's claim gives `refused`, and Foreman passes over that one item.
- To list the claims, run `python3 <plugin root>/skills/foreman/scripts/claim.py list` in a checkout of the project.

A claim that stands on origin harms nothing when no Foreman works on the project. To clear every claim, when no Foreman runs, run this in a checkout of the project:

```bash
git ls-remote origin 'refs/valcraft/claims/*' | cut -f2 | while read -r ref; do git push origin ":$ref"; done
```

## Development

- `plugins/valcraft/` is the plugin. Installs copy only this folder, so keep development material such as `evals/` outside it.
- Load the skills from a clone without installing: `claude --plugin-dir plugins/valcraft`, then `/reload-plugins` after each edit.
- The evals are in [evals/](evals/README.md).
- The tests of the plugin's programs are in `tests/`: those of `skills/status/scripts/plan-status.py`, of `skills/foreman/scripts/hc-wait.py` and `skills/foreman/scripts/claim.py`, and of the two programs under `skills/audit/scripts/`. The plan files under `tests/plans/` are of invented products. Run the tests with `python3 -m unittest discover tests`. That needs Python 3.11 or later, because some tests load the eval harness. Each pull request runs them in `.github/workflows/test.yml`, and runs the tests of the plugin's programs on Python 3.9 too.
- Claude Code reads `plugins/valcraft/.claude-plugin/plugin.json`, which has no `version` field. Claude Code then keys its cache by the commit, so every pushed commit is a new version.
- Codex reads `plugins/valcraft/.codex-plugin/plugin.json`, and keys its cache by that file's `version`.
- Neither CLI bars a model from starting `apply`. The skill's description says that a person starts it, or Foreman on its approval record or for a plan item of direct work, and nothing enforces it. A start without Foreman's line is recorded in `approval.md` as a person's approval.
- The plugin, both marketplace catalogs, and both manifests use the one name `valcraft`.

## Release

1. Set `version` in `plugins/valcraft/.codex-plugin/plugin.json` to the new version, in the change that lands the release.
2. After that change merges, tag the merge commit `v<version>`, push the tag, and create a GitHub release from it.

## License

MIT. See [LICENSE](LICENSE).
