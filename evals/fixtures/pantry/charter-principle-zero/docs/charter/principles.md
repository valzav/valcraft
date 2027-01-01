# Principles

Status: `stable`
Scope: questions of the pantry tool's design and behavior that come up in more than one change.
Decision authority: Robin Park
Sources: Robin Park's answers in the charter interview of 2026-10-18, accepted by Robin Park's merge.

**PRIN-01.** A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI.

**PRIN-02.** Dates appear in ISO 8601 form, such as 2027-03-01, wherever the tool prints or reads a date.

**PRIN-03.** A used-up item stays in the pantry with quantity 0 and shows in `list`, so that members see what to buy again.
