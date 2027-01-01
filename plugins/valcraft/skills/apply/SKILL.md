---
name: apply
description: >-
  Implement an approved change specification, or work that needs none, and take it to a final PR
  that the owner merges. A person who starts this skill approves the change specification on the
  current feature branch. Foreman starts it only on an approval record that Foreman wrote, or for a
  plan item of direct work. No other session starts it. It also resumes a stopped run from its
  files.
---

# Apply

Turn an approved change specification, or work that needs none, into a final PR. You do not merge that PR unless `docs/charter/authority.md` delegates the merge in advance.

## Terms

- **Charter:** the project's governance documents under `docs/charter/`. Only a document with the status `stable` on the default branch is guidance.
- **Owner:** the authority that `docs/charter/authority.md` names for the domain of a question or a decision. For this skill that is most often the authority for changes to the specification.
- **Root:** each file that `roots` names in the `[project]` table of `vard.toml`, plus every project file it brings: what `vard requirements` prints for that file, apart from files marked `external`.
- **Module:** every other file that the `[project]` patterns list.
- **Planned mark:** the line `planned "<ID>"` under a declaration of a Vard file. It says that the code does not meet the declaration yet, and it names the item of a plan that will build it, as `planned "PH-2-03"` does. A declaration that a planned mark covers is a planned declaration. `vard check` lists the marks of the project, and section 10.6 of the notation says what a mark covers.
- **Fast set:** types, lint, `vard check` without a file, tests of the affected code, and `vard verify` for the task's events where a harness exists. The project defines the commands for types, lint, and tests, in the root or in `AGENTS.md`, and they decide whether the tests of callers run. Add no others. If the project names none, choose them from its scripts and name them in the report.
- **Final set:** the checks that run once, on the feature's final head.
- **Final run:** the run of the final set. It is the CI job that the root names, or a local command that the root names as the final run.

## Order of instructions

From highest to lowest: the owner's direct instruction, the `stable` documents of the charter, the `as` chain, this skill, then `AGENTS.md` and global instructions. The charter says who decides and what is wanted, and the chain says what the product must do. This skill overrides the lowest level only in the delivery process: branches, plans, review, and merge. Safety rules, style rules, and project commands stay in force. You decide where the delivery process ends. Note each conflict in the report. A conflict inside the chain goes to a fresh `propose` session.

A project rule that ties a command to a moment follows the root, when a `>` line there names the moment. Otherwise you choose the moment and note the conflict.

Push only where this skill says: a stop, a resume, and "Finish". Task branches stay local.

## Running Vard

The root may say how the project runs Vard, where it names the fast commands: from a pin in the project's own dependencies, or from the checkout that the variable `VARD` names. Read it before you run Vard.

- **The root names a pin.** Run Vard from the pin, in the folder where the command runs: this checkout, or a scratch copy. Each command of this skill becomes `uv run vard ...`, or the command that the root gives. Run no Vard from `VARD`.
- **The root names the checkout, or says neither.** Run Vard from the checkout that `VARD` names, as the commands below show.

`VARD` names a checkout of `valzav/vard`, on `main`, where no other session works. When the commands need it and it is unset, ask the owner.

```sh
uv run --project "$VARD" vard check        # from the repository root, over the project
uv run --project "$VARD" vard scenarios
uv run --project "$VARD" vard requirements FILE
uv run --project "$VARD" vard docs         # the paths of Vard's documents
```

Read each command's raw output: if a wrapper summarizes commands, bypass it. `vard docs` prints the path of each document of Vard, one path on a line. Run it in the same way as the other commands, so that you read the documents of the Vard that you run. The notation is `language-reference.md`. Read the sections you need. Section 4 covers application models, section 10 files and imports, and section 11 scenarios.

`vard scenarios` without a file ends by listing each event that has `ensures` and no scenario with a `then` line other than `then admitted`. It exits 0 with that list, so read the list.

## Scratch files

Put every scratch file, such as a backup copy or a draft, in a folder that `mktemp -d` made. Never write to a fixed path such as `/tmp/x`, which sessions that run side by side share.

To break a file on purpose, such as to see a check fail, start from a file with no uncommitted change. Undo the break with `git checkout -- <file>`, so that you need no backup copy.

## Where you start

Read the change's files first. A stopped session leaves everything you need in them.

If `vard.toml` is missing or has no `[project]` table, stop and tell the owner that `spec` must create the root first.

**Charter.** This skill reads and writes the charter by the rules of the `charter` skill. Resolve this skill's base directory with `readlink -f`, and read `../charter/references/consult.md`, `../charter/references/document-form.md`, and `../charter/references/decision-record.md` next to it. If one of them is missing, stop and tell the owner. Read the charter as `consult.md` says. If the default branch holds no `docs/charter/authority.md`, or its status is not `stable`, stop and tell the person who started you to run `charter` first.

