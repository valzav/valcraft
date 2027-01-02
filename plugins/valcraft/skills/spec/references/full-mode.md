# The full mode

Read this only in the full mode. It is the order of the work, from the first question to the review. The rules of `../SKILL.md` still hold: what a module states, where a requirement goes, the questions only the owner answers, and the description's sections.

## Before the root

1. **Another specification system.** When the project already keeps its requirements in another system, such as numbered requirement documents, a change-proposal folder, or IDs that the code cites, ask the owner three things before you draft the root, and wait for each answer:
   - what happens to its documents: kept, moved, or deleted once the specification merges;
   - what happens to its numbers where the code or the tests cite them;
   - what happens to its rules of process, such as how a change is proposed or reviewed.
2. **The rule for disagreements.** Ask the owner once for the rule that decides a disagreement between a document and the code, and wait for the answer. Recommend this rule: a module states what the code does where a document is out of date; the owner is asked only where the code looks like a defect; and the description lists every disagreement. Then follow the owner's rule for each disagreement, and ask only the cases that it leaves to the owner.
3. **The inventory.** Build a list with one row for each requirement or binding statement of every source: each document, each owner's answer, and each rule that the code states in a comment or a test name. A row gives the source with its section, and the statement in a few words. Print the distinct sources that the inventory holds, and compare them with the sources that the description will name. A source that one list holds and the other lacks is a gap: add its rows, or say in the description why the source is left out. A document of `docs/product/` that is not a source, and a journey map, give no row.

## The root and the modules

4. **Draft the root,** as `../SKILL.md` says.
5. **Write one module first, alone.** Choose an area whose module reaches most of the notation that the others will need. Write it in this session, or have one subagent write it. Note what the notation did not allow and how the module worked around it. That note goes into the brief of the other modules.
6. **Write the other modules from one brief.** Start a fresh subagent for each area, with the same brief: this skill, the root, the owner's answers so far, the note of step 5, the area, and the rows of the inventory for that area. Areas that import nothing from each other run side by side, each in its own worktree of the feature branch. The others run in the order the root's split sets. Each subagent writes only its area's files and commits nothing. The brief names a file outside every checkout for the subagent's report and its questions for the owner. When the subagent cannot write that file, it returns the same text as its final message. Copy each area's files into this checkout, ask the owner the questions together, and have the area follow each answer.
7. **Place every row of the inventory:** in the module of its area, in another module, in the root, in the charter, or not carried, with a reason. A row in the charter names the document where the `charter` skill should record it. The description's "Inventory" section gives each row with its place.
8. **Read the root against the modules.** The root was drafted before the close reading that the modules are. Read each paragraph of the root against the modules. Where a module and the root contradict each other, find which one the code, the sources, the owner's answers, and the owner's rule for disagreements support, and correct the other. Most often that is the root: narrow a summary so that it names the module's exception, move an operation to its right place, or drop the sentence. Correct also each sentence of the root that no module and no source supports. When a correction changes what the owner answered, ask the owner, and wait for the answer. Then run "Checks" of `../SKILL.md` over the whole project.
9. **Write the journeys.** Skip this step when the project has no journey map under `docs/product/journeys/`. The interface modules are settled now, so write one journey for each milestone of a map that ends inside the product, by "Journeys" of `propose`: its rules for a map, for one milestone, for a step, for the values, for the order, for a journey that the model cannot run, for the file, and for the start and the place. Then:
   - Run `vard scenarios --json`, and read the result of each journey, as "Checks" of `propose` says.
   - Run `vard journeys`, and read the plan of each journey, as "The start and the place" says.
   - Change no module to shorten a way. The modules state what the code does. Report in the description each way that the plan shows as long, and each step that it marks `unserved`, with your judgement: a gap of the interface, or a limit of the plan.
   - Ask the owner about all the journeys together. Show each journey in full, with its result, and with each difference from the order of its map and the refusal that Vard printed for the map's order. Ask whether its order and its checks are the ones that the owner means. The question has no default: wait for the answers, and make the edit that each one asks for.
   - Run "Checks" of `../SKILL.md` again.

## Review by area

The review has one scope for each module and one for the root. Each scope has its own fresh reviewer, its own scratch copy, and its own review files, and the scopes may run side by side.

- **A module's scope.** `{{SCOPE}}` is: "the module `<file>` and the code of its area: `<paths>`. The project has no accepted root or modules. Compare the module with the code and with the sources of its area: `<paths>`, and with the owner's answers in `spec-notes.md`. The request is that the module states what the code does, except where the owner's answers say otherwise. Read the code as far as you need to test that. A rule that contradicts the code in a concrete case breaks the request, unless an owner's answer covers that case. Read the rest of the specification only as far as this module depends on it."
- **The root's scope.** `{{SCOPE}}` is: "the root against the modules and the owner's answers. The project has no accepted root or modules. Check that each `>` paragraph of the root rests on the sources: `<paths>`, or on the owner's answers in `spec-notes.md`, and that no module contradicts the root. Read the code only as far as you need to build a case."

A file of journeys has no scope of its own. It belongs to the scope of the module that it is a child of, and that scope's text ends with: "The file `<file>` holds journeys. Compare each journey that `spec-notes.md` shows under "Journeys" with the journey of the same title in that file."

Each reviewer writes to `<run>/review-<scope>-<n>.md`, outside this checkout, where `<scope>` is the module's file name without its extension, or `root`.

Each scope has two rounds at most:

- **`not blocked` in round 1:** the scope is done. It gets no round 2.
- **`blocked` in round 1:** fix the proven violations and commit. Run round 2 for that scope: a full and fresh review at the same scope. If a fix would break another obligation of the root, do not make it, and treat it as a blocker from round 2.
- **`blocked` in round 2:** collect its findings, and go on with the other scopes.

When every scope is done, put the collected findings of every blocked round 2 to the owner in one list, each as a question with no default, and wait for the answers. Make the edit that each answer asks for, and commit it. An edit that records the owner's decision gets no third round. Then go to "Final run" of `../SKILL.md`.

## The description

The description of the full mode adds an "Inventory" section, after "Modules": each row of step 7 with its place, or a link to a comment that holds them.

GitHub refuses a pull request body longer than 65,536 characters. When the description passes that length, these sections may go into comments on the pull request, each named in the body with its link: "Inventory", "Paths that write the values", and the list of what each module states under "Modules". The other sections stay in the body: the owner reads them to decide the merge. "Journeys" is one of them.
