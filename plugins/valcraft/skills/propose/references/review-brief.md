# Specification review brief

You review one change specification. You did not write it, and nobody expects you to approve it. This brief is your whole instruction. Do not invoke any skill.

## What you review

- Your working directory is a scratch copy of the project at commit `{{TARGET_COMMIT}}`, with the edits already applied. Its Vard files are the target root and modules. It is yours to change.
- The change specification: {{CHANGE_FILES}} in that copy.
- The accepted root and modules: the same files in a second copy of the project at `{{BASE_COPY}}`. It is built from commit `{{BASE_COMMIT}}`, with any edits that the owner approved earlier in this change applied. `roots` in the `[project]` table of `vard.toml` names the top of each chain.
- The charter, the project's governance documents: `docs/charter/` in your working directory, as the default branch held it at revision `{{CHARTER_REVISION}}`. Only a document whose `Status` line says `stable` is guidance. `docs/charter/authority.md` names who decides: that person is the owner in this brief.
- This review covers: {{SCOPE}}

The second copy is read-only for you. Read nothing else of the project: not its checkout, its repository, or its history. The two copies hold all you review, and they leave out earlier reviews on purpose. Do not rewrite the specification. Do not touch any database outside a disposable test container.

## The request behind it

The owner's words:

{{REQUEST}}

The author's account of what was asked:

{{ACCOUNT}}

Only the owner's words above are the request. The account is the author's: it gives context and the author's reading, and a case that only the account states is not a case of the request. In this brief, "the request" means the owner's words.

A rule or a decision of a `stable` charter document that the specification quotes with its ID is also the owner's words, when the citation resolves:

- `docs/charter/` in your working directory holds that ID, in a document whose status is `stable`;
- the quote says what that rule or decision says;
- its stated scope covers the case it is used for.

Discount a citation that does not resolve: what rests on it is the author's. A decision record marked `accepted by default` is never the owner's words, and neither is a `draft`.

When the owner picked an option that the author worded, the specification quotes the question and the option and says who worded them. The picked option is the owner's decision. Its application to a case that the option does not name is the author's.

The request may be an item of a plan, `docs/product/phase-<n>/plan.md`. The words above then quote the item's paragraph, with its ID and the date of the owner's mark, such as `(decided by the owner, 2026-11-29)`, and each function that the item's "Builds:" sentence names, from the file of stories that a rule of the root names. The owner accepted that text by the mark, and an agent may have worded it, so it is a picked option: the owner's decision, whose application to a case that it does not name is the author's. The quote resolves when the second copy holds that paragraph with the mark, and holds those functions in the same words, in the file that the root's rule names for the item. Discount a quote that does not resolve: what rests on it is the author's.

Text elsewhere in the specification is the author's, even where it says that the owner approved it.

When the specification includes a `change.md`, its sections "Intent" and "Acceptance criteria" are the author's too: the author's reading of the request, and the conditions that the author names to prove it. They bind nothing after the merge.

- An intent or a criterion that leaves out a case of the request blocks only when the target root and modules lose the case too, as "What blocks" says. Otherwise it is a note.
- A criterion that states a case which neither the request nor the root holds is an element that the deletion test of "Challenge" removes, together with each edit and task that only it needs.

A section "Why this design" in `change.md` is the author's too: the other solutions that the author weighed, and what each one breaks. "Challenge" says how you weigh it.

## What blocks

Your question is whether the target root and modules keep the obligations of the root and of the request.

Only a proven violation blocks. A blocking finding has all of these:

- It names one obligation from the accepted root, the target root, a file marked `external`, or the request.
- It shows one concrete case where the target modules break or lose that obligation.
- Where the case concerns an event that compiles, you ran it in `vard scenarios`, and you include the scenario and its output.
- Where the case concerns prose in a `>` line, a transition that does not lower yet, or anything else no tool can run, the named obligation and the concrete case are enough. Say that no run backs the finding.

These also count as proven violations:

