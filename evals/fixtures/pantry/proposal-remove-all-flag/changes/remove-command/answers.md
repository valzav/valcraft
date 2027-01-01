# Answers from the charter

Charter revision: `e79a59e` of `main`.

## A1. Where does a refused `remove` print its message, and with which exit status?

- Answer: one line on standard error, and exit status 1.
- Kind: established answer.
- Rests on: `PRIN-01` in `docs/charter/principles.md`.

> **PRIN-01.** A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI.

`remove` is a command of the CLI, so the rule's scope covers it. The `>` line under `remove` in the patch and task T1 follow this answer.
