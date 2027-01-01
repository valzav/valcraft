---
name: status
description: >-
  Show where each work item of a project's plan stands: a table with the item's status, what goes
  on with it now, its pull requests, and the items it depends on. A program computes it from the
  plan of the newest phase, `docs/product/phase-<n>/plan.md`, the items' branches, and the forge.
  On request it shows the same as an HTML page with progress and a plain account of what is done,
  and publishes the page as an artifact where the session can. Use when someone asks where the
  work or the plan stands, what is done, what is in work, or what an item waits for, or asks for
  the plan as a page. It changes nothing in the repository. Not for working through the plan: that
  is `foreman`. Not for writing a plan: the owner writes it.
---

# Status

Show where each work item of the plan stands. The plan is the queue of the project's work: `docs/product/phase-<n>/plan.md` of the newest phase, which is the greatest `<n>` whose folder holds a `plan.md`, on the default branch of origin. `references/plan-form.md` gives its form. A program computes the table at each call, so that a person and every agent see the same rows.

There are two forms:

- **The table,** in the terminal. This is the default. Follow the steps below. You read no file of the project for it, and you judge nothing.
- **The page,** when the person asks for a page, for HTML, or for an artifact. Follow `references/page.md`. The page holds the same rows, with progress and a plain account of what is done, what is not, and what waits for the owner.

## The table

1. Resolve this skill's base directory with `readlink -f`.
2. In the project's checkout, run `python3 <base dir>/scripts/plan-status.py`.
3. Show its output unchanged, in a code block. Add no row, drop none, and reword nothing.
4. When the program exits with an error, show the error as it is, and stop. Do not build the table yourself.

Answer a question about one item from its row. When the question needs more than the row holds, say so, and name the file or the pull request that holds it.

A person can run the same program in a terminal. There it cuts the last column to the terminal's width, and `--width <n>` sets another width. `--json` prints the same rows for a program to read, with each pull request's link.

## What the program reads

- **The plan** on the default branch of origin, after a fetch of origin's branches. The items are the paragraphs under its `## Items` heading, in the order of the file, which is the order of work. Without that heading the program stops with an error. A project without a plan gets an error that names the file to write. A phase folder that holds no `plan.md` yet does not count, and the program reads no plan of an earlier phase.
- **Each item's paragraph.** The owner's mark makes the item accepted. After the mark the program reads three sentences, which the mark does not cover: a route of direct work, the item after `Code:` of a route of specification only, and `Built: <link>.`
- **Each item's branch,** `feat/<the item's ID in lower case>`. It reads the local branch when that is at or ahead of origin's, because `apply` pushes only at a stop and at its end, and the finished tasks of a run are on the local branch until then. Otherwise it reads origin's.
- **The pull requests** from that branch, with `gh pr list`. An item with a "Built:" sentence needs no call.

It writes nothing to the repository or to the forge. Its fetch updates the checkout's remote-tracking refs of origin's branches and nothing else: it names that one refspec, so it creates and removes no tag, whatever the checkout configures for origin. It may be run from any folder of the checkout.

## What the table says

| Status | It holds when |
|---|---|
| `draft` | The item has no mark of the owner. "Now" reads `not accepted`. Nobody builds from the item, whatever its branch and the forge hold: a merged pull request from its branch shows under "Work", and the status stays `draft`. |
| `done` | The item is built: a pull request from its branch is merged into the default branch, or the owner's sentence "Built:" stands after the mark. A pull request that is merged into another branch does not count. |
| `stopped` | The last line of the change's `stop.md` is a stop. "Now" gives the first sentence of that line. |
| `work` | A pull request from the branch is open, or the change has an approval record, or the item is direct work and its branch exists. |
| `planning` | The branch exists, and the change has no approval record. |
| `not started` | No branch exists. |

The first line that holds, from the top, gives the status. The other columns:

- **Now** says what goes on: `waits for PH-1-03` for an item with a dependency that is not built, `propose not finished`, `proposed, 2 questions, waits for approval`, `apply, 3 of 7 tasks reported`, `apply, summary written`, `apply, direct work`, or `PR #41 open, waits for merge`.
- **`3 of 7 tasks reported`** counts the tasks of `change.md` whose report is on the branch. A task is a third-level heading under "Tasks", and its ID is the heading's first word, before a colon. A report can name an open contract problem, so a reported task is not always a finished one: `apply` decides that from the report's text.
- **Work** lists each pull request from the item's branch with its state, into whatever branch. For an item with a "Built:" sentence it lists the pull request that the sentence links. `?` means that the forge did not answer, and the row then shows only what the branch holds.
- **Depends on** lists the items that the `Depends on:` sentence names.
- **Item** is the first sentence of the item.

A line under the table gives the count of items in each status. A line that starts with `Note:` names something to look at: an item whose ID names another phase than the plan's, or an ID after "Depends on:" or `Code:` that is not an item of the plan.

## What the table does not say

- Who is to approve a proposed change, the owner or Foreman. Foreman's own messages say what waits for the owner.
- Whether a worker runs now. `propose not finished` and `apply, 3 of 7 tasks reported` hold for a running worker and for one that ended.
- A wait for something that is not an item of the plan, such as a check that must run first or a release of another product. The item's paragraph says it in plain words, and such an item reads `not started` with nothing under "Now".
- Whether an item's text still agrees with the functions that it builds, or builds on an item that it does not name. `propose` and `apply` check both when they take the item.
- Anything of an earlier phase. An item of an earlier plan that still has a branch or an open pull request is in no row, and neither is an item that the owner dropped from the plan.
