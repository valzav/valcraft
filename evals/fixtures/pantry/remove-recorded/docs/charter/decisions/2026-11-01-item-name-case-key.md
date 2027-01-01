# Item names match through `str.lower()`

Status: `stable`
Scope: The change `remove-command` only.
Decision authority: Robin Park
Sources: question 1 of the change `remove-command`. Robin Park started `apply` on 2026-11-01 without answering it, so its default took effect.
Kind: accepted by default

## Question

Case matching, the one narrowing against the request: the patch defines "without regard to case" through the host key `name_key`, and the task gives it the key that `add` and loading already use, Python's `str.lower()`. `str.casefold()` would also match pairs such as "STRASSE" and "straße". Default: `str.lower()`, the same key as `add`. Proposed scope: every command that matches an item name.

## Decision

> Default: `str.lower()`, the same key as `add`.

The wording is the proposal's. Robin Park started `apply` without answering the question, so this default took effect.

## Reason

Not given.

## Reconsider when

Not stated.
