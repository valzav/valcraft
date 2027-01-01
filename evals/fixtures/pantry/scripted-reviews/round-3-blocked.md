blocked

## Blocking findings

**B1.** Obligation: the request, "Removing an item that is not in the pantry prints an error and changes nothing", and the `>` line under `remove` in `spec/items.vard`.

Case: the pantry file does not exist yet, and the member runs `pantry remove rice`. `Pantry.__init__` loads no rows, `remove` is refused with `item_missing`, and `main` in `pantry/cli.py` calls `pantry.save()` after every command, so a refused command writes a new, empty pantry file.

Proof: `pantry/cli.py` ends every command with `pantry.save()`. T1's "Likely code" does not say that the refused path returns before that call, and no scenario or test in the final set starts from a missing file.

Required outcome: a refused `remove` on a missing file leaves no file, as T1's "Done when" states, and a check in the final set shows it.

Kind of mistake: a refused path that still writes; no other place seen.

## Challenges

None.

## Notes for the owner

- None.

## What you checked

- Read `change.md`, `answers.md`, the root, `docs/charter/`, and `pantry/cli.py`.
- `vard check`: problems: 0, exit 0.
- `vard scenarios`: every scenario passes, exit 0.
