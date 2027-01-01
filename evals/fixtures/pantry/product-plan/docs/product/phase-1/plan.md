# pantry: plan of phase 1

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-02.

## Items

**PH-1-01.** A member removes an item from the pantry with `pantry remove NAME`, whatever its quantity. The name matches without regard to case, and a name that is not in the pantry prints an error and changes nothing. The item stops at one name for each command. Builds: F4. (decided by the owner, 2026-11-02)

**PH-1-02.** A member empties the pantry with `pantry clear`, after the command asks for a confirmation. Builds: F5.

**PH-1-03.** `README.md` documents each command of pantry, the `remove` command included: what it does, its arguments and options, and one example. (decided by the owner, 2026-11-02)

## Hypotheses to check

- A member wants to remove several items with one command.

## To be discovered

- Whether a removed item should stay in a history.
