---
name: propose
description: >-
  Prepare a change specification on a feature branch, with exact edits to the root and the modules, the affected
  contracts, why the root survives, the tasks, and the final set of checks, and have it reviewed. Use when
  someone asks for new behavior, a contract change, or a journey on a project with Vard specifications, or when
  `apply` hands over a contract problem, a stopped feature, or a conflict. Not for a project without
  a root: that is `spec`. Not for a clear defect against an existing contract, work that adds no
  behavior and changes neither the root nor a module, a mechanical Vard notation update, or work that changes only
  model scenarios: those enter `apply`.
---

# Propose

Prepare one change specification, have it reviewed, and stop. You write no application code. The root and the modules stay unchanged on the feature branch until `apply` applies your edits. The owner approves by starting `apply`, or Foreman approves and starts it, as the `foreman` skill says.

## Terms

- **Charter:** the project's governance documents under `docs/charter/`. Only a document with the status `stable` on the default branch is guidance.
- **Owner:** the authority that `docs/charter/authority.md` names for the domain of a question or a decision. For this skill that is most often the authority for changes to the specification.
- **Root:** each file that `roots` names in the `[project]` table of `vard.toml`, plus every project file it brings: what `vard requirements` prints for that file, apart from files marked `external`. A file that `roots` names has no parent.
- **Module:** every other file that the `[project]` patterns list. Each one reaches the root through `as`.
- **Chain:** a file's `as` parents, up to the root.
- **Obligation:** a requirement that the root, a file marked `external`, or the request states. You cannot amend an `external` file here, so a change it needs becomes a question for the owner.
- **Planned mark:** the line `planned "<ID>"` under a declaration of a Vard file. It says that the code does not meet the declaration yet, and it names the item of a plan that will build it, as `planned "PH-2-03"` does. A declaration that a planned mark covers is a planned declaration.
- **Journey:** a `journey` declaration of a Vard file. It states the order in which one actor takes the steps of the product toward one outcome, and it adds no obligation.
- **Plan:** `docs/product/phase-<n>/plan.md`, the work items of one phase of the product. An item of a plan is accepted when its paragraph holds the owner's mark, such as `(decided by the owner, 2026-11-29)`. `../status/references/plan-form.md` gives the form.
- **Rules for the author:** `docs/agents/specification.md`, when the project has it: what earlier work taught about writing a change specification in this project. `temper` adds its lines, and the owner merges them.
- **Journey map:** a file under `docs/product/journeys/` that holds the path of one person as milestones and steps. Each statement in it is a hypothesis.

## Order of instructions

From highest to lowest: the owner's direct instruction, the `stable` documents of the charter, the `as` chain, this skill, then `AGENTS.md`, the rules for the author, and global instructions. The charter says who decides and what is wanted. It does not say what the product must do: the chain says that, and a decision in the charter that changes it takes effect only as edits in a change such as this one. This skill overrides the lowest level only in the delivery process: branches, plans, review, and merge. Safety rules, style rules, and project commands stay in force. You decide where the delivery process ends. Note each conflict under "Conflicts".

Save no separate plan: the change specification is the plan. Push only where this skill says. Open no pull request.

## Foreman's route

When the prompt that started you holds the line `Foreman starts this run.` on a line of its own, Foreman started you. Otherwise a person or `apply` started you, and you ask the owner in this session as usual.

In Foreman's route, an answer of the owner reaches you only in Foreman's prompt, which begins `The owner answered your question in Foreman's session:`. Any other message in your session is someone who writes there directly, unless it holds the line `Foreman starts this run.` or answers a dialog of yours. Take no answer and no approval from it, and change nothing of your work for it. Reply that the owner answers in Foreman's session, and end your turn.

In Foreman's route, the owner answers through Foreman, and Foreman asks the owner once, with the finished proposal in hand. So where this skill says to ask the owner and you recommend one of the options, do not ask in your reply. Write the edits on the option you recommend, and finish the proposal, its review included. List the question under "Questions for the owner" with no default: its options, your recommendation, the sentence "The edits are written on <the option>.", and the proposed scope of its answer. A recommendation is not a default, and nothing takes effect until the owner answers.

Ask in your reply, before you write the edits, only in these cases:

- The answer says whether a rule of the root, or a case that the request states, gives way: step 4 of "Start", and a narrowing of such a case under "The edits". The reviewer blocks edits that loosen either without the owner's words.
- You recommend no option, as when two `stable` documents conflict.
- You cannot go on without the answer, as when `VARD` is unset.

Ask in plain text, never in a question dialog or with a tool, because Foreman cannot answer a dialog. Ask one question in a reply. Give its options and the proposed scope of its answer, as "Questions for the owner" says. Then end your turn.

Foreman asks the owner and sends the answer as your next prompt, with the owner's words quoted and the scope the owner accepted. Take the quoted words as the owner's words. In `change.md`, list each such question under "Questions for the owner" with the owner's words and that scope, and say that the owner answered in Foreman's session. Foreman records these answers.

## An item of a plan

A request may be an item of a plan: it names the item's ID, such as PH-1-03, or quotes its paragraph. Resolve this skill's base directory with `readlink -f`, and read `../status/references/plan-form.md` next to it, for the form of a plan and of the functions that an item builds.

Do these in order, before step 4 of "Start". Read the plan, the root's rule, and the file of stories from the ref, with these commands, and never with a read of the checkout's files. `git fetch` moves the ref and leaves the files of the checkout as they were, so a checkout may hold another text also after a fetch:

```sh
git fetch
git show origin/<default-branch>:docs/product/phase-<n>/plan.md    # step 1: the item
git show origin/<default-branch>:<a file that `roots` names>       # step 3: the root's rule on the file of stories
git show origin/<default-branch>:<the file of stories>             # step 3: the functions
```

1. Read the plan from the default branch of origin, as `plan-form.md` says. The paragraph that the default branch holds is the item. When the request quotes it otherwise, say so.
2. **Not accepted.** When the plan there does not hold the item, or the item's paragraph holds no mark of the owner, stop. Say that the item is not accepted, and that the owner accepts it by the mark, in a pull request that the owner merges. Create no branch, and write nothing. The person who started you does not stand in for the mark. A request that the owner gives in the owner's own words, and that names no item, is an ordinary request.
3. **The functions.** Read each function that the item's "Builds:" sentence names, whole, from the file of stories that the root names, as "A function" of `plan-form.md` says. Read the root's rule and that file from the default branch of origin, with the commands above. Find no function through the folder of the plan. The mark covers the functions, so they are part of the request. An item without the sentence has no such part. When the root names no file of stories, follow "No file of stories" below before you go on.
4. **An item that cannot start.** Stop when one of these holds, and say what you found:
   - The item has a "Builds:" sentence, and its functions cannot be read: the root's rule leaves two files that hold the item's number, or the owner's answer under "No file of stories" names no file. Say which, and quote the root's rule or the answer. The item waits until the root's rule names the one file that holds them.
   - The item's text disagrees with a function that it builds, or the file of stories holds no function of that number. Quote both texts.
   - An item of its "Depends on:" sentence is not built. The item waits until that item is built.
   - The item's text builds on another item of the plan that its "Depends on:" sentence does not name, or on other work that the default branch does not hold. Name the item or the work. The item waits until the owner adds the dependency or narrows the item, also when that other item is built.

   Write no `change.md`, and ask the owner no question about it: an answer in this session changes neither the plan nor the file of stories. Do not go on with the part that agrees. Where the list names no other end of the wait, the item waits until the owner changes it. You may see the last only when you read the code in step 9 of "Start". Stop then too.

**No file of stories.** The item has a "Builds:" sentence, and the root on the default branch names no file of stories. Ask the owner once, before step 4 above:

- which file, or which files, hold the stories of the project;
- the form of the heading that carries a story's number;
- for several files, which of them holds the functions of an item.

