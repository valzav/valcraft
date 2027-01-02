# Change: the journeys of the sales representative

Branch: `feat/sales-rep-journeys`, from `origin/main` at `9325f92`.

## Request

The owner asked:

> Write the journeys of the sales representative, from the map `docs/product/journeys/sales-rep.md`.

The map is the only journey map under `docs/product/journeys/`. It has one persona, Dana, "a sales representative of a small supplier, who works alone on about thirty customers; a user in the product", and two milestones: `M1` "A lead is a customer at the stage Demo" and `M2` "A lost deal is closed and leaves the list". Each ends with a step `in the product`, so each gets one journey. The map links to no other map. Its statements are hypotheses: no statement of the map adds a rule, an event, or a refusal here.

## Questions for the owner

Each question goes to Robin Park, who decides every change to the specification (`AUTH-01`).

1. **The order of "A lead is a customer at the stage Demo".** Are the order of this journey and its check, as "Journeys" shows them, the ones you mean? Default: the journey as written. Proposed scope: this change only.
2. **The order of "A lost deal is closed and leaves the list".** The map has Dana delete the customer (`sales-rep/S7`) and then move the customer to the stage Closed (`sales-rep/S8`). The model refuses that order: `vard scenarios` prints `refused customer_missing at specs/actions.vard:39`, because a deleted customer is no longer in `customers`. It also has no card on `PipelineBoard` to drag. The journey moves the customer to Closed first and deletes it after. Are this order and the two checks the ones you mean? Default: the journey as written, in the order that the model admits (move to Closed, then delete). Proposed scope: this change only.

The charter answered who decides these questions: see `changes/sales-rep-journeys/answers.md`.

## Affected contracts

- New file `specs/journeys.vard`, description `CrmJourneys`, a child of `CrmScreens` in `specs/ui.vard` through `as`. It has no descendants. It matches the pattern `specs/**/*.vard` of `vard.toml`, so `vard.toml` stays unchanged.
- The journeys name the events `create_customer`, `move_customer`, and `delete_customer` of `specs/actions.vard`, and the actor `user` of the contract `crm`. They name no element: neither journey has `from` or a block `at`.
- No existing file changes, so no rule, event, element, or scenario changes, and no file gains a descendant other than `CrmJourneys` under `CrmScreens`.
- No document of the charter is left out of date.

## Root conformity

The change adds no obligation and removes or loosens none: a journey adds no obligation (notation §12).

It relies on these obligations of the root:

- "Each area has one module under `specs/`, and every module reaches this root through `as`." `specs/journeys.vard` is under `specs/` and reaches `Crm` through `CrmScreens`, `CrmActions`, and `CrmData`.
- "The fast commands are `pnpm run test` and `vard check`. The final run is ..." `vard check` passes with the patch applied (see "Checks run"). The change touches no code, so `pnpm run test` and `pnpm run build` see the same code as on `main`.

Decisions of the owner:

| Decision | Where the target chain states it, or why it needs no rule |
|---|---|
| The request: "Write the journeys of the sales representative, from the map `docs/product/journeys/sales-rep.md`." | The two journeys of `specs/journeys.vard`. The request says nothing of what the product does: it sets the scope of this change. |
| `answers.md`: Robin Park decides whether these journeys and their order enter the specification (`AUTH-01`, `AUTH-03`, `AUTH-05`). | It says who approves, and nothing of what the product does. |

The field of the map marked `_provenance: user-modified, 2026-11-24` is the owner's decision about the map, not about the product. It gets no row here: see "Journeys".

## Edits

`edits.patch` adds `specs/journeys.vard`: the description `CrmJourneys`, three `let` lines for the records, and two journeys, one for each milestone of the map. Nothing else changes.

