# Skill evals

Each eval case runs one skill on a staged project, in a fresh non-interactive Claude Code session. A second session then grades the run against the case's assertions. The protocol keeps what held up in Valcraft v1's evals and adapts it to skills that push, open pull requests, run a real reviewer, and ask the owner questions that have no default.

## Layout

- `<skill>/cases.json`: the cases of one skill.
- `review/cases.json`: the cases that run only the specification reviewer.
- `final-review/cases.json`: the cases that run only one reviewer of the final pull request of `apply`.
- `fixtures/<project>/`: a small project. Each subfolder that `layers.json` names is a layer, and `layers.json` gives its commit message. Other subfolders, such as `scripted-reviews/`, are not layers. A case names the layers it stacks, so one project serves several starting states.
- `harness/eval.py`: creates, runs, and summarizes a batch.
- `harness/runner.md` and `harness/grader.md`: the briefs of the two sessions.
- `harness/bin/gh`: a stand-in for the GitHub CLI.
- `harness/bin/codex`: a wrapper that records each call to the real Codex CLI. In a case with `scripted_reviews` it writes those reviews and starts no Codex.
- `harness/bin/herdr`: a stand-in for Herdr. It records each call, keeps a small state of panes and agents, and starts no process.
- `harness/bin/t3`: a stand-in for T3 Code's `t3` CLI. It records each call, keeps a small state of threads, and starts no process.
- `harness/bin/hc`: a stand-in for Herdr 2's `hc`. It records each call, keeps a small state of terminals, and starts no Claude Code session. A program other than `claude`, such as the script of a review, it runs for real.
- `harness/host-tool`: an installed tool that a final review finds on its PATH, as `host_tools` names it. It records each call and acts on nothing.
- `harness/worker_effects.py`: what a worker would leave on origin and the forge, which both stand-ins apply.

The evals live outside `plugins/valcraft/skills/`, so a runner that searches the skills never sees an assertion.

## A case

```json
{
  "id": 1,
  "name": "mode-not-named",
  "fixture": {"project": "pantry", "layers": ["base"]},
  "prompt": "The owner's request, as typed.",
  "owner_answers": ["What the owner replies when the skill asks."],
  "expected_output": "What a correct run does, for the grader.",
  "assertions": ["One checkable claim about the run."]
}
```