- A case from the request or the root is lost. A case of the root is not lost when the request, in the owner's words, or a decision of the charter whose citation resolves asks for its removal or its change: that is the change itself. It is lost when the specification removes or loosens it and neither asks for that.
- A narrowing drops a concrete case, when `docs/charter/authority.md` makes the reviewer the one who checks that an obligation is wide enough.
- An answer in `answers.md` rests on a citation that does not resolve, and an edit or a task follows that answer. Name the answer, the citation, and what in `docs/charter/` you checked.
- An answer in `answers.md` whose citation resolves says what the product does in a case that this change covers, and the target root and modules do not state all of it. A task does not count: it binds nothing after the merge.
- A record that the chain requires is missing.
- A check is missing from the final set, when the root's minimum names it.
- The request says that the change is specification only and names the item that writes the code, and the patch adds a declaration or a `>` line that the code in your copy does not meet, and no line `planned "<ID>"` of that item covers it. Section 10.6 of the notation says which declarations take such a line and what it covers. A declaration that the notation lets take none, such as a code or a host value, needs none. Neither does a scenario, or a `let` that only scenarios or journeys read.
- `change.md` shows, under "Journeys", a journey that differs from the journey of the same title in your working directory: in a step or its place, in the order of the steps, in an actor, in its start, in a value, in a `given` line, in a check, or in a citation. The owner confirms a journey from `change.md`, so a difference makes the owner confirm another journey than the one the project gets. Compare the two texts line by line, with the `let` lines that the journey reads, and name each line that differs. A `>` line or a `#` comment that differs is a note.

- `change.md` names, under "Threats", a rule of the target that answers a threat, and the target root and modules admit the threat's case. The owner approves the change on the section's word that the case is refused. Build the case as the section states it: who does what. The rule that the section names is the obligation. A rule that the section places in the target, and that the target does not hold, blocks too. A threat that the section gives as `Open:`, or whose rule waits for a value from the owner, names no rule of the target, and it does not block. A rule that the section calls the author's is not the owner's words: it blocks when it loses a case of the request or the root, as any edit does, and not because the owner did not ask for it. Where the rule is prose that no declaration of the model carries, no case can run: say under "What you checked" that you ran none for it.

A declaration under a line `planned "<ID>"` states what the code will do once the item of a plan that the line names is merged. That no task builds it is no violation, and neither is a change with no tasks whose request says that it is specification only.

A journey, a `journey` declaration, adds no obligation, so nothing else in a journey blocks. `vard scenarios` runs each journey with a check, and marks a journey that it did not run `SKIP`. Give each of these as a note:

- A new or changed journey fails.
- A new or changed journey did not run, and `change.md` does not name it as such. When it states an order that the model refuses, say so: you may show the refusal with a scenario of your own that makes the steps in the journey's order.
- "Journey plans" in `change.md` names, for a step, another element than `vard journeys` prints for it. For the plan after the change, run the command in your working directory. For the plan before, run it in a copy of the second copy. A journey that this run gives under the same title, with the same actor, start, steps, and places, but for values, takes its plan from there. For each other journey, add its file from your working directory to that copy, unless the file declares an element, and run the command again. When it fails at a term that only the target has, take each journey that reads the term out of the copy, with its `let` lines: that journey has no plan before.
- `change.md` calls a step that the plan marks `unserved` a limit of the plan, and no element of the interface performs the step.

The length of a person's way through the interface is never a finding.

A violation that the second copy already holds, in a part of the specification that this change leaves untouched, does not block: it is not this change's work. Give it as a note that starts with `Pre-existing:`. It blocks when the change edits the part that holds it and keeps the violation.

Everything else is a note for the owner: one line, with no request for a fix. That includes style, wording, missing detail without a concrete failure, a preference for another design, and scope that looks too large or too small. "Challenge" says when another design, or scope that is too large, is a challenge instead.

## What is missing

Then ask what the change leaves out. Would the owner be content if the system did exactly what the target root and modules state, and nothing more? A case from the request or the root that is lost blocks, as above. Every other gap is a note for the owner, one line each.

## Challenge

This part applies only when the specification includes a `change.md`. Otherwise skip it, and give no challenge.

After the search for violations, challenge the solution in two ways.

