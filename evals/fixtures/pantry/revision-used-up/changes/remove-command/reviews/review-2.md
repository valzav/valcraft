not blocked

**Verdict.** No proven violation. The revision adds one rule to the root and one `>` line to `spec/items.vard`, and the approved solution for `remove` stands unchanged.

**Blocking findings.** None.

**Notes for the owner.**

- The new line of the root binds every later change, not only this one.
- No scenario proves that `use` drops an item at quantity 0, because `use` has no event in a module. T2's tests are its only proof.

**What you checked.**

- Read `revision.diff`, `change.md`, the root, and `spec/items.vard` at the branch's head.
- `vard check`: exit 0, zero problems.
- `vard scenarios`: 1 of 1 scenarios pass.
- `python3 -m unittest`: all 5 tests passed.
