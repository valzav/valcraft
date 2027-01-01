"""Tests of the two programs of the skill `audit`, under plugins/valcraft/skills/audit/scripts/.

Each test builds a project in a temporary folder and runs a script as the skill
does. A stand-in for `vard` answers `vard graph` and `vard cases` from files, so
the tests need no Vard checkout.

Run: python3 -m unittest discover tests
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/valcraft/skills/audit/scripts"

VARD = """#!/bin/sh
# Stand-in for vard: answers `vard graph|cases` from $ANSWERS/<command>.json.
[ -f "$ANSWERS/$1.json" ] || { echo "specs/ui.vard:3: this file does not check" >&2; exit 2; }
cat "$ANSWERS/$1.json"
"""

ACTIONS = "specs/actions.vard"
GRAPH = {
    "nodes": [
        {
            "id": ACTIONS,
            "label": "actions.vard",
            "source_file": ACTIONS,
            "source_location": "L1",
        },
        {
            "id": f"{ACTIONS}#event.add_item",
            "label": "add_item",
            "source_file": ACTIONS,
            "source_location": "L10",
        },
        {
            "id": f"{ACTIONS}#event.remove_item",
            "label": "remove_item",
            "source_file": ACTIONS,
            "source_location": "L20",
        },
        {
            "id": "specs/data.vard#state.items",
            "label": "items",
            "source_file": "specs/data.vard",
            "source_location": "L5",
        },
        {
            "id": "specs/data.vard#state.log",
            "label": "log",
            "source_file": "specs/data.vard",
            "source_location": "L7",
        },
        {
            "id": "specs/s.vard#scenario.Adding an item",
            "label": "Adding an item",
            "source_file": "specs/s.vard",
            "source_location": "L3",
        },
        {
            "id": "specs/kit.vard#element.form",
            "label": "form",
            "source_file": "specs/kit.vard",
            "source_location": "L2",
        },
        {
            "id": "specs/ui.vard#element.form.AddForm",
            "label": "AddForm",
            "source_file": "specs/ui.vard",
            "source_location": "L4",
        },
    ],
    "edges": [
        {
            "source": "specs/s.vard#scenario.Adding an item",
            "target": f"{ACTIONS}#event.add_item",
            "relation": "tests",
        },
        {
            "source": "specs/ui.vard#element.form.AddForm",
            "target": f"{ACTIONS}#event.add_item",
            "relation": "sends",
        },
        {
            "source": "specs/ui.vard#element.form.AddForm",
            "target": f"{ACTIONS}#event.remove_item",
            "relation": "sends",
        },
        {
            "source": f"{ACTIONS}#event.add_item",
            "target": "specs/data.vard#state.items",
            "relation": "writes",
        },
        {
            "source": f"{ACTIONS}#event.remove_item",
            "target": "specs/data.vard#state.items",
            "relation": "writes",
        },
    ],
}
CASES = {
    "elements": [
        {
            "id": 1,
            "kind": "Kit.form",
            "name": "AddForm",
            "file": "specs/ui.vard",
            "line": 4,
        },
        {
            "id": 2,
            "kind": "Kit.button",
            "file": "specs/ui.vard",
            "line": 9,
            "inside": 1,
        },
    ],
    "cases": [
        {"path": [{"element": 1}], "sends": {"event": "add_item"}},
        {"path": [{"element": 1}], "sends": {"event": "add_item"}},
    ],
    "uncovered": [
        {
            "element": 2,
            "slot": "sends",
            "event": "remove_item",
            "file": "specs/ui.vard",
            "line": 9,
            "reason": "No scenario states an attempt of the event.",
        }
    ],
}
PROJECT = '[project]\nnotation = 11\nroots = ["specs/app.vard"]\nfiles = ["specs/**/*.vard"]\n'


class Project:
    """A git repository in a temporary folder, with a stand-in for vard on PATH."""

    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.root = self.tmp / "project"
        self.answers = self.tmp / "answers"
        self.answers.mkdir()
        (self.tmp / "bin").mkdir()
        self.vard = self.tmp / "bin" / "vard"
        self.vard.write_text(VARD)
        self.vard.chmod(0o755)
        self.env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "PATH": f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "ANSWERS": str(self.answers),
        }
        subprocess.run(
            ["git", "init", "-q", "-b", "main", str(self.root)],
            check=True,
            env=self.env,
        )

    def write(self, files):
        for path, text in files.items():
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)

    def commit(self, files):
        self.write(files)
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True, env=self.env)
        subprocess.run(
            ["git", "commit", "-q", "-m", "Change"],
            cwd=self.root,
            check=True,
            env=self.env,
        )

    def answer(self, graph=GRAPH, cases=CASES):
        for name, value in (("graph", graph), ("cases", cases)):
            if value is not None:
                (self.answers / f"{name}.json").write_text(json.dumps(value))

    def run(self, script, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / script), *args],
            cwd=cwd or self.root,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Project(tmp.name)


class TextInventory(Case):
    def rows(self):
        done = self.project.run("text-inventory.py", "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_each_file_of_text_gets_its_group_and_its_size(self):
        self.project.commit(
            {
                "AGENTS.md": "- One rule.\n",
                "skills/build/SKILL.md": "# Build\n",
                "skills/build/references/brief.md": "A brief.\n",
                ".cursor/rules/style.mdc": "Use tabs.\n",
                "docs/architecture.md": "The parts.\n",
                "README.md": "# Project\n",
                "src/app.py": "print('no text for a reader')\n",
            }
        )
        found = {row["path"]: row for row in self.rows()["files"]}
        self.assertEqual(
            {path: row["group"] for path, row in found.items()},
            {
                "AGENTS.md": "instructions",
                "skills/build/SKILL.md": "skills",
                "skills/build/references/brief.md": "skills",
                ".cursor/rules/style.mdc": "rules",
                "docs/architecture.md": "documents",
                "README.md": "documents",
            },
        )
        self.assertEqual(found["AGENTS.md"]["bytes"], len("- One rule.\n"))
        self.assertEqual(found["AGENTS.md"]["lines"], 1)

    def test_a_vard_file_counts_only_its_prose_lines(self):
        prose = ["    > Keep the items sorted.\n", "> Use no database.\n"]
        self.project.commit(
            {
                "specs/app.vard": "describe App\n"
                + prose[0]
                + "state items: set[Item]\n"
                + prose[1],
                "specs/data.vard": "entity Item:\n    id: text identity\n",
            }
        )
        files = self.rows()["files"]
        self.assertEqual(
            files,
            [
                {
                    "group": "specification prose",
                    "path": "specs/app.vard",
                    "bytes": sum(len(line) for line in prose),
                    "lines": 2,
                }
            ],
        )

    def test_a_link_is_listed_without_a_size(self):
        self.project.write({"AGENTS.md": "- One rule.\n"})
        (self.project.root / "CLAUDE.md").symlink_to("AGENTS.md")
        self.project.commit({})
        found = {row["path"]: row for row in self.rows()["files"]}
        self.assertEqual(
            found["CLAUDE.md"],
            {"group": "instructions", "path": "CLAUDE.md", "link": "AGENTS.md"},
        )
        text = self.project.run("text-inventory.py").stdout
        self.assertIn("CLAUDE.md -> AGENTS.md", text)
        self.assertIn("total: 2 files, 12 bytes", text)

    def test_a_tracked_link_that_is_deleted_is_skipped(self):
        self.project.write({"AGENTS.md": "- One rule.\n"})
        (self.project.root / "CLAUDE.md").symlink_to("AGENTS.md")
        self.project.commit({})
        (self.project.root / "CLAUDE.md").unlink()
        self.assertEqual([row["path"] for row in self.rows()["files"]], ["AGENTS.md"])

    def test_the_owners_documents_have_a_group_and_the_changes_are_left_out(self):
        self.project.commit(
            {
                "AGENTS.md": "- One rule.\n",
                "docs/charter/authority.md": "Status: stable\n",
                "docs/product/brief.md": "The brief.\n",
                "docs/guide.md": "How to work.\n",
                "changes/archive/2026-01-01-x/summary.md": "Done.\n",
                "changes/x/specs/new.vard": "describe X\n    > A rule.\n",
            }
        )
        result = self.rows()
        self.assertEqual(
            [(row["group"], row["path"]) for row in result["files"]],
            [
                ("instructions", "AGENTS.md"),
                ("owner's documents", "docs/charter/authority.md"),
                ("owner's documents", "docs/product/brief.md"),
                ("documents", "docs/guide.md"),
                ("specification prose", "changes/x/specs/new.vard"),
            ],
        )
        self.assertEqual(
            [row["path"] for row in result["left_out"]],
            ["changes/archive/2026-01-01-x/summary.md"],
        )
        text = self.project.run("text-inventory.py").stdout
        self.assertIn("owner's documents: 2 files", text)
        self.assertIn("left out: 1 files", text)
        self.assertIn("1 under changes/", text)

    def test_a_file_in_an_owners_folder_is_an_owners_document_whatever_its_name(self):
        self.project.commit(
            {
                "docs/charter/AGENTS.md": "Use English in charter documents.\n",
                "docs/product/skills/plan/SKILL.md": "# Plan\n",
                "docs/product/.cursor/rules/style.mdc": "Use tabs.\n",
                "docs/product/specs/draft.vard": "describe Draft\n    > A rule.\n",
            }
        )
        self.assertEqual(
            {row["path"]: row["group"] for row in self.rows()["files"]},
            {
                "docs/charter/AGENTS.md": "owner's documents",
                "docs/product/skills/plan/SKILL.md": "owner's documents",
                "docs/product/.cursor/rules/style.mdc": "owner's documents",
                "docs/product/specs/draft.vard": "specification prose",
            },
        )

    def test_a_file_that_git_does_not_track_is_not_listed(self):
        self.project.commit({"AGENTS.md": "- One rule.\n"})
        self.project.write({"NOTES.md": "Mine.\n"})
        self.assertEqual([row["path"] for row in self.rows()["files"]], ["AGENTS.md"])

    def test_it_runs_from_a_folder_below_the_root(self):
        self.project.commit({"AGENTS.md": "- One rule.\n", "src/app.py": ""})
        done = self.project.run("text-inventory.py", cwd=self.project.root / "src")
        self.assertIn("AGENTS.md", done.stdout)


@unittest.skipUnless(sys.version_info >= (3, 11), "vard-use.py needs tomllib")
class VardUse(Case):
    def test_without_vard_toml_it_stops(self):
        self.project.commit({"README.md": "# Project\n"})
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 2)
        self.assertIn("no vard.toml", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_without_a_project_table_it_stops(self):
        self.project.commit({"vard.toml": '[sources]\nui = "../ui"\n'})
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 2)
        self.assertIn("no [project] table", done.stderr)

    def test_without_vard_it_stops(self):
        self.project.commit({"vard.toml": PROJECT})
        self.project.vard.unlink()
        self.project.env["PATH"] = os.pathsep.join(
            folder
            for folder in self.project.env["PATH"].split(os.pathsep)
            if not (Path(folder) / "vard").exists()
        )
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 2)
        self.assertIn("no vard on PATH", done.stderr)

    def test_without_a_graph_it_prints_no_table(self):
        self.project.commit({"vard.toml": PROJECT})
        self.project.answer(graph=None)
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 2)
        self.assertIn("specs/ui.vard:3: this file does not check", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_project_that_uses_only_the_checks_of_the_specification(self):
        self.project.commit(
            {
                "vard.toml": PROJECT,
                "package.json": '{"scripts": {"check": "vard check"}}\n',
            }
        )
        self.project.answer()
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("[drive]    absent", done.stdout)
        self.assertIn("[plugins]  absent", done.stdout)
        self.assertRegex(
            done.stdout, r"add_item\s+specs/actions.vard:10\s+1\s+1\s+2\s+0\n"
        )
        self.assertRegex(
            done.stdout, r"remove_item\s+specs/actions.vard:20\s+0\s+1\s+0\s+1\n"
        )
        self.assertRegex(done.stdout, r"items\s+specs/data.vard:5\s+2\n")
        self.assertNotIn("in the state map", done.stdout)
        self.assertIn(
            "specs/ui.vard:9: remove_item: No scenario states an attempt of the event.",
            done.stdout,
        )
        self.assertRegex(done.stdout, r"check\s+package.json \(1\)\n")
        self.assertRegex(done.stdout, r"drive\s+none\n")

    def test_a_term_of_a_description_is_no_element_of_the_interface(self):
        self.project.commit({"vard.toml": PROJECT})
        self.project.answer()
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Declared elements: 1. Journeys: 0.", done.stdout)

    def test_a_vard_toml_that_does_not_parse_stops_it_with_one_line(self):
        for text in ("[project\n", "project = 3\n"):
            self.project.commit({"vard.toml": text})
            done = self.project.run("vard-use.py")
            self.assertEqual(done.returncode, 2, text)
            self.assertIn("vard.toml", done.stderr)
            self.assertNotIn("Traceback", done.stderr)
            self.assertEqual(done.stdout, "")

    def test_drive_plugins_and_the_state_map(self):
        self.project.commit(
            {
                "vard.toml": PROJECT
                + '[drive]\nmap = "maps/state.toml"\nload = ["x"]\nsend = ["x"]\n'
                + '[[drive.failing]]\nfile = "specs/s.vard"\nscenario = "Adding an item"\n'
                + "line = 'refused item_missing'\nreason = \"ROAD-06\"\n"
                + '[plugins.tables]\nmodel = "specs/data.vard"\nout = "schema.sql"\n[plugins.webui]\n',
                "maps/state.toml": '[states.items]\nquery = "select id from items"\n',
                "vard.generated.json": '{"tables": ["schema.sql"]}\n',
                "Makefile": "final:\n\tvard drive && vard drive --cases\n",
                "changes/archive/2026-01-01-x/reports/T1.md": "Ran `vard verify`.\n",
            }
        )
        self.project.answer()
        done = self.project.run("vard-use.py", "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        facts = json.loads(done.stdout)
        self.assertEqual(facts["drive"]["keys"], ["map", "load", "send"])
        self.assertEqual(facts["drive"]["failing"][0]["reason"], "ROAD-06")
        self.assertEqual(facts["plugins"], {"tables": 1, "webui": 0})
        self.assertEqual(
            {row["state"]: row["in_state_map"] for row in facts["states"]},
            {"items": True, "log": False},
        )
        self.assertEqual(facts["named"]["drive"], {"Makefile": 1})
        self.assertEqual(facts["named"]["verify"], {})
        text = self.project.run("vard-use.py").stdout
        self.assertIn("[drive]    map, load, send; absent: perform", text)
        self.assertIn(
            "specs/s.vard: Adding an item: refused item_missing (ROAD-06)", text
        )
        self.assertIn(
            "[plugins]  tables (1 generated files), webui (0 generated files)", text
        )
        self.assertRegex(text, r"log\s+specs/data.vard:7\s+0\s+no\n")

    def test_a_case_counts_for_the_event_that_its_element_sends(self):
        """Two files may each declare an event of one name."""
        other = "specs/other.vard#event.add_item"
        graph = {
            "nodes": GRAPH["nodes"]
            + [
                {
                    "id": other,
                    "label": "add_item",
                    "source_file": "specs/other.vard",
                    "source_location": "L3",
                }
            ],
            "edges": GRAPH["edges"],
        }
        self.project.commit({"vard.toml": PROJECT})
        self.project.answer(graph=graph)
        facts = json.loads(self.project.run("vard-use.py", "--json").stdout)
        found = {
            row["place"]: (row["cases"], row["uncovered"]) for row in facts["events"]
        }
        self.assertEqual(
            found,
            {
                "specs/actions.vard:10": (2, 0),
                "specs/actions.vard:20": (0, 1),
                "specs/other.vard:3": (0, 0),
            },
        )
        self.assertEqual(facts["unplaced"], {"cases": 0, "uncovered": 0})

    def test_a_case_that_the_graph_ties_to_no_event_is_counted_apart(self):
        cases = {
            **CASES,
            "cases": [{"path": [{"element": 7}], "sends": {"event": "add_item"}}],
        }
        self.project.commit({"vard.toml": PROJECT})
        self.project.answer(cases=cases)
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(
            done.stdout, r"add_item\s+specs/actions.vard:10\s+1\s+1\s+0\s+0\n"
        )
        self.assertIn("1 cases of the plan are in no row", done.stdout)

    def test_a_file_above_a_nested_project_that_names_a_command_is_found(self):
        self.project.commit(
            {
                "app/vard.toml": PROJECT,
                "Makefile": "check:\n\tcd app && vard check && vard scenarios\n",
                "app/changes/x/reports/T1.md": "Ran `vard verify`.\n",
                "changes/notes.md": "Run `vard drive` later.\n",
            }
        )
        self.project.answer()
        done = self.project.run("vard-use.py", "--json", cwd=self.project.root / "app")
        self.assertEqual(done.returncode, 0, done.stderr)
        facts = json.loads(done.stdout)
        self.assertEqual(facts["named"]["check"], {"Makefile": 1})
        self.assertEqual(facts["named"]["scenarios"], {"Makefile": 1})
        self.assertEqual(facts["named"]["verify"], {})
        self.assertEqual(facts["named"]["drive"], {"changes/notes.md": 1})
        self.assertEqual(facts["not_read"], "app/changes/")

    def test_without_a_plan_of_cases_it_says_so_and_counts_none(self):
        self.project.commit({"vard.toml": PROJECT})
        self.project.answer(cases=None)
        done = self.project.run("vard-use.py")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("`vard cases` gave no plan, so no case is counted", done.stdout)
        self.assertIn("this file does not check", done.stdout)
        self.assertNotIn("uncovered", done.stdout)

    def test_it_finds_vard_toml_from_a_folder_below_it(self):
        self.project.commit({"vard.toml": PROJECT, "specs/app.vard": "describe App\n"})
        self.project.answer()
        done = self.project.run("vard-use.py", cwd=self.project.root / "specs")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Vard use of project", done.stdout)


if __name__ == "__main__":
    unittest.main()