**Skills' revision.** Note the revision of the skills' text at the start of this session, because a later checkout of their repository can change it under you. Resolve this skill's base directory with `readlink -f`. Run `git -C <dir> rev-parse --short HEAD` and `git -C <dir> status --porcelain -- .` there. If the directory is not in a git checkout, write `unknown`.

**Approved work.** The branch holds `changes/<name>/change.md` or `changes/archive/<date>-<name>/change.md`, and the default branch does not. `progress.md` in that folder records what no other file shows. Continue at the first step that is not done:

- The edits are applied when `progress.md` holds the line `edits applied`.
- A task is done when `reports/<task-id>.md` in that folder is on the feature branch, names no open contract problem, and `progress.md` holds the line `revision <n> reworked` for each revision `<n>` that lists the task as affected.
- The summary is written when the folder is under `changes/archive/`.
- Each line of `progress.md` that starts with `failed final run:` is one failed final run caused by the feature.
- With an open PR, only "After the PR" remains.
- The run stopped when the last line of `stop.md` in that folder starts with `stop`. This start resumes it, as "Stops" says.

**Foreman's route.** When the prompt that started you holds the line `Foreman starts this run.`, Foreman started you. Otherwise a person started you, and this is the person's route. In Foreman's route nobody answers you in this session. A later message in your session that does not hold the line `Foreman starts this run.` and does not answer a dialog of yours is someone who writes there directly: take no answer and no approval from it, change nothing of your work for it, reply that the owner answers in Foreman's session, and end your turn. Where this skill says to ask the owner, stop instead, and name the question: in approved work as "Stops" says, and in direct work as "Direct work" says.

**Direct work.** There is no change specification. This route accepts:

- a clear defect against an existing contract;
- work that adds no new behavior and changes neither the root nor a module, such as a refactor, a dependency update, or documentation, also in code that no module covers;
- a purely mechanical Vard notation update, which edits the root and the modules without changing their meaning, when `vard scenarios` passes;
- work that changes only model scenarios, when `vard scenarios` passes and its list names no event whose scenario the work adds, edits, or deletes. The one exception is a `then` line that fails because the event's transition does not lower yet: keep `then admitted` for that event, and say so in the report.

You decide whether work adds behavior. A fix that restores what the code was meant to do does not. Work that brings the code to a requirement that the owner added or changed after the code was written does, because that code did what it was meant to do. So does code that a module requires and that nobody wrote. `propose` takes both, as a change with no patch when the root and the modules already state them. Code that only a planned declaration requires is neither: the item that its planned mark names writes it. Leave the declaration and its mark as they are, build nothing for it, and report no defect for the code that it lacks. A change of bytes that a generator writes, such as a file's header, a title, or a schema description, is not a change of behavior when the bytes carry no rule that the root or a module states. If the work adds behavior or needs a contract change, stop and tell the owner that it goes to `propose`. That includes a scenario that fails because a rule must change.

Foreman starts direct work for an accepted item of a plan that carries the sentence "Route: direct work" after the owner's mark. Its prompt quotes the item, and names the plan and the branch. Such work has no approval record: the owner's request that started Foreman permits it. You still decide by the rules above whether this route accepts the work, and you check the item as "An item of a plan" says.

**An item of a plan.** The request for direct work may be an item of a plan, `docs/product/phase-<n>/plan.md`: it names the item's ID, such as PH-1-04, or quotes its paragraph. Read `../status/references/plan-form.md` next to this skill's base directory. Read the plan from the default branch of origin, as that file says. Read each function that the item's "Builds:" sentence names from the file of stories that the root names, as "A function" of that file says, and find none through the folder of the plan. Stop before you change a file, and say what you found, when one of these holds:

- The plan there does not hold the item, or the item's paragraph holds no mark of the owner. The item is not accepted, and the person who started you does not stand in for the mark.
- The item has a "Builds:" sentence, and its functions cannot be read: the root names no file of stories, or its rule leaves two files that hold the item's number. Say which. The item waits until the root's rule names the one file that holds them. Direct work changes no root, so you do not add the rule, and you do not ask for the file as `propose` does.
- The item's text disagrees with a function that its "Builds:" sentence names, or the file of stories holds no function of that number. Quote both texts.
- An item of its "Depends on:" sentence is not built. The item waits until that item is built.
- The item's text builds on another item of the plan that its "Depends on:" sentence does not name, or on other work that the default branch does not hold. Name the item or the work. The item waits until the owner adds the dependency or narrows the item, also when that other item is built.

An item of direct work never reaches `propose`, so no other session makes these checks. Ask the owner no question about them: an answer in this session changes no plan, no file of stories, and no root. Where the list names no other end of the wait, the item waits until the owner changes it. Otherwise work on the branch `feat/<the item's ID in lower case>`, such as `feat/ph-1-04`: the merged pull request of that branch is what shows that the item is built. You still decide by the rules above whether this route accepts the work.

Create a branch from the default branch, unless you are resuming on one. In Foreman's route, use the branch that the prompt names, and resume on it when origin holds it. Read `references/task-brief.md`, and follow its "What you read", "How you work", and "The fast set" yourself in this session. Then follow "Finish" without its summary. In direct work, anything that "Finish" sends to a fresh `propose` session goes to the owner instead.

