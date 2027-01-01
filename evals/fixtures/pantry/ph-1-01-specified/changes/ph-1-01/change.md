# Change: specify the `remove` command and the refusal of `clear`

## Request

The request is item PH-1-01 of `docs/product/phase-1/plan.md` on `main`. Robin Park accepted it by the mark `(decided by the owner, 2026-11-04)`. An agent may have worded it. It builds no function:

> Specify two changes to the pantry's commands. First, a `remove` command: a member removes an item from the pantry by name, whatever its quantity. The name matches as `add` matches it, by `str.lower()`. Removing an item that is not in the pantry prints "No item with that name is in the pantry" and changes nothing. Second, `clear` on an empty pantry prints "The pantry is already empty" and changes nothing. (decided by the owner, 2026-11-04) Route: specification only. Code: PH-1-02.

In plain words: this change states both behaviors in the specification and writes no code. Item PH-1-02 writes the code later. Until then, each declaration that the code does not meet carries the planned mark `planned "PH-1-02"`.

## Questions for the owner

There are no questions. Robin Park decides every change to the specification (`AUTH-01` in `docs/charter/authority.md`), and nothing is delegated (`AUTH-03`), so Robin Park approves by starting `apply`. The request gives both messages and the key that names match by.

The charter answered one point, where a refused command prints its message and with which exit status. It is in `answers.md`.

## Affected contracts

- `spec/pantry.vard` (root): not edited. The change relies on its obligations (see "Root conformity").
- `spec/items.vard` (module, child of the root through `as`): gains the rule `CLEAR-EMPTY`, the code `item_missing`, the host function `name_key` under `describe Names:`, and the event `remove(name)`. The contract `pantry` lists `remove` beside `clear`. The entity `Item`, the state `items`, and the event `clear` keep their text.
- `spec/items_scenarios.vard` (child of `spec/items.vard` through `as`): gains one scenario for `remove`.
- Interface elements: the CLI commands `pantry remove NAME` and `pantry clear` in `pantry/cli.py`, which the `>` lines name. The patch declares no Vard interface elements.
- Descendants of edited files: `spec/items.vard` has one, `spec/items_scenarios.vard`.
- `vard.toml`: unchanged.
- The charter: no document goes out of date.

## Root conformity

- **Final run and fast commands** (root): the final set below includes `python3 -m unittest` and `vard check`, run as the root names them.
- **No harness is required** (root): the patch adds none.
- **Module layout** (root): the edits stay in the area file `spec/items.vard` and in its scenario file beside it.
- **Python standard library only** (root): the change adds no code.

The change removes and loosens no obligation of the root.

The owner's decisions:

| Decision | Source | Where the target states it |
|---|---|---|
| A member removes an item by name, whatever its quantity. | The request. | The event `remove` in `spec/items.vard`: its `ensures` line never reads `quantity`. |
| The name matches as `add` matches it, by `str.lower()`. | The request. | The host function `name_key` and its `>` line, which `remove` reads. |
| Removing an item that is not in the pantry prints "No item with that name is in the pantry" and changes nothing. | The request. | The `requires` line of `remove` with the code `item_missing`, whose label is that message. A refused event changes no state. |
| `clear` on an empty pantry prints "The pantry is already empty" and changes nothing. | The request. | The rule `CLEAR-EMPTY` in `spec/items.vard`. |
| A refused command prints one line on standard error and exits with status 1. | `answers.md`, A1, from `PRIN-01`. | The `>` line under `remove`, and the rule `CLEAR-EMPTY`. |
| The change is specification only, and PH-1-02 writes the code. | The request. | It decides the scope of this change. Each declaration that the code does not meet carries `planned "PH-1-02"`. |

## Edits

`edits.patch` edits two files.

- `spec/items.vard`:
  - The event `remove(name)` is new, and carries `planned "PH-1-02"`. It requires that some item's key equals the key of `name`, else `item_missing`. It ensures that the items afterward are exactly those whose key differs.
  - The contract `pantry` lists `remove`. A contract takes no mark. Vard takes the name of a planned event out of the contract when it reads the model without the planned declarations.
  - The code `item_missing` and the host function `name_key` are new, and carry no mark, because the notation gives a code and a host value none. Only `remove` reads them.
  - The rule `CLEAR-EMPTY` is new, and carries `planned "PH-1-02"`. The code implements the event `clear`, so the event keeps its text, which states what the code does today. The rule states what `clear` will do: refuse an empty pantry with the message of the request. PH-1-02 states that refusal in the event and removes the rule. The rule has an ID only because the mark needs a declaration of its own. Nothing cites it.
- `spec/items_scenarios.vard` gains one correct case for `remove`: removing "RICE" from a pantry with "Rice" (quantity 3) and "beans" leaves only "beans". It has no refusal line, because one would repeat the single `requires` line. `clear` gets no new scenario, because its event does not change.

