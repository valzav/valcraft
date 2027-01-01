---
journey: A sales representative takes a lead through the pipeline
created: 2026-11-20
last-modified: 2026-11-24
personas:
  - name: Dana
    role: a sales representative of a small supplier, who works alone on about thirty customers; a user in the product
    type: primary
---

## Milestone: M1

- title: A lead is a customer at the stage Demo
- description: From the first meeting with a lead to the agreed demo. At its end the lead is a customer in the product, at the stage Demo.

### Step: S1

- persona: [Dana]
- description: Dana meets a lead at a trade fair and takes the lead's business card.
- touchpoint: between people: a conversation at the fair

- next: → S2

### Step: S2

- persona: [Dana]
- description: Dana adds the lead as a customer, with the name, the company, the email address, and the phone number of the card.
- touchpoint: in the product: the form "Add customer"

- painPoint: Dana types the card by hand.
- next: → S3

### Step: S3

- persona: [Dana]
- description: Dana calls the customer and agrees on a date for the demo.
- touchpoint: in another tool: the phone

- failureMode: The customer does not answer.
- recoveryPath: → S3
- next: → S4

### Step: S4

- persona: [Dana]
- description: Dana writes a note of the call into the customer's record, with the agreed date.
- touchpoint: in the product: the customer's record

- next: → S5

### Step: S5

- persona: [Dana]
- description: Dana moves the customer to the stage Demo.
  - _provenance: user-modified, 2026-11-24
- touchpoint: in the product: the Pipeline board

- momentOfTruth: The board shows at a glance which demos are agreed.

## Milestone: M2

- title: A lost deal is closed and leaves the list
- description: From the customer's refusal to a clean list. At its end the customer is counted as closed and is no longer among the customers.

### Step: S6

- persona: [Dana]
- description: Dana learns from an email that the customer chose another supplier.
- touchpoint: in another tool: the email client

- emotion: disappointed
- next: → S7

### Step: S7

- persona: [Dana]
- description: Dana deletes the customer, so that the list holds only open deals.
- touchpoint: in the product: the button "Delete" in the table of customers

- next: → S8

### Step: S8

- persona: [Dana]
- description: Dana moves the customer to the stage Closed, so that the pipeline counts the deal as closed.
- touchpoint: in the product: the Pipeline board