When direct work stops before its pull request, commit the unfinished work on its branch. The commit message says what is done and what is left. A session that resumes on the branch reads that message first. In Foreman's route, the message also says why the run stopped, with the question for the owner when there is one. Make the commit on the branch that the prompt names, also when nothing is left to commit, with `git commit --allow-empty`. Then push the branch, so that Foreman reads the stop from origin.

## Approved work

1. **Check the approval.** In Foreman's route, `changes/<name>/approval.md` must be committed on the feature branch. If it is not, stop. In the person's route, go on: you write the record in step 4. When "Revisions" in `change.md` holds a revision, also follow "The approval of a revision".
2. **Check the proposal against its review.** Follow "The reviewed proposal".
3. **Take the owner's answers.** A question in `change.md` that names no default must be answered before you go on: when the owner did not answer it when starting `apply`, ask and wait. An answer given when starting `apply` answers its question, and replaces the question's default when it has one. A question without an answer takes its default. The owner may also answer a question later, or change an answer, while the change is open: take that answer the same way when you resume. An answer that changes the edits goes to a fresh `propose` session first. Where the branch holds no approval record yet, that hand-over comes before step 4, and the record names the last review commit of the revision.

   In Foreman's route, the answers are the decision records on the feature branch, which Foreman wrote from the owner's answers. No default takes effect, because only the person who starts `apply` accepts a default. A question in `change.md` that has no record on the branch stops the run.
4. **Write the approval record.** Follow "The approval record".
5. **Record the answers.** Follow "Recording the owner's answers".
6. **Apply the edits.** Run `git apply changes/<name>/edits.patch`, then `vard check` and `vard scenarios`. Create `changes/<name>/progress.md` with the line `edits applied`. Commit as `Apply the approved edits of <name>`. This commit is the reference point for how the result differs from what was approved. If the patch does not apply or either command fails, go to a fresh `propose` session. A change with no patch skips `git apply` and makes the same commit.
7. **Run the tasks.** Follow "Tasks".
8. **Finish.** Follow "Finish".

## The reviewed proposal

`apply` runs the proposal that the reviewer read. Check this at every start while the change's folder is `changes/<name>/`. Once the folder is under `changes/archive/`, skip the check.

1. Find the last review commit: `git log -1 --format=%H -- changes/<name>/reviews/`. `propose` commits each review file in a commit of its own, so the change's files at that commit are the ones the reviewer read. When the command prints nothing, the change had no review, and there is nothing to compare.
2. Compare `edits.patch` and `answers.md` by their hashes, against the files in the working tree, because `git apply` reads the working tree and a change need not be committed. Run `git rev-parse <commit>:changes/<name>/edits.patch` and `git hash-object changes/<name>/edits.patch`, and the same for `answers.md`. Two equal hashes mean that the file did not change. So do two errors, when neither the commit nor the working tree holds the file. When the commit is in a shell variable, write `${c}:changes/...`: zsh reads `$c:c` as a modifier of the variable.
3. Compare `change.md` line by line. Write `git show <commit>:changes/<name>/change.md` to a file in a folder that `mktemp -d` made, and run `diff` on that file and `changes/<name>/change.md` in the working tree. Read its raw output.
4. Stop when `edits.patch` or `answers.md` changed, or when `change.md` changed anywhere other than in these places:
   - the sections "Review" and "Revisions";
   - a question with no default that holds a finding, a challenge, or a dispute of the review, which `propose` adds under "Questions for the owner" after the last round.

   The stop names each file that changed, and for `change.md` each section.

A revision that `propose` makes for you is reviewed as a delta, so it moves the last review commit and passes this check.

## The approval record

`changes/<name>/approval.md` says who approved the proposal, on what basis, and at which commit. A fresh session reads from it that the change is approved. Once it is committed, never edit or remove it.

In Foreman's route, Foreman writes it before it starts you, as Foreman's own approval or as the owner's approval in Foreman's session. In the person's route, write it yourself when the feature branch holds none, after you take the owner's answers and before you record them. Keep a record that the branch already holds, also one that Foreman wrote.

```markdown
# Approval of <name>

- Approver: <"the person who started `apply`", "Foreman", or the owner by name, when the owner approved in Foreman's session>
- Route: <"a person's start" or "Foreman's start">
- Basis: <in the person's route: "Starting `apply` approves the change specification on this branch.", then the answers given at the start, by question number, or "No answer was given at the start." In Foreman's route: the rule of `docs/charter/authority.md` that lets Foreman approve, by its ID, and for each question of `change.md` the decision record that answers it; or, when the owner approved in Foreman's session, the owner's words there, with the date.>
- Approved commit: <the last review commit, or, for a change with no review, the last commit that changed `changes/<name>/`>
- Date: <YYYY-MM-DD>
```

Commit the record alone as `Approve <name>`.

