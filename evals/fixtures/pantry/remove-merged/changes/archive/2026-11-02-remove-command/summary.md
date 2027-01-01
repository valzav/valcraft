# Summary: remove-command

## Request

Robin Park asked for a command that removes an item from the pantry by its name, without regard to case, and that refuses a name that is not in the pantry.

## Affected contracts

- `spec/pantry.vard`, the root. The change added the event of removing an item and the refusal of a name that the pantry did not hold.
- No module existed yet, and `vard.toml` was unchanged.

## Decision records

None. The proposal held no question for the owner.

## Review findings

None.

## Changes after approval

None. The approved patch was applied unchanged.

## Not verified

Nothing checked the command on a pantry file that another program was writing at the same moment.