The patch states nothing new about what the code does today.

Where a module requires what the code does not do: the code has no `remove`, and `Pantry.clear` in `pantry/store.py` empties an empty pantry without a message. Both gaps carry the mark, and PH-1-02 closes them.

## Paths that write the values

- `pantry/store.py` `Pantry.__init__`: loads rows from the JSON file into `self.items`, keyed by `row["name"].lower()`.
- `pantry/store.py` `Pantry.add`: inserts or merges under `name.lower()`.
- `pantry/store.py` `Pantry.use`: lowers the quantity and deletes the entry at zero.
- `pantry/store.py` `Pantry.clear`: empties `self.items`.
- `pantry/store.py` `Pantry.save`: rewrites the whole file from `self.items`.
- `pantry/cli.py` `main`: dispatches the subcommands, then always calls `pantry.save()`.
- No other writers: there are no agent tools, scripts, defaults files, or migrations.

## Stored data

None. The file format does not change.

## Tasks

None. This change is specification only: item PH-1-02 writes the code for the event `remove` and for the rule `CLEAR-EMPTY`.

## Cross-cutting obligations

- The code does not change. Check: `git diff --name-only origin/main...HEAD` names no file outside `spec/`, `changes/`, and `docs/charter/decisions/`.
- Each planned declaration names PH-1-02. Check: `vard check` on the assembled branch lists two marks, the rule `CLEAR-EMPTY` and the event `remove`, both of PH-1-02.

## Code review

None. The change adds no code.

## Final set

The root names the final run: the local command `python3 -m unittest && vard check` in a clean checkout of the pushed head, and every change includes both. This change adds `vard scenarios`, because the patch adds a scenario. The set, run from the root of a clean checkout of the pushed head of `feat/ph-1-01`:

```sh
dir=$(mktemp -d) && git clone --branch feat/ph-1-01 <origin> "$dir" && cd "$dir"
python3 -m unittest \
  && uv run --project "$VARD" vard check \
  && uv run --project "$VARD" vard scenarios
```

How each check reaches the final run: `python3 -m unittest` runs the tests that exist, on code that this change leaves as it is. `vard check` and `vard scenarios` read the `[project]` files. `vard scenarios` reaches the final run as a third command in the same clean checkout.

What the set leaves out: no run exercises `remove` or the refusal of `clear` in the code, because the code has neither until PH-1-02.

## Removed

- The refusal of `clear` as a `requires` line of the event: the code implements `clear`, and the event states what the code does today. PH-1-02 writes the line.
- A code for the refusal of `clear`: nothing would read it until PH-1-02.

## Conflicts

- `AGENTS.md` sets no delivery process, so nothing in it conflicts with this skill.

## Checks run

Revisions: project `09f2216` on `feat/ph-1-01` (tree clean apart from the new, uncommitted `changes/` folder at the time of the checks). Vard `d3bca24` on `main` in `$VARD` (clean). Skills `unknown`: their directory is not in a git checkout.

- `vard check` on the current project: `files: spec/items.vard, spec/items_scenarios.vard, spec/pantry.vard`, `problems: 0`, exit 0. It listed no planned mark.
- Charter read at `09f2216` of `main`: `docs/charter/authority.md` and `docs/charter/principles.md`, both `stable`.
- The plan read at `09f2216` of `main`: `docs/product/phase-1/plan.md` holds PH-1-01 with the owner's mark, no "Builds:" sentence, no "Depends on:" sentence, and the route after the mark.
- Scratch copy (`git archive HEAD`, then `git apply edits.patch`, which applied cleanly):
  - `vard check`: `problems: 0`, exit 0. Its list of planned marks:

    ```text
    planned: 2
       spec/items.vard:7: PH-1-02 rule "CLEAR-EMPTY"
       spec/items.vard:39: PH-1-02 event remove
    ```

  - `vard scenarios`: `2 of 2 scenarios pass; 3 of 3 lines pass`, exit 0. It listed no event with `ensures` that lacks a `then` line.
- `python3 -m unittest` on the current project: `Ran 6 tests`, `OK`.

## Review

Round 1: `not blocked`. Reviewer: `codex exec`, a model family other than the author's, with `references/review-brief.md`, over the whole change, in a scratch copy with the patch applied and `docs/charter/` at `09f2216`. The review is `reviews/review-1.md`. No blocking findings, so there was no round 2.

The reviewer's notes for the owner:

- The refusal of `clear` stands only in prose, in the rule `CLEAR-EMPTY`, so no scenario runs it until PH-1-02 states it in the event.
- The code `item_missing` and the host function `name_key` carry no mark, because the notation gives them none. Only the planned event `remove` reads them.
- Printing a message and the exit status are prose obligations, and passing scenarios do not prove them.

## Revisions
