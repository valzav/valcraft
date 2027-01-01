# A decision record

One file under `docs/charter/decisions/` for one decision of an authority. A record keeps an answer after the session, the issue, or the change that held it is gone.

## When to write one

- An authority answered a question that a worker or a proposal put to it.
- A default took effect: a proposal named what happens without an answer, and the authority started `apply` without answering.
- An authority stated a decision and asked for it to be recorded.

Write none for an answer that the charter already gave, and none for an answer that already has a record.

Record only a decision of the authority that `docs/charter/authority.md` names for the question's domain. What anyone else said is a proposal for that person.

## The file

The name is `docs/charter/decisions/<date>-<slug>.md`: the date of the decision as `YYYY-MM-DD`, and a few words on its subject. When the date of the decision is not known, use the date you record it, and say so under "Sources".

```text
# <The decision in a few words>

Status: `stable`
Scope: <the cases this decision covers>
Decision authority: <the person who decided>
Sources: <where the decision was given, and when>
Kind: <stated | accepted by default>
Replaces: <the record this one reverses>

## Question

<The question as it was put.>

## Decision

> <The decision, in the decider's words.>

## Reason

<The reason in the decider's words, or "Not given.">

## Reconsider when

<The condition the decider named, or "Not stated.">
```

Leave out the `Replaces` line when the record reverses nothing.

- **Status.** A record is written as `stable`. It becomes guidance when the pull request that holds it is merged, and that merge is its acceptance. A record whose scope is wider than one change is merged by the authority, because it will answer later questions in the authority's place. A record whose scope is one change answers nothing outside that change, so whoever may merge the change's final pull request may merge it.
- **Scope.** The scope that the authority accepted, in the authority's words where possible. When a question proposed a scope and the authority agreed to it, that is the scope. A plain yes to a question that was put to the authority together with its proposed scope agrees to that scope. A yes to the question in other words, which left the scope out, accepts none. When the authority accepted no scope, the scope is the change in which the question arose: write "The change `<name>` only." Never widen a scope yourself.
- **Sources.** Name where the answer was given: the session and its date, question `<n>` of the change `<name>`, or the link of an issue. A later reader must be able to find it.
- **Decision.** Quote the decider exactly, in the language the decider used. Add no wording of yours inside the quote. When that language is not English, put a translation after the quote, and say that the translation is yours. When the decider picked an option that someone else worded, quote the question and the option, and say who worded them. The picked option is the decision, and its application to a case that the option does not name is not.
- **Reason.** Write only a reason that the decider gave. Where none was given, write "Not given." A missing reason does not hold up the record, and you never supply one.
- **Reconsider when.** The same: the decider's own condition, or "Not stated."

## A default that took effect

- `Kind` is `accepted by default`.
- "Decision" states the default as the proposal worded it, and says that the wording is the proposal's and that the authority started `apply` without answering.
- `Scope` is "The change `<name>` only."

Such a record shows what was done and why nobody was asked again inside that change. It answers nothing outside the change, nobody reasons from it to another case, and it is not the authority's words.

## Afterward

An accepted record is never rewritten. A record is accepted when the pull request that holds it is merged.

- **A correction** is a dated addendum at the end of the record: `## Addendum, <date>`, with what is corrected and who said so. The text above it stays.
- **A reversal** is a new record whose `Replaces` line names the old one. The old record stays as it is. A record that a `stable` record replaces answers nothing.
- **A record that is not accepted yet** is replaced when the authority answers the same question again before the merge: delete it, and write the record of the new answer. `Replaces` names only an accepted record.
- A decision that must change what the product does is also the request for a change through `propose`. The record does not change the root or a module.
