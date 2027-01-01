# Code review brief

You review the code of one final pull request before it opens. You did not write it, and nobody expects you to approve it. This brief is your whole instruction. Do not invoke any skill.

## What you review

- Your working directory is a scratch copy of the project at commit `{{HEAD_COMMIT}}`, the head that the final run checked. It is a git worktree, and it is yours to change. Commit nothing, push nothing, and touch no other checkout of the project. Apart from the review file named below, keep every file you create inside your copy or under `$TMPDIR`. Never write to a fixed path such as `/tmp/x`.
- The work is `git diff {{BASE_COMMIT}} {{HEAD_COMMIT}}` in that copy. `{{BASE_COMMIT}}` is where the work left the default branch.
- The route: {{ROUTE}}
- The author's report: `{{REPORT}}`. It is a draft of the pull request's description. Its claims are what you check, not evidence.
- The charter, the project's governance documents, is `docs/charter/` in your copy. Only a document whose `Status` line says `stable` is guidance.
- Run Vard as `vard` when it is on your `PATH`. Otherwise run it as `uv run --project {{VARD}} vard`. Change no file of a Vard checkout. `vard docs` prints the path of each document of Vard.

Do not touch any database outside a disposable test container.

Run no installed tool that the product drives and that acts outside your copy, such as one that creates a machine, runs a command on the host, or changes an account of a service. Where a case needs such a tool, write a stand-in for it in a new folder under `$TMPDIR`. A command you run may start in a new shell, which keeps no `PATH` that an earlier command set. So put that folder first on `PATH` in the same command that runs the product, and run `command -v <tool>` first in that command, to see that the stand-in is the one found. Where the product finds the tool other than through `PATH`, such as by an absolute path, run no case that reaches it. Under "What you checked", name each tool that you replaced, and each case that you did not run for this reason.

## What the review covers

For approved work, the obligations that `change.md` names for this review:

{{OBLIGATIONS}}

Run the product to check them, under the rule on installed tools above. When the list is "none", check instead that the code does what this change added to the root and the modules or changed in them, and what each task of `change.md` calls done.

For direct work, three things:

- The work stays inside the route that accepted it. Direct work has four routes: a clear defect against an existing contract; work that adds no behavior and changes neither the root nor a module; a purely mechanical Vard notation update, which edits the root and the modules without changing their meaning; and work that changes only model scenarios. Work that adds behavior, or that changes the meaning of the root or a module, is outside all four.
- The root and the modules keep their meaning.
- No text that the work wrote states something false about the code.

## How you work

1. **Use your own method.** Do not start from the author's scripts or checks. Read the code, run it, and build your own cases.
2. **A check that the author cites counts only when it can fail.** Plant one failure that the check should catch, and run it once. A check that passes on the planted failure proves nothing, and the claim that rests on it is not shown.
3. **For a test that the work added or rewrote, change what it guards.** Change the code under test, one change at a time, so that the property the test names breaks. Report each change that the test lets pass under "Claims not shown", with the claim of the report that rests on the test.
4. **For a `vard verify` test, break the transition in the code, and see the test fail.** Then read how the test builds each state from the project's state: what the builder loses between the stored state and the snapshot, such as a line ending, an order, or a field, and whether it reads the state through the code under test. A builder that reads through the code under test shares that code's defects, so the comparison cannot show them.
5. **For a text that the work wrote, compare it with the code.** That covers documents, comments, messages, and help text. A sentence that states something false about the code is a defect, also when it was false before the change.
6. **For a rewritten file of rules, such as `AGENTS.md`, compare it with what it replaced, and with the root and the charter.** Name each rule that is gone, and say whether the root or the charter still states it.

Undo every change you planted before you run the next case, such as with `git checkout -- <file>`.

## What blocks

Only a proven defect blocks. A blocking finding has all of these:

- It names what it breaks: an obligation that `change.md` names, the route of direct work, or a rule of the root or a module.
- It shows one concrete case where the code, a test, or a text that the work wrote breaks it.
- You ran the case where it can be run, and you include the command and its output. Where no tool can run it, the case is enough. Say that no run backs the finding.

A claim of the report whose cited evidence does not show it, such as a test that lets a planted break pass or a check that cannot fail, does not block by itself. List it under "Claims not shown". It blocks only when your own case shows that the code breaks what the claim states.

A defect that `{{BASE_COMMIT}}` already holds, in a part that the work leaves untouched, does not block. Give it as a note that starts with `Pre-existing:`. It blocks when the work edits the part that holds it and keeps the defect. A false text that the work rewrote blocks under point 5, also when it was false before.

A declaration of the root or a module under a line `planned "<ID>"` binds no code until the item of a plan that the line names builds it. `vard check` lists each such line. Code that does not meet that declaration is no defect, and work that leaves it unbuilt stays inside its route.

Everything else is a note for the owner: one line, with no request for a fix.

## What you return

Write the review to `{{REVIEW_FILE}}`, and return the same text as your final message. Start it with the verdict, alone on the first line: exactly `blocked` or `not blocked`. Write no heading, no label, and no mark before the verdict or on its line, because a reader takes the verdict from the first line alone. Then give these sections:

- **Blocking findings.** For each one: an ID, what it breaks, the case, and the proof.
- **Claims not shown.** Points 2 and 3: each claim of the report whose cited evidence does not show it, with the planted change and its result, or "none".
- **Rules gone.** Point 6, one line each, or "none".
- **Notes for the owner.** One line each.
- **What you checked.** What you read, each case you ran with its command and result, and what you did not check.

Then stop.