Say what you found, and choose nothing: a file that holds the item's numbers under headings, such as a `prd.md` in the plan's folder, is a finding for the owner, and the owner's answer decides. In Foreman's route, ask it in your reply, because you cannot read the request without the answer. The answer decides it for the project, so the proposed scope of the question is every later change of the project.

Then read the functions from the file that the answer names, on the default branch of origin, and go on with step 4. The patch of this change writes the answer into the root as a rule of its own, in `>` lines: the file or the files, the form of the heading, and which file holds the functions of an item. `plan-form.md` gives a wording for one file in each phase folder. A later item reads the rule there, and asks nothing. So this change has a patch, and a review, also when it would have none otherwise.

In `change.md`, "Questions for the owner" holds the question with the owner's words and that scope. "Edits" names the rule, and says that the owner did not ask for the edit in the request and decided it by the answer. "Root conformity" gives the rule as an obligation that the change adds.

Name the change by the item's ID in lower case, such as `ph-1-03`, so that its branch is `feat/ph-1-03`. The merged pull request of that branch is what shows that the item is built.

The item and its functions are an option that the owner picked and that someone else worded, as "Whose words" says. The mark accepts the text, and it does not say who worded it. Quote the paragraph exactly, with the plan's path, the item's ID, and the date of the mark, and quote each function that it builds. Say that the owner accepted them by the mark and that an agent may have worded them. Their application to a case that they do not name is yours: mark it as yours, and ask the owner where "Authority" says so.

"Request" of `change.md` holds those quotes, and so does `{{REQUEST}}` of the reviewer's brief.

## How this skill uses `charter`

This skill reads the charter by the rules of the `charter` skill. Resolve this skill's base directory with `readlink -f`, and read `../charter/references/consult.md` next to it. If the file is missing, stop and tell the owner.

You write nothing under `docs/charter/`: no document, no decision record, and no edit in `edits.patch`. `apply` or Foreman records the owner's answers, and the `charter` skill prepares every other change to the charter.

You write nothing under `docs/product/` either, nor in a file of stories that the root names, and you set no task that changes such a file. A mark of the owner in one of those documents counts only because the owner merged it, and the mark covers the functions that its item builds. So a final PR that changes one of these files is the owner's to merge whatever is delegated.

## Running Vard

The root may say how the project runs Vard, where it names the fast commands: from a pin in the project's own dependencies, or from the checkout that the variable `VARD` names. Read it before you run Vard.

- **The root names a pin.** Run Vard from the pin, in the folder where the command runs: this checkout, or a scratch copy. Each command of this skill becomes `uv run vard ...`, or the command that the root gives. Run no Vard from `VARD`.
- **The root names the checkout, or says neither.** Run Vard from the checkout that `VARD` names, as the commands below show.

`VARD` names a checkout of `valzav/vard`, on `main`, where no other session works. When the commands need it and it is unset, ask the owner.

```sh
uv run --project "$VARD" vard check        # from the repository root, over the project
uv run --project "$VARD" vard scenarios
uv run --project "$VARD" vard docs                                      # the paths of Vard's documents
uv run --project "$VARD" vard requirements FILE
uv run --project "$VARD" vard journeys                                  # the plan of each journey, as JSON
```

Read each command's raw output: if a wrapper summarizes commands, bypass it. `vard docs` prints the path of each document of Vard, one path on a line. Run it in the same way as the other commands, so that you read the documents of the Vard that you run. The notation is `language-reference.md`. Read the sections you need. Section 4 covers application models, section 8 interfaces, section 10 files and imports, and section 11 scenarios. Section 10.6 covers planned marks: where one stands, what it covers, and what each command does with a planned declaration. Section 12 covers journeys, and the section "vard journeys" of `vard/docs/cli.md` covers the plan.

## Scratch files

Put every scratch file, such as a backup copy or a draft, in a folder that `mktemp -d` made. Never write to a fixed path such as `/tmp/x`, which sessions that run side by side share.

To break a file on purpose, such as to see a check fail, start from a file with no uncommitted change. Undo the break with `git checkout -- <file>`, so that you need no backup copy.

## Start

If `apply` started you, go to "When `apply` hands over".

1. Run `git fetch`. Read `vard.toml`. If it is missing or has no `[project]` table, tell the owner that `spec` creates the project's specification first. Stop.
2. Read the charter, as `consult.md` says, and note the charter revision. If the default branch holds no `docs/charter/authority.md`, or its status is not `stable`, tell the person who started you to run `charter` first. Stop. Then read the rules for the author from the default branch of origin, with `git show origin/<default-branch>:docs/agents/specification.md`, and follow them in everything you write. A project without that file has none.
3. Read the request. Ask the owner only what changes the edits and what neither the project nor the charter answers: consult the charter before you ask, as "Questions and the charter" says. Silence in the root and the modules means freedom: you decide what the chain does not state. That freedom covers how work is done, and it does not widen your authority. When the request is an item of a plan, follow "An item of a plan" before the next step.
4. If the request conflicts with a rule of the root, only the owner can say which gives way. Consult the charter first. A `stable` decision whose scope covers the amendment is the owner's answer: make the amendment as part of this change, and write the answer into `answers.md`. A rule of the charter that only says otherwise than the rule of the root does not cover it, as "Authority" says. Otherwise ask the owner before you write the edits.
5. If the request is a clear defect against an existing contract, adds no behavior and changes neither the root nor a module, is a purely mechanical Vard notation update, or changes only model scenarios, tell the owner that it belongs in `apply`. Stop unless the owner tells you to go on. A clear defect is code that does not do what it was meant to do when it was written. Code that a module requires and that nobody wrote is not one, and neither is code that misses a requirement the owner added or changed after the code was written: both add behavior, and they stay here. Code that only a planned declaration requires is neither: the item that its planned mark names writes it, as "Planned marks" says.
6. Run `git switch --no-track -c feat/<name> origin/<default-branch>`. If this checkout holds someone else's work, use a new worktree.
7. Note the skills' revision, as "Skills' revision" says.
8. Run `vard check`. Run `vard requirements` on the root and on each file the change will touch. `vard check` lists each planned mark of the project with its item: read the list, as "Planned marks" says.
9. Read the code deeply enough that the tasks survive contact with it. Find every path that can write the values involved, including paths outside the obvious forms, such as agent tools and copied defaults.
10. When the request asks for a journey or names a journey map, or the change will edit an interface file, read every map under `docs/product/journeys/` and every journey of the project, as "Journeys" and "Layout" say.
11. Ask what the change opens to misuse, as "Threats" says, before you write the edits.

**Skills' revision.** Note the revision of the skills' text at the start of this session, because a later checkout of their repository can change it under you. Resolve this skill's base directory with `readlink -f`. Run `git -C <dir> rev-parse --short HEAD` and `git -C <dir> status --porcelain -- .` there. If the directory is not in a git checkout, write `unknown`.

## Questions and the charter

Before you put a question to the owner, in this session or in `change.md`, consult the charter on it by `consult.md`.

- **An established answer.** Follow it, and do not ask. Write it into `changes/<name>/answers.md`.
- **Not recorded.** The question is the owner's. Ask it by the rules of this skill.
- **A conflict between two `stable` documents.** The question is the owner's. Cite both sides, and name no default: a default would choose between them.
- **A need for live information.** Read the source that `docs/charter/sources.md` names, when you can. Otherwise the question is the owner's.

You give no judgement of your own in the owner's place. A rule or a decision whose stated scope does not cover the question does not answer it, however close it comes.

`changes/<name>/answers.md` holds every point that this change decides by the charter: each question that the charter answered in the owner's place, and each rule or decision of the charter that an edit or a task relies on. It starts with the charter revision. Each entry gives the question, the answer, the IDs it rests on with their files, and the rule or the decision quoted word for word. Leave the file out when the change rests on nothing in the charter.

