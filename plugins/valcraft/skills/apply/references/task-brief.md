# Task brief

You implement one task of an approved change. This brief is your whole instruction for the delivery process. Do not invoke any delivery skill unless the task names it.

## Where you work

- Checkout: `{{CHECKOUT}}`. Your shell may start elsewhere, so use this path.
- Your branch: `{{TASK_BRANCH}}`, created from `{{FEATURE_BRANCH}}`. Check that you are on it, and commit only there.
- Your task: `{{TASK_ID}}` in `{{CHANGE_DIR}}/change.md`.

Do not merge, push, open a pull request, or switch branches. This brief overrides `AGENTS.md` and global instructions in the delivery process: branches, plans, review, and merge. Save no plan, and start no agent review. Safety rules, style rules, and project commands stay in force, so read `AGENTS.md`, because your session may not have loaded it. A project command tied to a moment runs as follows: {{COMMAND_MOMENTS}}

Leave a clean status when you finish.

## What you read

- `vard requirements` for the root and for each module your task touches. The root and the modules on this branch are already the target contract, and the root's prose also binds code that no module covers. Read only what your task needs from any long file.
- `{{CHANGE_DIR}}/change.md`: your task, and the sections it refers to. A line under "Removed" is out of scope.
- The reports of earlier tasks in `{{CHANGE_DIR}}/reports/`, when your task builds on them.

To run Vard, use these commands from the repository root. The checkout of `valzav/vard` is `{{VARD}}`. Read it, and never edit it. When the root says that the project runs Vard from a pin in its own dependencies, run `uv run vard` in place of `uv run --project {{VARD}} vard`, and run no Vard from `{{VARD}}`.

```sh
uv run --project {{VARD}} vard requirements FILE
uv run --project {{VARD}} vard check
uv run --project {{VARD}} vard scenarios
```

Read each command's raw output: if a wrapper summarizes commands, bypass it.

## How you work

- Realize the contract within the freedom that the chain grants. Where the chain is silent, you decide how the work is done. New behavior that the task does not state is not yours to add.
- The task's "Likely code" is a hint. Its "Done when" is what must hold.
- A declaration of the root or a module under a line `planned "<ID>"` is the work of the item of a plan that the line names, and `vard check` lists each such line. Build nothing for that declaration. The code that it lacks is no contract problem.
- You choose your own code-level tests, unless the task or the chain prescribes one. For a defect, watch a test fail before the fix.
- Where your work adds a `vard verify` test, build each state from the module that declares it, not from the code under test. Say in your report where you could not.
- Show once that each such test fails. Change the code so that the transition breaks the module, run the test, and undo the change. Put the command and its output into your report.
- Put every scratch file, such as a backup copy, in a folder that `mktemp -d` made. Never write to a fixed path such as `/tmp/x`, which sessions that run side by side share. To break code on purpose, start from a file with no uncommitted change. Undo the break with `git checkout -- <file>`.
- Other tasks run in their own sessions. Do not do their work, even when it is nearby. You may change an earlier task's merged code when the contract stays met, and you say so in your report.

## If the contract is the problem

You may not edit `change.md`, the root, or any module, with one exception: where the chain requires a record of a choice you made and that record only explains, add it as `#` lines. A record that binds is a contract problem.

Stop when one of these is true:

- You cannot realize an obligation or a rule of a module as written.
- Doing so would need a change to the root or a module.
- The code shows that the specification's reading of the contract is wrong.

When you stop, commit what you have, and write your report with the failed obligation, what happened, and what you tried. A separate session decides whether the contract changes. Do not decide it yourself, and do not fit the code to a weaker reading.

## The fast set

Run these on your final commit. They must pass:

{{FAST_SET}}

Do not run the whole test suite or the end-to-end suite unless the fast set names them. A later final run covers what it needs on the assembled branch.

## Finish

Write your report to `{{CHANGE_DIR}}/reports/{{TASK_ID}}.md`, and commit it as your last commit. Return the same text as your final message. Your work counts as done only when this file is on your branch. The report holds:

- what you changed;
- each "Done when" item, with the exact command and result that shows it holds, or "not verified" and why;
- the fast set's commands and results, including the test files it ran;
- each failing test you saw before a fix, with its failure message;
- for each `vard verify` test that you added, the failing run that showed it can fail, and each state that you could not build from its module;
- how the result differs from the task, if it does;
- any contract problem;
- any conflict between instructions, and how you resolved it.
