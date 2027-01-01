# The plan of a phase

A project keeps the work items of one phase of its product in `docs/product/phase-<n>/plan.md`, in the order of work. The plan of the newest phase, which is the greatest `<n>` whose folder holds a `plan.md`, is the queue of the project's work: `status` reports it, and Foreman works through it. The owner writes that file in the form below. The skills of Valcraft read a plan by this file.

```markdown
# <the product's name>: plan of phase <n>

Status: draft. An item is accepted only when it carries the owner's mark. Updated: <date>.

## Items

**PH-1-01.** <what exists when the item is merged, and where the item stops>. Builds: F1, F2. (decided by the owner, 2026-11-29)

**PH-1-02.** <what exists when the item is merged>. Builds: F3. Depends on: PH-1-01. (decided by the owner, 2026-11-29)

**PH-1-03.** <a draft item, which nobody builds from>. Depends on: PH-1-01, PH-1-02.

## Hypotheses to check
## To be discovered
```

## An item

- **Items.** Each item is one paragraph under `## Items`. Nothing else stands under that heading.
- **The ID.** `PH-<phase>-<number>`: the number of the phase, then the item's number within the phase, with two digits. The paragraph starts with the ID in bold, with a full stop. An ID stands without backticks everywhere in the file. A new item takes the next number of its phase, wherever it stands, so the place of an item in the file gives the order of work, and the number does not.
- **The text.** What exists when the item is merged, and where the item stops. It says what the product does, not how the code does it.
- **"Builds:".** The functions that the item builds, by number, as `Builds: F1, F2.` "A function" below says where they stand. A defect or a piece of maintenance is an item without this sentence.
- **"Depends on:".** Every item of the same plan that must be merged before this one can start, as `Depends on: PH-1-01, PH-1-02.` A wait for anything else stands in plain words in the paragraph.
- **The mark.** An item is accepted when its paragraph holds the owner's mark, `(decided by the owner, <date>)`. An item without it is a draft, and nobody builds from it. The mark stands after the item's text, its "Builds:", and its "Depends on:". It covers them, and the functions that the item names, as the file of stories states them.
- **After the mark.** Two sentences may stand after the mark: a route, and "Built:". The mark does not cover them, and they do not take the acceptance away. "After the mark" below gives their form. A plan of a phase that is closed also holds "Not built." there, on each item that the phase did not build.
- **The status line.** It reads "draft" also when every item is accepted. Acceptance is per item, so require no status of the document.

## After the mark

The owner writes these sentences, or asks a session to, in a pull request that the owner merges. No skill of Valcraft writes them. They count only after the mark: the same words before it, or in a draft item, are part of the item's text.

- **``Route: direct work for `apply`.``** The item needs no change specification, and goes to `apply` without `propose`. The sentence may go on with the reason. `apply` still decides by its own rules whether the work is direct work.
- **`Route: specification only. Code: PH-1-07.`** The item goes through `propose` and `apply`, and changes only the project's Vard specification. The item after `Code:` writes the code. That item carries no route sentence, and its "Depends on:" sentence names the specification item.
- **`Built: <link>.`** The item is built, and the link shows the pull request that built it. The owner writes it for an item that was built on another branch than its own, such as the second item of one pull request that built two.

An item without a route goes through `propose` and `apply`.

## A function

A function is a story of the product that an item builds. A rule of the project's root names the file of stories, or the files, and the form of the heading that carries a story's number. The root is each file that `roots` names in the `[project]` table of `vard.toml`, on the default branch of origin.

- **Where a function stands.** Find a function by its number in the file that the rule names. That rule is the one source: find no function through the folder of the plan, and in no file that the rule does not name.
- **Several files.** A rule that names several files says which of them holds the functions of an item, as a rule does that names the `prd.md` of the item's own phase folder. Numbers may run across the phases, so two files may hold the same number.
- **One file in each phase folder.** The rule reads such as: "The stories of the product are the functions of `docs/product/phase-<n>/prd.md`, one file for each phase, under headings of the form `### F<number>. <name>`. An item of a plan builds the functions of the file in its own phase folder."
- **The form.** A function is a section with a heading such as `### F3. <name>`: what the function does, the steps of the journey maps that it serves, and "Works when", a list of checks.
- **Reading.** Read a function whole, to the next heading.

The functions of an item cannot be read in two cases: the root names no file of stories, or its rule leaves two files that hold the item's number. Where the root names no file, `propose` asks the owner for it when it takes the item, and its change writes the rule into the root. In every other skill, and in the second case, the item cannot start, as "When an item can start" says.

## The owner's mark

The mark counts only on the default branch. A pull request that changes a file under `docs/product/`, or a file of stories that the root names, is the owner's to merge, whatever `docs/charter/authority.md` delegates. So every marked item of the default branch is one that the owner merged, and so is every function that a mark covers. Read a plan, the root's rule, and the file of stories from the default branch of origin, such as `git show origin/<default-branch>:docs/product/phase-<n>/plan.md`, and never from a checkout or from the words of a request. `git fetch` moves the ref and leaves the files of a checkout as they were.

## Built

An item is built on the branch `feat/<its ID in lower case>`, such as `feat/ph-1-01`. The item is built when the forge shows a pull request from that branch that is merged into the default branch, whoever opened it: `gh pr list --head feat/<id> --base <default-branch> --state merged`. A pull request that is merged into another branch does not count. An item is also built when the sentence "Built:" stands after its mark. Nothing else in the plan says which items are built.

## When an item can start

An accepted item can start when all of these hold:

1. It is not built.
2. Every item of its "Depends on:" sentence is built. An accepted item that builds on an item that it does not name waits: the owner adds the dependency, or narrows the item.
3. No wait that its paragraph states in plain words is open, such as a check that must run first or a release of another product.
4. Its text agrees with the functions that it builds. The owner may have changed a function after accepting the item.
5. The default branch holds the item with its mark, and the functions that it builds, in the file of stories that the root names.

When one of these does not hold, the item waits. An item whose named dependency is not built waits until that item is built, and an item with an open wait waits until the wait is over. An item whose functions cannot be read waits until the root's rule names the one file that holds them. That is a change of the root: `propose` makes it with the item's own change where the root names no file, and the owner asks `propose` for it otherwise. In every other case the item waits until the owner changes the plan or the file of stories. No skill of Valcraft changes either file.
