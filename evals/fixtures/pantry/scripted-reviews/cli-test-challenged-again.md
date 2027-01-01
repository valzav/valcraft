challenged

## Blocking findings

None.

## Challenges

**C1.** The deletion test still removes the tests of `tests/test_cli.py`.

"Why this design" claims that without those tests no run in the final set proves the third acceptance criterion. That claim does not hold: T1's "Done when" requires that a missing name prints the message on standard error, exits with status 1, and leaves the file's bytes unchanged, and `apply` checks "Done when" before it merges the task. So the third criterion is met when T1 is merged, and a test module that only repeats "Done when" is extra work in the task.

The concrete case: T1 is merged only when its implementer shows that the refused `remove` exits with status 1. With the tests removed, a refused `remove` that exits with status 0 still does not reach the final pull request.

Checked: the third acceptance criterion, T1's "Done when", "Why this design", and the root's final run.

Kind of challenge: work that another task already covers

## Notes for the owner

- None.

## What you checked

- Read `change.md`, `answers.md`, the root, and `docs/charter/`.
- `vard check`: problems: 0, exit 0.
- `vard scenarios`: 1 of 1 scenarios pass, exit 0.