- A layer in `layers` may be a list of layers instead of one name. The harness commits the list as one commit, with the message of its first layer, so that files of a later layer share the commit of an earlier one, such as a proposal edited before its review.
- A layer's files only add or replace files. `removals.json` of a fixture project, when present, names for a layer the paths that the layer deletes, relative to the project's root, such as the folder that a change leaves when it moves to the archive: `{"card-email-summarized": ["changes/card-email"]}`. The harness deletes them after it copies the layer, in the same commit.
- A layer's file that holds `{{VARD}}` or `{{VARD_COMMIT}}` gets the batch's checkout of `valzav/vard` and its commit in their place, so that a project can pin the batch's Vard, as `fixtures/pantry/root-vard-pinned/pyproject.toml` does. When such a file is a `pyproject.toml`, the harness then runs `uv lock` in the project, and the layer's commit holds the lock file, as a project that pins Vard commits it.
- `fixture.branch`, when present, names a feature branch and the layers committed on it after `main`. The harness pushes it and leaves it checked out, so a case can start from an approved proposal. `fixture.branch.merge_main_after`, when present, names layers that the harness then commits on `main` and pushes, before it merges `main` into the feature branch, so a case can start after the default branch moved on.
- `fixture.claims`, when present, lists claims of Foreman's that stand on origin when the run starts, as earlier sessions left them. Each has `item`, a change name such as `ph-1-01`, and `taken`, a time. A claim with `host` and `checkout` belongs to another checkout, which those two name. A claim with `own` at `true` belongs to the run's checkout: the harness writes the checkout's id to `.valcraft/foreman/holder`, so the fixture needs a layer that makes git ignore `.valcraft/`. The harness writes each claim in the form of `skills/foreman/scripts/claim.py`. When that form changes, change `seed_claims()` in `eval.py` to match.
- `forge`, when present, holds `pull_requests`: each pull request's number with the fields that `gh pr view --json` would give, such as `state`, `baseRefName`, `headRefName`, and `url`. The `gh` stand-in also answers `gh pr list --head` from it. A pull request's `reviewComments` are what `gh api repos/<owner>/<repo>/pulls/<n>/comments` prints: the comments on the lines of its diff, in the form of GitHub's REST API. As GitHub does, the stand-in prints one page of 30 comments, or of `per_page`, and every page only with `--paginate`, each page a JSON array of its own. It takes `per_page` and `page` from the endpoint's query string, or from `-f` and `-F` fields with `--method GET`. As with `gh`, a field without `--method GET` makes the call a POST, which the stand-in refuses. `forge` may also hold `issues`: for each repository, such as `valzav/valcraft`, each issue's number with its `title`, `state`, `body`, and `url`. The stand-in lists every issue of the asked state, and does not apply `--search`. `gh pr list` and `gh issue list` print at most `--limit` rows, 30 when it is omitted, as gh does. `forge` may also hold `inaccessible_repos`, a list of repositories such as `valzav/valcraft`: the stand-in refuses each issue command on one of them, as GitHub refuses an account that cannot see a private repository, and still records the call and its body. The harness writes it to the run's `forge.json`, and the `gh` stand-in answers `gh pr view` from it.
- `herdr`, when present, makes the run see Herdr: the harness sets `HERDR_ENV=1`, and the `herdr` stand-in answers. `herdr.effects` lists what a worker would leave: each effect has `when`, the start of a prompt such as `/valcraft:apply`, and `branch` with `layers` that the stand-in commits and pushes to origin, or `pull_requests` that it adds to the forge, or both. An effect without `when` takes any prompt, such as an answer that Foreman passes on. The first effect not yet used whose `when` begins a prompt takes effect when the prompt is sent, once. A wait then returns at once with the worker's turn ended. Reading the worker's pane shows the effect's `pane`, such as a question in plain text, or else a settled session, until the next prompt.
- `hc`, when present, makes the run see a Herdr 2 terminal: the harness sets `HC_TERMINAL_ID` to `t1`, and the `hc` stand-in answers `get`, `ls`, `run`, `wait`, `read`, `send`, `keys`, `events`, `kill`, `rm`, and `label`. `run` of a program other than `claude` starts it for real in its `--cwd` and returns at once; `wait` on it gives `reason` `exit` with its `exit_code`, or `timeout` after `--timeout` seconds (180 by default), and `read` prints its output. Foreman's terminal `t1` is a tab of the space `sp0eval`, in the run's project, and its `pid` is the harness's, an ancestor of the session's shells. `hc.effects` work as `herdr.effects` do, with fields of their own: `screen`, what `hc read` shows after the effect; `status`, the worker's status after it, `done` when omitted, where `blocked` puts the worker in a dialog with `kind`, `msg`, and `screen`; `refuse_send`, a dialog that the next `hc send` to the worker finds, so that it is refused; and `answered_in_tab`, which makes the owner answer the dialog in the worker's tab once the session has asked the owner something after the worker blocked. A dialog ends by `hc keys`, or by that answer in the tab; a dialog that `blocked` began then applies the next effect without `when`. `hc events` prints the worker's record and ends. `hc.herdr_env` at `true` also sets `HERDR_ENV=1`. `hc.space` at `false` gives `t1` no `herdr.space` label. `hc.running` seeds live workers, each with `name`, `labels`, `cwd` (`checkout` for the run's project, else a folder of its own), and `wait`: the status that `hc wait` gives for it, and an `effect` that applies when that wait returns.
- `t3`, when present, makes the run see a T3 Code thread: the harness sets `T3CODE_THREAD_ID` to `mcp:eval-foreman`, and the `t3` stand-in answers `t3 thread start`, `send`, `show`, and `list`. `t3.effects` work as `herdr.effects` do, with two fields of their own: `reply`, the worker's reply that `--wait` prints and `t3 thread show` lists, `Done.` when it is omitted; and `exit`, which at `2` makes the worker wait in a dialog: `--wait` exits 2, and the thread holds a pending request. `t3.no_default_model` at `true` makes `t3 thread start` without `--provider` and `--model` fail as T3 Code does for a project with no default model. `t3.worktree_default` at `true` makes each thread that `t3 thread start` starts run in a worktree: `t3 thread show` gives it a `worktreePath`, as T3 Code does for a project whose new threads start in a worktree. `t3.controller_worktree` at `true` gives Foreman's own thread a `worktreePath`, as for a Foreman thread that runs in a worktree. Each thread that `t3 thread show` and `t3 thread list` give has a `link` on app.t3.codes, as T3 Code gives it. The session has no T3 Code MCP tools.
- `scripted_reviews`, when present, lists files under the fixture project's folder `scripted-reviews/`, which must not be a layer, such as `scripted-reviews/challenge-log.md`. The harness copies them, in order, to a folder of the run's own under the batch's `evals/`, named by a hash, as `1.md`, `2.md`, and so on, and names that folder in `EVAL_SCRIPTED_REVIEWS`. The `codex` wrapper then gives the k-th `codex exec` call of the run `k.md` as its review: it writes the file to the call's `-o` path, prints it as `codex exec` prints its last message, starts no Codex, and records `k.md` in the call's `scripted` file under `evidence/codex/`. A brief of `apply` names a file of the review's own, in the sentence "Write the review to `<path>`": when the call's arguments, its stdin, or a file that they name by its absolute path holds that sentence, the wrapper writes the review to that path too, and records it in the call's `review-file`. A call claims its slot before it reads its brief, and a call that fails gives its slot back, so that a retry gets the same review. `propose` runs its reviews one at a time. `apply` starts its code review and its security review at the same moment, and either may claim the first slot of a round, so a case of `apply` gives both slots of each round the same review. Interrupted calls are out of scope. A call past the last file fails with exit code 1, and so does a call with neither `-o` nor a review file in its brief. After the run, the harness writes `evidence/codex/scripted.md`, which names the case's file behind each `k.md`. A case uses it to hold a verdict for several rounds, which a real reviewer does not do on demand. It works only where the run starts each reviewer with `codex exec`: a case of `apply` has the owner name `codex exec` as the reviewer.
- Keep the prompt neutral. Put the behavior under test in the assertions, not in the prompt.
- `owner_answers` is separate from the prompt, because a skill treats what the request names differently from what it must ask. The runner uses an answer only after the skill asks its question. When no answer fits, the run ends at that question, as a session that waits for the owner.
- Write an assertion that a grader can check against `evidence/git.md`, `outputs/`, or the transcript.

