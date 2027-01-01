# Consulting the charter

How to answer a question from the charter. The `charter` skill follows this, and so does any skill that must know who decides or what was decided before it asks a person.

Consulting never edits the charter. It grants nothing: it does not accept a rule, waive one, or widen what an agent may do.

## Read the charter

1. Run `git fetch`. The revision is `git rev-parse --short origin/<default-branch>`. Note it: every answer names it.
2. Export `docs/charter/` at that revision into a scratch folder, and read the documents there:

   ```sh
   charter=$(mktemp -d)
   git archive origin/<default-branch> docs/charter | tar -x -C "$charter"
   ```

   If the fetch fails, say so in the answer, with the revision you could read. If the default branch holds no `docs/charter/`, there is no charter.
3. Read `docs/charter/authority.md` first, then each document that could bear on the question. Read the document itself, whole. Never answer from memory, from a summary, or from a rule's text quoted in another file.
4. Check each document's `Status` line. Only a `stable` document decides anything. A `draft`, a `deprecated` document, and a document on another branch do not, however well they would answer.

**Without a `stable` `docs/charter/authority.md`** nobody is recorded as the one who decides, so no question has an answer. Say that the charter is missing or not accepted. A skill that needs the charter then stops and tells the person who started it to run `charter` first.

## Whom the question belongs to

Find the question's domain among the domains of `docs/charter/authority.md`. The authority of the question is the person that domain's rule names.

When no rule lists the domain, the question has no recorded authority. The answer is "not recorded", and the person to ask is the one that the `Decision authority` line of `docs/charter/authority.md` names. Do not pick the nearest domain.

## What counts as an answer

A rule or a decision answers a question only when all of these hold:

- its document is `stable` at the revision you read;
- its scope covers the question: the `Scope` line of its document, and its own `Scope:` sentence when it has one;
- it states the answer. An answer that follows only by analogy from a rule about another case is not stated.

A decision record answers only inside the scope it states.

- A record that a `stable` record names in its `Replaces` line is history. It answers nothing.
- A record marked `accepted by default` answers nothing outside the change it names, and nobody reasons from it to another case.

## The kind of answer

Decide in this order:

1. **Conflict.** Two `stable` rules or decisions cover the question and disagree. Cite both. Do not choose between them, by date, by which is narrower, or by which reads better: a decision that means to replace or to except another one says so.
2. **Established answer.** One or more `stable` rules or decisions cover the question and agree. Give what they say.
3. **Judgement.** Nothing covers the question, and you reason from recorded rules to a case they do not state. This is allowed only to an agent to which a `stable` rule in `docs/charter/authority.md` delegates that class of questions. It cites the delegation and the records it reasoned from. A judgement is never a source for a later answer. Without such a delegation, the answer is "not recorded".
4. **Need for live information.** The answer depends on a present state that no document holds, such as what runs in production today. Name the source that `docs/charter/sources.md` gives for it. If you can read that source, read it and answer from it. If `docs/charter/sources.md` names none, the answer is "not recorded".
5. **Not recorded.** Everything else. If a `draft` would answer, or a decision whose scope does not cover the question comes close, name it and say why it does not answer.

## The answer

Give each answer in this form:

```text
Question: <the question>
Kind: <established answer | judgement | conflict | need for live information | not recorded>
Answer: <the conclusion, or what is missing>
Rests on: <each ID with its file, or "nothing">
Charter revision: <the revision>
Authority: <the person to ask or to escalate to>
```

- Quote the rule or the decision under the answer when the reader will act on it.
- For "not recorded" and for a conflict, the authority is the person who can settle it: the authority of the question's domain, or the one named by the `Decision authority` line of `docs/charter/authority.md` when no rule lists the domain.
- State what you are unsure of in one line. Do not soften a "not recorded" into a guess.
