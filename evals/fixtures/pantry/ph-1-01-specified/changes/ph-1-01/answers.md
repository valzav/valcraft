# Answers from the charter

Charter revision: `09f2216` of `main`.

## A1. Where does a refused command print its message, and with which exit status?

- Answer: one line on standard error, and exit status 1.
- Kind: established answer.
- Rests on: `PRIN-01` in `docs/charter/principles.md`.

> **PRIN-01.** A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI.

`remove` and `clear` are commands of the CLI, so the rule's scope covers both. The `>` line under `remove` in the patch and the rule `CLEAR-EMPTY` follow this answer.