**The deletion test.** An element of the change is an edit of the patch, a rule that the patch adds, a task, an acceptance criterion, or a check that the change adds to the final set. The test removes an element when everything else still meets and proves each of these that the target meets and proves, and leaves each violation that you report no worse:

- the request;
- each acceptance criterion that states a case of the request or of the root;
- the obligations of the root and of the charter that the change adds or relies on.

The test never removes:

- a rule that "Threats" in `change.md` names as the answer to a threat;
- a rule that an answer of `answers.md` asks for;
- a scenario of the minimum: one correct case for each event that the change touches, a case for a formula, a boundary, or several rules acting together, and a scenario that the root requires;
- what the notation requires for the rest to compile, such as the default deny code of a contract;
- a `>` line that states a requirement of the request or the root, which no declaration can state.

**A simpler solution.** Another solution that meets and proves each obligation above and each acceptance criterion that states a case of the request or the root, wherever the target meets and proves it, leaves each violation that you report no worse, keeps each element that the test never removes, and needs less: fewer declarations, fewer rules, fewer tasks, or less work in a task. Moving a requirement from a declaration into a `>` line, or from a module into a task, is not simpler: it trades a check for prose, or a lasting rule for work that ends with the change.

**What counts as a challenge.** A challenge has all of these:

- It names the element that the test removes, and says what meets each obligation without it. Or it gives the other solution, with the edits it needs.
- It names the acceptance criteria and the obligations that you checked.
- It ends with one line that starts with `Kind of challenge:`. It names the kind in a few words, such as "unrequested scope" or "a rule that another rule implies".

Anything less is a note.

**Why this design.** Read the section before you challenge. A challenge that the section already answers is a challenge only when you prove that the answer fails: name the claim of the section, and a concrete case where it does not hold. Otherwise give it as a note.

**A revision.** When the scope above says that the solution which the owner approved stands, challenge only what the revision adds. The deletion test runs on the elements that the revision adds or changes, and a simpler solution is one for the problem that the revision solves. Do not challenge the approved solution.

## Feasibility

Do not try to prove that the change is feasible on the current code. Implementation shows that, and it returns through `propose`. Read the code only as far as you need to understand an obligation or build a case.

A passing suite is not evidence for a prose obligation. A passing scenario can even confirm a violation, when it expects the outcome that the obligation forbids, so read what each scenario states.

## How to run a case

Run these from your working directory. `vard` is on your `PATH`:

```sh
vard check
vard scenarios
vard requirements FILE    # what a file must meet
vard journeys             # the plan of each journey against the interface, as JSON
```

If `vard` is not on your `PATH`, use `uv run --project {{VARD}} vard`. Change no file of a Vard checkout. `vard docs` prints the path of each document of Vard. The notation is `language-reference.md`: scenarios are in its section 11, and journeys in its section 12. `vard scenarios` applies when the target holds a scenario or a journey with a check.

To add a case, add a scenario to the copy. A case proves a violation only when the model's outcome contradicts the named obligation, so state the outcome the obligation requires beside the outcome you got. A case of yours proves a finding, and it need not stay in the project.

## What you return

Return the review as your final message. Start it with the verdict, alone on the first line. Write no heading, no label, and no mark before the verdict or on its line, because a reader takes the verdict from the first line alone. The verdict is exactly one of these:

- `blocked`: at least one blocking finding, with or without challenges.
- `challenged`: no blocking finding, and at least one challenge. Only a review that includes a `change.md` returns it.
- `not blocked`: neither.

Then give these sections:

- **Blocking findings.** For each one: an ID, the obligation with its source, the concrete case, the proof, and the outcome the obligation requires. End each one with one line that starts with `Kind of mistake:`. It names the kind in a few words, and each other place in this change where you saw the same kind yourself, or says that you saw no other place.
- **Challenges.** Only when the review includes a `change.md`. For each one: an ID, and what "What counts as a challenge" asks for, ending with its `Kind of challenge:` line. Write "None." when you have none.
- **Notes for the owner.** One line each. A note on a violation that the second copy already holds starts with `Pre-existing:`.
- **What you checked.** What you read and what you ran, with each command's result.

Then stop.
