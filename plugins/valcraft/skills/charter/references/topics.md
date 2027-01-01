# Interview topics

The questions for each document of the charter, in the order an interview covers them. Ask a question only when no source already answers it, and only when its answer would state a rule. Use the person's own terms for their project.

## `docs/charter/authority.md`: decision rights

Ask these of the person who has the final say over who decides. From anyone else, the answers are accounts: see "What a stakeholder can and cannot settle" in `interview.md`.

1. Which kinds of decisions does the project have, and who decides each? Offer the usual ones when the person names none: what the product must do, the architecture, changes to the specification, the order of work, releases, and these governance documents themselves. When one person decides every domain, one rule may say so.
2. What may an agent do without asking anyone? Ask about each of these separately, and record the answer in the person's words: amending the detailed specification (the modules), amending the project's top-level rules (the root), approving a proposal, and merging a pull request. For each one that is delegated, ask which agent may do it and what the delegation excludes, because a delegation names both. "Nothing" is an answer, and it is written as a rule.
   - With the question on approving a proposal, say that the `foreman` skill carries out such an approval: it writes the approval record and starts `apply`.
   - With the question on merging, say when a final pull request gets a code review: when the root requires one, when the owner asks, or when the proposal names an obligation for it.
   - With the question on merging, also say that a delegation here does not change the instructions that the person gives agents outside this project, such as their global instructions. Where those ask for an explicit instruction before a merge, an agent may still ask before each merge, and the delegation then saves no question. The person can name the delegation in those instructions.
3. Which places of the project are sensitive, so that a change to one needs the person's own decision whatever else is delegated? Offer candidates from the code and the documents. The files that do the sensitive work may be more than the ones a document names. Ask also what counts as stored data in this project, when a delegation or an exception depends on it.
4. Who checks that an obligation in a proposal is wide enough: you, through a list of the narrowings the proposal made, or the reviewer alone? When an agent may approve a proposal, say that nobody then reads that list before the work starts.
5. When these documents do not answer a question, whom does an agent ask, and how is that person reached?
6. Who decides the content of this document, and so any question in a domain it does not list?

## `docs/charter/purpose.md`: vision, goals, stakeholders

1. What is the project for? Whose problem does it solve, and what is that problem today?
2. Where should it be when it has succeeded? What would be true then that is not true now?
3. What are the goals for the period the person plans in? For each goal: how would you know it is met? Write a measure only when the person gives one.
4. Which one result matters most, if only one could be reached?
5. Who are the stakeholders: the people who use the product, pay for it, maintain it, or can stop it? For each: what do they need from the project, and how much say do they have?
6. Where do two stakeholders want different things?
7. What will the project deliberately not do?

## `docs/charter/principles.md`: how the project decides

1. Which rules hold across changes, whatever the feature? Ask for the ones the person has already had to repeat.
2. Where two good things pull apart, which one wins here? Ask for the pairs that have come up, such as speed against completeness, or a simple tool against a flexible one.
3. When two sources disagree, such as a document and the code, or an older decision and a newer request, which one states what is wanted?
4. What must an agent never decide alone, whatever else is delegated?
5. Which earlier decisions does the person expect to be asked about again? Record each as a decision record, with its scope.

## `docs/charter/sources.md`: where live information comes from

1. Which facts about the present does work on this project need: what is deployed, who uses it, what it costs, what failed?
2. For each: where is it read, who may read it, and may an agent read it?
3. Which facts exist nowhere that can be read, so that a person must be asked? Whom?

## `docs/charter/market.md`: go-to-market

Only for a project that offers the product to people outside its team.

1. Who is the first group of customers the project wants to win, and why that group first?
2. What marks a customer of that group: who they are, the job they need done, what they use today, and what shows that they are a fit?
3. Against what will they compare the product, and what does it do for them that the alternative does not?
4. What is the message for each audience, and what proves it?
5. Through which channels does the product reach them, and which channel comes first?
6. How is the product priced, and for whom is each price meant?
7. How will the project know that the offer works, and by when?
8. What could make the offer fail, and which group comes after the first one?

## Attribution

The question lists for `docs/charter/purpose.md` and `docs/charter/market.md` adapt section lists from `phuryn/pm-skills` at commit `9af7bfd` (https://github.com/phuryn/pm-skills): the product strategy canvas, the OKR and stakeholder map templates, and the go-to-market plan. The wording here is new. That repository is under the MIT License:

```text
MIT License

Copyright (c) 2026 Pawel Huryn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