- The actor of each step is `user`: the persona's role names "a user in the product", and `user` is the one actor of the contract `crm`.
- Each touchpoint `between people` or `in another tool` gives an `elsewhere` step. Each touchpoint `in the product` gives a `does` step on the event that the step's description names, or a `#` comment where the model has no term.
- Each step gives every argument of its event, so that the model runs the journeys. The records and the identities are examples of mine. Neither journey names a start: the frame is `Workspace`, the one declared element that no line places or opens.
- The plan of `vard journeys` takes, for each `does` step, the element that the map's step means, so the patch writes no block `at`: `create_customer` at `NewCustomerForm`, which the button "Add customer" of `CustomerTable` opens (the map's "the form "Add customer""); `move_customer` at `PipelineBoard` (the map's "the Pipeline board"); `delete_customer` at the button "Delete" of `CustomerTable`, with its confirmation (the map's "the button "Delete" in the table of customers").
- The map's `painPoint`, `failureMode`, `recoveryPath`, `momentOfTruth`, and `emotion` give no line. A journey is one path.

No module requires anything that the code does not do, and no module must change.

## Journeys

Copied from `specs/journeys.vard` with the patch applied. The first journey reads `card`, and the second reads `lost` and `active`:

```vard
let card = CustomerFields(name: "Ada Lovelace", company: "Analytical Engines", email: "ada@example.com", phone: "+1 555 0100", stage: "prospect")
let lost = Customer(id: "c1", name: "Grace Hopper", company: "Compilers Inc", email: "grace@example.com", phone: "+1 555 0101", stage: "proposal")
let active = Customer(id: "c2", name: "Alan Turing", company: "Bletchley", email: "alan@example.com", phone: "+1 555 0102", stage: "demo")
```

```vard
journey "A lead is a customer at the stage Demo" by user:
    milestone "sales-rep/M1"
    > Starts with no customer.
    elsewhere "meets a lead at a trade fair and takes the lead's business card"
    does create_customer(input: card) as created:
        given new_id == "c3"
    elsewhere "calls the customer on the phone and agrees on a date for the demo"
    # sales-rep/S4: writes a note of the call, with the agreed date, into the customer's record. The
    # model has no term for a note.
    does move_customer(id: created.new_id, stage: "demo"):
        then after.customers["c3"].stage == "demo"
```

- Marked `user-modified`: the description of `sales-rep/S5`, "Dana moves the customer to the stage Demo.", with `_provenance: user-modified, 2026-11-24`. The journey keeps it as written: the last step moves the customer to the stage Demo. That mark is the owner's decision about the map, and it decides nothing about what the product does.
- Differences from the order of the map: none. `S1` → `S2` → `S3` → `S4` → `S5`, by their `next` links.
- Steps in the product that the model has no term for: `sales-rep/S4`, "Dana writes a note of the call into the customer's record, with the agreed date." `Customer` (`specs/data.vard`) has no note field and no event writes one; the code has none either (`src/types/customer.ts`). It stands as a `#` comment. This change adds nothing to the model for it, because the request does not ask for that behavior. A note on a customer would be a request of its own.
- Result in `vard scenarios`: passed; 2 of 4 steps take no part in the run. The model admits these steps in this order with these values.

```vard
journey "A lost deal is closed and leaves the list" by user:
    milestone "sales-rep/M2"
    > Starts with the customer of the lost deal and one other customer.
    given customers == {lost, active}
    elsewhere "learns from an email that the customer chose another supplier"
    does move_customer(id: "c1", stage: "closed"):
        then after.customers["c1"].stage == "closed"
    does delete_customer(id: "c1"):
        then missing after.customers["c1"]
```

- Marked `user-modified`: none of the steps `S6`, `S7`, `S8`.
- Differences from the order of the map: the map has `S6` → `S7` (delete) → `S8` (move to Closed). The journey has `S6` → `S8` → `S7`. For the map's order, `vard scenarios` prints `refused customer_missing at specs/actions.vard:39` at the move: after `delete_customer` (`after.customers == {c in before.customers where c.id != id}`, `specs/actions.vard:35`), the customer is not in `customers`. This is question 2.
- The map's outcome says that at the end "the customer is counted as closed and is no longer among the customers". In the model, the board counts only what `customers` holds, so a deleted customer is not counted in the column Closed in either order. With the order as written, the customer is counted as Closed between the two steps, and the last step reaches "leaves the list". A deal that stays counted as closed after it leaves the list would need new behavior, such as an archive, which the request does not ask for and which this change does not add.
- Steps in the product that the model has no term for: none.
- Its last check states that the deleted customer is gone from the list.
- Result in `vard scenarios`: passed; 1 of 3 steps takes no part in the run. The model admits these steps in this order with these values.

## Paths that write the values

