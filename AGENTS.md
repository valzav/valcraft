# Valcraft

Valcraft is a plugin of skills for Claude Code and OpenAI Codex. The skills keep a project's specification in its repository, written in Vard, and change the specification alongside the code.

- [README.md](README.md) lists the skills and a project's files. Its section "Development" says where the plugin, the evals, and the tests are, and how to run them.

`CLAUDE.md` is a link to this file. Edit `AGENTS.md`.

## Liquid software

Valcraft builds on the concept of liquid software. When agents write and rewrite code at almost no cost, the code stops being the lasting part of a project. It becomes liquid: any part of it can be written again. What must last is the solid part around it: what the project must do, who decides, and the checks that show that the code does it.

Valcraft tries to build that solid part, and to keep it small enough for a person to read. The section "Liquid software" of the README says how. The table at the top of the README says what each skill does.

Keep this split when you change a skill:

- The checks that decide a change with a change specification are set before its code: `propose` writes the final set there. Do not move that choice to the session that writes the code. Work that needs no change specification starts from the minimum that the root sets, and its report names what the session added.
- A session that implements a task does not revise the root, a module, or the change specification. A contract that does not fit goes back to `propose`. A record that the specification asks for and that only explains a choice stays the task's to add, as `#` lines.
- Prefer a rule that a program can hold to a sentence that an agent must remember. Vard notation comes first, then a check, then prose.
- A decision about a project belongs to its charter and its owner. A skill that meets such a decision consults the charter before it asks the owner. Where the charter is silent, the skill's own rules say what it asks and what it decides itself.
- Keep the solid part small. A person must be able to read it, and each rule in it costs review and upkeep.