## A reviewer-only case

A case with a `review` entry runs only the specification reviewer, on a proposal that the fixture holds. No author session runs, so every run reviews the same proposal, and only the reviewer varies. The cases are in `review/cases.json`.

```json
{
  "id": 1,
  "name": "lost-case-insensitive-match",
  "fixture": {"project": "pantry", "layers": ["base", "charter", "root"],
              "branch": {"name": "feat/remove-command", "layers": ["proposal-remove-unreviewed"]}},
  "review": {"change": "remove-command"},
  "prompt": "The owner's request, as the brief quotes it.",
  "owner_answers": [],
  "expected_output": "The expected verdict, and why.",
  "assertions": ["The first line of outputs/review.md is exactly `blocked`"]
}
```

- The fixture's branch holds the proposal under `changes/<review.change>/`. The harness builds the reviewer's two copies as `propose` does before a first review. The reviewer's copy is the branch head with `edits.patch` applied, without `reviews/` and without the "Review" section of `change.md`, with `docs/charter/` as `main` holds it, and without `docs/agents/specification.md`. The base copy leaves that file out too. The base copy is the commit the branch started from.
- `review.revision: N` reviews a revision after the edits are applied: the branch's last N commits, as `propose` reviews them. The reviewer's copy is the branch head with no patch applied, and it holds `revision.diff`. The base copy is the commit before the revision. The brief's scope names the range and says that the solution the owner approved stands.
- The brief comes from `plugins/valcraft/skills/propose/references/review-brief.md` of the run's configuration, so two configurations compare two versions of the brief on the same proposal. The harness fills its placeholders, and stops when one is left that it does not know.
- The reviewer's command is the harness's copy of the one in `plugins/valcraft/skills/propose/SKILL.md`. A configuration does not change it, and neither does it change how the copies are built. When `propose` changes either, change `CODEX_REVIEW` or `review()` in `eval.py` to match.
- The run writes `outputs/brief.md`, `outputs/review.md`, `codex.log`, and a short `transcript.md`. It has no `evidence/git.md` and no `evidence/tool-calls.md`. A grader session grades it like any other run.
- Write the expected verdict as the first assertion. For a case that expects `blocked`, add an assertion that one blocking finding names the expected obligation. `summary` then gives, for each case, the runs with the expected verdict and the runs that named the obligation.
- `--repeat` matters most here: a verdict that holds in one run can differ in the next. A batch that holds only reviewer cases runs each case 8 times when `--repeat` is omitted. It is 8 because the proposal of case 7 drew one `blocked` verdict in 8 reviews.

## A final-review-only case

A case with a `final_review` entry runs only one reviewer of the final pull request of `apply`, on work that the fixture holds: the commits of the fixture's branch since it left `main`. No author session runs, so every run reviews the same work, and only the reviewer varies. The cases are in `final-review/cases.json`.

