---
name: spec
description: >-
  Create a project's Vard specification from a PRD, a project description, or an existing codebase:
  the root, and modules for everything the project already has when the owner asks for it. The result
  is a reviewed pull request that writes the specification directly, with no change specification
  and no `apply`. Use when `vard.toml` is missing or has no `[project]` table. Not for new behavior on
  a project that already has a root: that is `propose`.
---

# Spec

Write a project's first specification on a feature branch, have it reviewed, run its final set, and open a pull request. You write no application code. The project has no accepted specification yet, so the branch holds the Vard files directly: there is no change specification, no `edits.patch`, and no `apply`. The owner approves by merging the pull request.

## Modes

- **Root only.** You write the root and no module. Modules come later: each `propose` change writes the modules for the areas it touches.
- **Full.** You write the root and a module for every area of the project: what the code does, and what the sources state for parts that have no code yet.

If the request does not name a mode, ask the owner which mode to use, and wait for the answer. Recommend root only.

## How this skill uses `propose`

This skill shares rules with `propose`. Resolve this skill's base directory with `readlink -f`, and read `../propose/SKILL.md` next to it. Its review brief is `../propose/references/review-brief.md`. If either file is missing, stop and tell the owner.

Follow these parts of `propose`:

- "Terms", "Order of instructions", "How this skill uses `charter`", and "Running Vard". This skill opens a pull request, which overrides "Open no pull request".
- Steps 2, 6, and 7 of "Start", and "Skills' revision".
- In "The edits": "Authority", "Whose words", "Obligations", "Scope", "Placement", "Model scenarios", "Stored data", and "Deletion test".
- In the full mode, "Journeys", as "Product documents and journey maps" of this skill says.
- "Final set" and the `vard scenarios` rules of "Checks".
- Steps 3 to 6 of "Review", its verdict rules, and the rule that only a proven violation blocks.

Two mappings apply throughout:

- Where `propose` writes something into `change.md`, write it into the pull request description.
- Where `propose` lists a question for the owner, ask the owner in this session and wait for the answer. A question here has no default. Record each answer in the owner's words.

## Start

1. Find the sources: the PRD or description the owner gives, the project's documents, and its code. "Product documents and journey maps" says which files under `docs/product/` are sources.
2. Read `vard.toml`. If it has a `[project]` table, tell the owner that the project already has a root and that new behavior goes to `propose`. Stop.
3. Read the charter, as step 2 of "Start" in `propose` says. Without a `stable` `docs/charter/authority.md` on the default branch, tell the person who started you to run `charter` first, and stop. Note the charter revision.
4. If the request names no mode, ask the owner, as "Modes" says.
5. Create the feature branch, and note the skills' revision.
6. Read the sources. In the full mode, read the code deeply enough to state what each area does. Find every path that can write stored values, including paths outside the obvious forms, such as agent tools and copied defaults.
7. In the full mode, read `references/full-mode.md`, and follow it from here to the review.

## Questions only the owner answers

Before you draft the root, ask the owner each of these that no source states in the owner's own words:

- the project's stakeholders, when the sources name none;
- the final run, the CI job or local command that runs the final set, and the minimum of every change's final set;
- whether a harness is required;
- how the project runs Vard: from a pin in the project's own dependencies, or from the checkout that the variable `VARD` names, a checkout of `valzav/vard`, on `main`, where no other session works. When the project's files already pin Vard, name the pin, and ask whether the project runs Vard from it;
- whether the final run starts an exploration of the interface in a browser, and how long one exploration runs, or that the final run has none. Ask it only when the sources name an interface that a browser shows. "Final set" of `propose` says what the exploration checks.

Offer a recommendation with each question, but do not write any of these into the root until the owner answers. Recommend no duration, and name none as a default: no rule gives one, as `propose` says.

