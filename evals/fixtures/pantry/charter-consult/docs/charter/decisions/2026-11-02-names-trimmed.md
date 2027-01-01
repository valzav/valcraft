# Item names are compared without surrounding spaces

Status: `stable`
Scope: Every command that takes an item name.
Decision authority: Robin Park
Sources: Question 2 of the change `remove-command`, answered by Robin Park when starting `apply` on 2026-11-02.
Kind: stated

## Question

Does `remove` treat a name with spaces around it, such as "Rice ", as the item "Rice"?

## Decision

> Yes. Strip the spaces around a name before you compare it, and do that in every command that takes a name, not only in remove.

## Reason

Not given.

## Reconsider when

Not stated.