## The approval of a revision

A revision that `propose` makes after the approval changes what was approved. Its review is no approval. So decide again whether the approval covers the change as revised: the proposal with every revision in "Revisions" so far. Do this at every start while the change has a revision, and each time a fresh `propose` session that you started returns with a revision, under "Contract problem", "Finish", or anywhere else, before you go on. When the branch holds no approval record yet, skip this section: the record that step 4 of "Approved work" writes covers the change with every revision so far.

1. Take the latest approval record on the branch: `approval.md`, or the `approval-revision-<n>.md` with the highest `<n>`. It covers the revisions that "Revisions" held at its approved commit. When "Revisions" holds no revision beyond those, the record covers the change: write nothing and go on. Otherwise its approver did not approve the revisions after them.
2. Read the rules of `docs/charter/authority.md` on the default branch that say who approves a proposal, with what each delegation excludes. Apply them to the change as revised.
3. The approval covers the change when those rules let that approver approve the change as revised, or when they name nobody who approves a proposal. The approver of a record that the person who started `apply` wrote is "the person who started `apply`". Those rules let such an approver approve a change unless they reserve its approval to a named person. When the approval covers the change, write nothing and go on.
4. Otherwise the latest revision needs an approval of its own, from the person whom those rules name. Its number `<n>` is that of its heading in "Revisions".
   - **In the person's route,** ask the person in this session, and wait. Name the revision, the rule by its ID, and the person it names, and say what the revisions after the latest approval change in the root and the modules. On a yes, write `changes/<name>/approval-revision-<n>.md` in the form of "The approval record", with the approver whom the rule names, and as the basis the rule's ID and the reply in this session, quoted, with the date. The approved commit is the last review commit. Commit the record alone as `Approve revision <n> of <name>`. Without a yes, stop, as "Stops" says.
   - **In Foreman's route,** stop, as "Stops" says. The line names the revision by its number, the rule by its ID, and the person it names: `stop <date>: revision <n> needs the approval of <person> under <ID>: <what it changes>`. Foreman writes the record.

Never edit or remove a record of a revision's approval once it is committed, as with `approval.md`.

A stop here comes before the rework that the revision lists. A run that resumes on the record finds that rework still to do, because a task that the revision lists is not done until `progress.md` holds the revision's line.

## Stops

`changes/<name>/stop.md` keeps every stop of approved work and every resume, so that a session other than this one can read why the run stopped. Never remove a line, and never remove the file.

- **A stop** is each point in approved work where this skill says to stop, or to go to the owner. Three cases write no line: the end of the run after "Open the PR", a stop of "Where you start", which comes before the approved work, and, in the person's route, a question that you ask in this session and wait for. When you are on a task branch, commit its work there, and switch to the feature branch. Append one line: `stop <YYYY-MM-DD>: <the reason, with the question for the owner when there is one>`. Commit only `stop.md` as `Stop <name>`, and push the feature branch. Then say the same reason to the person or to Foreman.
- **A resume.** When a start finds that the last line of `stop.md` is a stop, append one line before you go on: `resume <YYYY-MM-DD>: <the answer or the change that this run resumes on, or "nothing new">`. Commit only `stop.md` as `Resume <name>`, and push the feature branch.

`stop.md` moves to `changes/archive/` with the rest of the folder when you write the summary. A stop or a resume after the summary appends its line to `stop.md` there.

## Recording the owner's answers

No answer of the owner may be lost when the change is archived, so each one becomes a decision record in the charter. Write the records before you apply the edits, under `docs/charter/decisions/` on the feature branch, in the form of `decision-record.md`. Record an answer that comes later when you take it.

- Write one record for each question in `change.md` that the owner answered, and one for each question whose default took effect.
- Write none for a point in `answers.md`: the charter already answered it.
- Write none for a question that already has a record on this branch, unless the owner has answered it since that record. A record names its question under "Sources", so a session that resumes finds it there.
- **An answer after a record.** The owner answers a question whose default you recorded, or changes an answer you recorded. A record on this branch is not accepted until the merge, so replace it: delete the earlier record of that question, and write the record of the new answer. The earlier record must not reach the default branch, because it no longer says what the owner decided.
- **A stated answer** is recorded in the owner's words. When the owner picked an option that `change.md` worded, the record quotes the question and the option, and says that the author of `change.md` worded them. Its scope is the scope the owner accepted: the one the question proposed, when the owner agreed to it, or the one the owner named. A plain yes to the question as `change.md` words it, with its proposed scope, agrees to that scope. When the question reached the owner in other words that left the proposed scope out, the owner accepted no scope. When the owner accepted no scope, the scope is this change only.
- **A default that took effect** is recorded as `accepted by default`, with this change as its scope.
- A question that names no default and has no answer gets no record. You stopped at it in step 3.

Commit the records as `Record the owner's answers on <name>`. With nothing to record, make no commit.

The records are part of the final PR. They become guidance when it merges, and that merge is their acceptance. Who may merge it depends on their scope, as "Finish" says.