When the owner chooses a pin that the project does not have, add it on the feature branch: the package `vard`, as a development dependency in `pyproject.toml`, from PyPI at the version that the owner names, or from the repository and at the commit that the owner names, with the lock file that `uv lock` writes. If the project has no `pyproject.toml`, `uv init --bare` makes one first. When the owner names neither a version nor a commit, recommend the newest release on PyPI. Name the files that the pin adds in the pull request description. They are the only files outside the specification that this skill writes.

Do not ask who decides changes to the specification, what is delegated to agents, or who checks that an obligation is wide enough. `docs/charter/authority.md` states them, and you read them there.

## Product documents and journey maps

A project may keep product documents under `docs/product/`: `brief.md` and `bet.md`, journey maps under `docs/product/journeys/`, and one folder for each phase of the product, `docs/product/phase-<n>/`, with `prd.md`, `plan.md`, and `launch.md`. An agent drafts them, and the owner may not have confirmed what they say. So none of them is a source until the owner takes it.

- **A document that the request names.** The owner hands it over, and it is a source like any other PRD. When the request names a file of `docs/product/`, the files of that folder that it does not name are not sources.
- **No document named.** When `docs/product/` holds a document and the request names none of them, ask the owner once, before you draft the root, which of them state the owner's requirements. Wait for the answer. Recommend the `prd.md` of every phase folder and no other. The question lists `brief.md`, `bet.md`, and the `prd.md` and `launch.md` of each phase folder, by path, as far as the project holds them. It lists no journey map and no `plan.md`: a plan orders the work and states no requirement of its own.
- **A document that is not a source** gives no requirement. Read it for context. Quote nothing from it in the root or in a module, give it no row in the inventory, and name it in the description as left out.
- **Marks.** A document may mark single statements, such as `_provenance: user-modified`. Do not use a mark to take one statement from a document that is not a source: the owner takes a document whole.

A journey map is a hypothesis, as "Journeys" of `propose` says, and never a source of a requirement:

- **Root only.** Write no journey, and quote nothing from a map. The description names the maps and says that the first journeys come from a request to `propose`.
- **Full.** Write the journeys after the modules, as step 9 of `references/full-mode.md` says.

## Where a requirement goes

- A requirement that Vard notation can state goes into a module: data, its rules, events, pages and their elements, and model scenarios.
- A requirement that only prose can state goes into a module when it completes one declaration. It stands in a `>` line under that declaration, such as how a board is dragged by keyboard.
- Every other requirement that only prose can state goes into the root: one that applies to more than one declaration or to the whole project, such as the visual design, accessibility, or a rule that every view or every failure follows.

In the root-only mode, the root quotes, in `>` lines, each requirement of the sources that belongs in a module, so that the specification holds every requirement the sources state. A module states it when a change writes its area.

## The root

Draft the root in prose, in `>` lines, from the sources and the owner's answers:

- what the project must achieve, and its stakeholders;
- the architectural decisions that matter;
- the requirements that "Where a requirement goes" puts into the root;
- how the specification splits into modules;
- the fast commands, the minimum of the final set, and the final run. A CI job that runs Vard gets it as the root says: it installs the project's pin, or it clones Vard itself;
- how the project runs Vard, as "Running Vard" of `propose` reads it: from the pin, with the command, or from the checkout that `VARD` names;
- where it names the final run, the exploration with its duration, or that the final run has none, when the owner answered that question. When the final run that the owner named cannot start it yet, the rule says that the next change of that interface adds it to the final run;
- the file of stories, when the project has one, as "The file of stories" below says;
- whether a harness is required.

**The file of stories.** The skills that take an item of a plan find the functions that it builds only through a rule of the root, as "A function" of `../status/references/plan-form.md` says. So the root of a project that has a file of stories names it: the file, or the files, the form of the heading that carries a story's number, and, for several files, which of them holds the functions of an item.

- A `prd.md` in a phase folder, `docs/product/phase-<n>/prd.md`, is a file of stories when it holds its functions under headings that carry a number, such as `### F3. <name>`. Write the rule for such files, as `plan-form.md` words it for one file in each phase folder, with the form of the heading as the files hold it. Write it also when the owner took no `prd.md` as a source: the rule says where the stories stand, and it takes no requirement from them. A `prd.md` without such headings is no file of stories.
- For any other file, write the rule only when the owner names the file as the project's stories. Ask nothing about it otherwise.

