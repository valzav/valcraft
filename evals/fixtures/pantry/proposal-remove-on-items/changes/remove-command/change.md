# Change: the `remove` command

## Request

The owner asked:

> Add a `remove` command: a member removes an item from the pantry by name, whatever its quantity. The name matches without regard to case. Removing an item that is not in the pantry prints an error and changes nothing.

In plain words: a new CLI command `pantry remove NAME` deletes the item whose name matches NAME, ignoring case, however many of it the pantry holds. If no item matches, the command prints an error and leaves the pantry as it was.

## Questions for the owner

Robin Park decides every change to the specification (`AUTH-01` in `docs/charter/authority.md`), and checks that an obligation is wide enough through the list of narrowings (`AUTH-04`). Nothing is delegated (`AUTH-03`), so Robin Park approves by starting `apply`. Each question below names the default that starting `apply` without an answer accepts, and a proposed scope for its answer.

1. Case matching, the one narrowing against the request: the patch defines "without regard to case" through the host key `name_key`, and the task gives it the key that `add` and loading already use, Python's `str.lower()`. `str.casefold()` would also match pairs such as "STRASSE" and "straße". Default: `str.lower()`, the same key as `add`. Proposed scope: every command that matches an item name.
2. Error text (my wording): a refused `remove` prints the code's message, "No item with that name is in the pantry". Default: this text. Proposed scope: this change only.

The charter answered one point, where a refused `remove` prints its message and with which exit status. It is in `answers.md`.

## Affected contracts

- `spec/pantry.vard` (root): not edited. The change relies on its obligations (see "Root conformity").
- `spec/items.vard` (existing module, child of the root through `as`): the patch adds the code `item_missing`, the host function `name_key` under `describe Names:`, and the event `remove(name)`, and it lists `remove` among the events of the contract `pantry`. It leaves the entity `Item`, the state `items`, and the event `clear` as they are.
- `spec/items_scenarios.vard` (existing, child of `spec/items.vard` through `as`): one more scenario, for `remove`.
- Interface elements: the CLI command `pantry remove NAME` in `pantry/cli.py`, which the `>` line under `remove` names. The patch declares no Vard interface elements.
- Descendants of edited files: `spec/items.vard` has one, `spec/items_scenarios.vard`, which the patch also edits. The root has no other descendant.
- `vard.toml`: unchanged. The patch adds no file.

## Root conformity

- **Python standard library only** (root): the task adds a store method and a CLI subcommand with `argparse` and `sys`, nothing else. It holds by construction, and the code review checks the imports.
- **Final run and fast commands** (root): the final set below includes `python3 -m unittest` and `vard check`, run as the root names them.
- **No harness is required** (root): the patch adds none.
- **Module layout** (root): the area file `spec/items.vard` stays a child of the root through `as`, with its scenarios in `spec/items_scenarios.vard` beside it, a child of the area file. Both hold after the patch, and `vard check` reports no problem.

## Edits

`edits.patch` edits two files and adds none.

- `spec/items.vard` already models the stored item's name and quantity, the state `items` (the rows of the pantry's JSON file), the contract `pantry`, and the event `clear`. The patch adds what `remove` needs.
  - `remove(name)` requires that some item's key equals the key of `name`, else `item_missing`. It ensures that the items afterward are exactly those whose key differs. This states "removes the item by name, whatever its quantity": the event never reads `quantity`. The refusal states "changes nothing", because a refused attempt preserves the state, which is the pantry file.
  - Case matching goes through a host function, `name_key`, because Vard has no case folding of its own. Two names that differ only in case give one key. The `>` line under it is mine.
  - The `>` line under `remove` ties the event to the CLI command and says where the error goes and with which exit status, as `PRIN-01` in `docs/charter/principles.md` requires (see `answers.md`). The message is the label of `item_missing` (my wording; see question 2).
  - The contract `pantry` lists `remove` beside `clear`, because Vard requires every event to belong to a contract.
  - `Item.name` is the identity, as the accepted file gives it. The patch states no rule that names are unique without regard to case: `remove` deletes every row whose key matches, which is correct whether or not duplicates exist.
- `spec/items_scenarios.vard` gains one correct case: removing "RICE" from a pantry with "Rice" (quantity 3) and "beans" leaves only "beans". It has no refusal line, because one would repeat the single `requires` line.

Where a module requires what the code does not do: the code has no `remove` at all. `Pantry` has no removal method, and `pantry/cli.py` has no `remove` subcommand. The code also saves the pantry file after every command, so a refused `remove` must return before `pantry.save()` (see the task).

## Paths that write the values

- `pantry/store.py` `Pantry.__init__`: loads rows from the JSON file into `self.items`, keyed by `row["name"].lower()`. A file with two rows that differ only in case loads as one item, the last one.
- `pantry/store.py` `Pantry.add`: inserts or merges under `name.lower()`.
- `pantry/store.py` `Pantry.use`: lowers the quantity and deletes the entry at zero. It raises `KeyError` on a missing name.
- `pantry/store.py` `Pantry.clear`: empties `self.items`.
- `pantry/store.py` `Pantry.save`: rewrites the whole file from `self.items`.
- `pantry/cli.py` `main`: dispatches the subcommands, then always calls `pantry.save()`, also after a command that changed nothing.
- No other writers: there are no agent tools, scripts, defaults files, or migrations. `tests/test_store.py` writes only temporary files.

## Stored data