## Threats

Before you write the edits, ask what the change opens to misuse. Every change gets this pass, also one without a patch.

1. **Name what is at stake.** Take it from the request, the root and the modules, and the code you read:
   - the assets that the change touches: a record, a stored value, a credential, or a resource that costs the project money or time;
   - each trust boundary that the change adds or moves: a place where a value arrives from a party that the project does not control, such as a request, an upload, a file, a message, or another service's reply;
   - who could misuse the change: a person without an account, a person with an account who acts against another person or against the owner, and a party whose content the product reads.
2. **Ask four groups of questions** about each event, each interface element, and each stored value that the change adds or edits:
   - **Access.** Can one caller read, change, or learn of another's records? Can a caller skip a step that the model requires, or reach an event by a path that the interface does not offer?
   - **Disclosure.** Which value must never leave the server, or enter a log, an error message, or an address?
   - **Cost.** Which call that is cheap for the caller, or needs no account, starts work that is costly for the project?
   - **Misuse of a valid feature.** What does a caller gain from a request sent twice, from two requests at the same moment, or from a feature used as built against the owner's wishes?
3. **State each threat as one concrete case:** who does what through what this change adds or edits, and what harm follows. Leave out a case that has no such path, and a case whose harm you cannot name.
4. **Give each threat one outcome.**
   - **A rule answers it.** The accepted root, a module, or a `stable` document of the charter already states the obligation. The edits apply it to what this change adds, and "Root conformity" lists it as an obligation that the change relies on.
   - **A protective rule of yours.** Nothing states the obligation, and a rule can answer the threat that only refuses a case which the request does not describe. You decide it: write the rule into the edits, and say in "Threats" that it is yours. Ask no question for it. The owner reads the list before starting `apply`, and the start accepts it. This is the one exception to "Authority", which sends every other substantive edit that the owner did not ask for to the owner. The rule must lose no case of the request or the root. Where two rules would answer the threat, such as refusing a whole file or leaving out its bad rows, pick one, and name the other in the same line. The deletion test does not delete such a rule.
   - **A value that nobody stated.** The rule needs a number or another value that neither the request, the root, the charter, nor a measurement gives, such as the largest size or count that the product accepts. Do not choose the value, and do not write the rule. List one question under "Questions for the owner" for all such values of the change, with no default. It names each rule in words, what its value bounds, and a value you recommend only where you can name its source. In Foreman's route, list this question too, and do not ask it in your reply.
   - **Open.** The request states the case that a rule would refuse or change. The request decided it, so write no rule. Give the threat as open, with the rule in words and the words of the request that it would change. List one question under "Questions for the owner" for all open threats of the change, so that the owner sees them without reading "Threats". Its default is that the request stands as written, so a person who starts `apply` accepts it by the start. In Foreman's route no default takes effect, and the owner's plain yes to Foreman takes it. Its proposed scope is this change only. It names each open threat in a few words, and says that the owner may ask for any of the rules.
   - **Pre-existing.** The same case works on the accepted project, through a part that this change leaves untouched. It is not this change's work.

"Threats" in `change.md` holds the result. Each threat you found stands there with one of these outcomes: leave none out because its rule adds work. The reviewer builds each threat for which the section names a rule of the target as a case against the target root and modules, and blocks when they admit it.

## The edits

`changes/<name>/edits.patch` holds the exact edits to the root and the modules as a unified diff, including new model scenarios and any change to `vard.toml`. To produce it, edit in a temporary worktree and stage everything there. Write `git diff --cached` to the file, bypassing any wrapper that summarizes git output. Then remove the worktree. To change the edits later, make the change in a new worktree with the patch applied, and write the patch again the same way. Never edit `edits.patch` by hand: its index lines then no longer match the files it produces.

A change that edits neither the root nor a module, such as code that a module already requires, has no patch. It gets no review, and its "Review" section says so. Step 5 of "Start" says when such code is a clear defect instead, which `apply` takes as direct work.

**Authority.** A substantive change to a business requirement, an architectural decision, or agent authority needs the owner's decision, unless a `stable` rule in `docs/charter/authority.md` delegates that kind of amendment. You cannot widen your authority: the rule that grants it stands in the charter, which you do not edit. An ordinary textual edit that keeps the meaning is not substantive. Recording a decision the owner already made needs no second approval, and a `stable` decision in the charter whose scope covers the edit is such a decision. A `stable` rule of the charter that only says otherwise than a rule of the root is not: it shows that the rule of the root is out of date, and it does not say what the root must state. It decides the edit only when it says that the rule of the root gives way, or what the root must state instead. List every other substantive edit under "Questions for the owner", with no default. A protective rule that "Threats" lets you add is the one exception.

**Whose words.** Quote the owner's words exactly. A rule or a decision of a `stable` charter document, quoted with its ID, is the owner's words. A decision record marked `accepted by default` is not. In `change.md`, mark wording you drafted as yours, also when the owner approved adding the obligation.

When the owner picked an option that someone else worded, quote the question and the option, and say who worded them. The picked option is the owner's decision. Its application to a case that the option does not name is the author's, and you mark it as yours. An accepted item of a plan is such an option, as "An item of a plan" says.

**The owner's decisions on the product.** A decision of the owner that says what the product does stands whole in the target root or a module, for each case that this change covers. This holds whatever the decision's source: an answer in `answers.md`, or the owner's words that `change.md` quotes, a picked option included. Only the chain binds the product. `answers.md` and `change.md` record where a decision came from, and a task, or a document that a task writes, binds nothing after the merge. The reviewer blocks when a part of such a decision stands only there. "Root conformity" lists each decision with the rule that states it.

**Obligations.** Word each new obligation as narrowly as this change proves. A wide wording adds tasks and blockers. If `docs/charter/authority.md` says who checks that an obligation is wide enough, follow it. Otherwise list each narrowing against the request or the root as a question for the owner. A listed narrowing does not stop the reviewer from blocking on a case that the request or the root states, so ask the owner about such a case first.

**Scope.** A new or tightened rule of the root states its own scope. Without one it applies to the whole chain, and this feature brings all affected modules and code into line. To leave older code for later, narrow the scope with a condition in the rule itself, because `>` lines bind at once.

**Placement.**

- A requirement that Vard notation can state goes into a module. A requirement that only prose can state goes into a module, in a `>` line under the one declaration it completes. Any other prose-only requirement, one that applies to more than one declaration or to the whole project, goes into the root.
- A rule that binds each user of a name stands under that name's declaration.
- A file writes `as` when another file's rules bind it whole, and imports single names otherwise.
- A new Vard file must match a `[project]` pattern. If none matches, the patch edits `vard.toml`. `vard check` says nothing about a file that no pattern finds, and `vard scenarios` does not run it.
- `>` binds, and `#` does not. Record an implementation choice with `>` only when the record binds.
- A rule takes `rule "ID":` only when a citation in another file or repository must outlive edits of its text.
- A module appears only for an area this change touches. A harness appears only where the root requires one.
- The applicable specification sets its own detail. Mirroring helpers is neither required nor forbidden.

**Model scenarios.** They live in their own Vard file beside the description they exercise, as a child through `as`. Write them only where a run shows what reading does not:

- For each event the change touches, write one correct case.
- Add a case for a formula, a boundary, or several rules acting together.
- Do not write a refusal that repeats one line of a rule.
- State one correct case, then one line for each deviation. Use `let` for named records and states.

**Stored data.** When the change alters stored data, describe conversion and recovery in `change.md`, as part of the feature's work. What must hold afterward goes into a module as a rule. A new rule on a stored field that existing rows may break needs the same decision: describe a conversion, or keep the rule and report the obligation as not verified for those rows.

