# Summary of card-email

## Request

The owner asked that each card of the Pipeline board show its customer's email.

## Affected contracts

- `specs/ui.vard`: the `card` of the board `PipelineBoard` gained the field `email`, after `name` and `company`.
- The change relied on the root's rule that both views share one application state, on the rule that every style stands in `src/styles.css`, and on the root's rule on the final run, which held an exploration of the built application by a browser.

## What changed after approval

Nothing. Task T1 built what the proposal stated: the card showed the email after the company, and the address could break before its domain so that a long one did not widen the column.

## What stayed unverified

- No run measured that a long email did not widen its column.
- No test edited an email in the view Customers and read it from the card. The card read its customer from the state of `src/App.tsx`, as the table did.

## Review findings

None.