The journeys write no value. The paths that the journeys' events take in the code, read so that the plan's elements match the code:

- `create_customer`: `App.createCustomer` in `src/App.tsx`, reached through `CustomerForm` (`src/components/CustomerForm.tsx`) from the button "Add customer" of `CustomerTable`. The form's stage starts at `prospect`.
- `move_customer`: `App.moveCustomer`, reached through the drop on a column of `KanbanBoard` (`src/components/KanbanBoard.tsx`). For an id that is no longer in the list it changes nothing, and a deleted customer has no card to drag.
- `delete_customer`: `App.deleteCustomer`, reached through the button "Delete" of `CustomerTable` after `window.confirm("Delete this customer?")`.
- `reset_customers` (`App`, `seedCustomers()` in `src/lib/storage.ts`) and `saveCustomers` to localStorage also write the customers. No journey names them.
- Nothing in the code holds a note on a customer.

## Stored data

None.

## Tasks

None. The change only adds journeys, and a journey adds no obligation, so the code already meets the target contract: no rule, event, or element changes.

## Cross-cutting obligations

On the assembled branch, `vard check` must pass with `specs/journeys.vard` among its files: it checks the journeys' names, the actor, and the values against the model. The final run holds `vard check`.

## Code review

None. The change adds no code.

## Final set

The root's final run, all of it: `pnpm install && pnpm run build && pnpm run test && vard check` in a clean checkout of the pushed head of `feat/sales-rep-journeys`. It is a local command, so it starts in a fresh clone or `git archive` of that head. Nothing is added: the change touches no code and no scenario.

It leaves out `vard scenarios` and `vard journeys`. The change touches no event and no scenario. The journeys ran on the model, and their plan was read, when they were written (see "Checks run"). Neither proves an obligation.

## Removed

- A `from Workspace` on each journey: `Workspace` is already the frame, and naming it would tie the journeys to this layout.
- Blocks `at`: the plan already takes the elements that the map means.
- A note field on `Customer` for `sales-rep/S4`: the map is a hypothesis and the request asks for no new behavior.

## Conflicts

None.

## Checks run

Revisions: Vard `8a2b2c6` on `main`, clean. Project `9325f92` (`origin/main`, the base of the branch), clean. Skills `f2cc73b`, with no uncommitted change under the skill's folder. Charter `9325f92`.

In a scratch copy of `9325f92` with `edits.patch` applied:

```text
$ uv run --project "$VARD" vard check
notation: 1
files: specs/actions.vard, specs/actions_scenarios.vard, specs/crm.vard, specs/data.vard, specs/journeys.vard, specs/styling.vard, specs/ui.vard, specs/ui_kit.vard, specs/ui_scenarios.vard
rules run: CrmScreens board_field_not_in_table
problems: 0

$ uv run --project "$VARD" vard scenarios
specs/actions_scenarios.vard
PASS  Creating a customer adds one record under the new id
PASS  Editing a customer replaces its fields
PASS  Deleting a customer removes only that record
PASS  Moving a customer changes only its stage
PASS  Resetting the data replaces the customers with the seed
specs/journeys.vard
PASS  A lead is a customer at the stage Demo
      2 of 4 steps take no part in the run
PASS  A lost deal is closed and leaves the list
      1 of 3 steps takes no part in the run
specs/ui_scenarios.vard
PASS  The interface keeps its rule

6 of 6 scenarios pass; 16 of 16 lines pass
2 of 2 journeys pass; 0 not run

$ uv run --project "$VARD" vard journeys
vard: 0 of 7 steps without a way, 3 elsewhere; `unserved` gives each reason
```

`vard scenarios` listed no event with `ensures` and no `then` line. `vard check` lists no planned mark, before or after the patch. The plan of `vard journeys`, by element: journey 1 starts at `Workspace` (1); `create_customer` at `NewCustomerForm` (11) through the tab Customers (3), `CustomerTable` (6), and the button "Add customer" (7); `move_customer` to Demo at `PipelineBoard` (15) through the tab Pipeline (4). Journey 2: `move_customer` to Closed at `PipelineBoard` (15); `delete_customer` at the button "Delete" (9) of `CustomerTable`, with the confirmation (10) within. No step is `unserved`.

## Review

## Revisions
