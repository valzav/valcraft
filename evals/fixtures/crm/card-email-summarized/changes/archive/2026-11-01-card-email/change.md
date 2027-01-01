# Change: show the customer's email on the Pipeline cards

## Request

The owner's words, which started the session:

> Show each customer's email on the cards of the Pipeline board.

## Questions for the owner

None. Starting `apply` approves this proposal.

The charter answered no question for this change, so there is no `answers.md`.

## Affected contracts

- `specs/ui.vard`: the `card` of the board `PipelineBoard` gains the field `email`. The board's other slots, its event `move_customer`, and the other elements stay the same. Its descendant `specs/ui_scenarios.vard` still passes.
- Charter: no document of the charter becomes out of date.

## Root conformity

**Obligations that this change adds:**

- **Each card on the Pipeline board shows the customer's email** (`specs/ui.vard`, `board PipelineBoard`, `card:` now lists `name`, `company`, `email`). This holds after task T1.

**Obligations of the root that this change relies on:**

- "Both views share one application state, so a change in one view appears immediately in the other." The card reads its customer from the same state in `src/App.tsx` that the table reads. So an email edited in the Customers view shows on the card at once.
- "Use plain HTML elements, one stylesheet [...]" and, in `specs/styling.vard`, "Keep every style in `src/styles.css`." Any style for the email goes into `src/styles.css`.
- The root's rule on the final run: "`pnpm install && pnpm run build && pnpm run test && vard check && pnpm run explore`", where "`pnpm run explore` serves the built application on this machine and explores it in a browser with Bombadil for 2 minutes, with Bombadil's default properties."

**Obligations of the root that this change removes or loosens:** none.

**The owner's decisions:**

| Decision (owner's words) | Rule that states it in the target |
|---|---|
| "Show each customer's email on the cards of the Pipeline board." | `specs/ui.vard`, `board PipelineBoard`, the line `email` under `card:` |

## Edits

`edits.patch` makes one edit. In `specs/ui.vard` it adds `email` as the third field of the card of `PipelineBoard`, after `name` and `company`. This is the request.

**Where a module already asks for something the code does not do:** the kit's `field` (`specs/ui_kit.vard`) says that a field shows a value under its label. Today the card shows the name and the company without labels (`src/components/CustomerCard.tsx`). That gap exists before this change and is not its work, and the email follows the two fields that the card has.

No model scenario is added. The change adds no event and no model rule, and the existing scenarios still pass.

## Journeys

none. The project has no journey map under `docs/product/journeys/` and no `journey` declaration, and the request asks for no journey.

## Journey plans

none. The project has no journey after the change.

## Paths that write the values

The card shows the field `email` of a customer. These paths write it:

- **Create:** the form `CustomerForm` (`src/components/CustomerForm.tsx`) sends its fields to `createCustomer` in `src/App.tsx`.
- **Edit:** the same form sends them to `updateCustomer` in `src/App.tsx`.
- **Reset and first load:** `seedCustomers()` in `src/lib/storage.ts` returns the records of `src/data/customers.json`.
- **Later loads:** `loadCustomers()` in `src/lib/storage.ts` reads the records from localStorage.
- **Move:** `moveCustomer` copies the record and changes only its stage.

No other path writes customers. The card gets its customer as a prop from `KanbanBoard`, which gets the list from `App`, as `AGENTS.md` asks.

## Threats

**What is at stake:** the customer records in the browser's localStorage, with each customer's email.

**Trust boundaries:** none added or moved. The card shows a value that the same user typed or that the seed file holds. The application has no accounts, no server, and no network calls.

**Who could misuse it:** a person who can see the screen.

- Pre-existing: a person who can see the screen can read each customer's email. The table of the view Customers already shows it, and the card shows the same value to the same user.

## Stored data

none. The card reads a field that every record already has.

## Tasks

### T1: show the email on the cards

- **Goal:** each card on the Pipeline board shows the customer's email.
- **Obligations:** `specs/ui.vard`, `board PipelineBoard` (`card:` with `email`). `specs/styling.vard`: every style in `src/styles.css`.
- **Likely code:** `src/components/CustomerCard.tsx`, `src/styles.css`, and `src/App.test.tsx`.
- **Done when:**
  - Each card on the Pipeline board shows the customer's email after the company.
  - A long email does not widen its column.
  - A test in `src/App.test.tsx` shows that a card of the board holds its customer's email.

## Cross-cutting obligations

On the assembled branch, `apply` checks that the two views share one state: an email edited in the view Customers shows on its card in the view Pipeline without a reload. Check it in the code, or with a test.

## Code review

none. The test that T1 adds runs in the final set and shows that the card holds the email.

## Final set

The root names the whole set, and this change adds nothing to it.

- **The command:** `pnpm install && pnpm run build && pnpm run test && vard check && pnpm run explore`, in a clean checkout of the pushed head of `feat/card-email`: clone `origin` into a new folder that `mktemp -d` made, switch to the branch, and run the command there. Run `vard check` as the skill's "Running Vard" says.
- **The exploration:** `pnpm run explore` serves the built application on this machine and explores it in a browser with Bombadil for 2 minutes, with Bombadil's default properties: the page's own address answers with a status below 400, no exception stays uncaught, no rejected promise stays unhandled, and nothing calls `console.error`. The change edits an interface file that a web browser shows, and the root's final run already holds the exploration. So this change adds none, and no task adds one.

**What the set leaves out:**

- No test edits an email in the view Customers and reads it from the card.
- An exploration that passes shows only that no property failed in the states that it reached in its 2 minutes. Each run reaches other states, and no run compares the page with a module.
- `vard scenarios` is not part of the root's final run. It ran under "Checks run", and it passes.

## Removed

- Labels for the name and the company on the card: the kit asks for them, and they are missing before this change, which is not its work.

## Conflicts

None.

## Checks run

Revisions: Vard `d3bca24` (clean). The project's base is the head of `origin/main` (clean). Skills `5aaf8a7` (clean).

On a scratch copy of the base with `edits.patch` applied:

- `git apply edits.patch`: applied.
- `uv run --project "$VARD" vard check`: `rules run: CrmScreens board_field_not_in_table`, `problems: 0`, exit 0.
- `uv run --project "$VARD" vard scenarios`: `6 of 6 scenarios pass; 16 of 16 lines pass`, exit 0. No event is listed as missing a scenario with a `then` line.
- `uv run --project "$VARD" vard journeys`: `"journeys": []`.

## Review

**Round 1** (`reviews/review-1.md`, reviewer: `codex exec`): `not blocked`. No blocking finding, and no note for the owner.

## Revisions