**Lasting facts.** `apply` moves the change specification to `changes/archive/` before merge, and it binds nothing there, so a difference or decision that must keep applying goes into the root or a module. `changes/archive/` is dated history. Use it as a hint, never edit it, and follow the root and the modules when they disagree.

**Deletion test.** Delete every edit and task whose removal leaves the request, and the obligations of the root this change adds or relies on, met and proven. Delete every acceptance criterion that states no case of the request or of those obligations, and every criterion that another criterion already covers. Delete every scenario beyond the minimum above. Code that does not yet meet other parts of the root or a module is not this change's work. Give a line under "Removed" only to what the owner might expect or a later reader might add back.

## Journeys

Section 12 of the notation gives the form of a journey. Write a journey in two cases only:

- The request asks for it.
- The change edits an interface file, the project has journey maps, and a milestone of a map has a step whose touchpoint is an element of that file. Write the journey of that milestone when the project has none for it yet, so that "Journey plans" can judge the layout.

**Journey maps are hypotheses.** A map is not the owner's words, and no statement of a map adds a rule, an event, or a refusal to the root or a module: that takes the request or the owner's words. A field of a map with the line `_provenance: user-modified, <date>` under it is the owner's decision about the map. It decides nothing about what the product does, and it is not the owner's words: cite it under "Journeys" in `change.md`, and give it no row in the table of the owner's decisions.

**One journey for one milestone.** A journey follows one milestone of a map whose last step has a touchpoint `in the product`. Its title names the milestone's outcome, and its last step reaches that outcome. Its line `milestone "<map>/<milestone id>"` cites the milestone. Follow the steps by their `next` links. A link into another map, `→ <map>/<step id>`, takes the journey there, so read every map before you write.

**From a step to its lines.** A step of a map gives one line or more. The model gives every name, because a map names no event.

- The actor of a step is the actor of the contract that the role of the step's persona names.
- A touchpoint `in the product` gives `does NAME` for an event or an action, or `sees NAME` for a state or a host value that the person reads.
- A touchpoint `in another tool` or `between people` gives `elsewhere "TEXT"`.
- A step in the product that the model has no term for gives no step. Write a `#` comment in its place that cites it as `<map>/<step id>`, and report the missing term under "Journeys" in `change.md`. Add nothing to the model for it, unless the request asks for that behavior.
- A wait gives the step of whoever ends it: `does NAME by ACTOR` when another actor of the model ends it, `elsewhere "TEXT"` when something outside the product ends it, and a `#` comment with a report, as above, when the product itself ends it and the model has no term.
- A journey is one path. `failureMode`, `recoveryPath`, `emotion`, `painPoint`, `opportunity`, and `momentOfTruth` give no line.

**The values.** The model runs each new or changed journey, as section 12.3 of the notation says. So the journey states its `given` lines, the values of its steps, and at least one check. Its last check states the outcome that its title names, as far as the model's state can. Name a record once, in a `let` line.

**The order.** `vard scenarios` runs the journey, and fails it at a step that the model refuses. Where a map states an order that the model refuses, run that order in a scratch copy, and quote the refusal. Then write the order that the model admits, and list the difference as a question for the owner. Its default is the order that the model admits. When a step that you moved carries the mark `user-modified`, the question names no default.

**A journey that the model cannot run.** Leave the values out only where `vard check` refuses them, as for a journey over two roots. Check the order of a journey with the result `not run` by reading: read the `requires` lines of each step's event against the state that the earlier steps leave.

**The file.** Journeys stand in a Vard file of their own beside the interface file, as its child through `as`. In a project with no interface file, the file is a child of the model's file.

**The start and the place.** Each element that a journey names ties it to one layout, so name as few as you can.

- A journey names no start. The person then starts at the frame: the one declared element that no line places or opens, such as `app` of `WebUI`. Where the interface has no such element, or more than one, `from` names the declared element where the person starts.
- Write no block `at` first. Run `vard journeys` in the worktree that holds your edits, and read the plan. Where the plan takes another element than the one that the map's step means, tell the steps apart by an argument. Write a block `at` only when no argument does.

**The owner confirms each journey.** The order of a journey's steps is a decision on the product, and so is what its checks state. A new journey is a question for the owner, and so is one that changes in more than its values, as "The change specification" says. The values are the arguments, the `given` lines, and the `let` lines.

A journey adds no obligation, so it needs no task and no model scenario. A change that only adds or changes journeys has no tasks.

## Layout

The layout is what an interface file states of a person's way: which elements stand on which page and in what order, where a person stands after an event, the order of the tabs and the tab that opens first, and the menu and the home of the frame. The look is not part of it.

Write the layout from the journeys that pass through the elements you write. A person does the steps of a journey in their order, so put what the next step needs where the step before leaves the person. `vard journeys` shows it: `place` is where a person stands after a step, `leaves` what the person leaves for the next one, and `enters` what the person enters.

- **The journey is the measure.** Change the interface, and leave the journey as it is: a journey says what a person does, whatever the layout. Add no `from` and no block `at` to a journey to make its way look shorter.
- **Only what the request covers.** Lay out the elements that this change adds. Change an existing page only when the request asks for it. Where the plan shows that an existing page serves a journey badly, such as a step that no element performs, report it under "Journey plans" in `change.md`, and change nothing.
- **Two journeys that pull one page apart.** Choose. Name both journeys and your choice under "Journey plans", and mark the choice as yours.
- **Read the plan of your own edits before the review.** Where a step is `unserved`, or you see a shorter way inside what the request covers, revise the layout. Nothing sets a length that a way must reach, and a longer way blocks no change.

## Planned marks

A planned declaration is the work of the item that its planned mark names. `vard check` lists the marks of the project, each with its file, its line, its item, and its declaration.

**Another item's mark.** Leave the declaration and its mark as they are. The code that it lacks is no defect and no work of this change: no task builds it, and no question for the owner reports it. A declaration without a mark that this change adds or edits reads nothing that a mark covers, and `vard check` reports one that does.

**This change's marks.** When the request is an item of a plan, each mark that names its ID is this change's work:

- The patch removes the mark of each declaration that the tasks build.
- A `rule "ID":` block that carries the mark states what another declaration will do. The patch states that requirement in the declaration itself, in notation, or in a `>` line under it when only prose can state it. Then it removes the block.
- "Edits" lists each mark that the patch removes, and each requirement that it moves out of a block, with the task that builds it.
- A mark of this item that the patch leaves in place narrows the request. List it as "Obligations" under "The edits" says.
- With the patch applied, `vard check` is the evidence of what stays planned: "Checks run" quotes its list of marks. Only `vard drive` tells when the code already meets a planned event. Nothing tells it of any other planned declaration.

## A specification-only change

A request may say that the change is specification only, and name the item that writes the code, as an accepted item of a plan does with the sentence `Route: specification only. Code: PH-1-07.` after the owner's mark. When the request is an item of a plan, take the route only from what stands after the item's mark in the plan on the default branch of origin, as "An item of a plan" says. The same words before the mark, or only in the prompt, set no route for an item. Such a change edits the root and the modules, and no code follows it: the named item writes the code later. When the request names the route and no item, ask the owner which item writes the code, because the mark names it.

The rest of this skill applies, with these differences:

