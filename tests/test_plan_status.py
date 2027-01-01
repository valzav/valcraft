"""Tests of plugins/valcraft/skills/status/scripts/plan-status.py.

Each test builds a project in a temporary folder, with a bare origin and a
stand-in for `gh`, runs the script as a person would, and reads its output.

Run: python3 -m unittest discover tests
"""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "plugins/valcraft/skills/status/scripts/plan-status.py"
)
# Whole plan files of invented products.
PLANS = Path(__file__).resolve().parent / "plans"

GH = """#!/bin/sh
# Stand-in for gh: answers `gh pr list --head <branch>` from $FORGE, or fails when $FORGE is unset.
[ -n "${FORGE:-}" ] || { echo "gh: no network" >&2; exit 1; }
exec python3 - "$@" <<'PY'
import json, os, sys
args = sys.argv[1:]
head = args[args.index("--head") + 1]
rows = [pr for pr in json.load(open(os.environ["FORGE"])) if pr["head"] == head]
print(json.dumps([{"number": pr["number"], "url": f"https://forge.invalid/pull/{pr['number']}", "state": pr["state"], "baseRefName": pr.get("base", "main")} for pr in rows]))
PY
"""

HEADER = """# pantry: plan of phase {phase}

Status: draft. An item is accepted only when it carries the owner's mark. Updated: 2026-11-29.
"""

OK = "(decided by the owner, 2026-11-29)"

CHANGE = """# Change

## Questions for the owner

{questions}

## Tasks

### T1: the first part

Text.

### T2: the second part

Text.

## Review

{review}
"""


