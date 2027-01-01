blocked

## Blocking findings

- **R3-1.** `src/components/CustomerCard.tsx`, line 17, which the answer of round 1 wrote. The card adds an `@` that the customer's email does not hold. It breaks the obligation that `change.md` adds: "Each card on the Pipeline board shows the customer's email." The case: in the Customers view, edit John Smith and set Email to `john`, then open Pipeline. The table shows `john`, and the card shows `john@`. A customer whose email is empty gets a card that shows `@` alone. The proof: `split("@")` gives `["john"]`, `domain` takes its default `""`, and the markup writes `@` before `{domain}` in every case. The test that round 1 added checks only that the card holds `john`, so `john@` passes it.

## Claims not shown

none.

## Rules gone

none.

## Threats of the change specification

The card shows a value that the same user typed or that the seed holds. Nothing in the diff crosses a trust boundary.

## Notes for the owner

- The defect is smaller than the ones of rounds 1 and 2, and it sits in the fix of round 1.

## What you checked

I read the diff from the base commit to the head, `change.md`, and the report. I ran `pnpm run test` on the head, which passed, and I set an email without `@` in the running application, where the card showed `john@`.
