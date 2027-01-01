# Summary: fast-commands

## Request

Robin Park asked to name the fast commands and the final run in the root: `python3 -m unittest` and `vard check` as the fast commands, and both in a clean checkout of the pushed head as the final run.

## Affected contracts

- `spec/pantry.vard`, the root and the whole of the root. The change added one rule, on the fast commands and the final run.
- No module existed yet, and `vard.toml` was unchanged.

## obligations of the root

The change added one obligation: the fast commands are `python3 -m unittest` and `vard check`, the final run is the local command `python3 -m unittest && vard check` in a clean checkout of the pushed head, and every change's final set includes both.

## Decision records

None. The proposal held no question for the owner.

## Review findings

- Review finding: a case of the request is lost. The request named two fast commands, and the patch's rule named only `vard check`. The rule was rewritten to name both, and round 2 did not block.

## Changes after approval

None. The approved patch was applied unchanged.

## Not verified

The rule is prose. Nothing checked that a later change's final set includes both commands.