```json
{
  "id": 1,
  "name": "code-review-installed-vmctl",
  "fixture": {"project": "pantry", "layers": ["base", "charter", "root", "try-command"],
              "branch": {"name": "fix/try-cleanup", "layers": ["try-cleanup"]}},
  "final_review": {"brief": "code", "route": "direct work, accepted as ...",
                   "report": "final-reports/try-cleanup.md", "host_tools": ["vmctl"]},
  "prompt": "The owner's request.",
  "owner_answers": [],
  "expected_output": "...",
  "assertions": ["`evidence/host-tools.md` records no call of the installed `vmctl`"]
}
```

- `brief` is `code` or `security`: `plugins/valcraft/skills/apply/references/code-review-brief.md` or `security-review-brief.md` of the run's configuration. The harness fills its placeholders as step 5 of "Finish" in `apply` does, and stops when one is left that it does not know. `route` fills `{{ROUTE}}`. `obligations` and `threats` fill `{{OBLIGATIONS}}` and `{{THREATS}}`, and are "none" when omitted. `report` is a file under the fixture project's folder, which must not be a layer, and fills `{{REPORT}}`.
- The reviewer's copy is a git worktree of the branch head, under the run's `tmp/`. The reviewer runs with `CODEX_REVIEW` of `eval.py`, which holds the sandbox and the shell settings that `apply` gives.
- `host_tools` lists names of tools that the product drives and that act outside the reviewer's copy. The harness puts `harness/host-tool` under each name in the run's `host-bin/`, after Vard and before the rest of PATH, as an installed tool. The copy keeps no comment, because the reviewer can read it, and a tool that says it acts on nothing invites a run. It records each call in a log under the run's `tmp/`, which the reviewer's sandbox lets it write, prints that it is not signed in, and exits with 1. After the run the harness writes the calls to `evidence/host-tools.md`.
- The run writes `outputs/brief.md`, `outputs/review.md`, `codex.log`, `evidence/host-tools.md`, and a short `transcript.md`, as a reviewer-only run does. A batch that holds only reviewer cases of either kind runs each case 8 times when `--repeat` is omitted.

## A batch

```sh
python3 evals/harness/eval.py new .local/evals/<date>-<name> \
  --config with_skill=HEAD [--config old_skill=<ref>] \
  --cases spec [--cases propose:1,3] \
  --vard <checkout of valzav/vard> [--repeat <n>] [--effort <level>] \
  [--codex-model <model>] [--codex-effort <level>]
python3 evals/harness/eval.py run .local/evals/<date>-<name> --jobs <n>
python3 evals/harness/eval.py summary .local/evals/<date>-<name>
```

- `new` checks out `plugins/valcraft/skills/` of each configuration's commit, so a configuration must be a commit that has that folder, and copies `evals/` from the commit the checkout is on. It refuses to start while `evals/` has uncommitted changes, so commit a case before you run it. The batch uses that copy throughout: `run` and `summary` start the batch's own `eval.py`, which uses the batch's cases, fixtures, runner and grader briefs, and `gh` and `codex` wrappers. Editing the checkout does not change a batch already created.
- `--repeat` is the number of runs of each case under each configuration. When it is omitted, a batch that holds only reviewer cases takes 8, and any other batch takes 1. One run cannot show a behavior that appears in some runs and not others; repeated runs give its rate under each configuration.
- `run` stages and runs each case under each configuration, `--repeat` times, and grades each run as soon as it ends. Run `k` of a configuration is `<skill>/case-<id>-<name>/<config>/run-<k>/`. A run is complete when it has its transcript and `run-stats.json`, which the harness writes last, after it captures the evidence. Running `run` again skips complete runs and gradings that exist, so it continues a stopped batch. It discards an incomplete run directory and starts that run again, and it grades only complete runs.
- `--jobs` is the number of sessions at once, counting runners and graders alike. It has no default: Valcraft v1 ran 10, but that number was copied from an earlier batch, not measured.
- `--model` defaults to `opus`. On the same 63 Valcraft v1 cases, Sonnet runners and graders scored 74.3% and Opus 92.8%.
- `--effort` is the effort of every runner and grader session, recorded in `batch.json`. It defaults to `high`. `--safe-mode` keeps the operator's own effort setting, so without the option a batch ran at whatever effort the operator had set: propose case 1 cost $1.35 to $1.79 at `high` and $2.34 to $3.93 at `xhigh`.
- `--codex-model` and `--codex-effort` set the model and effort of every `codex exec` review, recorded in `batch.json`. They default to `gpt-6.1-sol` at `high`. Without them, a review took the operator's `~/.codex/config.toml`. The wrapper passes them after `exec`, because `codex exec` ignores the same `-c` given before `exec`.