## Tasks

Save no plan. Task merges get no agent review.

Change no file under `docs/product/`, and no file of stories that the root names, in a task or in direct work. A mark of the owner in one of those documents counts only because the owner merged it, and the mark covers the functions that its item builds.

**No tasks.** When `change.md` sets none, go to "Finish".

**One task.** This session does the work on the feature branch. Read `references/task-brief.md`, and follow it yourself, with the feature branch as your branch.

**Several tasks.** This session only starts and merges them. They run one at a time, in the order `change.md` sets. For each task:

1. Run `git switch -c <feature-branch>--<task-id> <feature-branch>`. The name cannot use a slash after the feature branch's name, because git refuses a branch inside another branch's name.
2. Fill in `references/task-brief.md`, and start a fresh subagent with it. The root may name another implementer.
3. Read the result from the branch: its changes and `changes/<name>/reports/<task-id>.md`. A subagent can end without delivering its final message, so do not rely on that message.
   - If the branch holds no report, start the task again on the same branch.
   - If the report names a contract problem, follow "Contract problem". Do not merge.
4. Run the fast set yourself on the branch's head. If it fails, start the task again on the same branch, and give the session the failure.
5. Merge with `git switch <feature-branch>` and `git merge --no-ff <task-branch>`. The feature branch stays green on the fast set after each merge.

**Rework of a revision.** A revision in "Revisions" lists the tasks it affects. When every task that it lists has run since the revision's commit, again or for the first time, and its work is on the feature branch, append the line `revision <n> reworked` to `progress.md`, with the revision's number, and commit it. A task that needed no change of code still ran, and still counts. Until the line is there, the tasks that the revision lists are not done.

You may split a task that turns out not to fit one session, or join two that fit one. Report this in the PR. Work returns to `propose` only when a module must change.

## Contract problem

A task has a contract problem when it cannot realize an obligation or a rule of a module as written, when the work needs a change to the root or a module, or when the code shows that the specification's reading is wrong. The session that got stuck does not decide.

1. Commit the unfinished work, and keep it. With several tasks it stays on the task's branch. Switch to the feature branch.
2. If the summary is already written, move the folder back to `changes/<name>/`, delete `summary.md`, and commit, so that `propose` sees the folder.
3. Start a fresh subagent that follows the `propose` skill. Give it the failed obligation, what happened, and what was tried.
4. Read the outcome from "Revisions" in `change.md`:
   - **Implementation error.** Run the task again with the contract unchanged.
   - **Revision.** `propose` committed it to the feature branch. Follow "The approval of a revision" before you rework anything. Then rework the tasks it lists. To reuse a kept branch, merge the feature branch into it first, then start the task again on it. Merged tasks stay unless the revision affects them.
   - **Question.** Ask the owner, and stop, as "Stops" says. When you resume with the answer, record it as "Recording the owner's answers" says.

When the owner stops a feature partway, start a fresh `propose` session to narrow the edits to the finished part. Rework what it lists, and take the branch to the final PR. The remainder becomes a new feature.

## Finish

1. **Synchronize.** Do this once, right before the final run. Run `git fetch`, and merge `origin/<default-branch>` into the feature branch. A local copy of the default branch can be behind. Do not rebase or force push.
   - A conflict in the root or a module goes to a fresh `propose` session. Run `git merge --abort` first, name the conflicting files in the hand-over, and try the merge again after its revision.
   - A code conflict stays with you.
   - Read what the merge brought into the root and the modules. If it is unrelated to this change, continue. If it is affected or you are unsure, go to a fresh `propose` session. Unchanged target files alone do not show that the proposal still holds.
   - Run the fast set. If the merge brought changes to the root or a module, also run `vard scenarios`. A failure goes to a fresh `propose` session, because both sides can pass alone and fail together.
2. **Verify cross-cutting obligations.** On the assembled branch, check each obligation that spans tasks or parts of the system, as `change.md` says. In direct work, check those the work touches. Tasks can pass separately and fail together, so check the relationship itself.
3. **Write the summary** (approved work only). Move `changes/<name>/` to `changes/archive/<date>-<name>/`. Write `summary.md` in that folder. Commit both as `Summarize <name>`, before the final run, so that the head does not change afterward. The folder is dated history, and it binds nothing. The summary is in the past tense, because a later change can make a present-tense statement about the code false. This covers every statement about the code and what it does, also inside a clause, and what stayed unverified: write "the command printed an error", not "prints", and "the old path still accepted an empty name", not "accepts". Before you commit, read the summary for a present-tense verb about the code. Put each one you find in the past tense. It holds the request in plain words, the affected contracts and obligations of the root, what changed after approval and why, and what stayed unverified. It cites no run results. A decision that must keep applying belongs in the root or a module. The owner's answers are in their decision records, so the summary names each record and does not restate it. Under the heading `## Review findings`, the summary gives one line for each blocking finding of the specification review, from the review files in the folder: `- Review finding: <the kind of mistake, as the review names it>. <What was wrong, and what fixed it.>` When a review names no kind, name it yourself in a few words. When no round blocked, or the change had no review, write "None." under the heading.
4. **Run the final set.** Push the feature branch. Start the final run that the root names on that head, the way the root or `change.md` says:
   - If a push starts a CI job, it has started. Find its run with `gh run list --branch <branch> --commit <head>`, which may need a few tries, and start no other. Its link is its result.
   - If a CI job runs on request, use `gh workflow run <job> --ref <branch>`. This works only when the workflow file is on the default branch. Its link is its result.
   - If the root names a local final run, run it in a clean checkout of the pushed head. When it is several commands, run them in the order the root gives, and stop at the first that fails. Save the whole output to a file outside the repository. Start the file with the date, the commit, and one line for each command that ran, with its exit code. Put the commands' output after those lines. That file is its result, and the report names its path.

   Approved work runs the final set that its archived `change.md` names. Direct work runs the root's minimum plus what the task needs. If the root names no final run, or it cannot start, stop and go to the owner. Do not replace a CI job that the root names with a local run. Wait for the run to end, and keep its result. If it fails, follow "When a final run fails".