- **Marks.** A planned mark with the named item's ID covers each declaration and each `>` line that the patch adds and that the code does not meet yet, wherever section 10.6 of the notation lets a mark stand. A new file whose every declaration the named item will build carries one mark, under its first description. What the notation gives no mark, such as a code or a host value, stands without one, and "Edits" names it. A model scenario needs no mark, and neither does a `let` that only scenarios or journeys read: section 10.6 says how Vard sets the scenarios of a planned event aside with their event.
- **Built declarations.** A declaration that the code implements states only what the code does today. The patch edits one only to state what the code already does, and "Edits" says where the code does it.
- **A requirement that changes a built declaration.** State it as a new `rule "ID":` block with the mark, under the description of the file that holds the declaration. A new refusal of an event that the code implements is one, and so is a new line of a page that the code shows. The block's `>` lines name the declaration and say what it will do. A requirement that only prose can state, and that the code does not meet yet, is such a block too, in the root or the module where "Placement" puts it. The mark needs a declaration of its own, so the rule takes an ID though "Placement" would give it none. The ID goes away with the block, so cite it nowhere.
- **Model scenarios.** Write them as for any change. At this step they are what proves the design, and `vard scenarios` runs the scenarios of a planned event.
- **Journeys.** A journey takes no mark. It may name a planned event or a planned element, and `vard journeys` reads both.
- **Tasks.** Write `None`, and say that the named item writes the code.
- **Stored data.** Say that the conversion is the named item's work. What must hold afterward is a rule in a module, with the mark.
- **Code review.** Write "none": the change adds no code.
- **Final set.** It runs on code that this change leaves as it is. The change adds no exploration by a browser to it, and asks the owner nothing about one. When a check of the root's minimum can pass only after the code changes, such as a check that generated files are up to date, add a question for the owner with no default.
- **Checks.** With the patch applied, `vard check` lists each mark that the patch adds. Quote the list under "Checks run".

## The change specification

`changes/<name>/change.md` has these sections:

- **Request.** The request in plain words, with the owner's words quoted.
- **Intent.** The outcome that the owner wants and why, in your words, and what the change leaves out. Mark it as yours. It states no case that neither the request nor the root holds.
- **Acceptance criteria.** The smallest set of conditions that prove the intent, one line each. Each one states what this change adds, and names its proof:
  - a model scenario of the target, by its file and its title;
  - a check of the final set;
  - a run of `vard check`, `vard scenarios`, or `vard journeys` that "Checks" makes.
  - for a requirement that only a `>` line states and that no run shows, such as one under a planned mark: that line, by its file and a short quote. Cite no ID of a rule that a planned mark carries, because the ID goes away with the block. The review compares the line with the request.

  A criterion names "Code review" as its proof only where that section already lists the obligation: a criterion never adds one there by itself. A criterion binds nothing after the merge. What must hold for good is a rule of the root or a module, as "Placement" says.

  The intent and the criteria are yours, as a protective rule is. Ask no question for them. The owner reads them in this file, and starting `apply` accepts them with the rest.
- **Questions for the owner.** Only the questions that the charter does not answer, one line each. Each names the default that starting `apply` without an answer accepts. A substantive edit the owner did not ask for, a conflict inside the charter, and a finding or a dispute that the review leaves open, as "Review" says, name no default, so `apply` stops until the owner answers them. Neither does a question that "Foreman's route" has you list with your recommendation: it gives the recommendation and says that the edits are written on it. Each question also carries a proposed scope for its answer: the later cases that the same answer would decide, or "this change only". `apply` records the answer with the scope the owner accepts, so that the charter answers the same question next time. Each new journey gives one question, and so does each journey whose steps, their order or places, an actor, the start, a check, or a citation changed: whether its order and its checks are the ones that the owner means. Its default is the journey as written, and its proposed scope is this change only. A journey whose values alone changed gives no question. When `docs/charter/authority.md` names more than one authority, each question names the one it goes to. The section ends by naming `answers.md`, when the charter answered any question.
- **Affected contracts.** The files, events, and interface elements the change touches, and the descendants of each edited file, because a parent's rules and imports bind them too. Name each document of the charter that the change will leave out of date, such as one that cites a rule the change removes. You do not edit it: `apply` passes it on in its report.
- **Root conformity.** Each obligation the change adds or relies on, and why it holds afterward. Each obligation of the root that the change removes or loosens, with the owner's words or the `stable` decision that asks for it. Then a table of the owner's decisions: one row for each decision that `change.md` quotes in the owner's words, and one for each entry of `answers.md`. Beside each decision, name the rule of the target root or module that states it. When the decision says nothing of what the product does, give the reason instead, such as that it decides the scope of this change, the order of the work, or who approves. A task, or a document that a task writes, never stands there, as "The owner's decisions on the product" says.
- **Edits.** What the patch does and why. Say where a module already requires something the code does not do, and where a module itself must change.
- **Journeys.** Each journey that gives a question, in full, in a code block, as the target file states it, with the file's `let` and `given` lines that it reads: copy it from the file with the patch applied, because the owner confirms the journey from this text and the reviewer blocks when the two differ. Under each journey, give:
  - each step whose field of the map carries the mark `user-modified`, with the mark;
  - each difference from the order of the map, with the refusal that Vard printed for the map's order, or the line of the model that refuses it when the journey did not run;
  - each step in the product that the model has no term for;
  - its result from `vard scenarios`, with the number of its steps that took no part. A journey that passes shows that the model admits its steps in this order with these values: claim no more. For the result `not run`, give Vard's reason, and say that you checked the order by reading.

  Then list each journey whose values alone changed: its title, each value before and after, and its result.

  Write "none" when the change adds or changes no journey.
- **Journey plans.** What `vard journeys` prints before and after the change, as "Checks" says how to run it. Give the journeys whose plan differs between the two runs, and each new or changed journey. For each of their steps, give the element that performs it, what the person leaves, and what the person enters, before and after. Name an element by its name, or by its kind and its title when it has no name. Give no totals and no judgement of length: the plan compares, and the owner judges.
  - A journey without a plan before says so, with the reason that "Checks" gives for it.
  - Each step that the plan marks `unserved` stands here with the plan's reason, and with your judgement: a gap of the interface, or a limit of the plan, which reads no `let` and no expression of a slot. Mark the judgement as yours.
  - Each report and each choice that "Layout" asks for stands here.
  - When the change edits no interface file, the two plans are the same: give the plan once.

  Write "none" when the project has no journey after the change.
- **Paths that write the values.** What you found in the code.
- **Threats.** The assets, the trust boundaries, and who could misuse the change, as "Threats" says. Then one line for each threat: the case, and its outcome.
  - For a threat that a rule answers, name the rule, with its file and the declaration it stands under, and the rule of the root or the charter that states the obligation.
  - For a protective rule of yours, name the rule, with its file and the declaration it stands under, and say that it is yours and that the owner did not ask for it.
  - For a rule that waits for a value, give the rule in words, and name the question.
  - A threat that stays open because its rule would change the request starts with `Open:`. The first of them names the question that lists them.
  - A threat that the accepted project already holds starts with `Pre-existing:`.

  When the change touches no asset and adds or moves no trust boundary, write "none", and say why.
- **Stored data.** Conversion and recovery, or "none".
- **Tasks.** See "Tasks".
- **Cross-cutting obligations.** What `apply` must check on the assembled branch, and how.
- **Code review.** Each obligation that the final PR's code review must cover, or "none". Name an obligation that no run in the final set will prove and that a session other than the author should check. The owner sees this list before starting `apply`. Any other obligation with no cited run stays under "Not verified" with no fresh review.
- **Final set.** See "Final set".
- **Removed.** One line each.
- **Why this design.** Empty at first. When you defend the solution against a reviewer's challenge, as "Review" says: each other solution or element that was weighed, and the criterion, the obligation, or the constraint that it breaks. Name no round, no verdict, and no reviewer, because the next reviewer reads this section.
- **Conflicts.** Each conflict between instructions, and how you resolved it.
- **Checks run.** Each command and result, with the Vard revision, the project revision, and the skills' revision, and whether any of these trees is dirty.
- **Review.** Written after the last round. For each round, give its verdict. Under it, write one line for each finding and each challenge of the round, with a label:
  - `- decided: <the kind, as the review names it>. <What the finding or the challenge named.> <Fixed, Reworked, or Defended: what changed, or for a defense why the solution stayed.>` The rounds closed it.
  - `- flagged: <the kind, as the review names it>. <What the finding or the challenge named.> Under "Questions for the owner".` The owner decides it: a dispute, a conflict, or a finding or a challenge of round 3.

  A finding or a challenge that several rounds raise gets the label of where it ended in each of its lines: a defended challenge that a later round proves again is `flagged` in both. Then give the reviewer's notes for the owner. A revision's review adds its rounds after the rounds already there, under the revision's name. The archived change keeps this section, and `apply` reads its lessons from it.
