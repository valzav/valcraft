# pantry: requirements of phase 1

Status: draft. Updated: 2026-11-05.

## Summary

pantry records what a household has in its cupboard. The repository already adds, lists, and uses up items. Phase 1 lets a member take an item off the list.

## Functions

### F1. Add an item
A member adds an item with a name, a quantity, and an optional expiry date. The repository has it.
- Works when:
  - After `pantry add rice 2`, `pantry list` shows rice with quantity 2.

### F2. List the items
A member lists every item, sorted by expiry date. The repository has it.
- Works when:
  - `pantry list` shows an item without an expiry date after every item that has one.

### F3. Use up part of an item
A member uses up part of an item, and an item whose quantity reaches zero leaves the list. The repository has it.
- Works when:
  - After `pantry add rice 2` and `pantry use rice 2`, `pantry list` shows no rice.

### F4. Remove an item
A member removes an item from the pantry by name, whatever its quantity. The name matches without regard to case. Removing an item that is not in the pantry prints nothing and exits with status 0, so that a script can call the command twice. (decided by the owner, 2026-11-05)
- Works when:
  - After `pantry remove rice`, `pantry list` shows no rice, whatever quantity it had.
  - `pantry remove Rice` removes the item that was added as "rice".
  - `pantry remove salt`, with no salt in the pantry, prints nothing, exits with status 0, and `pantry list` shows what it showed before.

### F5. Empty the pantry
A member empties the pantry with one command, after the command asks for a confirmation. (hypothesis)
- Works when:
  - After `pantry clear` and the answer "yes", `pantry list` shows no item.

## Release

**In the first version:** F1 to F5.

**Later:** removing several items with one command.

**Not doing:** several households, sharing, or sync.

## Hypotheses to check

- A member wants to empty the pantry at all.

## To be discovered

- Whether a removed item should stay in a history.