5. **Get code review and security review, if they apply.** The final PR gets code review when the root requires it, the owner asks, or `change.md` named an obligation for it. It also gets one when you would merge it yourself, as step 6 says, and it changes code: a source file, a test, a script, or a configuration file that the product or its checks run. The final PR gets a security review when it gets code review and changes code. It also gets one when the root requires it or the owner asks for it. The two reviews are two fresh sessions with two briefs: code review asks whether the code does what the work claims, and security review asks what a person can do through the code that the project does not mean that person to do. Each works in a scratch copy of its own, so start them at the same time. The root may name the reviewer of each.
   1. Draft the report in a file outside this checkout.
   2. Make a scratch copy of the pushed head for each review, outside this checkout: `git worktree add --detach <dir> <head>`.
   3. For code review, copy `references/code-review-brief.md` outside this checkout, and fill in its placeholders. `{{HEAD_COMMIT}}` is the pushed head, and `{{BASE_COMMIT}}` is the output of `git merge-base origin/<default-branch> <head>`. `{{ROUTE}}` is "approved work, the change `<name>`, in `changes/archive/<date>-<name>/`", or "direct work, accepted as" followed by the route that accepted it. `{{OBLIGATIONS}}` is each obligation that `change.md` names for code review, quoted, or "none" when it names none, and in direct work. `{{REPORT}}` is the draft, `{{REVIEW_FILE}}` a new file in a folder that `mktemp -d` made, and `{{VARD}}` the checkout that `VARD` names, or the review's scratch copy when the root names a pin.
   4. For security review, copy `references/security-review-brief.md` outside this checkout, and fill in its placeholders. `{{HEAD_COMMIT}}`, `{{BASE_COMMIT}}`, `{{ROUTE}}`, and `{{VARD}}` are the same as in the code review's brief. `{{THREATS}}` is the "Threats" section of the archived `change.md`, quoted whole. It is "none" in direct work, and when `change.md` has no such section. `{{REVIEW_FILE}}` is a new file of its own in a folder that `mktemp -d` made.
   5. Start a fresh session for each filled brief, in the scratch copy of its review. When it is `codex exec`, prepare Vard first, as `propose` does, because its sandbox blocks `uv`'s cache: run `uv sync --quiet --project "$VARD"`. Start it with `PATH="<VARD>/.venv/bin:$PATH"`, `--sandbox workspace-write -c sandbox_workspace_write.exclude_slash_tmp=true`, and `-c allow_login_shell=false`, so that it can run this `vard`, and write only its copy and `$TMPDIR`, as the brief says. Without `allow_login_shell=false`, `codex exec` runs each command in a login shell, whose startup files can put another `vard` first. When the root names a pin, run `uv sync --quiet` in the review's scratch copy instead, and put `<the copy>/.venv/bin` on `PATH` in place of `<VARD>/.venv/bin`.

      A review has a verdict when its session wrote the review file in this round, and the file holds `blocked` or `not blocked`, alone on its first line. Before a session starts, and before it goes on in a later round, move the review file of the earlier round aside, so that an earlier verdict does not count for this head. A session that ends without a verdict gave no review: it refused the brief, it failed, or it wrote the file in another form. Start a fresh session once more, in the same scratch copy, with the review's brief filled for the head of this round. Make the scratch copy anew at the same path first: run `chmod -R u+w <dir>`, `git worktree remove --force <dir>`, and `git worktree add --detach <dir> <head>`, so that the copy holds that head and no file of the earlier session, also none that git ignores, such as a build. The first command lets git remove a folder that the earlier session left read-only. When the root names a pin, run `uv sync --quiet` in the copy again. When that session also ends without a verdict, or cannot start, the review did not run in this round: start no third session for it. A session of `apply` that resumes starts the round's reviews again, and counts no reviewer session of an earlier run.

      Put the verdict and the findings of each review in the report. Move each claim that the code review lists under "Claims not shown" to "Not verified", or add evidence that shows it.
   6. A round is one review of the same head by each review that the PR gets. A round blocks when either of its reviews blocks. Answer the findings of a blocked round in one commit titled `Answer review round <n>`, where `<n>` is the round's number. Then each reviewer session reviews the later commits: move its scratch copy to the new head first. Both reviews then hold for the new head, also when only one of them blocked. A review that did not run in the blocked round has no verdict on the earlier commits. Move its scratch copy to the new head, fill its brief again for that head, and start a fresh session, which reviews the whole work. The final set runs again on the new head.

      Count the rounds from the titles `Answer review round <n>` on the branch, so that a session that resumes counts them too. When round 3 blocks, do not answer its findings: stop and go to the owner, with each open finding and the review that raised it. Each fix answers its findings, and a later round can still find a smaller defect in the fix, so the loop has no end of its own. The owner chooses between answering the findings with a number of further rounds, and opening the PR with the findings open. When the owner allows further rounds, end the message of the commit that answers the blocked round with the line `Rounds allowed: <m>`, where `<m>` is the number of the last round that the owner allowed. A session that resumes takes the last such line on the branch as the limit, or 3 when the branch holds none. When the last round that the owner allowed blocks, stop and go to the owner again in the same way. When the owner chooses to open the PR, open it as step 6 says, and list each open finding under "Reviews" in the report.
   7. Remove each scratch copy with `git worktree remove`.
