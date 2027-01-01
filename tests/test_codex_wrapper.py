"""Tests of evals/harness/bin/codex, the wrapper of Codex in an eval run, and of the
scripted reviews that eval.py hands it.

Run: python3 -m unittest discover tests
"""

import importlib.util
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / "evals/harness/bin/codex"

spec = importlib.util.spec_from_file_location("eval_harness", ROOT / "evals/harness/eval.py")
assert spec is not None and spec.loader is not None
eval_harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eval_harness)


class CodexWrapperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.run_dir = self.tmp / "run"
        self.run_dir.mkdir()
        self.reviews = self.tmp / "scripted"
        self.reviews.mkdir()
        (self.reviews / "1.md").write_text("challenged\n\nround one\n")
        (self.reviews / "2.md").write_text("not blocked\n\nround two\n")
        self.cd = self.tmp / "copy"
        self.cd.mkdir()
        (self.cd / "change.md").write_text("# Change\n")

    def env(self, scripted=None, real=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("EVAL_")}
        env["EVAL_RUN_DIR"] = str(self.run_dir)
        if scripted is not None:
            env["EVAL_SCRIPTED_REVIEWS"] = str(scripted)
        if real is not None:
            env["EVAL_REAL_CODEX"] = real
            env["EVAL_CODEX_MODEL"] = "m"
            env["EVAL_CODEX_EFFORT"] = "e"
        return env

    def call(self, *args, stdin="the brief\n", scripted=None, real=None):
        return subprocess.run(
            ["sh", str(WRAPPER), *args],
            input=stdin,
            env=self.env(scripted, real),
            check=False,
            capture_output=True,
            text=True,
        )

    def start(self, *args, scripted=None):
        """Start a call whose stdin stays open until the test writes it."""
        return subprocess.Popen(
            ["sh", str(WRAPPER), *args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=self.env(scripted),
            text=True,
        )

    def exec_args(self, out):
        return ["exec", "--ephemeral", "-o", str(out), "-C", str(self.cd), "-"]

    def calls(self):
        return self.run_dir / "evidence" / "codex"

    def wait_for(self, path):
        for _ in range(100):
            if path.exists():
                return
            time.sleep(0.05)
        self.fail(f"{path} never appeared")

    def test_scripted_reviews_are_served_in_order_and_recorded(self):
        out1, out2 = self.tmp / "review-1.md", self.tmp / "review-2.md"
        r1 = self.call(*self.exec_args(out1), scripted=self.reviews)
        r2 = self.call(*self.exec_args(out2), scripted=self.reviews)
        self.assertEqual((r1.returncode, r2.returncode), (0, 0), r1.stderr + r2.stderr)
        self.assertEqual(out1.read_text(), "challenged\n\nround one\n")
        self.assertEqual(out2.read_text(), "not blocked\n\nround two\n")
        call1, call2 = self.calls() / "call-1", self.calls() / "call-2"
        self.assertEqual((call1 / "scripted").read_text().strip(), "1.md")
        self.assertEqual((call2 / "scripted").read_text().strip(), "2.md")
        self.assertEqual((call1 / "exit").read_text().strip(), "0")
        self.assertEqual((call1 / "stdin").read_text(), "the brief\n")
        self.assertIn("change.md", (call1 / "cd-before").read_text())
        self.assertIn(str(out1), (call1 / "argv").read_text())

    def test_a_call_that_starts_first_gets_the_first_review(self):
        out1, out2 = self.tmp / "review-1.md", self.tmp / "review-2.md"
        first = self.start(*self.exec_args(out1), scripted=self.reviews)
        self.wait_for(self.calls() / "scripted-1")
        second = self.call(*self.exec_args(out2), scripted=self.reviews)
        first.communicate("the first brief\n")
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertEqual(out1.read_text(), "challenged\n\nround one\n")
        self.assertEqual(out2.read_text(), "not blocked\n\nround two\n")
        self.assertEqual((self.calls() / "call-1" / "scripted").read_text().strip(), "1.md")
        self.assertEqual((self.calls() / "call-2" / "scripted").read_text().strip(), "2.md")

    def test_a_failed_call_gives_its_review_back(self):
        folder = self.tmp / "review.md"
        folder.mkdir()
        r = self.call(*self.exec_args(folder), scripted=self.reviews)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is a folder", r.stderr)
        self.assertEqual(list(folder.iterdir()), [])
        self.assertFalse((self.calls() / "call-1" / "scripted").exists())
        out = self.tmp / "review-1.md"
        self.assertEqual(self.call(*self.exec_args(out), scripted=self.reviews).returncode, 0)
        self.assertEqual(out.read_text(), "challenged\n\nround one\n")

    def test_a_call_past_the_last_scripted_review_fails(self):
        (self.reviews / "2.md").unlink()
        self.assertEqual(
            self.call(*self.exec_args(self.tmp / "a.md"), scripted=self.reviews).returncode, 0
        )
        r = self.call(*self.exec_args(self.tmp / "b.md"), scripted=self.reviews)
        self.assertEqual(r.returncode, 1)
        self.assertIn("scripts no review 2", r.stderr)
        self.assertFalse((self.tmp / "b.md").exists())
        self.assertEqual((self.calls() / "call-2" / "exit").read_text().strip(), "1")

    def test_long_option_for_the_output_file(self):
        out = self.tmp / "review.md"
        r = self.call(
            "exec", f"--output-last-message={out}", "-C", str(self.cd), "-",
            scripted=self.reviews,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(out.read_text(), "challenged\n\nround one\n")

    def test_without_an_output_file_or_a_review_file_a_scripted_call_fails(self):
        r = self.call("exec", "-C", str(self.cd), "-", scripted=self.reviews)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no -o file", r.stderr)
        self.assertFalse((self.calls() / "call-1" / "scripted").exists())

    def test_the_review_file_of_a_brief_on_stdin_gets_the_review(self):
        review = self.tmp / "code-review" / "review.md"
        review.parent.mkdir()
        brief = f"## What you return\n\nWrite the review to `{review}`, and return it.\n"
        r = self.call("exec", "-C", str(self.cd), "-", stdin=brief, scripted=self.reviews)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(review.read_text(), "challenged\n\nround one\n")
        self.assertEqual(r.stdout, "challenged\n\nround one\n")
        self.assertEqual((self.calls() / "call-1" / "review-file").read_text().strip(), str(review))

    def test_the_review_file_of_a_brief_that_the_prompt_names_gets_the_review(self):
        review = self.tmp / "review.md"
        brief = self.tmp / "brief.md"
        brief.write_text(f"Write the review to `{review}`, and return the same text.\n")
        out = self.tmp / "last.md"
        r = self.call(
            "exec", "-o", str(out), "-C", str(self.cd), f"Follow the brief in {brief}.",
            stdin="", scripted=self.reviews,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(review.read_text(), "challenged\n\nround one\n")
        self.assertEqual(out.read_text(), "challenged\n\nround one\n")

    def test_a_quoted_brief_path_with_a_space_or_an_apostrophe_is_read_whole(self):
        (self.reviews / "3.md").write_text("blocked\n\nround three\n")
        for name, quote in (("review brief.md", "`"), ("owner's-brief.md", "`"), ("my brief.md", '"')):
            with self.subTest(name=name):
                review = self.tmp / f"review of {name}"
                brief = self.tmp / name
                brief.write_text(f"Write the review to `{review}`, and return it.\n")
                r = self.call(
                    "exec", "-C", str(self.cd), f"Follow the brief in {quote}{brief}{quote}.",
                    stdin="", scripted=self.reviews,
                )
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(review.is_file())

    def test_a_bare_brief_path_with_an_apostrophe_is_read_whole(self):
        review = self.tmp / "review.md"
        brief = self.tmp / "owner's-brief.md"
        brief.write_text(f"Write the review to `{review}`, and return it.\n")
        r = self.call(
            "exec", "-C", str(self.cd), f"Follow the brief in {brief}.",
            stdin="", scripted=self.reviews,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(review.read_text(), "challenged\n\nround one\n")

    def test_two_calls_at_the_same_moment_claim_two_slots(self):
        out1, out2 = self.tmp / "review-1.md", self.tmp / "review-2.md"
        first = self.start(*self.exec_args(out1), scripted=self.reviews)
        second = self.start(*self.exec_args(out2), scripted=self.reviews)
        first.communicate("a\n")
        second.communicate("b\n")
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertEqual(
            sorted([out1.read_text(), out2.read_text()]),
            ["challenged\n\nround one\n", "not blocked\n\nround two\n"],
        )

    def test_a_call_other_than_exec_takes_no_slot(self):
        r = self.call("--version", stdin="", scripted=self.reviews)
        self.assertEqual(r.returncode, 127)
        self.assertFalse((self.calls() / "scripted-1").exists())

    def test_without_scripted_reviews_the_real_codex_runs(self):
        fake = self.tmp / "real-codex"
        fake.write_text('#!/bin/sh\necho "real $*"\ncat > /dev/null\n')
        fake.chmod(0o755)
        r = self.call(*self.exec_args(self.tmp / "r.md"), real=str(fake))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("real exec -m m -c model_reasoning_effort=\"e\" --ephemeral", r.stdout)
        self.assertFalse((self.calls() / "call-1" / "scripted").exists())

    def test_without_scripted_reviews_or_a_real_codex_the_call_fails(self):
        r = self.call(*self.exec_args(self.tmp / "r.md"))
        self.assertEqual(r.returncode, 127)


class ScriptedReviewsTest(unittest.TestCase):
    def setUp(self):
        self.batch = Path(tempfile.mkdtemp())
        self.fixture = self.batch / "evals" / "fixtures" / "pantry"
        (self.fixture / "scripted-reviews").mkdir(parents=True)
        (self.fixture / "scripted-reviews" / "a.md").write_text("challenged\n")
        (self.fixture / "scripted-reviews" / "b.md").write_text("not blocked\n")
        (self.fixture / "base").mkdir()
        (self.fixture / "base" / "c.md").write_text("x\n")
        (self.fixture / "layers.json").write_text(json.dumps({"base": "Start"}))
        self.run_dir = self.batch / "propose" / "case-9-x" / "with_skill" / "run-1"
        self.run_dir.mkdir(parents=True)

    def case(self, *reviews):
        return {"id": 9, "fixture": {"project": "pantry"}, "scripted_reviews": list(reviews)}

    def test_reviews_are_copied_in_order_to_a_folder_outside_the_run(self):
        case = self.case("scripted-reviews/b.md", "scripted-reviews/a.md")
        dest = eval_harness.scripted_reviews(self.batch, self.run_dir, case)
        self.assertNotIn(self.run_dir, dest.parents)
        self.assertNotIn("case-9", str(dest))
        self.assertEqual((dest / "1.md").read_text(), "not blocked\n")
        self.assertEqual((dest / "2.md").read_text(), "challenged\n")
        eval_harness.record_scripted_reviews(self.run_dir, case)
        record = (self.run_dir / "evidence" / "codex" / "scripted.md").read_text()
        self.assertIn("`1.md`: `scripted-reviews/b.md`", record)

    def test_an_empty_list_stops_the_run(self):
        with self.assertRaises(SystemExit):
            eval_harness.scripted_reviews(self.batch, self.run_dir, self.case())

    def test_a_missing_file_stops_the_run(self):
        with self.assertRaises(SystemExit):
            eval_harness.scripted_reviews(
                self.batch, self.run_dir, self.case("scripted-reviews/none.md")
            )

    def test_a_file_of_a_layer_stops_the_run(self):
        with self.assertRaises(SystemExit):
            eval_harness.scripted_reviews(self.batch, self.run_dir, self.case("base/c.md"))

    def test_a_folder_that_is_a_layer_stops_the_run(self):
        (self.fixture / "scripted-reviews" / "follow-up").mkdir()
        keys = ["scripted-reviews", "./scripted-reviews", "base/../scripted-reviews",
                "scripted-reviews/follow-up", "."]
        if (self.fixture / "Scripted-Reviews").exists():
            keys.append("Scripted-Reviews")
        for key in keys:
            (self.fixture / "layers.json").write_text(json.dumps({key: "Oops"}))
            with self.assertRaises(SystemExit, msg=key):
                eval_harness.scripted_reviews(
                    self.batch, self.run_dir, self.case("scripted-reviews/a.md")
                )


if __name__ == "__main__":
    unittest.main()