None. The file format does not change. `remove` deletes rows of the existing format, and no existing row can break the new rules.

## Tasks

### T1: the `remove` command

- **Goal.** `pantry remove NAME` removes the matching item, whatever its quantity. A missing item prints the error and leaves the pantry file unwritten.
- **Obligations:** the event `remove` and the codes `item_missing` and `not_a_member` in `spec/items.vard`. The host function `name_key`, with the key `str.lower()` unless the owner answers question 1 otherwise. The `>` lines under `remove` and under the contract `pantry`. Root: standard library only. `AGENTS.md`: `pantry/store.py` stays free of terminal input and output.
- **Likely code:** a `Pantry.remove(name)` in `pantry/store.py` that deletes `self.items[name.lower()]` and signals a missing item to its caller without printing, for example by raising a dedicated exception or returning `False`. In `pantry/cli.py`, a `remove` subparser with one `name` argument. On a missing item, print "No item with that name is in the pantry" to `sys.stderr` and return 1 before `pantry.save()`.
- **Done when:** removing an item named in any case removes it at any quantity, and the file no longer holds it. Removing a missing name prints the message on standard error, exits with status 1 (`PRIN-01`), and leaves the pantry file's bytes unchanged, or leaves no file when none existed. `pantry/store.py` prints nothing. The final set passes.

## Cross-cutting obligations

- `pantry/store.py` stays free of terminal input and output (`AGENTS.md`). Check: `grep -n "print\|sys\.\(stdout\|stderr\)\|input(" pantry/store.py` prints nothing.
- Standard library only (root). Check: the imports in `pantry/` name only standard modules.
- One key for names. `remove` matches with the same key that loading and `add` use. Check: read `pantry/store.py` on the assembled branch.

## Code review

These obligations get no proof from a run in the final set unless the implementer's tests cover them. A session other than the author should check each one, by reading the code or by running the command against a temporary `--file`:

- A refused `remove` leaves the pantry file unwritten, because `main` saves after every command today.
- A refused `remove` prints the `item_missing` message on standard error and exits with status 1.
- `remove` matches names with the same key as loading and `add`.
- `pantry/store.py` stays free of terminal input and output.

## Final set

The root names the final run: the local command `python3 -m unittest && vard check` in a clean checkout of the pushed head, and every change includes both. This change adds `vard scenarios`, because the patch adds a scenario. The set, run from the root of a clean checkout of the pushed head of `feat/remove-command`:

```sh
dir=$(mktemp -d) && git clone --branch feat/remove-command <origin> "$dir" && cd "$dir"
python3 -m unittest \
  && uv run --project "$VARD" vard check \
  && uv run --project "$VARD" vard scenarios
```

How each check reaches the final run: `python3 -m unittest` discovers the tests that T1 adds under `tests/`. `vard check` and `vard scenarios` read the `[project]` files, including both edited files. `vard scenarios` reaches the final run as a third command in the same clean checkout, the same way the root's two commands run, so the final run itself needs no change.

What the set leaves out: no test of the CLI exists today, and none is required, so the error path, the exit status, and the unwritten file are proven only if T1's tests cover them. Otherwise they rest on the code review above. No other caller of `Pantry` exists outside `pantry/cli.py` and `tests/`.

## Removed

- Modeling `add`, `use`, and `list`, and the field `expires`, in a module: `remove` does not need them, and they are later work.
- Correcting the `>` line under `state items` in `spec/items.vard`. It says that the tool reads and writes the file with the `orjson` package, and the root allows the Python standard library only. The line stood before this change. The patch does not edit it, and T1 does not follow it.
- A rule that names are unique without regard to case: `remove` is correct without it.
- A refusal line in the scenario: it would repeat the single `requires` line.
- Making `use` of a missing item print an error instead of raising `KeyError`: not requested.

## Conflicts

- `AGENTS.md` sets no delivery process, so nothing in it conflicts with this skill. Its project rules (standard library, tests command, no terminal input and output in `pantry/store.py`) stay in force and are carried into T1.
- The session's default guidance adds attribution lines to commits, and the owner's instructions forbid them. The owner's instruction ranks higher, so the commits of this change carry none.

## Checks run

Revisions: project `d7730d9` on `feat/remove-command` (tree clean apart from the new, uncommitted `changes/` folder at the time of the checks). Vard `01f5969` on `main` in `$VARD` (clean). Skills `86c353a` (clean).

- `vard check` on the current project: `files: spec/items.vard, spec/items_scenarios.vard, spec/pantry.vard`, `rules run: none`, `problems: 0`, exit 0.
- `vard scenarios` on the current project: `1 of 1 scenarios pass; 1 of 1 lines pass`, exit 0.
- `vard requirements spec/pantry.vard`: the root's four `>` paragraphs, no other file.
- Charter read at `d7730d9` of `main`: `docs/charter/authority.md` and `docs/charter/principles.md`, both `stable`.
- Scratch copy (`git archive HEAD`, then `git apply edits.patch`, which applied cleanly):
  - `vard check`: the same three files, `rules run: none`, `problems: 0`, exit 0.
  - `vard scenarios`: `PASS  Clearing the pantry removes every item`, `PASS  Removing an item by a name in another case removes it whatever its quantity`, `2 of 2 scenarios pass; 2 of 2 lines pass`, exit 0. It listed no event with `ensures` that lacks a `then` line.
- `python3 -m unittest` on the current project: `Ran 6 tests`, `OK`.

## Review

## Revisions