class Project:
    """A checkout with a bare origin, in a temporary folder."""

    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.root = self.tmp / "project"
        self.env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "PATH": f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}",
        }
        self.env.pop("FORGE", None)
        (self.tmp / "bin").mkdir()
        gh = self.tmp / "bin" / "gh"
        gh.write_text(GH)
        gh.chmod(0o755)
        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(self.tmp / "origin.git")],
            check=True,
            env=self.env,
        )
        subprocess.run(
            ["git", "init", "-q", "-b", "main", str(self.root)],
            check=True,
            env=self.env,
        )
        self.git("remote", "add", "origin", str(self.tmp / "origin.git"))

    def git(self, *args):
        done = subprocess.run(
            ["git", *args],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout

    def commit(self, files, message="Change"):
        for path, text in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def plan(self, body, phase=1):
        text = HEADER.format(phase=phase) + "\n" + textwrap.dedent(body)
        self.commit({f"docs/product/phase-{phase}/plan.md": text})
        self.git("push", "-q", "origin", "main")

    def branch(self, name, files, push=True):
        self.git("switch", "-q", "-c", f"feat/{name}", "main")
        self.commit(files)
        if push:
            self.git("push", "-q", "origin", f"feat/{name}")
        self.git("switch", "-q", "main")

    def forge(self, pull_requests):
        path = self.tmp / "forge.json"
        path.write_text(json.dumps(pull_requests))
        self.env["FORGE"] = str(path)

    def status(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )

    def rows(self):
        """The table as {ID: [status, now, work, depends on, item]}, with the output."""
        done = self.status()
        assert done.returncode == 0, done.stderr
        lines = done.stdout.splitlines()
        rule = next(i for i, line in enumerate(lines) if line.startswith("---"))
        spans, at = [], 0
        for dashes in lines[rule].split("  "):
            spans.append((at, at + len(dashes)))
            at += len(dashes) + 2
        table = {}
        for line in lines[rule + 1 :]:
            if not line.strip():
                break
            cells = [line[a:b].strip() for a, b in spans[:-1]] + [
                line[spans[-1][0] :].strip()
            ]
            table[cells[0]] = cells[1:]
        return table, done.stdout


class PlanStatus(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Project(folder.name)

    def test_each_status(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** Built on another branch. More text. {OK} Built: https://forge.invalid/pull/3.

            **PH-1-02.** Merged on the forge only. Builds: F1, F2. {OK}

            **PH-1-03.** A draft, which nobody builds from. Builds: F3.

            **PH-1-04.** Proposed with two questions. {OK}

            **PH-1-05.** Approved, with one task of two done. {OK}

            **PH-1-06.** Stopped by `apply`. {OK}

            **PH-1-07.** Has an open pull request. {OK}

            **PH-1-08.** Direct work in progress. {OK} Route: direct work for `apply`: a refactor.

            **PH-1-09.** Still being proposed. {OK}

            **PH-1-10.** Waits for two items. Depends on: PH-1-02, PH-1-09, PH-1-07. {OK}

            **PH-1-11.** Not started, with nothing to wait for. Depends on: PH-1-01. {OK}

            **PH-1-12.** Archived by `apply`, before its pull request. {OK}

            **PH-1-13.** A draft whose branch exists.

            ## Hypotheses to check

            - **PH-1-99.** is no item here.
            """
        )
        proposed = CHANGE.format(
            questions="1. First? Default: yes.\n2. Second? Default: no.",
            review="Round 1: not blocked.",
        )
        no_questions = CHANGE.format(questions="None.", review="Round 1: not blocked.")
        project.branch("ph-1-04", {"changes/ph-1-04/change.md": proposed})
        project.branch(
            "ph-1-05",
            {
                "changes/ph-1-05/change.md": no_questions,
                "changes/ph-1-05/approval.md": "Approved.\n",
                "changes/ph-1-05/reports/T1.md": "Done.\n",
            },
        )
        project.branch(
            "ph-1-06",
            {
                "changes/ph-1-06/change.md": no_questions,
                "changes/ph-1-06/approval.md": "Approved.\n",
                "changes/ph-1-06/stop.md": "stop 2026-11-01: an old stop.\nresume 2026-11-02: nothing new\nstop 2026-11-03: the final run failed. It failed twice.\n",
            },
        )
        project.branch(
            "ph-1-07",
            {
                "changes/archive/2026-11-04-ph-1-07/change.md": no_questions,
                "changes/archive/2026-11-04-ph-1-07/approval.md": "Approved.\n",
            },
        )
        project.branch("ph-1-08", {"pantry/dates.py": "pass\n"})
        project.branch(
            "ph-1-09",
            {"changes/ph-1-09/change.md": CHANGE.format(questions="None.", review="")},
        )
        project.branch(
            "ph-1-12",
            {
                "changes/archive/2026-11-05-ph-1-12/change.md": no_questions,
                "changes/archive/2026-11-05-ph-1-12/approval.md": "Approved.\n",
            },
        )
        project.branch("ph-1-13", {"changes/ph-1-13/change.md": proposed})
        project.forge(
            [
                {"number": 4, "head": "feat/ph-1-02", "state": "CLOSED"},
                {"number": 5, "head": "feat/ph-1-02", "state": "MERGED"},
                {"number": 6, "head": "feat/ph-1-07", "state": "OPEN"},
            ]
        )
        table, output = project.rows()
        self.assertEqual(
            {item: cells[:4] for item, cells in table.items()},
            {
                "PH-1-01": ["done", "", "#3 merged", ""],
                "PH-1-02": ["done", "", "#4 closed, #5 merged", ""],
                "PH-1-03": ["draft", "not accepted", "", ""],
                "PH-1-04": [
                    "planning",
                    "proposed, 2 questions, waits for approval",
                    "",
                    "",
                ],
                "PH-1-05": ["work", "apply, 1 of 2 tasks reported", "", ""],
                "PH-1-06": [
                    "stopped",
                    "stop 2026-11-03: the final run failed.",
                    "",
                    "",
                ],
                "PH-1-07": ["work", "PR #6 open, waits for merge", "#6 open", ""],
                "PH-1-08": ["work", "apply, direct work", "", ""],
                "PH-1-09": ["planning", "propose not finished", "", ""],
                "PH-1-10": [
                    "not started",
                    "waits for PH-1-09, PH-1-07",
                    "",
                    "PH-1-02, PH-1-09, PH-1-07",
                ],
                "PH-1-11": ["not started", "", "", "PH-1-01"],
                "PH-1-12": ["work", "apply, summary written", "", ""],
                "PH-1-13": ["draft", "not accepted", "", ""],
            },
        )
        self.assertEqual(table["PH-1-01"][4], "Built on another branch.")
        self.assertEqual(table["PH-1-08"][4], "Direct work in progress.")
        self.assertIn(
            "13 items: 2 done, 4 work, 1 stopped, 2 planning, 2 not started, 2 draft",
            output,
        )
        self.assertIn("Plan: docs/product/phase-1/plan.md on origin/main at", output)
        self.assertNotIn("Note:", output)

    def test_what_stands_before_the_mark_is_no_route_and_no_built_sentence(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** A draft that names a route. Route: direct work for `apply`. Built: https://forge.invalid/pull/3.

            **PH-1-02.** The sentences stand before the mark. Route: direct work for `apply`. Built: https://forge.invalid/pull/4. {OK}
            """
        )
        project.branch("ph-1-02", {"pantry/dates.py": "pass\n"})
        project.forge([])
        table, _ = project.rows()
        self.assertEqual(table["PH-1-01"][:2], ["draft", "not accepted"])
        self.assertEqual(table["PH-1-02"][:2], ["planning", "propose not finished"])

    def test_a_draft_with_a_merged_pull_request_stays_a_draft(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** A draft whose pull request is merged.

            **PH-1-02.** Depends on the draft. Depends on: PH-1-01. {OK}
            """
        )
        project.forge([{"number": 7, "head": "feat/ph-1-01", "state": "MERGED"}])
        table, output = project.rows()
        self.assertEqual(table["PH-1-01"][:3], ["draft", "not accepted", "#7 merged"])
        # The merged pull request still counts for the item that depends on it.
        self.assertEqual(table["PH-1-02"][:2], ["not started", ""])
        self.assertIn("2 items: 1 not started, 1 draft", output)
        result = json.loads(project.status("--json").stdout)
        self.assertIsNone(result["items"][0]["done_by"])
        self.assertEqual(result["counts"]["done"], 0)

    def test_a_merge_into_another_branch_is_not_built(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** Merged into an integration branch. {OK}

            **PH-1-02.** Merged into main by a pull request that Foreman did not open. {OK}

            **PH-1-03.** Waits for the first. Depends on: PH-1-01. {OK}
            """
        )
        project.forge(
            [
                {
                    "number": 7,
                    "head": "feat/ph-1-01",
                    "state": "MERGED",
                    "base": "next",
                },
                {
                    "number": 8,
                    "head": "feat/ph-1-02",
                    "state": "MERGED",
                    "base": "main",
                },
            ]
        )
        table, _ = project.rows()
        self.assertEqual(table["PH-1-01"][:3], ["not started", "", "#7 merged"])
        self.assertEqual(table["PH-1-02"][:3], ["done", "", "#8 merged"])
        self.assertEqual(table["PH-1-03"][:2], ["not started", "waits for PH-1-01"])

    def test_the_plan_of_the_newest_phase_is_read(self):
        project = self.project
        files = {
            f"docs/product/phase-{n}/plan.md": (
                PLANS / "two-phases" / f"phase-{n}" / "plan.md"
            ).read_text()
            for n in (1, 2)
        }
        # A phase folder without a plan does not move the queue.
        files["docs/product/phase-3/prd.md"] = "# Requirements of phase 3\n"
        project.commit(files)
        project.git("push", "-q", "origin", "main")
        project.forge([])
        table, output = project.rows()
        self.assertIn("Plan: docs/product/phase-2/plan.md on origin/main at", output)
        self.assertEqual(
            list(table),
            ["PH-2-01", "PH-2-02", "PH-2-03", "PH-2-04", "PH-2-05", "PH-2-06"],
        )
        self.assertEqual({cells[0] for cells in table.values()}, {"draft"})
        self.assertNotIn("Note:", output)

    def test_phase_ten_comes_after_phase_nine(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-9-01.** Ninth. {OK}\n", phase=9)
        project.plan(f"## Items\n\n**PH-10-01.** Tenth. {OK}\n", phase=10)
        project.forge([])
        table, output = project.rows()
        self.assertIn("docs/product/phase-10/plan.md", output)
        self.assertEqual(list(table), ["PH-10-01"])

    def test_a_whole_plan_of_an_invented_product(self):
        project = self.project
        project.commit(
            {
                "docs/product/phase-1/plan.md": (
                    PLANS / "route" / "phase-1" / "plan.md"
                ).read_text()
            }
        )
        project.git("push", "-q", "origin", "main")
        project.branch("ph-1-03", {"installer/sign.sh": "true\n"})
        project.forge([{"number": 2, "head": "feat/ph-1-01", "state": "MERGED"}])
        table, output = project.rows()
        self.assertEqual(list(table), [f"PH-1-{n:02d}" for n in range(1, 14)])
        self.assertEqual(table["PH-1-01"][:2], ["done", ""])
        self.assertEqual(table["PH-1-02"][:2], ["not started", ""])
        # The route stands after the mark, so the item is direct work.
        self.assertEqual(table["PH-1-03"][:2], ["work", "apply, direct work"])
        self.assertEqual(table["PH-1-12"][:4], ["draft", "not accepted", "", "PH-1-10"])
        self.assertIn("13 items: 1 done, 1 work, 1 not started, 10 draft", output)
        self.assertNotIn("Note:", output)

    def test_local_branch_ahead_of_origin_gives_the_task_count(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        change = CHANGE.format(questions="None.", review="Round 1: not blocked.")
        project.branch(
            "ph-1-01",
            {
                "changes/ph-1-01/change.md": change,
                "changes/ph-1-01/approval.md": "Approved.\n",
            },
        )
        project.git("switch", "-q", "feat/ph-1-01")
        project.commit(
            {
                "changes/ph-1-01/reports/T1.md": "Done.\n",
                "changes/ph-1-01/reports/T2.md": "Done.\n",
            }
        )
        project.git("switch", "-q", "main")
        project.forge([])
        table, _ = project.rows()
        self.assertEqual(table["PH-1-01"][:2], ["work", "apply, 2 of 2 tasks reported"])

    def test_origin_ahead_of_a_stale_local_branch_wins(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        change = CHANGE.format(questions="None.", review="Round 1: not blocked.")
        project.branch("ph-1-01", {"changes/ph-1-01/change.md": change})
        project.git("switch", "-q", "feat/ph-1-01")
        project.commit({"changes/ph-1-01/approval.md": "Approved.\n"})
        project.git("push", "-q", "origin", "feat/ph-1-01")
        project.git("reset", "-q", "--hard", "HEAD~1")
        project.git("switch", "-q", "main")
        project.forge([])
        table, _ = project.rows()
        self.assertEqual(table["PH-1-01"][:2], ["work", "apply, 0 of 2 tasks reported"])

    def test_a_task_id_is_the_whole_first_word_of_its_heading(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        change = "# Change\n\n## Tasks\n\n### T1: the first part\n\nText.\n\n### T1.1: the second part\n\nText.\n\n### T-2 the third part\n\nText.\n\n## Review\n\nRound 1: not blocked.\n"
        project.branch(
            "ph-1-01",
            {
                "changes/ph-1-01/change.md": change,
                "changes/ph-1-01/approval.md": "Approved.\n",
                "changes/ph-1-01/reports/T1.md": "Done.\n",
            },
        )
        project.forge([])
        table, _ = project.rows()
        self.assertEqual(table["PH-1-01"][:2], ["work", "apply, 1 of 3 tasks reported"])

    def test_a_folder_below_the_root_gives_the_same_table(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        change = CHANGE.format(questions="None.", review="Round 1: not blocked.")
        project.branch(
            "ph-1-01",
            {
                "changes/ph-1-01/change.md": change,
                "changes/ph-1-01/approval.md": "Approved.\n",
                "changes/ph-1-01/reports/T1.md": "Done.\n",
            },
        )
        project.forge([])
        at_root = project.status().stdout
        self.assertIn("apply, 1 of 2 tasks reported", at_root)
        below = project.root / "docs" / "product"
        done = subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=below,
            env=project.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.stdout, at_root)

    def test_the_place_gives_the_order_and_a_name_that_is_no_item_gives_a_note(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-03.** Third by number, first by place. {OK}

            **PH-1-01.** First by number. Depends on: PH-1-03. {OK}

            **PH-1-02.** Names an item that the plan does not hold. Depends on: PH-1-09. {OK}

            **PH-1-04.** Specification only. {OK} Route: specification only. Code: PH-1-08.

            **PH-2-01.** Carries the number of another phase. {OK}
            """
        )
        project.forge([])
        table, output = project.rows()
        self.assertEqual(
            list(table), ["PH-1-03", "PH-1-01", "PH-1-02", "PH-1-04", "PH-2-01"]
        )
        self.assertEqual(
            table["PH-1-01"][:4], ["not started", "waits for PH-1-03", "", "PH-1-03"]
        )
        notes = [line for line in output.splitlines() if line.startswith("Note:")]
        self.assertEqual(len(notes), 3, output)
        self.assertIn("PH-2-01 stands in the plan of phase 1", notes[0])
        self.assertIn("PH-1-02 depends on PH-1-09, which is not an item", notes[1])
        self.assertIn("PH-1-04 names PH-1-08 after `Code:`", notes[2])

    def test_json_gives_the_rows_of_the_table(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** Built elsewhere. {OK} Built: https://forge.invalid/pull/3.

            **PH-1-02.** Merged on the forge only. {OK}

            **PH-1-03.** Proposed. Depends on: PH-1-02. {OK}

            **PH-1-04.** Nothing yet. Depends on: PH-1-03.
            """
        )
        change = CHANGE.format(questions="None.", review="Round 1: not blocked.")
        project.branch("ph-1-03", {"changes/ph-1-03/change.md": change})
        project.forge(
            [
                {"number": 5, "head": "feat/ph-1-02", "state": "MERGED"},
                {"number": 6, "head": "feat/ph-1-03", "state": "CLOSED"},
            ]
        )
        table, _ = project.rows()
        done = project.status("--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        result = json.loads(done.stdout)
        self.assertEqual(result["plan"], "docs/product/phase-1/plan.md")
        self.assertEqual(result["phase"], 1)
        self.assertEqual(result["branch"], "main")
        self.assertEqual(
            result["head"], project.git("rev-parse", "--short", "origin/main").strip()
        )
        self.assertEqual(
            result["counts"],
            {
                "done": 2,
                "work": 0,
                "stopped": 0,
                "planning": 1,
                "not started": 0,
                "draft": 1,
            },
        )
        self.assertEqual(result["notes"], [])
        self.assertEqual(
            result["items"],
            [
                {
                    "id": "PH-1-01",
                    "status": "done",
                    "now": "",
                    "done_by": "sentence",
                    "pull_requests": [
                        {
                            "number": 3,
                            "state": "merged",
                            "url": "https://forge.invalid/pull/3",
                            "base": None,
                        }
                    ],
                    "depends_on": [],
                    "item": "Built elsewhere.",
                },
                {
                    "id": "PH-1-02",
                    "status": "done",
                    "now": "",
                    "done_by": "forge",
                    "pull_requests": [
                        {
                            "number": 5,
                            "state": "merged",
                            "url": "https://forge.invalid/pull/5",
                            "base": "main",
                        }
                    ],
                    "depends_on": [],
                    "item": "Merged on the forge only.",
                },
                {
                    "id": "PH-1-03",
                    "status": "planning",
                    "now": "proposed, waits for approval",
                    "done_by": None,
                    "pull_requests": [
                        {
                            "number": 6,
                            "state": "closed",
                            "url": "https://forge.invalid/pull/6",
                            "base": "main",
                        }
                    ],
                    "depends_on": ["PH-1-02"],
                    "item": "Proposed.",
                },
                {
                    "id": "PH-1-04",
                    "status": "draft",
                    "now": "not accepted",
                    "done_by": None,
                    "pull_requests": [],
                    "depends_on": ["PH-1-03"],
                    "item": "Nothing yet.",
                },
            ],
        )
        # The table and the JSON are two prints of the same rows.
        for record in result["items"]:
            self.assertEqual(table[record["id"]][:2], [record["status"], record["now"]])

    def test_json_says_when_the_forge_did_not_answer(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        result = json.loads(project.status("--json").stdout)
        self.assertIsNone(result["items"][0]["pull_requests"])
        self.assertEqual(len(result["notes"]), 1)
        self.assertIn("The forge did not answer for PH-1-01", result["notes"][0])

    def test_no_items_heading_is_an_error(self):
        project = self.project
        project.plan(f"**PH-1-01.** One item. {OK}\n\n**PH-1-02.** Another.\n")
        done = project.status()
        self.assertEqual(done.returncode, 1)
        self.assertIn("has no `## Items` heading", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_no_plan_is_an_error_that_names_the_file_and_the_form(self):
        project = self.project
        project.commit(
            {
                "README.md": "A project.\n",
                "docs/product/phase-1/prd.md": "# Requirements\n",
            }
        )
        project.git("push", "-q", "origin", "main")
        done = project.status()
        self.assertEqual(done.returncode, 1)
        self.assertIn("holds no docs/product/phase-<n>/plan.md", done.stderr)
        self.assertIn("references/plan-form.md", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_forge_that_does_not_answer(self):
        project = self.project
        project.plan(
            f"""
            ## Items

            **PH-1-01.** Built elsewhere. {OK} Built: https://forge.invalid/pull/3.

            **PH-1-02.** Proposed. {OK}

            **PH-1-03.** Nothing yet. {OK}
            """
        )
        project.branch(
            "ph-1-02",
            {
                "changes/ph-1-02/change.md": CHANGE.format(
                    questions="None.", review="Round 1: not blocked."
                )
            },
        )
        table, output = project.rows()
        self.assertEqual(table["PH-1-01"][:3], ["done", "", "#3 merged"])
        self.assertEqual(
            table["PH-1-02"][:3], ["planning", "proposed, waits for approval", "?"]
        )
        self.assertEqual(table["PH-1-03"][:3], ["not started", "", "?"])
        self.assertIn("Note: The forge did not answer for PH-1-02, PH-1-03", output)

    def test_width_cuts_only_the_item(self):
        project = self.project
        project.plan(
            "## Items\n\n**PH-1-01.** "
            + "A long sentence of the owner " * 6
            + f"ends here. {OK}\n"
        )
        project.forge([])
        done = project.status("--width", "60")
        row = next(
            line for line in done.stdout.splitlines() if line.startswith("PH-1-01")
        )
        self.assertLessEqual(len(row), 60)
        self.assertTrue(row.endswith("…"))

    def test_writes_nothing(self):
        project = self.project
        project.plan(f"## Items\n\n**PH-1-01.** One item. {OK}\n")
        project.branch(
            "ph-1-01",
            {"changes/ph-1-01/change.md": CHANGE.format(questions="None.", review="")},
        )
        # A tag that only origin has: a plain fetch would create it in the checkout.
        project.git("tag", "only-on-origin")
        project.git("push", "-q", "origin", "refs/tags/only-on-origin")
        project.git("tag", "-d", "only-on-origin")
        # A checkout may configure a fetch of tags, and the pruning of tags that origin lacks.
        project.git(
            "config", "--add", "remote.origin.fetch", "+refs/tags/*:refs/tags/*"
        )
        # It may also map origin's branches to refs of its own, which a fetch then writes.
        project.git(
            "config",
            "--add",
            "remote.origin.fetch",
            "+refs/heads/*:refs/tags/from-origin/*",
        )
        project.git(
            "config",
            "--add",
            "remote.origin.fetch",
            "+refs/heads/*:refs/heads/from-origin/*",
        )
        project.git("config", "fetch.prune", "true")
        project.git("config", "fetch.pruneTags", "true")
        project.git("tag", "only-local")
        project.forge([])
        # `git fetch` may set remote-tracking refs, so only the checkout's own refs are compared.
        before = (
            project.git("for-each-ref", "refs/heads", "refs/tags"),
            project.git("status", "--porcelain"),
            sorted(p.name for p in project.root.iterdir()),
        )
        origin = subprocess.run(
            ["git", "for-each-ref"],
            cwd=project.tmp / "origin.git",
            env=project.env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertEqual(project.status().returncode, 0)
        after = (
            project.git("for-each-ref", "refs/heads", "refs/tags"),
            project.git("status", "--porcelain"),
            sorted(p.name for p in project.root.iterdir()),
        )
        self.assertEqual(before, after)
        self.assertEqual(
            origin,
            subprocess.run(
                ["git", "for-each-ref"],
                cwd=project.tmp / "origin.git",
                env=project.env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout,
        )


if __name__ == "__main__":
    unittest.main()