- **Revisions.** Empty at first. See "When `apply` hands over".

## Tasks

A feature is one task unless it does not fit one session. That is the only reason to split, so parts that could run independently stay together. Tasks run one at a time, in the order you set, and each sees the merged code of the ones before it. Set the order by what they depend on and by what a contract requires, such as a data migration before a backfill.

A change that needs no code has no tasks. Write `None` under this heading, and say why the code already meets the target contract. In a specification-only change, say instead which item writes the code.

Give each task an ID and these fields:

- **Goal.**
- **Obligations:** the obligations and elements of modules it realizes.
- **Likely code:** a hint for the implementer.
- **Done when:** what must hold.

The implementer chooses the steps and the code-level tests, so prescribe a test only where the root or a module requires it.

## Final set

Start from the minimum and the final run that the root names. A final run is a CI job, or a local command that the root names as the final run. Add what this task needs, such as the tests of callers. When the root states no minimum, you decide the whole set. Write the set in `change.md`, and say what it leaves out, because a broken caller or two tasks that fail together can reach the owner's merge when the set does not cover them.

Say how the final run starts on the feature's head. For a CI job, a `push` trigger also runs a workflow that is only on the feature branch, and `gh workflow run` works only when the workflow file is on the default branch. A local command runs in a clean checkout of the pushed head.

Say how each added check reaches the final run: through an input the job or command accepts, or through a task that changes it. A check that cannot run there does not count as run.

If the root names no final run, add a question for the owner: `apply` stops before the final run without one.

**An interface that a web browser shows.** When the change edits an interface file, a web browser shows that interface, and the change is not specification only, the final set holds an exploration of the running product by Bombadil (`https://github.com/antithesishq/bombadil`). Bombadil opens the product in a browser. It clicks, types, and moves between pages at random for a set time, and it checks properties in each state that it reaches. Without a specification file of its own it checks four: the page's own address answers with a status below 400, no exception stays uncaught, no rejected promise stays unhandled, and nothing calls `console.error`. The status of a request that the page sends is not among them.

This part adds nothing to the final set of any other change. A change of an interface that no browser shows, such as a command line, is one. So is a specification-only change, which adds no code. A final run that the root names still runs whole for every change, with an exploration that it holds.

The exploration is a check of the final run, so the root names it where it names the final run, with its duration. For a change that this part covers, read what the root says:

- **The final run starts an exploration.** Name it in the final set: its command, its duration, and the properties that it checks. Add nothing. When the root names an exploration with its duration and the final run does not start it yet, as when `spec` wrote the rule before the product had an interface, a task of this change adds it to the final run.
- **The root says that the final run has no exploration.** Add none. Say so in the final set, with the root's words.
- **The root says neither.** Ask the owner, before you write the edits, whether the project's final run gets an exploration, and how long one exploration runs. Choose no duration: Bombadil runs until something stops it, and no rule gives a value. In Foreman's route, ask it in your reply, because you recommend no duration. The answer decides it for the project, so the proposed scope of the question is every later change of the project. The patch writes it into the root's rule that names the final run: the exploration with its duration, or that the final run has none. A later change reads it there, and asks nothing. With a yes, a task of this change adds the exploration to the final run.

That task's "Done when" names each of these:

- The exploration starts the product for itself, from the head that the final run checked out, with data that the run creates and discards. It explores the address of the instance that it started, and never a server that another process holds on the same port. Bombadil presses every button that it finds, a deletion included. So it never runs against an instance that holds a person's data, and no outside service gets a real request from it.
- The command is `bombadil browser test --headless --exit-on-violation --time-limit <duration> --output-path <trace file> <origin>`. `--time-limit` takes a number followed by the unit `s`, `m`, `h`, or `d`. The command exits 0 when the time ends with no violation, and 2 at a violation. The trace file stands outside the repository.
- A page behind a sign-in is reached with a session that the run creates, through `--cookie` or `--header`. No credential of a person enters the command.

Bombadil's manual, `https://antithesishq.github.io/bombadil/`, says how a project installs it.

An exploration that passes shows that no property failed in the states that it reached in its time. Each run reaches other states, and none compares the page with a module. Say both where the final set says what it leaves out.

## Checks

Check the target specification in a scratch copy, so that this checkout stays unchanged:

```sh
tmp=$(mktemp -d)
git archive HEAD | tar -x -C "$tmp"
cd "$tmp"
git apply /absolute/path/to/edits.patch    # skip this with no patch, or once the edits are on the branch
uv run --project "$VARD" vard check
uv run --project "$VARD" vard scenarios
```

Both must pass before review. If one cannot pass, stop, and give the owner its exact output. `vard scenarios` applies when the target holds a scenario or a journey with a check. Otherwise say that scenarios do not apply. `vard scenarios --mutate` is not required.

A journey that did not run has the mark `SKIP`, and the command still exits 0. So read the result of each new or changed journey from `vard scenarios --json`. An old journey without a check is not this change's work.

When the target holds a journey, also run the plan of the journeys on the target and on the base, and keep the files for "Journey plans":

```sh
uv run --project "$VARD" vard journeys -o "$tmp/after.json"    # still in the scratch copy with the edits
base=$(mktemp -d)
git -C /absolute/path/to/this/checkout archive <base commit> | tar -x -C "$base"    # the scratch copy is no repository
(cd "$base" && uv run --project "$VARD" vard journeys -o "$base/before.json")    # the base as it stands
# Only for a journey that takes no plan from before.json, as the list below says:
# copy the journey's `file` from "$tmp" to the same path under "$base".
# Do not copy a file that also declares an element: it is part of the interface.
(cd "$base" && uv run --project "$VARD" vard journeys -o "$base/copied.json")
```

`<base commit>` is the commit the feature branch started from.

- A journey that the base holds under the same title, with the same actor, start, steps, and places, but for values, takes its plan before from `before.json`. Do not copy it for its new values: they may name a field that the base lacks.
- Each other journey takes its plan before from `copied.json`, which reads it against the interface of the base.
- When the run on the copies fails at a term that only the target has, take each journey that reads the term out of the copy, with its `let` lines, and run again.
- A journey that neither file gives has no plan before. Say so in "Journey plans", with the reason: it names a term that only the target has, its file also declares an element, or `[project]` of the base does not list its file.
- When the change edits no interface file, only the run on the target is needed.

The command exits 0 also when a step has no way, so read the plans and not the exit code.

`vard scenarios` without a file ends by listing each event that has `ensures` and no scenario with a `then` line other than `then admitted`. It exits 0 with that list, so read the list. An event this change touches must not be on it. The one exception is a `then` line that fails because the event's transition does not lower yet: keep `then admitted` for that event, and say so under "Checks run". Older events on the list are not this change's work.

## Review

Review runs on every proposal that changes the root or a module, and on every revision as a delta. The reviewer comes from another model family by default, and from a Claude session that is `codex exec`.