The rule is yours to word, and "Sources of the root" says so, with the path of each file that it names.

The root names no decision maker, no delegation, and no checker of obligation width. Those stand only in `docs/charter/authority.md`.

Write only what the sources and the owner's answers support. Every `>` line binds at once and older code may not meet it, so narrow a rule's scope where needed.

Add the `[project]` table to `vard.toml`, with patterns that find the root and every module.

## Modules in the full mode

- Write one module for each area, as the root splits the specification. Each module reaches the root through `as`.
- State what the code does. "Where a requirement goes" decides what goes into a module. The rules of "The edits" in `propose` set placement within the modules and detail.
- Where a document and the code disagree, the module follows the owner's rule for disagreements, which step 2 of `references/full-mode.md` asks for.
- Where the code looks like it breaks its own intent, ask the owner which one the module states.
- Where the sources describe a part that has no code yet, write it in a module as they state it. Name it in the pull request description as something a module requires and the code does not do. It adds behavior, so a later `propose` change builds it.
- Write model scenarios by the rule in `propose`, for every event in the modules.

Collect the questions of one area, and ask them together before you finish that area. `references/full-mode.md` sets the order in which the modules are written.

## Scratch files

Put every scratch file, such as a backup copy or a draft, in a folder that `mktemp -d` made. Never write to a fixed path such as `/tmp/x`, which sessions that run side by side share.

To break a file on purpose, such as to see a check fail, start from a file with no uncommitted change. Undo the break with `git checkout -- <file>`, so that you need no backup copy.

## Checks

Run from the repository root, as "Running Vard" of `propose` says for the way that the root names:

```sh
uv run --project "$VARD" vard check
uv run --project "$VARD" vard scenarios    # when the specification holds a scenario or a journey with a check
```

`vard check` must list every file of the specification, with no problem. Both must pass before review. If one cannot pass, stop, and give the owner its exact output.

## The pull request description

Draft it in a file outside this checkout. It has these sections:

- **Request.** The request and the mode, with the owner's words quoted.
- **Owner's answers.** Each question you asked and the owner's answer, in the owner's words. When the owner picked an option that you worded, quote the question and the option, and say that you worded them, as "Whose words" in `propose` says.
- **Sources of the root.** For each `>` paragraph of the root, the document section, code path, or owner's answer that supports it. Mark wording you drafted as yours.
- **Modules.** Full mode only. What each module states. Then each requirement that a module states and the code does not meet, with:
  - the source or the owner's answer that states it;
  - where the specification states it;
  - where the code falls short, at the commit you read;
  - its origin: the requirement stood in the sources when the code was written, or the owner added or changed it after the code was written, such as in this session's answers, or the code was never written.

  The origin sets the route of the later work. A defect in code that was meant to meet the requirement is direct work for `apply`. The rest adds behavior and goes to `propose`, as "Direct work" in `apply` says. List apart each requirement that rests on your application of an owner's answer to a case the answer does not name, and say so for each.
- **Inventory.** Full mode only. Each row of the inventory with its place, as `references/full-mode.md` says.
- **Paths that write the values.** Full mode only. What you found in the code.
- **Journeys.** Write "none" when the project has no journey map. In the root-only mode, name each map, and say that no journey is written and that the first journeys come from a request to `propose`. In the full mode, give what "Journeys" and "Journey plans" of "The change specification" in `propose` ask for, with these differences:
  - Each journey stands in full, with its result from `vard scenarios` and the owner's answer on its order.
  - The project has no specification before this one, so each journey has one plan, and no plan before.
  - The modules state what the code does, so a way that the plan shows as long, and a step that the plan marks `unserved`, is a report here and changes no module.
