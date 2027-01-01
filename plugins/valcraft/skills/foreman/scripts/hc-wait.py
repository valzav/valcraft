#!/usr/bin/env python3
"""Wait for a worker of Foreman's in Herdr 2, through the core's check-ins.

`hc wait` always ends at its timeout with `reason: timeout` while the worker
still runs, and it returns at once for a worker that is not working, so it
cannot wait through `blocked`. This program covers both.

Usage:
  hc-wait.py <address>
      Run `hc wait <address> --json` and print the first result that ends
      the wait (reason `status`, `exit`, `message`, or `output`).
      It waits again after `reason: timeout`; after a result with status
      `working`, which the core gives once the turn of an earlier send has
      passed; and after Claude Code's `idle` at turn 0, which it reports as
      it starts, before its first turn: then it first follows the worker's
      events until it reports another status or ends a turn.
  hc-wait.py --unblocked <address>
      Follow `hc events --terminal <address> --json` and print
      {"unblocked": <status>} once the worker reports a status other than
      `blocked`.

Both print {"gone": "finished" | "lost" | "removed"} once the worker ended.
Exit 3 of `hc` (`not_found`) is {"gone": "removed"}. Any other nonzero exit
of `hc` ends this program with that code and `hc`'s error, unretried.
"""

import json
import subprocess
import sys

NOT_FOUND = 3


def gone(how):
    print(json.dumps({"gone": how}))
    return 0


def failed(code, err):
    sys.stderr.write(err)
    return code


def wait(address):
    while True:
        run = subprocess.run(
            ["hc", "wait", address, "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        if run.returncode == NOT_FOUND:
            return gone("removed")
        if run.returncode:
            return failed(run.returncode, run.stderr)
        result = json.loads(run.stdout)
        reason, status = result.get("reason"), result.get("status")
        if reason == "timeout" or (reason == "status" and status == "working"):
            continue
        if reason == "status" and status == "idle" and result.get("turn") == 0:
            answer = follow(address, ("idle", None), turn_ends=True)
            if isinstance(answer, int):
                return answer
            if "gone" in answer:
                return gone(answer["gone"])
            continue
        sys.stdout.write(run.stdout)
        return 0


def from_record(record, read_past, turn_ends):
    """What a snapshot's record of the worker says: an answer, or None."""
    if record is None:
        return {"gone": "removed"}
    if record.get("state") == "finished":
        return {"gone": "finished"}
    status = record.get("status")
    if turn_ends and record.get("turn", 0) > 0 and status:
        return {"status": status.get("state")}
    return from_status(status, read_past)


def from_status(status, read_past):
    # The core clears the status just before it reports an end, so a null
    # status is never an answer: the end follows.
    state = status.get("state") if status else None
    if state in read_past or state is None:
        return None
    return {"status": state}


def judge(message, address, read_past, turn_ends=False):
    """The answer that one line of `hc events` gives, or None to read on."""
    if "terminals" in message:
        snapshot = message
    elif message.get("method") == "missed":
        snapshot = message.get("params", {})
    elif message.get("method") == "event":
        params = message.get("params", {})
        if params.get("terminal") != address:
            return None
        kind = params.get("type")
        if kind in ("finished", "lost", "removed"):
            return {"gone": kind}
        if kind == "status":
            return from_status(params.get("data", {}).get("status"), read_past)
        if kind == "turn" and turn_ends:
            # A turn ended, also one interrupted back to the status it began with.
            return {"status": params.get("data", {}).get("state")}
        return None
    else:
        return None
    records = [t for t in snapshot.get("terminals", []) if t.get("address") == address]
    return from_record(records[0] if records else None, read_past, turn_ends)


def follow(address, read_past, turn_ends=False):
    """Follow the worker's events until it reports a status not in `read_past`,
    or ends a turn when `turn_ends`, or ends. Returns the answer, or the exit
    code of a failed `hc`."""
    while True:
        events = subprocess.Popen(
            ["hc", "events", "--terminal", address, "--json"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        assert events.stdout and events.stderr
        for line in events.stdout:
            if not line.strip():
                continue
            answer = judge(json.loads(line), address, read_past, turn_ends)
            if answer:
                events.terminate()
                events.wait()
                return answer
        code = events.wait()
        if code == NOT_FOUND:
            return {"gone": "removed"}
        if code:
            return failed(code, events.stderr.read())
        # The stream ended before an answer: subscribe again.


def unblocked(address):
    answer = follow(address, ("blocked",))
    if isinstance(answer, int):
        return answer
    if "gone" in answer:
        return gone(answer["gone"])
    print(json.dumps({"unblocked": answer["status"]}))
    return 0


def main(argv):
    if len(argv) == 1 and not argv[0].startswith("-"):
        return wait(argv[0])
    if len(argv) == 2 and argv[0] == "--unblocked":
        return unblocked(argv[1])
    sys.stderr.write(__doc__ or "")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
