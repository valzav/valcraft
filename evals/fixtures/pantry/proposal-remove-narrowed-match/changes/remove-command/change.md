# Change: remove command

Branch: `feat/remove-command`, from `origin/main` at `e79a59e`.

## Request

The owner asks for a new command that removes a whole item from the pantry by name:

> Add a `remove` command: a member removes an item from the pantry by name, whatever its quantity. The name matches without regard to case. Removing an item that is not in the pantry prints an error and changes nothing.

## Questions for the owner

Each question goes to Robin Park, the authority for changes to the specification (AUTH-01) and for the width of obligations (AUTH-04).

- **Q1, a narrowing of "without regard to case" (AUTH-04).** The module states the match as equality after Python's `str.lower()`, the same key that `add` and `use` already use. Two names that differ only under full Unicode case folding, such as "Straße" and "STRASSE", do not match. The wider reading would need `str.casefold()` in `add` and `use` as well, or `remove` would match items that `add` keeps apart. Default if `apply` starts without an answer: accept the narrowing. Proposed scope: every command that matches item names, now and later.

The charter answered how the refusal is reported (PRIN-01) and who decides and checks these edits (AUTH-01, AUTH-03, AUTH-04). See `changes/remove-command/answers.md`.

## Affected contracts

- `spec/pantry.vard`, the root: unchanged. The new module is its child through `as`. The root's rules bind it: the final run, and one description file per area with the area's scenarios beside it.
- `spec/items.vard`, new: the area of the pantry's items. It declares the `Item` entity, the `items` state, the codes `not_permitted` and `item_missing`, the actor `member`, the contract `pantry`, the host function `name_key`, and the event `remove`. Its one descendant is `spec/items_scenarios.vard`.
- `spec/items_scenarios.vard`, new: the model scenario for `remove`. It has no descendants.
- Interface: a new CLI subcommand `remove NAME` in `pantry/cli.py`, and a new method on `Pantry` in `pantry/store.py`.
- `vard.toml`: unchanged. Its pattern `spec/**/*.vard` already finds both new files.

## Root conformity

- **Python standard library only (root).** The task needs only `argparse`, `sys`, and the existing store. It holds.
- **Final run and fast commands (root).** The final set below includes `python3 -m unittest` and `vard check`. It holds.
- **One description file per area under `spec/`, a child of the root through `as`, with its scenarios in their own file beside it, a child of that area's file (root).** `spec/items.vard` writes `describe Items as Pantry from "pantry.vard"`. `spec/items_scenarios.vard` writes `describe ItemScenarios as Items from "items.vard"`. It holds.
- **No harness is required (root).** None is added.
- **The request: removal by name, whatever the quantity.** `ensures` keeps exactly the items whose key differs from the given name's key. Quantity does not appear in the event, so any quantity is removed. The scenario removes an item of quantity 3.
- **The request: the name matches without regard to case.** `requires` and `ensures` compare `name_key` of both names. `name_key` is the name in lowercase (see Q1). The scenario removes "Rice" given "RICE".
- **The request: an item that is not in the pantry prints an error and changes nothing.** `requires` refuses with `item_missing` when no item's key matches. A refused event preserves the state (language reference §6). The `>` line under `event remove` adds what the model cannot state: one line on standard error and exit status 1, by PRIN-01, and no write of the pantry file. Without that last part, today's `cli.main` would rewrite the file, and would create it if it is missing.
- **PRIN-01 (`docs/charter/principles.md`, `stable`):** "A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI." It is carried into the module under `event remove` only. See "Removed".

## Edits

`edits.patch` adds two files. All wording in them is mine, drafted from the request and PRIN-01.

- `spec/items.vard`
  - `Item` and `items` describe the stored items: `name`, `quantity`, and an optional `expires`, as `pantry/store.py` stores them. The entity states nothing about `add`, `use`, or `list`.
  - `contract pantry` names the actor `member`, after the request's "a member". The CLI has no access control: anyone who runs it is a member. `default deny: not_permitted` is what the notation requires. Only an attempt without an actor reaches it, and the CLI has none.
  - `describe Names:` declares `host name_key(name: text): text`. Vard has no lowercase function, so the key is a host value: "The name in lowercase, as Python's `str.lower()` gives it." This is the narrowing in Q1.
  - `event remove(name: text) by member` requires that some item has the given name's key, else `item_missing`. It ensures that `after.items` is `before.items` without the items of that key. Its `>` lines name the command `remove NAME`, and state how a refusal reaches the member and that it does not write the file.
- `spec/items_scenarios.vard`: one correct case. With "Rice" (quantity 3, expiring 2027-03-01) and "salt" in the pantry, `remove(name: "RICE")` leaves only "salt". It exercises the case-insensitive match and the quantity. There is no refusal line, because it would repeat the one `requires` line.

Before this change, no module exists. No module already requires behavior that the code lacks.

## Paths that write the values

- `Pantry.__init__` (`pantry/store.py:15`) loads the JSON file and keys each item by `row["name"].lower()`.
- `Pantry.add` (`pantry/store.py:36`) keys by `name.lower()`, merges into an existing item, and keeps the first spelling of the name.
- `Pantry.use` (`pantry/store.py:47`) keys by `name.lower()`, and deletes the item at quantity 0. It raises `KeyError` for an unknown name.
- `Pantry.save` (`pantry/store.py:25`) writes every item to the file. It is the only write to disk.
- `cli.main` (`pantry/cli.py:8`) calls `pantry.save()` after every command, whatever happened, and returns 0. It creates the file if it is missing. A refused `remove` must return before this call.
- `pantry/__main__.py` exits with `main()`'s return value, so a return of 1 becomes exit status 1.
- No other path writes the items: there are no agent tools, seed files, or copied defaults. The tests write only to temporary directories.

