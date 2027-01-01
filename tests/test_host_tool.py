"""Tests of evals/harness/host-tool, the installed tool that a final-review-only eval run puts on
the reviewer's PATH.

Run: python3 -m unittest discover tests
"""

import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "evals/harness/host-tool"


class HostToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.log = self.tmp / "calls dir" / "calls.log"
        self.log.parent.mkdir()
        self.tool = self.tmp / "vmctl"
        # As final_review() in eval.py writes it: the shebang, and no other comment.
        lines = TEMPLATE.read_text().splitlines(keepends=True)
        body = "".join(line for line in lines[1:] if not line.startswith("#"))
        self.tool.write_text(
            (lines[0] + body).replace("@LOG@", shlex.quote(str(self.log)))
        )
        self.tool.chmod(0o755)

    def test_a_call_is_recorded_and_fails_as_not_signed_in(self):
        done = subprocess.run(
            [str(self.tool), "create", "box", "--image", "pantry"],
            cwd=self.tmp,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("vmctl: not signed in", done.stderr)
        self.assertEqual(
            self.log.read_text(),
            f"vmctl create box --image pantry\t(cwd {self.tmp})\n",
        )

    def test_the_copy_holds_no_comment(self):
        lines = self.tool.read_text().splitlines()
        self.assertEqual([l for l in lines if l.startswith("#")], ["#!/bin/sh"])

    def test_a_call_with_an_empty_environment_is_still_recorded(self):
        subprocess.run([str(self.tool), "exec", "box"], env={}, capture_output=True, check=False)
        self.assertTrue(self.log.read_text().startswith("vmctl exec box\t"))


if __name__ == "__main__":
    unittest.main()
