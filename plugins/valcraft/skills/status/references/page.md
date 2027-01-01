# The plan as a page

Build one HTML page that shows a person where the work of the plan stands. The program gives the facts of its table, so the page and the table in the terminal agree. The words are yours.

## Sources

Read them fresh at each call. Use nothing that you remember from an earlier call.

1. **The program.** Resolve this skill's base directory with `readlink -f`. In the project's checkout, run `python3 <base dir>/scripts/plan-status.py --json`. It gives the plan's path and its phase, the default branch and its head, and for each item: its ID, its status, what goes on with it now, its pull requests with their links and the branch that each goes into, the items it depends on, its first sentence, and, for a `done` item, whether the owner's sentence "Built:" in the plan says so (`done_by` is `sentence`) or the forge shows a pull request that is merged into the default branch (`forge`). When the program exits with an error, show the error as it is, and stop.
2. **The plan, the requirements, the charter, and the changes,** on the default branch of origin, which the program names. Read a file with `git show origin/<branch>:<path>`. `plan-form.md` gives the form of the plan and of a function.
   - The plan, at the path that the program gives: the whole text of each item, the parts that an item names, a wait that its paragraph states in plain words, what stands after its mark, and the sections `## Hypotheses to check` and `## To be discovered`.
   - The file of stories that the project's root names, as "A function" of `plan-form.md` says: the functions that each item's "Builds:" sentence names. Read the root, each file that `roots` names in the `[project]` table of `vard.toml`, for the rule. When the functions of an item cannot be read there, because the root names no file of stories or its rule leaves two files that hold the item's number, give the item's numbers without their text, and say on the page which of the two holds.
   - `prd.md` of the plan's folder, where the project has one: the lists "later" and "not doing" of its section `## Release`. A project that wrote its plan by hand may have no `prd.md`: say so on the page.
   - `docs/charter/decisions/`: each record that decides something about an item, or that names its parts.
   - `changes/archive/*/summary.md`: what each merged change did, and what it left for later.
3. **The forge.** Read a pull request with `gh pr view <number>` when you say what it did. Where an item waits for something outside the repository that the forge can show, such as a pull request or a release of another repository, read its state there. When you cannot read it, say so on the page.

## The table

The table has one row for each item of the program's output: no more, and no fewer. Its columns:

- **Item:** the ID.
- **What it is:** one line, in your words, from the item's text and the functions that it builds. Under it, a second, smaller line on its present state: what the program gives as "now", and what you read, such as what is merged and what is left.
- **Progress:** see below.
- **Status:** the program's status, unchanged.
- **Work:** each pull request of the program's output as a link, with its number and its state. Write "not read" where the program gives none because the forge did not answer.
- **Depends on:** the items that the program gives. Add, in plain words, anything else that the item's text says it waits for.

Sort the rows by status, in this order: `stopped`, `work`, `planning`, `not started`, `draft`, `done`. Inside a status, keep the program's order, which is the order of the plan.

**Progress** is a count, never an estimate.

- The parts of an item are what its text or a decision record names as parts: the entries of a numbered list, the rows that it lists, or the pieces of work that it names one by one. The functions of its "Builds:" sentence are not its parts: an item may build a part of a function. An item that names no parts is one part.
- Progress is the merged parts over the named parts, as a percent with the count beside it: "33%, 1 of 3".
- A part is merged only when a merged pull request or a file on the default branch shows it. Work on a branch, an open pull request, or a finished task of a running `apply` is not merged. Say it in the line on the present state.
- For a `done` item, its merged pull request shows its parts as merged, unless a source that you read, such as the change's summary, says that a part was left out. Count such a part as not merged, so the item stays `done` with a progress below 100%, and say under the table which part, and what says so.
- A `draft` item is "not counted": the owner has not accepted it.
- Do not estimate effort, or how far unmerged work has come.

Above the table, give the phase and the plan's path, the count of items in each status, from the program, the date, and the default branch with its head.

Under the table, say how you counted the progress: for each item with more than one part, which parts you counted and what shows that each merged one is merged. Say which `done` items the plan marks with the owner's sentence "Built:", and which the forge shows as merged. Show each note of the program.

## The account

Under that, write in plain words, in the language that the person writes to you in:

- **What is done so far,** in blocks by area of the product, with the pull requests as links.
- **What is not done.**
- **What waits for the owner's decision:** each draft item, which waits for the owner's mark, each change that waits for an answer or an approval, each pull request that waits for the owner's merge, and each stopped run.
- **What is still open in the plan:** its sections `## Hypotheses to check` and `## To be discovered`, in short.
- **What the phase leaves out:** the lists "later" and "not doing" of the requirements. They are statements of a draft: say of each whether it carries the owner's mark, `(decided by the owner, <date>)`, and call one without the mark a hypothesis.
- **What you could not verify.**

## Rules

- State nothing that you did not check. Name what you could not verify.
- The statuses, the pull requests, and the dependencies between items are the program's. Change none of them, also where you read the evidence differently: say the difference under "What you could not verify".
- The page follows the viewer's light or dark theme.
- The page is one file that shows without the network: it loads no script, style sheet, font, or image from another address. A link that the viewer follows, such as one to a pull request or to the plan on the forge, is not a load.
- The file starts with `<meta charset="utf-8">`, so that the copy on the disk shows every letter right when a browser opens it.

## Where the page goes

1. Write the page to `.valcraft/status/index.html` in the project's checkout. The skills keep their working files under `.valcraft/`, which the project's `.gitignore` names. When `git check-ignore -q .valcraft/status` fails, write nothing in the checkout: write the page in a folder that `mktemp -d` makes instead, and tell the person that the project does not ignore `.valcraft/`.
2. Publish the page when this session has a tool that publishes an HTML file as an artifact, such as the Artifact tool of Claude Code, and the person did not ask for a file only. Follow that tool's own rules for a page.
   - When `.valcraft/status/artifact-url` holds a link, publish a new version of that artifact. When that artifact no longer exists, publish a new one.
   - Write the link of the artifact that you published to `.valcraft/status/artifact-url`, as its only line. Where the project does not ignore `.valcraft/`, write no such file: the link is in your message only, and a later call publishes a new artifact.
   - An artifact goes to the person's own account at the tool's service. Say so with the link.
3. Tell the person the file's path, the artifact's link when there is one, the count of items in each status, and what you could not verify.

You change nothing else: you make no commit, create no branch, push nothing, and write nothing on the forge.
