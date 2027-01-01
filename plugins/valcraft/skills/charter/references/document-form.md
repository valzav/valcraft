# The documents of the charter

## The standard documents

| File | Holds | Rule IDs |
|---|---|---|
| `docs/charter/authority.md` | Who decides each domain of decisions. What is delegated to agents. Who checks that an obligation is wide enough. Whom to escalate to. | `AUTH-01` |
| `docs/charter/purpose.md` | What the project is for: its vision, its goals, and its stakeholders with what each of them needs. | `PURP-01` |
| `docs/charter/principles.md` | How the project decides questions that come up in more than one change: principles, policies, and which source wins when two disagree. | `PRIN-01` |
| `docs/charter/sources.md` | Where live information comes from, such as the state of a deployment or the number of users, and who may read each source. | `SRC-01` |
| `docs/charter/market.md` | Whom the product is offered to and how: its segments, positioning, channels, and price. | `MKT-01` |
| `docs/charter/decisions/<date>-<slug>.md` | One decision of an authority. See `decision-record.md`. | the file's path |

- Only `docs/charter/authority.md` is required. Any other document may be absent, and a question that needs it gets the answer "not recorded".
- A project writes `docs/charter/market.md` when it offers the product to people outside its team.
- A project adds a document of its own, such as a glossary, when its questions need one. It takes the same header and a prefix of its own for its IDs.
- No document of the charter holds the queue of work. The work items of a phase of the product stand in `docs/product/phase-<n>/plan.md`, outside the charter.
- `docs/charter/README.md` lists the documents that exist, with one line on each. It names `decisions/` in one line, whether or not the folder holds a record yet, and it does not list the records: a new record then changes no other file. It is an index: it states no rule and carries no header.

Who decides, what is delegated to agents, who checks that an obligation is wide enough, and whom to escalate to stand in `docs/charter/authority.md` and nowhere else. No other document of the charter states them, and neither does the project's Vard specification.

## The header

Every document starts with its title and these four lines:

```text
# Title

Status: `draft`
Scope: what the document covers, and what it leaves out
Decision authority: who decides its content
Sources: where the content comes from, and how far each source is confirmed
```

- **Status** is `draft`, `stable`, or `deprecated`. A `draft` is not accepted. A `stable` document on the default branch is accepted guidance. A `deprecated` document is kept as history.
- **Scope** limits every rule in the document. A rule applies to nothing outside it.
- **Decision authority** names the person who decides the document's content. In `docs/charter/authority.md` this line also names who decides a question in a domain that the document does not list.
- **Sources** names each source in plain words: a person and the date of the interview, a document and its section, or a decision record. It says how far each is confirmed, such as "confirmed by Robin Park" or "from the PRD, not confirmed". Link to nothing that a reader of the repository cannot open.

## Rules and IDs

A rule is one paragraph that starts with its ID in bold:

```text
**PRIN-02.** A command that refuses a request prints one line on standard error and exits with status 1. Scope: every command of the CLI.
```

- A rule may narrow its scope with a `Scope:` sentence of its own. Without one, it applies to the whole scope of its document.
- A rule in a `draft` ends with who said it: `(Robin Park, interview of 2026-11-09)` or `(docs/prd.md, "Goal")`.
- When the person picked an option that someone else worded, the rule quotes the question and the option, and says who worded them. The picked option is the person's statement. Its application to a case that the option does not name is not: when only the authority can make it, it goes under "Not accepted".
- Keep a rule's ID when you clarify the same rule. Give a new rule the next unused number of its document.
- Never reuse an ID, and never delete one. A rule that no longer applies stays in place, marked `Retired`, with the ID of the rule or the decision record that replaced it.
- Store each rule once. Where another document needs it, cite its ID.
- Before a rule's meaning changes, find the documents, skills, and decision records that cite its ID. They change in the same pull request, or the pull request lists them.

Cite a rule as its ID with its file, such as `PRIN-02` in `docs/charter/principles.md`. Cite a decision record by its path without the extension, such as `decisions/2026-11-04-export-encoding`.

## What a document may say

- Write in English, in plain sentences.
- Keep apart what an authority decided, what people report that they do, what somebody proposes, and what nobody knows. Say which one each statement is.
- State a gap as a gap. Never fill it with an invented fact, name, date, number, or reason.
- A goal needs no number. Where nobody gave one, write the goal without it.
- Besides its rules, a document may hold two sections that state no rule:
  - `## Open questions`: each question for the authority, with the accounts that disagree and who gave each.
  - `## Not accepted`: each statement that only the authority can make and that somebody else made, with the speaker.

## What `docs/charter/authority.md` holds

- **Domains.** One rule for each domain of decisions, naming its authority. Typical domains are what the product must do, the architecture, changes to the specification (the root and the modules), the order of work, releases, and the charter itself. Use the domains that the project's people name. When one person decides every domain, one rule may name that person for all of them.
- **Delegated to agents.** One rule for each thing an agent may do without asking, as the authority stated it or accepted it: which agent, which kind of decision, and what it excludes. Where nothing is delegated, one rule says so.
- **Sensitive places.** One rule that lists the paths of the project where a change needs the authority's own decision, whatever else is delegated, and one rule that says what counts as stored data in the project, when a delegation or its exclusion depends on it. Both as the authority stated them or accepted them. Where the authority names none, leave them out.
- **Obligation width.** One rule that says who checks that an obligation in a proposal is wide enough: the authority, through the list of narrowings in the proposal, or the reviewer alone.
- **Escalation.** One rule for whom to ask when the charter does not answer, and how that person is reached.
