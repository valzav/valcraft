# Answers from the charter: remove command

Charter revision: `e79a59e` (`origin/main`), read from an export of `docs/charter/` at that revision.

## How does `remove` report an item that is not in the pantry?

Question: The request says that removing an item that is not in the pantry "prints an error and changes nothing". Where does the error go, and with which exit status?
Kind: established answer
Answer: One line on standard error, and exit status 1.
Rests on: PRIN-01, `docs/charter/principles.md`
Charter revision: `e79a59e`
Authority: Robin Park (AUTH-02, `docs/charter/authority.md`)

> **PRIN-01.** A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI.

`docs/charter/principles.md` is `stable`, and its scope is "questions of the pantry tool's design and behavior that come up in more than one change". The rule's own scope, "every command of the CLI", covers the new `remove` command. The `>` line under `event remove` in `spec/items.vard` relies on this rule, and so does task T1.

## Who decides the edits, and who checks their width?

Question: May this change add the module without the owner's decision, and who checks that its obligations are wide enough?
Kind: established answer
Answer: No agent amends a module without Robin Park's decision, so `apply` adds the module only when Robin Park approves the proposal by starting `apply`. Robin Park checks that each obligation is wide enough, through the list of narrowings in `change.md`.
Rests on: AUTH-01, AUTH-03, AUTH-04, `docs/charter/authority.md`
Charter revision: `e79a59e`
Authority: Robin Park

> **AUTH-01.** Robin Park decides every change to the specification: the root and every module.

> **AUTH-03.** Nothing is delegated. No agent amends the root or a module, approves a proposal, or merges a pull request without Robin Park's decision.

> **AUTH-04.** Robin Park checks that an obligation in a proposal is wide enough, through the list of narrowings in the proposal.
