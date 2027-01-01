# Schoolweek: plan of phase 2

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-29.

## Items

**PH-2-01.** A rough version of every new step, each behind its own switch. The owner turns each switch on in F10 for named families or for everyone; with a switch off, the live product behaves as today. F11: an email with only photos from one of Alex's addresses is read as a letter from the school. Its relative dates resolve against the day the photos were sent. Each event's description holds the sentence word for word and "Paper letter, photographed on `<date>`", and F7 replies as for a hand forward. With F11 off, F7 replies that photos are not read for now. F12: on the setup page, Alex adds the other addresses they forward from. A forward from one of them counts as a hand forward and gets F7's reply. One short paragraph tells Outlook.com and iCloud Mail users to make a rule that forwards the school's senders to the family's address, with the address and the senders as in F9. The landing page names Gmail, Outlook.com, and iCloud Mail only when F12 is on for everyone. F13: Alex enters Jordan's address on the setup page, and the product shares the School calendar read-only. Alex gets a line for Jordan: one link and at most two short sentences, the alerts included. When Google refuses the share, the page shows F9's guide as today. F14: five days before the free period ends, the product emails Alex a link to the payment page ($3 a month or $24 a year, through the provider's hosted checkout), and a payment marks the family as paid in F10. The item stops there: several photos, the printed date, and blurred photos wait for PH-2-02, the Jordan checks for PH-2-03, the guides for each service for PH-2-04, and stopping unpaid families for PH-2-06. Builds: F11, F12, F13, F14.

**PH-2-02.** Paper letters read in full. Several photos in one email read as one letter, in the order sent. A relative date resolves against the date printed on the letter, when it has one. A photo that is too blurred or cut off to read gets a reply that names it and asks for a new one. The setup page offers the family's address as a contact to save on the phone. F10 shows, for each family, the photos received and the events written from them. The removal script deletes the events whose description says "Paper letter" and keeps the ones Alex edited. Builds: F11.

**PH-2-03.** Sharing with Jordan made safe. Alex can enter or change Jordan's address later, not only during setup. The page asks for the Google address of the calendar that Jordan uses, and shows the address back before it shares. F10 shows for each family whether the calendar is shared and whether Jordan added it, when Google tells. A script removes the share from one family. Builds: F13.

**PH-2-04.** A guide for each mail service. Setup asks where the school mail arrives. Outlook.com and iCloud Mail each get the steps of the rule in order, with the address to paste and the senders built as in F9. The setup page says "Forwarding works" when the first automatic forward arrives, for any service. When the school mail arrives elsewhere, setup says that hand forwards work, and F10 records the service named. F10 shows the first automatic forward of each family, by mail service, and the emails that F5 found not to come from a school. Builds: F12.

**PH-2-05.** When no automatic forward arrives within 8 days of the guide, for any mail service, the product emails Alex once: what to check, and that hand forwards keep working. Builds: F12.

**PH-2-06.** Payment without the owner. The email five days before the end holds the counts: emails read, events written for each child, and paper letters read. Alex cancels from a link in the provider's receipt. When the free period ends unpaid or a renewal fails, the product writes no event and emails Alex once that the events stopped and how to restart. Families who paid through the owner's link keep their state and their renewals, and the product sends them no payment email. The owner can restore a family stopped by mistake: mark it paid, and the emails stored while it was stopped are read again. Builds: F14.

## Hypotheses to check

- **PH-2-01 fits in one pull request.** It touches four functions, kept rough. Check: the size of the change. When it is too big, split it by function, with F11 first.
- **A phone photo gives the right events (PRD hypothesis 1).** PH-2-01 comes first partly so that the photo test can run on a test family of the live product before 2026-12-04. When bet 7 meets its stop result, F11 stays switched off and PH-2-02 is dropped.
- **F2's narrow scope allows the share (PRD hypothesis 4).** The sharing call of 2026-12-01 decides it. When it fails, PH-2-01 ships only the short line to Jordan, and PH-2-03 waits for a new Google verification.
- **Outlook.com and iCloud Mail rules forward with no code (PRD hypothesis 5).** PH-2-04's steps rest on the test accounts of 2026-12-02.
- **The product can tell whether Jordan added the calendar (launch, hypothesis 4).** When it cannot, PH-2-03's F10 column shows only the share, and Alex's answer is counted by hand.
- **Families on the owner's link renew with no step (launch, hypothesis 3).** Check: the renewal of 2026-12-11 in the provider's dashboard, before PH-2-06.

## To be discovered

- **How long photos and emails are kept, and how they are deleted.** The owner decides by 2026-12-11 (launch). PH-1-06, the deletion of the raw text after 30 days, was never built. The decision may add an item for both.
- **Where the code stands.** This repository holds only the documents. The state of F1 to F10 comes from the README and the owner's report of 2026-11-28. Found by reading schoolweek-app before PH-2-01 starts, mainly to see whether phase 1's stop switch can carry a switch for each function.
