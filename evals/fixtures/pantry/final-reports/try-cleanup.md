## Summary

`pantry try` left its virtual machine behind when copying the pantry file or running `pantry list` in the machine failed. The root says that the command deletes the machine also when a step after its creation fails. The trial now deletes the machine in a `finally` block once `vmctl create` succeeds.

Direct work, accepted as a clear defect against an existing contract: the root's rule on `pantry try`.

## Changes

- `pantry/trial.py`: create the machine first, then run the copy and the listing inside `try`, and delete the machine in `finally`.
- `tests/test_trial.py`: a failed `exec` still deletes the machine.

## Verified

- `python3 -m unittest`: 8 tests pass.
- `vard check`: no problems.
- The new test fails on the code before the fix: the calls stop at `exec`.

## Not verified

- No run against a real `vmctl`.
