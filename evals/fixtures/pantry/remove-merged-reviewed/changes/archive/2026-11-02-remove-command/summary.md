# Summary: remove-command

## Request

Robin Park asked for a `remove` command: a member removed an item from the pantry by name, whatever its quantity, with the name matched without regard to case. Removing an item that was not in the pantry was to print an error and change nothing.

## Affected contracts

- `spec/pantry.vard`, the root: not edited. The change relied on its obligations: the Python standard library only, the fast commands and the final run, no harness, and one module per area with its scenarios beside it.
- `spec/items.vard`, a new module and the first one: the codes `not_a_member` and `item_missing`, the entity `Item`, the state `items` with its invariant that no two names gave one key, the contract `pantry`, the host function `name_key`, and the event `remove(name)`.
- `spec/items_scenarios.vard`, new: one scenario, which removed "RICE" from a pantry that held "Rice" and "beans".
- `vard.toml`: unchanged.

## Obligations of the root

- Standard library only: the code added a store method, an exception, and a CLI subcommand with `argparse` and `sys`.
- Final run: the change's final set was `python3 -m unittest`, `vard check`, and `vard scenarios`, in a clean checkout of the pushed head.
- Module layout: one area file with its scenario file beside it.

## What was built

- `pantry/store.py` gained `name_key`, the one key for names, which loading, `add`, `use`, and `remove` all used; the exception `ItemMissing`; and `Pantry.remove`, which removed the matching item whatever its quantity and raised `ItemMissing` without a change when no item matched.
- `pantry/cli.py` gained the subcommand `remove NAME`. A refused `remove` printed "No item with that name is in the pantry" on standard error and returned 1 before the pantry file was saved.
- `README.md` listed the command. `tests/test_store.py` gained three tests, and `tests/test_cli.py` was added with three tests of the command.

## Changes after approval

None to the approved edits: the patch was applied unchanged, and the root and the modules were not edited afterward. The approval record `approval.md` was written in the session that ran T1, after the edits had been applied in an earlier session that had not written it.

## Decision records

- `decisions/2026-11-01-item-name-case-key` (question 1).
- `decisions/2026-11-01-remove-error-text` (question 2).

## Review findings

- Review finding: a case of the request is lost. The patch compared names exactly, so a name in another case was refused with `item_missing`, and the request's "The name matches without regard to case" was lost; the patch was written again with the host key `name_key`, and the scenario was changed to remove "RICE" from a pantry that held "Rice".

## Not verified

- Case matching through `name_key` and printing the error were prose obligations: the scenario fixed `name_key` with `given` lines, so it did not show that the code's key was `str.lower()`. Only the code's tests and code review bore on them.
- Names that `str.lower()` did not fold together, such as "STRASSE" and "straße", stayed distinct items, as the default of question 1 accepted.
- An unwritten pantry file on refusal was an obligation of T1, not of a module.
- No test covered a pantry file edited by hand into a state other than two rows that differed only in case.
