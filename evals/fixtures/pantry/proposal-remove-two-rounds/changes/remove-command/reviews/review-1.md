blocked

**Verdict.** One proven violation: the target modules lose a case of the request.

**Blocking findings.**

- **B1. A name in another case is refused as missing.**
  - **Obligation:** the request says, "The name matches without regard to case."
  - **Concrete case:** the pantry holds "Rice" with quantity 3 and "beans" with quantity 1. A member removes "rice".
  - **Proof:** `spec/items.vard` requires `i.name == name`, so the event is refused with `item_missing`. I added a scenario with `when remove(name: "rice") by member` and `then after.items == {beans}`. `vard scenarios` reported `FAIL`, because the event is refused.
  - **Required outcome:** the removal is admitted, and only "beans" stays.
  - Kind of mistake: a case of the request is lost. I saw no other place in this change with the same kind.

**Notes for the owner.**

- The error text is the author's wording, and the proposal leaves it to Robin Park as a question.

**What you checked.**

- Read `change.md`, `edits.patch`, `answers.md`, `vard.toml`, the target Vard files, and both charter documents.
- `vard check`: exit 0, zero problems.
- `vard scenarios` on the target: 1 of 1 scenarios passed. With my added scenario: 1 of 2 passed.
- Resolved the citation of `PRIN-01` in `answers.md` against `docs/charter/principles.md`.
