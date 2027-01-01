# pantry: plan of phase 1

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-04.

## Items

**PH-1-01.** Specify two changes to the pantry's commands. First, a `remove` command: a member removes an item from the pantry by name, whatever its quantity. The name matches as `add` matches it, by `str.lower()`. Removing an item that is not in the pantry prints "No item with that name is in the pantry" and changes nothing. Second, `clear` on an empty pantry prints "The pantry is already empty" and changes nothing. (decided by the owner, 2026-11-04) Route: specification only. Code: PH-1-02.

**PH-1-02.** Build what PH-1-01 specifies: the `remove` command, and the refusal of `clear` on an empty pantry. Depends on: PH-1-01. (decided by the owner, 2026-11-04)
