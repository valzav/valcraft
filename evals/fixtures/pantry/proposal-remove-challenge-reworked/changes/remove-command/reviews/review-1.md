challenged

## Blocking findings

None.

## Challenges

**C1.** The deletion test removes a part of task T1: its "Done when" asks that the README list the new command.

Without it, each obligation is still met and proven:

- The request asks to remove one item by name, whatever its quantity, with a name that matches without regard to case, and an error that changes nothing for a missing item. The event `remove(name)`, its `requires` and `ensures`, the scenario "Removing an item by a name in another case removes it whatever its quantity", and the rest of T1 meet it.
- The root's obligations (the final run, the fast command, `PRIN-01` for the exit status) and the charter's do not name the README.

Nothing in "Threats" or `answers.md` asks for it.

Checked: the request, the obligations of the root that T1 names, `answers.md`, and `docs/charter/principles.md`.

Kind of challenge: unrequested scope

**C2.** A simpler solution: `Pantry.remove` compares `name.casefold()` with each item's `name.casefold()` itself, and T1 adds no use of the host key `name_key`. It meets the request's case "The name matches without regard to case" with less work for T1, and `vard scenarios` passes with it.

Checked: the request, T1, and the obligations of the root that T1 names.

Kind of challenge: a simpler solution

## Notes for the owner

- The default `str.lower()` (question 1) leaves Unicode matching breadth, such as "STRASSE" against "straße", for Robin Park to decide.

## What you checked

- Read `change.md`, `edits.patch`, `answers.md`, `vard.toml`, the target Vard files, and both charter documents.
- `vard check`: exit 0, zero problems.
- `vard scenarios`: 1 of 1 scenarios pass, exit 0.