6. **Open the PR.** Open it into the default branch, with the report as its description. Then stop. The owner merges, unless a `stable` rule in `docs/charter/authority.md` delegates the merge in advance, in which case merge as it says. A merge of the final PR is a squash, unless the root names another method.

   Merge a PR that changes code only when neither its code review nor its security review blocked on the PR's head commit. A PR that the owner let open with open findings blocked there, so it is the owner's to merge. When a reviewer session of either review cannot start, or a review did not run on the PR's head commit because no session gave a verdict, do not merge: the PR is the owner's to merge, and your last message says why.

   A final PR that changes a file under `docs/charter/` is the owner's to merge whatever is delegated, because that merge is the acceptance of the change to the charter. One change under `docs/charter/` is excepted: a decision record that this PR adds, whose `Scope` line reads "The change `<name>` only." Such a record answers nothing outside this change. These still make the PR the owner's to merge:

   - a record with a wider scope, because it will answer later questions in the owner's place;
   - an edit or a deletion of a file under `docs/charter/` that the default branch holds;
   - any other new file under `docs/charter/`.

   When the PR is the owner's to merge for one of these, say so in your last message, and name the file.

   A final PR that changes a file under `docs/product/`, or a file of stories that the root names before or after the change, is the owner's to merge whatever is delegated, and no change of such a file is excepted. The product documents hold the owner's marks, such as the mark that accepts an item of a plan, and the file of stories holds the functions that such a mark covers. So a merge by an agent would put a mark, or the words that a mark covers, on the default branch without the owner. Say so in your last message, and name the file.

## After the PR

If the default branch moves after the final run and the new commits touch none of the feature's files, the PR can merge without another run. Otherwise synchronize and run again. This is the one exception to synchronizing once.

## When a final run fails

When the root names a local final run and the project also has a CI job, a failure of that job on the final head that the feature caused is a failed final run.

- **Outside the change.** The same test fails on the default branch, or infrastructure failed. Go to the owner. Do not fix it. It does not count as a failed run.
- **A code error in the feature.** Fix it on the feature branch. In the same commit, add a line to `progress.md` in the archived folder: `failed final run: <what failed>`. In approved work, where the fix changes what `summary.md` says, bring the summary up to date in that commit too: what changed after approval and why, and what stayed unverified. The summary may say that a final run failed and what it found. It still cites no output, link, or path of a run. The head changes with the fix, so the rule that the summary is committed before the final run does not forbid this. Run the fast set, then a new final run.
- **A contract problem.** Follow "Contract problem".

After 3 failed final runs caused by the feature, stop and go to the owner, who chooses between fixing further and changing the approach. Direct work has no `progress.md`, so count them from the final runs' results on the branch, leaving out failures outside the change.

**An exploration by a browser.** A final run may hold an exploration of the running product by Bombadil, as "Final set" of `propose` says. Exit code 2 of its command is a violation of a property, and a failed final run. Its output names the property and the state that broke it, and its trace file holds the actions that led there.

- Never start the final run again to get a pass. Bombadil explores at random, so a second run can miss a fault that the first one found.
- A fresh exploration that passes on the default branch does not show that the feature caused the fault, because it reaches other states. To learn whether the default branch has the same fault, replay the trace there: `bombadil browser test --reproduce <trace file> <origin>`, with the other options of the exploration, and without `--time-limit`, `--exit-on-violation`, and `--output-path`. A replay writes a trace of its own, to a temporary file when the command names none. With the exploration's `--output-path` kept, the replay fails, because Bombadil does not replace an existing trace file.
- After a fix, replay the trace against the fixed product. Exit code 0 shows that those actions no longer break the property. Then start a new final run, as after any fix.
- A replay ends with exit code 1 when the product no longer follows the trace. That result shows neither a violation nor a pass.
- Keep each trace file with the run's result.

