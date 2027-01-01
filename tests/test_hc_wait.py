"""Tests of plugins/valcraft/skills/foreman/scripts/hc-wait.py.

Each test puts a stand-in `hc` on PATH that answers its calls in order from a
script of replies, runs the program as Foreman would, and reads its output.

Run: python3 -m unittest discover tests
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "plugins/valcraft/skills/foreman/scripts/hc-wait.py"
)

HC = """#!/bin/sh
# Stand-in for hc: gives the next reply of $HC_REPLIES and logs the call.
exec python3 - "$@" <<'PY'
import json, os, sys
replies = json.load(open(os.environ["HC_REPLIES"]))
log = os.environ["HC_REPLIES"] + ".log"
n = sum(1 for _ in open(log)) if os.path.exists(log) else 0
with open(log, "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
if n >= len(replies):
    sys.exit("stand-in hc: no reply left for " + " ".join(sys.argv[1:]))
reply = replies[n]
assert sys.argv[1] == reply["cmd"], (sys.argv, reply)
for line in reply.get("out", []):
    print(line if isinstance(line, str) else json.dumps(line), flush=True)
sys.stderr.write(reply.get("err", ""))
sys.exit(reply.get("rc", 0))
PY
"""

T = "t7"


def snapshot(state="live", status="blocked", address=T):
    record = {
        "address": address,
        "state": state,
        "status": {"app": "claude-code", "state": status} if status else None,
    }
    return {"seq": 1, "terminals": [record]}


def event(kind, data=None, address=T):
    params = {"type": kind, "terminal": address, "data": data or {}, "seq": 2}
    return {"method": "event", "params": params}


def status_event(state, address=T):
    return event("status", {"status": {"app": "claude-code", "state": state}}, address)


def waited(reason, status="done"):
    return {
        "terminal": T,
        "ended": reason != "timeout",
        "reason": reason,
        "status": status,
    }


class HcWaitTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        hc = self.dir / "hc"
        hc.write_text(HC)
        hc.chmod(0o755)

    def run_program(self, replies, *args):
        path = self.dir / "replies.json"
        path.write_text(json.dumps(replies))
        env = dict(
            os.environ, PATH=f"{self.dir}:{os.environ['PATH']}", HC_REPLIES=str(path)
        )
        run = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )
        log = self.dir / "replies.json.log"
        calls = (
            [json.loads(line) for line in log.read_text().splitlines()]
            if log.exists()
            else []
        )
        self.assertEqual(len(calls), len(replies), "every reply is used")
        return run, calls

    def answer(self, run):
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    # hc-wait.py <address>

    def test_a_check_in_then_a_status(self):
        run, calls = self.run_program(
            [
                {"cmd": "wait", "out": [waited("timeout", "working")]},
                {"cmd": "wait", "out": [waited("status", "done")]},
            ],
            T,
        )
        self.assertEqual(self.answer(run)["reason"], "status")
        self.assertEqual(calls, [["wait", T, "--json"], ["wait", T, "--json"]])

    def test_a_working_result_is_waited_through(self):
        run, calls = self.run_program(
            [
                {"cmd": "wait", "out": [waited("status", "working")]},
                {"cmd": "wait", "out": [waited("status", "done")]},
            ],
            T,
        )
        self.assertEqual(self.answer(run)["status"], "done")
        self.assertEqual(len(calls), 2)

    def test_the_idle_of_a_start_is_waited_through(self):
        start = dict(waited("status", "idle"), turn=0)
        run, calls = self.run_program(
            [
                {"cmd": "wait", "out": [start]},
                {
                    "cmd": "events",
                    "out": [snapshot(status="idle"), status_event("working")],
                },
                {"cmd": "wait", "out": [dict(waited("status", "done"), turn=1)]},
            ],
            T,
        )
        self.assertEqual(self.answer(run)["turn"], 1)
        self.assertEqual([c[0] for c in calls], ["wait", "events", "wait"])

    def test_an_interrupted_first_turn_ends_the_start(self):
        start = dict(waited("status", "idle"), turn=0)
        idle_again = dict(snapshot(status="idle"))
        idle_again["terminals"][0]["turn"] = 1
        run, calls = self.run_program(
            [
                {"cmd": "wait", "out": [start]},
                {"cmd": "events", "out": [idle_again]},
                {"cmd": "wait", "out": [dict(waited("status", "idle"), turn=1)]},
            ],
            T,
        )
        self.assertEqual(self.answer(run)["turn"], 1)
        self.assertEqual([c[0] for c in calls], ["wait", "events", "wait"])

    def test_a_turn_event_ends_the_start(self):
        start = dict(waited("status", "idle"), turn=0)
        run, _ = self.run_program(
            [
                {"cmd": "wait", "out": [start]},
                {
                    "cmd": "events",
                    "out": [
                        snapshot(status="idle"),
                        event("turn", {"turn": 1, "state": "idle"}),
                    ],
                },
                {"cmd": "wait", "out": [dict(waited("status", "idle"), turn=1)]},
            ],
            T,
        )
        self.assertEqual(self.answer(run)["turn"], 1)

    def test_an_idle_after_a_turn_ends_the_wait(self):
        run, calls = self.run_program(
            [{"cmd": "wait", "out": [dict(waited("status", "idle"), turn=1)]}], T
        )
        self.assertEqual(self.answer(run)["status"], "idle")
        self.assertEqual(len(calls), 1)

    def test_a_worker_that_ends_while_starting(self):
        start = dict(waited("status", "idle"), turn=0)
        run, _ = self.run_program(
            [
                {"cmd": "wait", "out": [start]},
                {"cmd": "events", "out": [snapshot(status="idle"), event("lost")]},
            ],
            T,
        )
        self.assertEqual(self.answer(run), {"gone": "lost"})

    def test_a_message_ends_the_wait(self):
        run, _ = self.run_program(
            [{"cmd": "wait", "out": [waited("message", "working")]}], T
        )
        self.assertEqual(self.answer(run)["reason"], "message")

    def test_a_wait_on_a_removed_worker(self):
        run, _ = self.run_program([{"cmd": "wait", "rc": 3, "err": "not found\n"}], T)
        self.assertEqual(self.answer(run), {"gone": "removed"})

    def test_a_wait_passes_on_another_error(self):
        run, _ = self.run_program(
            [{"cmd": "wait", "rc": 5, "err": "core unavailable\n"}], T
        )
        self.assertEqual(run.returncode, 5)
        self.assertIn("core unavailable", run.stderr)

    # hc-wait.py --unblocked <address>

    def test_a_snapshot_that_is_not_blocked(self):
        run, calls = self.run_program(
            [{"cmd": "events", "out": [snapshot(status="working")]}], "--unblocked", T
        )
        self.assertEqual(self.answer(run), {"unblocked": "working"})
        self.assertEqual(calls, [["events", "--terminal", T, "--json"]])

    def test_a_change_from_blocked_to_working(self):
        run, _ = self.run_program(
            [{"cmd": "events", "out": [snapshot(), status_event("working")]}],
            "--unblocked",
            T,
        )
        self.assertEqual(self.answer(run), {"unblocked": "working"})

    def test_a_missed_snapshot_holds_the_change(self):
        missed = {"method": "missed", "params": snapshot(status="done")}
        run, _ = self.run_program(
            [{"cmd": "events", "out": [snapshot(), missed]}], "--unblocked", T
        )
        self.assertEqual(self.answer(run), {"unblocked": "done"})

    def test_other_changes_are_ignored(self):
        lines = [
            snapshot(),
            event("title", {"title": "x"}),
            {"method": "heartbeat", "params": {"seq": 3}},
            status_event("working", address="t8"),
            status_event("blocked"),
            status_event("idle"),
        ]
        run, _ = self.run_program([{"cmd": "events", "out": lines}], "--unblocked", T)
        self.assertEqual(self.answer(run), {"unblocked": "idle"})

    def test_a_finish_a_loss_and_a_removal(self):
        for kind in ("finished", "lost", "removed"):
            with self.subTest(kind=kind):
                self.setUp()
                run, _ = self.run_program(
                    [{"cmd": "events", "out": [snapshot(), event(kind)]}],
                    "--unblocked",
                    T,
                )
                self.assertEqual(self.answer(run), {"gone": kind})

    def test_a_cleared_status_before_a_finish_is_no_answer(self):
        cleared = event("status", {"status": None})
        run, _ = self.run_program(
            [{"cmd": "events", "out": [snapshot(), cleared, event("finished")]}],
            "--unblocked",
            T,
        )
        self.assertEqual(self.answer(run), {"gone": "finished"})

    def test_a_snapshot_of_a_finished_or_missing_worker(self):
        run, _ = self.run_program(
            [{"cmd": "events", "out": [snapshot(state="finished", status="done")]}],
            "--unblocked",
            T,
        )
        self.assertEqual(self.answer(run), {"gone": "finished"})
        self.setUp()
        run, _ = self.run_program(
            [{"cmd": "events", "out": [{"seq": 1, "terminals": []}]}], "--unblocked", T
        )
        self.assertEqual(self.answer(run), {"gone": "removed"})

    def test_a_stream_that_ends_while_blocked_is_followed_again(self):
        run, calls = self.run_program(
            [
                {"cmd": "events", "out": [snapshot()]},
                {"cmd": "events", "out": [snapshot(status="working")]},
            ],
            "--unblocked",
            T,
        )
        self.assertEqual(self.answer(run), {"unblocked": "working"})
        self.assertEqual(len(calls), 2)

    def test_exit_3_is_a_removal(self):
        run, _ = self.run_program(
            [{"cmd": "events", "rc": 3, "err": "not found\n"}], "--unblocked", T
        )
        self.assertEqual(self.answer(run), {"gone": "removed"})

    def test_another_error_is_passed_on_without_a_retry(self):
        run, calls = self.run_program(
            [
                {
                    "cmd": "events",
                    "out": [snapshot()],
                    "rc": 5,
                    "err": "core unavailable\n",
                }
            ],
            "--unblocked",
            T,
        )
        self.assertEqual(run.returncode, 5)
        self.assertIn("core unavailable", run.stderr)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
