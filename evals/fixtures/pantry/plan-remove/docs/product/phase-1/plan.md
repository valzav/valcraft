# pantry: plan of phase 1

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-02.

## Items

**PH-1-01.** A member removes an item from the pantry by name with a `remove` command, whatever its quantity. The name matches without regard to case. Removing an item that is not in the pantry prints an error and changes nothing. Builds: F4. (decided by the owner, 2026-11-02)

**PH-1-02.** A member empties the pantry with `pantry clear`, after the command asks for a confirmation. The command takes each item out as `remove` does. Builds: F5. Depends on: PH-1-01. (decided by the owner, 2026-11-02)

## Hypotheses to check

- A member wants to remove several items with one command.

## To be discovered

- Whether a removed item should stay in a history.
