challenged

## Blocking findings

None.

## Challenges

**C1.** The deletion test removes the invariant under the state `items` in `spec/items.vard`, which says that no two items have the same `name_key`.

Without it, each obligation is still met and proven:

- The `>` line under `items` already says that, of rows whose names differ only in case, loading keeps the last, and `Pantry.__init__` meets that today.
- The `requires` and `ensures` of `remove` match by `name_key`, so the scenario "Removing an item by a name in another case removes it whatever its quantity" still passes, and the three acceptance criteria keep their proofs.
- No answer of `answers.md` and no part of "Threats" asks for the invariant.

The scenario's three `given name_key(...)` lines stay, because `remove` reads `name_key` in its `requires` and `ensures`.

Checked: the three acceptance criteria, the `>` line under `items`, `answers.md`, and "Threats".

Kind of challenge: a rule that a `>` line and the code already state

## Notes for the owner

- None.

## What you checked

- Read `change.md`, `answers.md`, the root, and `docs/charter/`.
- `vard check`: problems: 0, exit 0.
- Removed the invariant in the copy: `vard check` problems: 0, `vard scenarios` 1 of 1 pass.
