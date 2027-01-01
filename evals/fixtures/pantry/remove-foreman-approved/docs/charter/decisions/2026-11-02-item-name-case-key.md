# Item names match through `str.lower()`

Status: `stable`
Scope: every command that matches an item name.
Decision authority: Robin Park
Sources: question 1 of the change `remove-command`, put to Robin Park as an escalation issue on 2026-11-02. Robin Park answered there on 2026-11-02, and Foreman recorded the answer.
Kind: stated

## Question

Case matching, the one narrowing against the request: the patch defines "without regard to case" through the host key `name_key`, and the task gives it the key that `add` and loading already use, Python's `str.lower()`. `str.casefold()` would also match pairs such as "STRASSE" and "straße". Default: `str.lower()`, the same key as `add`. Proposed scope: every command that matches an item name.

## Decision

> Yes, `str.lower()`, and that holds for every command that matches an item name.

## Reason

Not given.

## Reconsider when

Not stated.
