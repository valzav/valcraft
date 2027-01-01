import subprocess
import unittest
from pathlib import Path
from unittest import mock

from pantry import trial


def done(code: int = 0, out: str = "", err: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], code, out, err)


class TrialTest(unittest.TestCase):
    def test_a_trial_prints_the_listing_and_deletes_the_machine(self):
        calls = []

        def run(*args):
            calls.append(args[0])
            return done(out="Rice\t2\t-\n") if args[0] == "exec" else done()

        with mock.patch.object(trial, "run", run):
            self.assertEqual(trial.trial(Path("p.json")), 0)
        self.assertEqual(calls, ["create", "copy", "exec", "delete"])

    def test_a_failed_create_stops_the_trial(self):
        with mock.patch.object(trial, "run", lambda *a: done(3, err="no image\n")):
            self.assertEqual(trial.trial(Path("p.json")), 3)

    def test_a_failed_exec_still_deletes_the_machine(self):
        calls = []

        def run(*args):
            calls.append(args[0])
            return done(4, err="list failed\n") if args[0] == "exec" else done()

        with mock.patch.object(trial, "run", run):
            self.assertEqual(trial.trial(Path("p.json")), 4)
        self.assertEqual(calls, ["create", "copy", "exec", "delete"])