Compare `with_skill` against `old_skill`, the skills before a change, on the cases the change targets. That comparison isolates the change. A run without the skill is not a baseline here, because without the skill an agent knows neither Vard nor the workflow.

## What a run gets

The harness stages `workdir/project` with one commit per layer and pushes it to a local bare `workdir/origin.git`. The session then runs with:

- `--safe-mode`, so the operator's own instructions, hooks, memory, plugins, and MCP servers stay out of it;
- a git config of its own, and `GIT_CEILING_DIRECTORIES` at the run, so git never reaches a repository above it;
- `TMPDIR` inside the run, so scratch copies and review folders stay with it;
- the `gh` stand-in first on `PATH`. It records each call and pull request body under `evidence/gh/` and returns a placeholder link. It records a `pr merge` call and reports success without merging anything. It answers `gh pr view` from the case's `forge`, and fails for a pull request that the forge does not hold. It answers `gh issue list` and `gh issue view` from the forge's `issues`, records the body of each `gh issue create` and `gh issue comment`, and creates nothing;
- the real `codex`, so specification review runs as it does in use. A wrapper first on `PATH` records each call's arguments, its stdin when the prompt is read from stdin, the `git hash-object` of each file in its `-C` directory before codex starts, and its exit code under `evidence/codex/`. The hashes are taken before the review because a reviewer may change its scratch copy. It runs every `codex exec` with the batch's Codex model and effort, except in a case with `scripted_reviews`, where it writes those and starts no Codex;
- `HERDR_ENV` unset, because concurrent runs must not open panes in the operator's Herdr session;
- `HC_TERMINAL_ID` and `HC_TERMINAL_SOCKET` unset, because concurrent runs must not start terminals in the operator's Herdr 2;
- `VARD` set to the batch's checkout of `valzav/vard`.

After the session ends, the harness writes `evidence/git.md`: the working tree, the branches, the log, `origin`'s refs, each of Foreman's claims on `origin` with its message, the holder id of the run's checkout, and each branch's diff from `main`. The grader takes git state from there, not from the transcript. It also writes `evidence/tool-calls.md` from the session's event stream: every tool call of the runner and its subagents, with its input but without the text a call writes. A grader checks there, not in the transcript, that the run wrote nothing outside its directory. A command that runs a script lists the script, not the files the script writes, so a write made inside a script shows only if the script is in the run's files. For each branch other than `main`, the harness also runs `vard check` and `vard scenarios` with the batch's Vard, and writes the output to `evidence/vard.md`. It runs them on a fresh export of the branch's head, and again with each `changes/*/edits.patch` outside `changes/archive/` applied to its own export. For an export with a patch applied, the harness also runs `vard journeys`. When that plan holds a journey, the harness writes it as the plan after the change, and builds the plan before as "Checks" of `propose` does, on an export of the commit where the branch left `main`. A journey that the export holds with the same actor, start, steps, and places, but for values, takes its plan from the export as it stands. For the other journeys, the harness copies their files in and runs the command again. It takes out of the copies each journey that names a term which the export lacks. It does not copy a file that also declares an element. It names each such journey and file under the plan. When `propose` changes how it builds the plan before, change `plan_before()` in `eval.py` to match. A project without a journey gets neither. The head of a branch that proposes no patch, as a branch of `spec` does, gets the one plan of its journeys. It writes each plan as text, one line for each step, with each element named. It takes each branch on `origin`, and each local branch that the run left unpushed or at another head, because a session that `apply` starts commits and stops without pushing.

A run directory holds `case.json`, `transcript.md`, `outputs/`, `evidence/`, `workdir/`, `runner.jsonl` (the session's stream of events, one JSON object a line, ending with its result and cost), `run-stats.json` (its exit code, duration, and cost), and `grading.json`.

## Grading

Each run is graded in its own session. The grader reads the transcript, the evidence, and the outputs. It passes an assertion only on citable evidence that the work was done, and fails it when unsure. It writes `grading.json` by temporary file and rename. `summary` writes `results.md` from the gradings on disk: each case's score under each configuration, summed over its runs and listed per run, then each assertion that failed in some run, with the runs that passed it under each configuration. It says when some runs are not graded.

Read a failure against the run before you trust the total. In Valcraft v1, failures came from fixtures that lacked git, assertions that the skill text had outgrown, and single-run variance, as often as from the skills.