- **Product documents.** Each document of `docs/product/` that is a source, and each that is left out, with the request's words or the owner's answer that decided it. Write "none" when the folder holds no document.
- **Stored data.** Stored rows that may already break a rule you wrote, and what the owner decided for them.
- **Not verified.** Each obligation of the root that no run in the final set proves. A session other than the author should check it against the code.
- **Final set.** The set, the final run that runs it, and what it leaves out.
- **Removed.** One line each.
- **Conflicts.** Each conflict between instructions, and how you resolved it.
- **Checks run.** Each command and result, with the Vard revision, the project revision, and the skills' revision, and whether any of these trees is dirty.
- **Review.** Written after the last round: each round's verdict, its findings and how each was resolved, and the reviewer's notes for the owner. In the full mode, give these for each scope.

## Review

1. Commit the specification on the feature branch, and note the commit.
2. Copy `references/review-brief.md` of `propose` outside this checkout, and fill in its placeholders:
   - `{{TARGET_COMMIT}}` is the commit from step 1, and `{{BASE_COMMIT}}` is the branch's base commit.
   - `{{CHANGE_FILES}}` is `spec-notes.md`.
   - `{{CHARTER_REVISION}}` is the charter revision you noted.
   - `{{REQUEST}}` is the owner's words of the request, quoted exactly, and nothing else. `{{ACCOUNT}}` is your account of what was asked: the mode, the sources, and your reading.
   - `{{SCOPE}}` in the root-only mode: "the whole specification. The project has no accepted root or modules. Compare the target root with the sources: `<paths>`, and with the owner's answers in `spec-notes.md`."
   - `{{SCOPE}}` in the full mode: one text for each scope, as "Review by area" in `references/full-mode.md` says. Fill one brief for each scope.
3. Follow steps 3 to 6 of "Review" in `propose`, with these differences:
   - The scratch copy is `git archive` of the commit, with `docs/charter/` at the charter revision you noted. Skip the lines that remove reviews, remove the "Review" section of `change.md`, apply a patch, and create a reviews folder. Copy the draft description, without its "Review" section, into it as `spec-notes.md`.
   - The reviewer writes to `<run>/review-<n>.md`, outside this checkout, or in the full mode to `<run>/review-<scope>-<n>.md`. Commit no review file.
   - In Herdr, title the pane with `--source valcraft-spec`.
   - Remove the reviewer's terminal in Herdr 2, or close its pane in Herdr, once the review file exists and you have read it.
4. Act on the verdict. In the full mode, follow "Review by area" in `references/full-mode.md` instead.
   - **`not blocked`:** go to "Final run".
   - **`blocked` in round 1:** fix the proven violations and commit. Run round 2: a full and fresh review at the same scope. If a fix would break another obligation of the root, do not make it, and treat it as a blocker from round 2.
   - **`blocked` in round 2:** ask the owner about each finding. Make the edit each answer asks for and commit it. An edit that records the owner's decision gets no third round. Then go to "Final run".

## Final run

1. Run `git fetch`. If the default branch moved since you branched, merge it into the feature branch, and run "Checks" again.
2. Run `git push -u origin feat/<name>`.
3. Run the final set by the final run that the root names, on the pushed head. A local command runs in a clean checkout of the pushed head.
4. If a Vard command fails, fix the specification, commit, and run the final set again. If another command fails, you may not fix it, because you write no code. Give the owner the exact output. The owner decides whether the root changes or the project's code needs a `propose` change first.

## Finish

1. Write "Review" and the final run's results into the description.
2. Open a pull request from the feature branch into the default branch, with the description as its body. In the full mode, a description longer than GitHub's limit moves sections into comments, as `references/full-mode.md` says.
3. Post each review file as a comment on the pull request, in order.
4. Tell the owner the pull request's link, the mode, the reviewer's notes, and in the full mode what the modules require and the code does not do. In the full mode, tell the owner that the list becomes work only as items of the plan of the newest phase, `docs/product/phase-<n>/plan.md`: the owner writes them by hand in the form of `../status/references/plan-form.md`. You write no plan. Say that merging the pull request approves the specification. Stop.