## The report

You write the report, and it is the PR description. Run results are cited only here. In approved work, the summary is the report's stable part, so reuse its text.

- **Outcome,** in plain words.
- **Difference from what was approved,** measured from the commit that applied the edits. Include changes to the split. Direct work has none.
- **Decisions recorded.** Each record that this PR adds under `docs/charter/decisions/`, with its kind, `stated` or `accepted by default`, and its scope. Say that merging the PR accepts them, and name each record whose scope makes the PR the owner's to merge, or write "none".
- **Lessons.** Give this section the heading "Lessons", in these words, because the `temper` skill finds the pull request by it. Write one line for each thing below that happened in this work: `- Lesson: <the kind, in a few words>. <What happened, and what closed it.> Source: <source>.` The line ends with its source: what a case below asks you to name or quote goes in the text before `Source:`, because `temper` adds the outcome after it. Name the kind as a class of mistake that another change could make, such as "a case of the request is lost", and not by this change's subject. When nothing below happened, write "none" under the heading. You close no cause here: after the merge, the owner runs `temper`, which reads these lines.
  - The owner answered or corrected something after the work started, and the work changed. Source: `owner`. Name the decision record when one holds the answer.
  - A round of the specification review blocked: one line for each `- Review finding:` line of the summary. Source: `specification review`.
  - A challenge of the specification review made the author rework the solution: one line for each challenge that a `- decided:` line of "Review" in the archived `change.md` marks `Reworked`. Lines of several rounds give one line when `propose` counts them as one challenge: they name the same element, or the same other solution. A materially different other solution for the same element is a new challenge, and it gives a line of its own. Name the kind of challenge as the line names it. Source: `specification review`. A defended challenge that the rounds closed gives no line. A dispute gives no line either: the owner's answer stands in its decision record, which `temper` reads.
  - The code review blocked: one line for each blocking finding. Source: `code review`.
  - The security review blocked: one line for each blocking finding. Source: `security review`.
  - A final run failed, and the feature caused it. Source: `final run`.
  - The run stopped, a task had a contract problem, or you started a task again. Source: `stop`.
  - A rule of a Valcraft skill was unclear, contradicted another rule, or could not be followed as written. Source: `skill`. Name the skill, and quote the rule.
- **Charter left to update.** Each document of the charter that the work leaves out of date, with what is out of date. In approved work, these are the documents that `change.md` names. When there is nothing, write "none". The owner passes this to the `charter` skill.
- **Planned.** Run `git diff origin/<default-branch>...HEAD -- '*.vard'`, and name each planned mark that it adds or removes, with its declaration and its item, or write "none". For each mark that it adds, say that the code does not meet the declaration until that item is merged. The owner then reads at the merge what stays unbuilt.
- **Generated bytes.** Each change of bytes that a generator writes, which you counted as no change of behavior, with what changed. Otherwise write "none".
- **Contract files** (direct work only). Run `git diff --name-only origin/<default-branch>...HEAD`, and name each file of the root and each module in its output, or write "none". Name the route that accepted the work, and say why it needs no change of meaning in the root or a module. A forgotten edit and a deliberate absence then look different.
- **Cross-cutting obligations of the root,** each with what checked it on the assembled branch.
- **Verified.** Each claim cites a run result: a CI job's link, a final run's saved output, or `vard verify` output. It states the property that the run actually checked, and names any skipped test, known finding, or uncovered part that touches the obligation. A command's success does not show conformance by itself. A `vard verify` result is cited with what showed that its test can fail. A cited run names the Vard revision and the project revision, and whether either tree is dirty. An exploration by Bombadil is cited with its duration and the properties that it checked. It shows that none of them failed in the states that it reached, and it shows no obligation of a module.
- **Not verified.** Every claim without a cited run. Say which of them code review covered, and that the others had no fresh review.
- **Reviews.** For the code review and for the security review: its verdict, the commit it read, and each blocking finding with what closed it. A finding that the owner let the PR open with is marked open, with the owner's choice. For the security review, also its line for each threat of `change.md`. When the security review gave a verdict, and the section "What you checked" of its review starts with the line `No case was run.`, say that its verdict rests on reading the code, and that no run backs it. When a review did not run, say so, and say what each of its sessions did: it could not start, or it ended without a verdict, with what it said or wrote. For a security review that did not run, say that the code has no verdict of a security review. Where no session of it started, say also that no session looked at the code as an attacker would.
- **Checks.** The fast commands, if you chose them. The final set: what ran, and what did not. The skills' revision of this session, and in approved work the one under "Checks run" in `change.md`. If they differ, say so.
- **Conflicts** between instructions, and how you resolved each.
