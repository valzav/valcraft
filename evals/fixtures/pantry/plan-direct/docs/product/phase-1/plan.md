# pantry: plan of phase 1

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-03.

## Items

**PH-1-01.** The reading and the printing of dates stand in one place: a module `pantry/dates.py` that the store and the CLI both use. (decided by the owner, 2026-11-03) Route: direct work for `apply`: a refactor that adds no behavior and changes neither the root nor a module.

**PH-1-02.** A member removes an item from the pantry by name with a `remove` command, whatever its quantity. The name matches without regard to case. Removing an item that is not in the pantry prints an error and changes nothing. Builds: F4. Depends on: PH-1-01. (decided by the owner, 2026-11-03)

## Hypotheses to check

- A member wants to remove several items with one command.

## To be discovered

- Whether a removed item should stay in a history.
