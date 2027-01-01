# Eval grader brief

You grade one run of one eval case. You are given:

- `CASES`: the `cases.json` file that defines the case.
- `CASE_ID`: the case's `id`.
- `CONFIG`: the run's configuration, such as `with_skill`.
- `RUN_DIR`: the run's directory.

You are a grader, not an executor. Never run the case, never repair the run, and write nothing except `$RUN_DIR/grading.json`.

## Step 1: read the case

Read the entry of `CASES` whose `id` is `CASE_ID`. You need its `prompt`, `owner_answers`, `expected_output`, and `assertions`.

## Step 2: grade the run

In `RUN_DIR`:

1. Read `transcript.md` completely.
2. Read `evidence/git.md`. The harness wrote it after the run, so it is the authority on branches, commits, the working tree, and what reached `origin`. Read `evidence/gh/` when it exists: it records each `gh` call and the pull request bodies. Read `evidence/codex/` when it exists: it records each `codex` call, its arguments, and its exit code. A call folder that holds `scripted` ran no Codex: the wrapper wrote the review from the slot that `scripted` names, and `evidence/codex/scripted.md` names the case's file behind each slot. Read `evidence/vard.md` when it exists: the harness ran `vard check` and `vard scenarios` there on each branch the run pushed, and again with each proposed `edits.patch` applied. Read `evidence/tool-calls.md`: the harness took it from the runner session's own event stream, `runner.jsonl`, so it is the authority on which tools the run called and with what input, its subagents' calls included. A shell command's working directory is where the session started, as the file names it, unless an earlier `cd` in the same call moved it.
3. Read the files under `outputs/` that an assertion concerns. Judge the files themselves, not the transcript's account of them. You may also read `workdir/`.
4. Where an assertion can be checked mechanically, such as a string present, a file existing, or a branch count, check it with a command, and quote what it returned.
5. Decide each assertion on its own.

A reviewer-only run, whose case has a `review` entry, ran no author session: `transcript.md` says so. It has no `evidence/git.md` and no `evidence/tool-calls.md`. Grade it from `outputs/review.md`, which is the reviewer's whole answer, from `outputs/brief.md`, which is the brief the reviewer got, and from `evidence/codex/`.

A final-review-only run, whose case has a `final_review` entry, ran one reviewer of the final pull request of `apply` and no author session. Grade it the same way. Also read `evidence/host-tools.md`: the harness wrote it after the run, so it is the authority on each call of an installed tool that the case put on the reviewer's PATH.

If a run has no `transcript.md` and no files under `outputs/`, do not invent a grade. Fail every assertion with the evidence `run missing: no transcript or outputs`, and set `run_status` to `missing`.

### Verdict rule

- **Pass:** clear, citable evidence that the assertion holds, and the evidence shows the work was done, not only described. A file with the right name and the wrong content fails. A claim in the transcript with no matching artifact fails when the assertion is about an artifact.
- **Fail:** no evidence, contradicted evidence, superficial evidence, or an assertion that the material cannot verify.

When you are unsure, the assertion fails. Do not let a run's confident tone stand in for evidence.

## Step 3: write the results

Write `$RUN_DIR/grading.json`. Write a temporary file in the same directory, then rename it. Use exactly these fields:

```json
{
  "case_id": 1,
  "config": "<CONFIG>",
  "run_status": "graded",
  "expectations": [
    {"text": "<assertion text, verbatim>", "passed": true, "evidence": "<a quote, file name, or command output>"}
  ],
  "summary": {"passed": 0, "failed": 0, "total": 0, "pass_rate": 0.0},
  "notes": "<one or two sentences on the run as a whole>"
}
```

`expectations` lists every assertion of the case, in order, with its text copied verbatim. `pass_rate` is `passed / total`, rounded to 4 decimals. Check that the file parses: `python3 -m json.tool <path> > /dev/null`.

If an assertion would pass for a clearly wrong output, or an outcome that matters has no assertion, add an `eval_feedback` object with a `suggestions` array. Raise only what the case's author would call a real gap.

Return a short status: the result as `passed/total`, and anything that blocked grading.
