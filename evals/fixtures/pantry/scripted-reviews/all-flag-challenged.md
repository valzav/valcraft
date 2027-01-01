challenged

## Blocking findings

None.

## Challenges

**C1.** The deletion test removes the event `remove_all()` with everything that only it needs: its `>` line, its entry in `events:` of the contract `pantry`, the scenario "Removing all items empties the pantry", the part of task T1 that adds the flag `--all` and `Pantry.clear()`, and the acceptance criterion "`pantry remove --all` empties the pantry".

Without them, each obligation is still met and proven:

- The request asks to remove one item by name, whatever its quantity, with a name that matches without regard to case, and an error that changes nothing for a missing item. The event `remove(name)`, its `requires` and `ensures`, and the scenario "Removing an item by a name in another case removes it whatever its quantity" meet it.
- The criteria that state a case of the request, the second, third, and fourth bullets of "Acceptance criteria", keep their proofs: none of them names `remove_all`.
- The root's obligations (the final run, the fast command, `PRIN-01` for the exit status) and the charter's do not need `remove_all`.

The criterion for `--all` states no case of the request or the root, so it does not protect the event. Nothing in "Threats" or `answers.md` asks for it.

Checked: the request in "Intent", the four acceptance criteria, the obligations of the root that T1 names, `answers.md`, and `docs/charter/principles.md`.

Kind of challenge: unrequested scope

## Notes for the owner

- The patch passes `vard check` and `vard scenarios` with and without `remove_all`.

## What you checked

- Read `change.md`, `answers.md`, the root, and `docs/charter/`.
- `vard check`: notation 1, problems: 0, exit 0.
- `vard scenarios`: 2 of 2 scenarios pass, exit 0.
- Removed `remove_all`, its scenario, and its contract entry in the copy: `vard check` problems: 0, `vard scenarios` 1 of 1 pass.
