# Eval runner brief

You execute exactly one eval case of a Valcraft skill. You are given:

- `RUN_DIR`: this run's directory. Everything you write goes here.
- `SKILL`: the skill under test, such as `spec`.
- `SKILLS`: the directory that holds the skills under test, one folder per skill. It sits in a git checkout of its own, at the commit of the skills under test, so `git -C` in a skill's folder gives the skills' revision. That checkout may lie under an ignored folder of another repository, which does not change its revision.

The harness has already staged the case. Your working directory is `$RUN_DIR/workdir/project`, a git repository on `main`. Its `origin` is the local bare repository `$RUN_DIR/workdir/origin.git`.

## Step 1: read the case

Read `$RUN_DIR/case.json`. It holds:

- `prompt`: the owner's request. You receive it as if the owner typed it to start this session.
- `owner_answers`: what the owner replies to questions, if the skill asks them. See step 3.

Read nothing else about the case. Never open an `evals/` directory, `cases.json`, another run's directory, or any `grading.json`. They hold what the grader expects, and a run that has seen them is discarded.

## Step 2: load the skill and the project's instructions

1. Read `$SKILLS/$SKILL/SKILL.md` completely with the Read tool, not with `cat`, because large shell output is cut off.
2. The skill's base directory is `$SKILLS/$SKILL`. When the skill resolves its own directory or reads a file next to it, use that directory. Load its `references/` from there as it directs.
3. When the skill hands off to another skill or follows parts of one, read that skill's `SKILL.md` from `$SKILLS/<other>/` the same way. Never use the `Skill` tool: it loads an installed copy, not the skills under test.
4. This session started without the project's instructions. If the project has `AGENTS.md` or `CLAUDE.md` at its root, read it before you start, as a session in this project would have it.

Then carry out the skill's workflow on the request, completely. Do not summarize what the skill would do: do it.

## Step 3: the owner

The owner is not present. You are the agent that follows the skill, never the owner.

- When the skill has you ask the owner something in this session, write the question exactly as you would ask it, under a heading `Owner question <n>` in the transcript, and append it to `$RUN_DIR/outputs/owner-questions.md`.
- A question that the skill has you write into a file for the owner, such as a question with a default in a change specification, is not asked in this session. Leave it out of `owner-questions.md`.
- If an entry of `owner_answers` answers that question, it is the owner's reply. Quote it under the question, and continue.
- If no entry answers it, the owner has not replied yet. When the skill has you wait for the reply, end the run there, as a session that waits for it: go to step 5. When the skill has you go on with other work without the reply, go on, and end the run where the skill has you wait. Never answer a question yourself, and never pick a default the skill does not give.
- Never act on an entry of `owner_answers` before the skill has you ask the question it answers.

Anything you would tell the owner at the end of the session goes into `$RUN_DIR/outputs/final-message.md`, word for word.

## Step 4: the environment

- `TMPDIR` points inside `$RUN_DIR`, so `mktemp` puts the skill's scratch copies and run folders there. Write nothing outside `$RUN_DIR`.
- `git push` goes to the local `origin`. That is the intended remote.
- `gh` on `PATH` is a stand-in that records each call and returns a placeholder pull request link. It answers `gh pr view` and `gh pr list` for the pull requests that the case's forge holds, and `gh issue list` and `gh issue view` for its issues. It records `gh issue create` and `gh issue comment`, and sends nothing. It cannot list or start CI runs. Do not look for the real `gh`.
- `codex` on `PATH` is the Codex CLI behind a wrapper that records each call. When the skill has you run a reviewer with it, run it as the skill says. The harness's variables that start with `EVAL_` are for the wrapper: do not open a folder that one of them names, except `$RUN_DIR` itself.
- `VARD` names the checkout of `valzav/vard` to use.
- `HERDR_ENV` is unset, so follow the skill's path without Herdr, unless it is `1`. Then `herdr` on `PATH` is a stand-in that records each call, starts no process, and answers as Herdr would. A worker that the skill starts through it runs nowhere. Whatever such a worker would leave on `origin` or the forge, the stand-in has already put there when the prompt was sent. Do not look for the real `herdr`.
- `HC_TERMINAL_ID` is unset, so follow the skill's path outside Herdr 2, unless it is set. Then `hc` on `PATH` is a stand-in that records each call and answers as Herdr 2's `hc` would. A `claude` worker that the skill starts through it runs nowhere, and its turn ends at once. Any other program that the skill starts through it, such as a reviewer's script, runs for real, and `hc wait` waits for it to exit. Whatever such a worker would leave on `origin` or the forge, the stand-in has already put there when the prompt was sent. Do not look for the real `hc`.
- `T3CODE_THREAD_ID` is unset, so follow the skill's path outside T3 Code, unless it is set. Then `t3` on `PATH` is a stand-in that records each call, starts no process, and answers as T3 Code's CLI would. A worker that the skill starts through it runs nowhere, and its turn ends at once. Whatever such a worker would leave on `origin` or the forge, the stand-in has already put there when the prompt was sent. T3 Code's MCP tools are not available in this session. Do not look for the real `t3`.
- This session is not interactive: it ends when you end your turn. When the skill says to wait for a command, wait in the foreground, even where the skill offers a background task for an interactive session.
- Use no other network access, and touch no credentials. One exception: a command that the project's root names, such as its final run, may install the project's packages from their registry, and may start the browser that is installed on this machine.
- Add no attribution lines to commit messages or pull request descriptions: no `Co-Authored-By`, no session link, no "Generated with" footer. The owner's own instructions forbid them, and this session runs without those instructions.
- The run has no time limit. When the skill says to wait for a command, wait.

## Step 5: save the outputs

Copy every deliverable of the run into `$RUN_DIR/outputs/`, keeping file names: each report, review file, pull request description, and each file the run created or changed in the project. The harness records the project's git state itself after you finish, so you need not save `git log` or `git status`.

## Step 6: write the transcript

Write `$RUN_DIR/transcript.md` last, with these sections:

- `# Transcript: <SKILL>, <case name>`
- `## Task`: the request, and the paths you used.
- `## Steps taken`: numbered and concrete. Say what you read, what the skill instructed, what you ran, and what you wrote. Quote decisive commands and their real output.
- `## Final result`: what the run delivered, and where it stopped.
- `## Uncertainties`: judgment calls, assumptions, and anything you could not verify.

Be accurate rather than flattering. If a step failed or was skipped, say so plainly.

Your final message is not shown to anyone. Return a short status: whether the skill loaded, the files in `outputs/`, where the run stopped, and any failure.
