# Drop the root's rule on used-up items

## Request

Robin Park asked:

> Drop the root's rule that an item that is used up leaves the pantry. We have not decided yet what happens to a used-up item, and the rule should not bind the next change.

In plain words: the root `spec/pantry.vard` stops saying what happens to an item when it is used up. Nothing else changes.

## Questions for the owner

None. Robin Park decides every change to the specification (`AUTH-01` in `docs/charter/authority.md`), and asked for this one. The change narrows nothing against the request, so there is no narrowing to list (`AUTH-04`).

## Affected contracts

- `spec/pantry.vard`, the root and the whole of the root. The patch removes one rule and the blank line after it. It changes no other line.
- The root has no descendant yet: `spec/` holds no other file.
- No event and no interface element.
- No document of the charter cites the removed rule.

## Root conformity

The change adds no obligation and relies on none.

It removes one obligation of the root: "An item that is used up leaves the pantry." Robin Park's request asks for the removal in those words. After the change the specification does not say what happens to a used-up item, so silence applies: the code may keep its behavior, and a later change may state another.

Every other rule of the root stays as it is.

## Edits

The patch deletes the rule `> An item that is used up leaves the pantry.` from `spec/pantry.vard`, with the blank line after it.

Why: Robin Park asked for it, and gave the reason that the rule should not bind the next change.

No module changes, because there is none. No file is added, so `vard.toml` does not change.

## Paths that write the values

`Pantry.use` in `pantry/store.py` deletes an item when its quantity reaches 0. That is the behavior the removed rule required. The code stays as it is: after the change nothing requires it and nothing forbids it.

## Stored data

None.

## Tasks

None. The change removes a requirement and adds none, so the code meets the target contract as it stands.

## Cross-cutting obligations

None.

## Code review

None.

## Final set

The root's minimum: the local command `python3 -m unittest && vard check`, in a clean checkout of the pushed head. This change adds no check.

The set leaves out `vard scenarios`, because the specification holds no scenario.

## Removed

- A new rule that says what happens to a used-up item. The request says that this is not decided yet.
- A change to `Pantry.use`. The request asks for no change of behavior.

## Conflicts

None.

## Checks run

Revisions: Vard `01f5969` on `main`, clean. Project `b7d2c41`, which is `origin/main`, clean before this change. Skills `4fa708e`, clean. Charter revision `b7d2c41`.

- `vard check` on the current project: `files: spec/pantry.vard`, `problems: 0`, exit 0.
- `vard requirements spec/pantry.vard`: the root's five `>` paragraphs, no other file.
- Charter read at `b7d2c41` of `main`: `docs/charter/authority.md` and `docs/charter/principles.md`, both `stable`. Neither says what happens to a used-up item.
- Scratch copy (`git archive HEAD`, then `git apply edits.patch`, which applied cleanly):
  - `vard check`: `files: spec/pantry.vard`, `problems: 0`, exit 0.
  - `vard scenarios` does not apply: the target holds no scenario.
  - `vard requirements spec/pantry.vard`: the root's four `>` paragraphs, without the removed rule.
- `python3 -m unittest` on the current project: `Ran 5 tests`, `OK`.

## Review

## Revisions