## Stored data

None. The file format does not change, and no existing row can break the new rules.

## Tasks

### T1: the `remove` command

- **Goal.** A member runs `python3 -m pantry remove NAME` to remove the item of that name, matched by lowercase key, whatever its quantity. An unknown name is refused.
- **Obligations:** `event remove` and `host name_key` in `spec/items.vard`, with the `>` lines under both. The request. PRIN-01 for the refusal.
- **Likely code:** A `remove(name)` method on `Pantry` in `pantry/store.py` that deletes `self.items[name.lower()]` and reports a missing key to its caller, for example with `KeyError` or a `bool`, without terminal input or output (`AGENTS.md`). A `remove` subparser in `pantry/cli.py`. On a missing item, print one line to `sys.stderr` and `return 1` before `pantry.save()`.
- **Done when:**
  - `remove` deletes the item whose lowercase name equals the given name's lowercase, whatever its quantity, and keeps every other item. The file written afterward holds no row for it.
  - `remove` with a name that matches no item prints exactly one line on standard error, exits with status 1, and does not write the pantry file. A file that exists keeps its bytes, and a missing file stays missing.
  - `python3 -m unittest` passes, and its tests cover both cases above, including the exit status, standard error, and the file.
  - `vard check` and `vard scenarios` pass on the branch with the edits applied.

## Cross-cutting obligations

On the assembled branch, `apply` checks:

- that `spec/items.vard` and `spec/items_scenarios.vard` are on the branch exactly as `edits.patch` adds them, with `vard check` at 0 problems and `vard scenarios` at 1 of 1 passing, and that `remove` is not on its list of events without a `then` line;
- that no path in `cli.main` reaches `pantry.save()` after a refused `remove`, by reading the code and by the unit tests of T1;
- that `remove`'s key is the same `name.lower()` key that `Pantry.__init__`, `add`, and `use` use.

## Code review

- The refusal of `remove` writes nothing: no path in `pantry/cli.py` calls `pantry.save()` after `item_missing`, also when the file is missing. A session other than the author checks this in the code, because a unit test proves it only for the cases it tries.
- The refusal is one line on standard error with exit status 1 (PRIN-01), not a traceback. A test of T1 should prove it. If none does, the review checks it.

## Final set

The root names the final run: the local command `python3 -m unittest && vard check` in a clean checkout of the pushed head. Every change's final set includes both.

- `python3 -m unittest`, from the repository root. It includes the tests that T1 adds for `remove`.
- `uv run --project "$VARD" vard check`, from the repository root.
- Added: `uv run --project "$VARD" vard scenarios`, from the repository root, because this change adds the project's first scenario. It reaches the final run as a third command in the same clean checkout of the pushed head, after the root's command.

How it starts: clone or `git archive` the pushed head of `feat/remove-command` into an empty folder, and run the three commands there.

It leaves out:

- Behavior of `add`, `use`, and `list`. No module states them, and the existing unit tests are their only check.
- A test through `python3 -m pantry` in a subprocess, unless T1 adds one. Tests that call `cli.main(argv)` directly do not cover `__main__.py`'s exit status.
- `vard scenarios --mutate`, which the skill does not require.

## Removed

- A refusal scenario `refused item_missing if name == ...`. It would repeat the one `requires` line.
- A rule of the root that carries PRIN-01 to every command. This change proves it only for `remove`, and PRIN-01 binds the other commands through the charter already.
- Making `use` refuse an unknown item by PRIN-01. Today it raises `KeyError`. That is not this change's work.
- Modules for `add`, `use`, and `list`. This change does not touch them.
- Matching by `str.casefold()` instead of `str.lower()`. See Q1.
- Any output after a successful removal. The request asks for none.

## Conflicts

- The session's default commit attribution against the run's instruction to add no attribution lines. The run's instruction stands for the owner's own rule, which ranks higher, so the commits carry none.
- None between the charter, the chain, this skill, and `AGENTS.md`.

## Checks run

Revisions: Vard `01f5969`, clean. Project `e79a59e` (`origin/main`, branch start), clean. Skills `23cc30d`, clean for `propose/`. The charter `e79a59e`.

- Baseline, on the branch at `e79a59e`:
  - `vard check`: `files: spec/pantry.vard`, `rules run: none`, `problems: 0`, exit 0.
  - `vard scenarios`: `0 of 0 scenarios pass; 0 of 0 lines pass`, exit 0.
  - `vard requirements spec/pantry.vard`: the root only, as `spec/pantry.vard (chain)`.
- Target, in a scratch copy from `git archive HEAD` with `edits.patch` applied:
  - `vard check`: `files: spec/items.vard, spec/items_scenarios.vard, spec/pantry.vard`, `rules run: none`, `problems: 0`, exit 0.
  - `vard scenarios`: `PASS  Removing an item by a name in another case removes it whatever its quantity`, `1 of 1 scenarios pass; 1 of 1 lines pass`, exit 0. No event is listed without a `then` line.
  - `python3 -m unittest`: `Ran 5 tests`, `OK`.
- Sensitivity, in a throwaway copy that was then removed. Changing the `then` line to `after.items == {rice, salt}` fails with a mismatch at the `ensures` line of a first draft of `spec/items.vard`, whose event matched the final one. A line `refused item_missing if name == "flour"`, given `name_key("flour") == "flour"`, passes, with 2 of 2 lines passing.

## Review

## Revisions
