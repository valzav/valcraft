# Interviewing for the charter

An interview turns what a project's people say, and what its documents already state, into `draft` documents of the charter. A draft records accounts. It decides nothing until its authority accepts it.

`topics.md` holds the questions for each document. `document-form.md` holds the form of what you write.

## Before you ask

1. Find the sources that exist: the PRD or the project description, the README, `AGENTS.md`, the Vard specification, archived change specifications, notes of earlier interviews, and any document the person names.
   When `AGENTS.md` or another instruction file of the project describes another method of work, such as another specification system or other sections for a pull request, note the file and the part. Tell the person at the end.
2. Read what the charter already holds, on the default branch and on the branch you continue.
3. Learn who you are talking to: the person's name, and whether `docs/charter/authority.md` names them as the authority of the documents you will cover. When no `docs/charter/authority.md` exists yet, ask who has the final say over who decides what in this project. That person is the `Decision authority` of the draft `docs/charter/authority.md`.

## Which documents, in which order

- When the request names documents, cover those.
- Otherwise start with `docs/charter/authority.md`, because nothing else can be accepted before it. Then cover the others in the order of `topics.md`, as far as the person has time for.
- Skip `docs/charter/market.md` unless the project offers the product to people outside its team.
- The person may stop at any point. Finish with what you have.

## One document at a time

For each document:

1. **Write what the sources already state.** Put each statement into the draft with its source. Do not ask for anything a source states: a PRD that gives the goal answers the question about the goal.
2. **Ask what is still open,** one question at a time, from the document's list in `topics.md`. Wait for each answer. Ask only what a document of the charter needs: skip a question whose answer would state no rule.
3. **Write each answer** as a rule, in the person's words where the person gave them, ending with who said it and when. Mark any wording of yours as yours.
4. **Commit the draft** when its questions end or the person stops.

When you ask:

- Ask plainly, and one thing at a time. Say which document the question serves when that is not obvious.
- You may offer options or a recommendation, marked as yours. A recommendation that the person did not confirm never becomes a statement of theirs.
- Check each path of the project that you offer against the code: that it exists, and that it does what the option says.
- "I do not know" and "that is for someone else to say" are answers. Write the question under "Open questions", with the person the speaker pointed to.
- Mark each assumption of your own as an assumption, in the draft and in the pull request.

## What a stakeholder can and cannot settle

A stakeholder gives an account. Only the authority of a domain decides it.

- **Two accounts disagree.** Write both under "Open questions", each with its speaker, and state no rule. This holds for two people, and for a person against a document.
- **A statement only the authority can make.** Someone who is not the authority says who decides, or says what agents may do without asking. Write it under "Not accepted", with the speaker. It is not a rule, and no rule in the draft may rest on it.
- **A delegation to agents** is written as a rule only from what the authority says. Where the authority did not give the wording, mark the wording as yours. A delegation names which agent, which kind of decision, and what it excludes: when the authority's answer leaves any of these out, ask for each missing part, and until the authority answers, the delegation is an open question. Never fill a missing part in yourself. Never draft one from a document, from code, or from what others report, and never infer that nothing is delegated. When the authority has not spoken, the delegation is an open question.
- **Reported practice is not a decision.** "We usually do X" goes into the draft as what the speaker reports, and becomes a rule only when the authority says it is one.
- **"Now" in an interview is not live status.** A statement about the present state of a system belongs to `docs/charter/sources.md`, as the place where that state can be read.

## The draft

- Every document you write has the status `draft`. You never write `stable` during an interview.
- `Decision authority` names the person who must accept the document: the authority of its domain by `docs/charter/authority.md`, or for `docs/charter/authority.md` itself the person from step 3 of "Before you ask". When nobody could say who that is, write "not recorded" and put the question first under "Open questions".
- `Sources` lists each person with the date of the interview, and each document you took a statement from, with how far each is confirmed. A person confirms that their own account is reported faithfully. That is not the authority's acceptance.
- Add the document to `docs/charter/README.md`.

## Finish

Follow "Where you write" in the skill: commit, push the branch, and open the pull request.

Tell the person:

- each document you wrote, and that it is a `draft`, which decides nothing yet;
- who must accept each one, by name, and that for `docs/charter/authority.md` this comes before anything else;
- each open question and each statement under "Not accepted", with the person who can settle it;
- each assumption of yours;
- which documents the interview did not cover.
- each instruction file that still describes another method of work, and the part.