1. Commit `changes/<name>/`, and note the commit.
2. Copy `references/review-brief.md` outside this checkout, and fill in its placeholders. `{{REQUEST}}` is the owner's words, quoted exactly, and nothing else. For an item of a plan, it is the quotes that "An item of a plan" names, with the words of the request that started you. `{{ACCOUNT}}` is your account of what was asked: the context and your reading, or "None." `{{CHANGE_FILES}}` is `changes/<name>/change.md` and `changes/<name>/edits.patch`, and `changes/<name>/answers.md` when it exists. `{{CHARTER_REVISION}}` is the charter revision you noted. `{{SCOPE}}` is "the whole change", or for a revision, "the revision in `<first>..<last>`, which `revision.diff` in your working directory holds: what it changes, and whether the approved obligations survive". On a revision after the edits are applied, add: "The solution that the owner approved stands: challenge only what the revision adds."
3. Prepare the reviewer's environment. The reviewer works inside a scratch copy, and the sandbox refuses writes to this checkout. `vard` must be ready in advance, because the sandbox blocks `uv`'s cache. The copies leave out earlier reviews and the "Review" section of `change.md`, and the brief names no path in this checkout, so that each reviewer is fresh. The reviewer's copy holds `docs/charter/` as the default branch had it at the charter revision, so that the reviewer resolves each citation against what you consulted. Both copies leave out the rules for the author, so that the reviewer looks with its own eyes and not for the mistakes that you were told of.

   ```sh
   uv sync --quiet --project "$VARD"
   strip_review() { for f; do awk '/^## /{skip=/^## Review$/} !skip' "$f" > "$f.new" && mv "$f.new" "$f"; done; }
   tmp=$(mktemp -d)
   git archive <commit> | tar -x -C "$tmp"
   rm -rf "$tmp/changes/<name>/reviews" "$tmp/docs/agents/specification.md"
   strip_review "$tmp/changes/<name>/change.md"
   rm -rf "$tmp/docs/charter" && git archive <charter revision> docs/charter | tar -x -C "$tmp"
   (cd "$tmp" && git apply /absolute/path/to/edits.patch)    # skip this once the edits are applied on the branch
   base=$(mktemp -d)
   git archive <base commit> | tar -x -C "$base"
   rm -rf "$base/docs/agents/specification.md"
   rm -rf "$base/changes/<name>/reviews"    # only on a revision
   strip_review "$base/changes/<name>/change.md"    # only on a revision
   (cd "$base" && git apply changes/<name>/edits.patch)    # only on a revision before the edits are applied
   ```

   When the root names a pin, as "Running Vard" says, the reviewer runs the `vard` of its own copy instead. Replace `uv sync --quiet --project "$VARD"` with `(cd "$tmp" && uv sync --quiet)`, and, on a revision, `(cd "$base" && uv sync --quiet)` as well. In step 4, put `<tmp>/.venv/bin` on the reviewer's `PATH` in place of `<VARD>/.venv/bin`, and fill `{{VARD}}` in the brief with `<tmp>`. Where this step runs Vard in `$base`, run `uv run vard` there.

   On a revision, also write `revision.diff`. Its part for `change.md` compares the two versions without their "Review" sections, because a plain diff shows lines around each edit, and those can quote an earlier verdict. `git diff --no-index` exits 1 when the files differ.

   ```sh
   git diff <first> <last> -- . ':(exclude)changes/<name>/reviews' ':(exclude)changes/<name>/change.md' > "$tmp/revision.diff"
   cm=$(mktemp -d)
   mkdir -p "$cm/a/changes/<name>" "$cm/b/changes/<name>"
   git show <first>:changes/<name>/change.md > "$cm/a/changes/<name>/change.md"
   git show <last>:changes/<name>/change.md > "$cm/b/changes/<name>/change.md"
   strip_review "$cm/a/changes/<name>/change.md"
   strip_review "$cm/b/changes/<name>/change.md"
   (cd "$cm" && git diff --no-index --no-prefix a/changes/<name>/change.md b/changes/<name>/change.md) >> "$tmp/revision.diff"
   ```

   Then prepare the run folder:

   ```sh
   run=$(mktemp -d)
   ```

   `<base commit>` is the commit that `{{BASE_COMMIT}}` names:

   - on the first review, the commit the feature branch started from;
   - on a revision before the edits are applied, the patch commit: the output of `git log -1 --format=%H <first> -- changes/<name>/edits.patch`. The approved modules exist only in the patch, and the patch applies to the tree it was written against. That tree is the patch commit's, because a proposal commits only `changes/<name>/`. The branch head may have moved since, for example when `apply` hands over a patch that does not apply;
   - on a revision after the edits are applied, `<first>`.

   The edits are applied on the branch once `changes/<name>/progress.md` says `edits applied`. Fill `{{BASE_COPY}}` in the brief with the absolute path of `$base`. Number the review files in order across the whole change.

4. Write the reviewer's command to `$run/review-<n>.sh`. Replace every placeholder with an absolute path, because the script may run in another shell. The script creates the review folder itself, because `codex exec` cannot write its review into a folder that does not exist:

   ```sh
   mkdir -p "<checkout>/changes/<name>/reviews"
   PATH="<VARD>/.venv/bin:$PATH" codex exec --skip-git-repo-check --ephemeral \
     --sandbox workspace-write -c sandbox_workspace_write.exclude_slash_tmp=true \
     -c 'approval_policy="never"' -c features.hooks=false -c features.memories=false \
     -c allow_login_shell=false \
     -o "<checkout>/changes/<name>/reviews/review-<n>.md" -C "<tmp>" - < "<filled brief>"
   echo $? > "<run>/review-<n>.exit"
   echo "review-<n> finished"
   ```

   `allow_login_shell=false` keeps that `PATH` in the reviewer's commands. By default `codex exec` runs each command in a login shell, whose startup files can put another `vard` first, one that reads another notation.

5. Run the script, and wait for it to finish. Stay in this turn until it ends. A subagent that ends its turn while a background command runs may not resume. Check the branches below in their order, and take the first that holds. Each one that opens a session for the reviewer titles it `review <n> · <name> · codex`, so that the owner can tell it from the other sessions.

   - **In Herdr 2.** When `HC_TERMINAL_ID` is set, `hc get "$HC_TERMINAL_ID" --json` shows that terminal `live`, with a `pid` that is an ancestor of your shell (walk up from `$$` with `ps -o ppid= -p <pid>`), and its `labels` hold `herdr.space`, run the script in a terminal of its own, shown as a tab of that space, so that the owner can watch the reviewer work. Run no `hc` command when `HC_TERMINAL_ID` is not set: each one starts a core when none runs.
     1. Start it, with the space's id from the label `herdr.space`:

        ```sh
        hc run --bg --json --no-notify --cwd <run> --label herdr.space=<space id> \
          --label "tab.title=review <n> · <name> · codex" sh <run>/review-<n>.sh
        ```

        Read its address from `.address`. Give it no `--name`: a name allows only 32 characters. It is a child of your terminal, and ends when your session ends.
     2. Wait with this command, as one shell call. Set `<s>`, in seconds, below your shell's command limit. Do not wrap it in a loop, and do not hide its error output.

        ```sh
        hc wait <address> --json --timeout <s>; echo "wait exit: $?"; cat "<run>/review-<n>.exit" 2>/dev/null
        ```

        - If it prints `"reason":"exit"`, or the exit code from `<run>/review-<n>.exit`, the script has finished.
        - If it prints `"reason":"timeout"` and no exit code, run the same command again in a new shell call. Repeat this for as long as it takes. The review has no time limit.
        - If it prints `"reason":"message"`, end the shell call: the message arrives as your next input. Read it, then run the same command again.
        - On any other output, stop and give the owner the exact output. Do not start the reviewer again, because it may still be running.
     3. Remove the terminal with `hc rm <address>` after you commit the review file. Its tab closes with it.

     If step 1 fails, stop and give the owner the exact output. Do not run the script again, with or without a backend: Herdr 2 can report a failure after the reviewer started.
   - **In Herdr.** When `HERDR_ENV` is `1` and `herdr status server` answers, run the script in its own pane, so that the owner can watch the reviewer work:
     1. Run `herdr pane neighbor --direction right --current`. If its result has a `neighbor_pane_id`, the direction is `down`. Otherwise it is `right`.
     2. Run `herdr pane split --current --direction <direction> --cwd <run> --no-focus`, and read the pane id from `.result.pane.pane_id`.
     3. Title the pane: `herdr pane report-metadata <pane> --source valcraft-propose --title "review <n> · <name> · codex"`. A failed title does not stop the review.
     4. Run `herdr pane run <pane> "sh <run>/review-<n>.sh"`.
     5. Wait with this command, as one shell call. Set `<ms>` below your shell's command limit. Do not wrap it in a loop, and do not hide its error output.

        ```sh
        herdr pane wait-output <pane> --match "review-<n> finished" --timeout <ms> >/dev/null; echo "wait exit: $?"; cat "<run>/review-<n>.exit" 2>/dev/null
        ```

        - If it prints `wait exit: 0`, or it prints the exit code from `<run>/review-<n>.exit`, the script has finished.
        - If it prints an error with the code `timeout` and no exit code, run the same command again in a new shell call. Repeat this for as long as it takes. The review has no time limit.
        - On any other error, stop and give the owner the exact output. Do not start the reviewer again, because it may still be running.
     6. Close the pane with `herdr pane close <pane>` after you commit the review file.

     If step 1, 2, or 4 fails, close any pane you created, and run the script without a backend. Each of those steps fails before the reviewer starts.
   - **Without a backend.** Run `sh <run>/review-<n>.sh` in the foreground with the longest timeout your shell allows, or in a wait loop.

   The reviewer finished when `<run>/review-<n>.exit` holds `0` and the review file exists. Otherwise give the owner the exit code and the end of the reviewer's output.

6. If `codex` is unavailable, a fresh subagent of your own model family reviews with the same brief, and "Review" in `change.md` notes this. Tell it to work inside the scratch copy and to write its review to the review file, because a subagent's final message can be lost. The root may tighten this rule or name another reviewer.
7. Commit the review file in a commit of its own, with no other change. `apply` compares the change with the commit that last changed `reviews/`, so the change's files at that commit must be the ones the reviewer read. Keep verdicts and notes out of `change.md` until the last round, so that a later reviewer does not see them.

Only a proven violation blocks. A challenge asks you to rework the solution or to defend it. Notes go to the owner as one line each, with no fix round.

The verdict is the first line of the review file:

- **`not blocked`:** no violation and no challenge.
- **`blocked`:** at least one proven violation. The round may hold challenges too.
- **`challenged`:** no proven violation, and at least one challenge.

The review has three rounds at most. After `not blocked`, write "Review" in `change.md`, and go to "Finish". After round 1 or 2 with another verdict, do this:

1. Fix each proven violation. Check each other place that a finding names under `Kind of mistake`, and fix it only where the same violation holds there. If a fix would break another obligation of the root, do not make it. That conflict is the owner's: put it under "Questions for the owner" with no default. When a later round finds the same conflict, leave its question as it is. When a later edit lets the fix meet that obligation too, make the fix, and remove the conflict's question in the same commit.
2. Answer each challenge that this round raises first in one of two ways:
   - **Rework.** Change the solution so that what the challenge names is gone. Before the edits are applied, write `edits.patch` again, as "The edits" says. On a revision after that, commit the edits to the modules, as "When `apply` hands over" says, and leave `edits.patch` as the owner approved it. Bring each section of `change.md` that the rework touches up to date. Run "Checks" again.
   - **Defend.** Keep the solution, when removing the element or taking the other solution breaks a criterion, an obligation, or a constraint that the challenge does not weigh, or leaves a criterion with no run that proves it. Write that under "Why this design". The reviewer of the next round reads it.
3. A challenge that names the same element or the same other solution as a challenge that you defended in an earlier round, and holds that your defense fails, is a dispute. You defend a solution once. A materially different other solution for the same element is a new challenge: answer it by step 2. Put the dispute under "Questions for the owner" at once, with no default and no recommendation: the reviewer's challenge as this round states it, and your defense. Do not answer it again. It stays there through any later round, as one question: when a later round raises it again, leave the question as it is.
4. A challenge that names the same element or the same other solution as one that you reworked in an earlier round gets a new answer, by step 2.
5. Commit. Run the next round, a full and fresh review at the same scope, unless the round holds nothing but disputes, conflicts, and notes. Then write "Review" in `change.md`, and go to "Finish".

A challenge of an earlier round that the next round does not raise is closed. A dispute is not: its question stays.

Round 3 is the last. Put each violation and each challenge that it holds under "Questions for the owner", with no default: a violation with its finding, and a challenge with the reviewer's text and your defense. A dispute or a conflict that round 3 raises again keeps its one question. For a challenge that has no defense yet, write the defense into the question, and leave "Why this design" as the reviewer read it. There is no fourth round. Write "Review" in `change.md`, and go to "Finish".

A question that holds a finding, a challenge, a dispute, or a conflict names no default and no recommendation, because the owner decides it.

## When `apply` hands over

You are a fresh session on the feature branch, and the session that got stuck does not decide. Read the charter and the rules for the author first, as step 2 of "Start" says. Write your outcome under "Revisions" in `change.md` and commit it, because `apply` reads it from there. Give a revision the heading `### Revision <n>: <what it answers>`, numbered from 1 in the order of the revisions: `apply` names its approval by that number.

A revision before the edits are applied rewrites `edits.patch`. A revision after that is a commit of edits to modules on the feature branch, separate from `change.md`. A revision that edits an interface file or a journey writes "Journeys" and "Journey plans" of `change.md` again. A revision that changes what the change delivers, or that changes, moves, or drops a proof that a criterion names, brings "Intent" and "Acceptance criteria" up to date.

The review of a revision has the same rounds as "Review" says, and the reviewer challenges it. Before the edits are applied, the challenge covers the whole solution. After that, tasks may be merged, so it covers only what the revision adds: step 2 of "Review" says so in `{{SCOPE}}`.

**Contract problem.** You receive the failed obligation, what happened, and what was tried. Choose one outcome:

- **Implementation error.** The contract stands. Say why, and what the task must do differently.
- **Revision within existing authority.** Make the revision. List the affected tasks. Say why each requirement survives and how that will be verified. Review the delta. You may restructure a contract, such as moving a calculation from one module to another, when your analysis shows that requirements survive. This is not permission to weaken a requirement.
- **Anything else.** Consult the charter, as "Questions and the charter" says. If it does not answer, write one question for the owner.

If the review of a revision leaves a question for the owner, which holds a finding, a challenge, a dispute, or a conflict, your outcome is a question for the owner, with it.

**Stopped feature.** Narrow the edits to the root and the modules to the finished part, as an ordinary revision on the same branch. Separate finished work from unfinished work, and list the merged tasks that the narrowing affects. Review the delta. The remainder becomes a new feature.

**An answer of the owner.** The owner answered one or more questions of `change.md`, and the answers change the edits. You receive each question by its number, with the answer in the owner's words or in its decision record. The owner decided each question: do not weigh an answer against the proposal, and write no question that asks it again. Make one revision that carries the answers out. List the affected tasks. Say why each requirement survives and how that will be verified. Review the revision, as above.

**Any other hand-over.** A conflict at synchronization, a change on the default branch that affects this one, a conflict inside the chain, or a patch that does not apply gets the three outcomes of a contract problem.

## Finish

When the owner or Foreman started you, run `git push -u origin feat/<name>`. Then tell the owner the path to `change.md`, the questions with their defaults and proposed scopes, what the charter answered and the path to `answers.md`, and the reviewer's notes. Say that starting `apply` approves the proposal, once the owner has answered each question with no default. Stop.

When `apply` started you, commit and stop. `apply` continues.
