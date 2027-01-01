#!/usr/bin/env python3
"""Take, read, and release Foreman's claim of a plan item on origin.

A claim is the ref refs/valcraft/claims/<change name> on origin. Origin holds
one claim for an item at a time, and a claim that this program wrote names
one checkout's id: the holder of the item. Foremen work in two checkouts on one machine or on two
machines, and each runs this program before a step on an item: it takes the
step only when the program says that its checkout holds the item's claim.
Origin accepts a new ref from one push only, and replaces or deletes a ref
only for a push that names the object it holds, so every write here states
that condition.

The ref points to a commit with no parent and an empty tree. Its message
holds the item, the holder, the host, the checkout, and the time. The holder
is the checkout's own id, which this program writes once to
.valcraft/foreman/holder. A claim is yours when it holds that id. Two sessions
in one checkout have one id, and so does a copy of a checkout that includes
that file: the claim does not keep those apart. The host and the checkout are
for the owner to read. Nothing reads the time: two machines' clocks differ.

Usage: run in the project's checkout.
  claim.py take <change name>
      Take the item's claim. Prints {"result": ..., "claim": {...}}:
      "taken", "held" (your checkout already holds it), or "refused"
      (another checkout holds it; `claim` is that claim).
  claim.py take <change name> --over <object id>
      Take the claim over from another checkout, while origin still holds
      the claim with that object id. When origin holds another checkout's
      claim with another object id: "refused", with "changed". When the
      claim is gone, the item is free, and the command takes it: "taken".
      When the claim is already yours: "held".
  claim.py release <change name> [--over <object id>]
      Delete your own claim, or with --over another checkout's, on the same
      condition. Prints "released", "none" (no claim stands), or "refused".
      With --over, a claim that is yours by now is released as your own.
  claim.py list
      Prints {"claims": [...]}: every claim on origin, by item.

Exit 0 when the claim is yours, is released, or is listed. Exit 1 for
"refused". Exit 3 for {"result": "unreachable", "error": ...}: the command
did not finish. Origin did not answer, or git failed, or origin refused the
write twice and showed the same claim as before after each refusal. The
result does not say what origin holds: a push whose answer did not arrive can
have changed the claim. `claim.py list` shows the claims that origin shows to
a reading from this checkout, which can be others than a push finds. Exit 2
for a wrong call.
"""

import json
import os
import re
import secrets
import socket
import subprocess
import sys
import tempfile

# timezone.utc and not datetime.UTC: the program runs on Python 3.9, as the README says.
from datetime import datetime, timezone

REF = "refs/valcraft/claims/"
NAME = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
OBJECT = re.compile(r"[0-9a-f]{40,64}\Z")
HOLDER = ".valcraft/foreman/holder"
FIELDS = {
    "Item": "item",
    "Holder": "holder",
    "Host": "host",
    "Checkout": "checkout",
    "Taken": "taken",
    "Took over from": "took_over_from",
}
REFUSED, USAGE, UNREACHABLE = 1, 2, 3


class Unreachable(Exception):
    """The command did not finish: origin did not answer or refused the write,
    or git failed. What origin holds is then not known."""


def git(*args, text=None):
    return subprocess.run(
        ["git", *args], input=text, capture_output=True, text=True, check=False
    )


def must(*args, text=None):
    done = git(*args, text=text)
    if done.returncode:
        raise Unreachable(done.stderr.strip() or f"git {args[0]} failed")
    return done.stdout.strip()


def holder_id(root):
    """The checkout's id. The first call writes it, and only one writer wins."""
    path = os.path.join(root, HOLDER)
    if not os.path.exists(path):
        folder = os.path.dirname(path)
        os.makedirs(folder, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=folder, delete=False) as draft:
            draft.write(secrets.token_hex(16) + "\n")
        try:
            os.link(draft.name, path)
        except FileExistsError:
            pass
        os.unlink(draft.name)
    with open(path) as file:
        return file.read().strip()


def have(oid):
    return git("cat-file", "-e", oid + "^{commit}").returncode == 0


def parse(item, oid, me):
    """The claim that a commit's message holds. A message in another form is
    still a claim, of a holder that nobody is."""
    message = must("cat-file", "commit", oid).partition("\n\n")[2]
    claim = dict.fromkeys(FIELDS.values())
    for line in message.splitlines():
        key, colon, value = line.partition(": ")
        if colon and key in FIELDS:
            claim[FIELDS[key]] = value.strip()
    claim["item"] = item
    claim["object"] = oid
    claim["yours"] = claim["holder"] == me
    return claim


def read(me, name=None):
    """The claims on origin, by item: all of them, or the one of `name`."""
    pattern = REF + (name or "*")
    failed = None
    while True:
        listed = git("ls-remote", "origin", pattern)
        if listed.returncode:
            raise Unreachable(listed.stderr.strip() or "git ls-remote failed")
        refs = {}
        for line in listed.stdout.splitlines():
            oid, _, ref = line.partition("\t")
            if ref.startswith(REF) and (name is None or ref == REF + name):
                refs[ref] = oid
        missing = [ref for ref, oid in refs.items() if not have(oid)]
        if not missing:
            return {
                ref[len(REF) :]: parse(ref[len(REF) :], oid, me)
                for ref, oid in sorted(refs.items())
            }
        if failed is not None and failed[0] == refs:
            # The same claims twice, and their commits still do not arrive.
            raise Unreachable(failed[1])
        fetched = git(
            "fetch",
            "--quiet",
            "--no-tags",
            "--no-recurse-submodules",
            "--no-write-fetch-head",
            "--refmap=",
            "origin",
            *missing,
        )
        # A claim that changed since the listing fails this fetch, or brings
        # another commit than the one listed: list again.
        failed = (refs, fetched.stderr.strip() or "a claim's commit did not arrive")


def make(name, me, root, earlier=None):
    """Write the commit of a new claim, and return its object id."""
    lines = [
        f"Claim {name} for Foreman",
        "",
        f"Item: {name}",
        f"Holder: {me}",
        f"Host: {socket.gethostname()}",
        f"Checkout: {root}",
        f"Taken: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",  # noqa: UP017
    ]
    if earlier:
        lines.append(
            f"Took over from: the Foreman in {earlier['checkout']} on {earlier['host']}, "
            f"which held it since {earlier['taken']}, on the owner's word"
        )
    return must("commit-tree", must("mktree", text=""), text="\n".join(lines) + "\n")


def push(name, new, held):
    """Set the claim to `new`, or delete it when `new` is None, while origin
    holds `held` ("" for no claim). None when origin did so, else what git
    said of the refused write."""
    ref = REF + name
    done = git(
        "push",
        "--porcelain",
        # The project's pre-push hook checks the project's commits. A claim holds none.
        "--no-verify",
        f"--force-with-lease={ref}:{held}",
        "origin",
        f"{new or ''}:{ref}",
    )
    if done.returncode == 0:
        return None
    refused = [line for line in done.stdout.splitlines() if line.startswith("!")]
    if refused:
        return " ".join([*refused, done.stderr.strip()]).strip()
    raise Unreachable(done.stderr.strip() or "git push failed")


def stop_without_progress(refusals, held):
    """Stop when two pushes in a row were refused, and origin showed what the
    push named after each of them.

    `refusals` holds what each refused push named and what git said of it.
    After a refused push the command reads origin again. A reading that shows
    another claim is progress: the command decides from it. A reading that
    shows what the push named does not say why origin refused. The cause can
    be over, as when another checkout took the claim and released it around
    the push, or when origin refused one write only. Or origin refuses every
    push. So the command pushes once more, and stops when the second refusal
    also leaves the reading unchanged."""
    if refusals and refusals[-1][0] != held:
        del refusals[:]
    if len(refusals) == 2:
        raise Unreachable(
            "origin refused the claim twice, and showed the same claim as before "
            f"after each refusal: {refusals[-1][1]}"
        )


def take(name, over, me, root):
    refusals = []
    while True:
        claim = read(me, name).get(name)
        if claim and claim["yours"]:
            return 0, {"result": "held", "claim": claim}
        if claim and over != claim["object"]:
            refused = {"result": "refused", "claim": claim}
            if over:
                refused["changed"] = True
            return REFUSED, refused
        held = claim["object"] if claim else ""
        stop_without_progress(refusals, held)
        new = make(name, me, root, claim)
        # Read the new claim before the push, so that nothing fails after it.
        mine = parse(name, new, me)
        said = push(name, new, held)
        if said is None:
            return 0, {"result": "taken", "claim": mine}
        refusals.append((held, said))


def release(name, over, me):
    refusals = []
    while True:
        claim = read(me, name).get(name)
        if not claim:
            return 0, {"result": "none"}
        if not claim["yours"] and over != claim["object"]:
            refused = {"result": "refused", "claim": claim}
            if over:
                refused["changed"] = True
            return REFUSED, refused
        stop_without_progress(refusals, claim["object"])
        said = push(name, None, claim["object"])
        if said is None:
            return 0, {"result": "released", "claim": claim}
        refusals.append((claim["object"], said))


def usage():
    sys.stderr.write(__doc__ or "")
    return USAGE


def main(argv):
    command, args = (argv[0], argv[1:]) if argv else (None, [])
    over = None
    if command in ("take", "release") and len(args) == 3 and args[1] == "--over":
        over, args = args[2], args[:1]
        if not OBJECT.match(over):
            return usage()
    if command == "list" and not args:
        name = None
    elif command in ("take", "release") and len(args) == 1 and NAME.match(args[0]):
        name = args[0]
    else:
        return usage()
    top = git("rev-parse", "--show-toplevel")
    if top.returncode:
        sys.stderr.write("claim: not inside a git repository\n")
        return USAGE
    root = os.path.realpath(top.stdout.strip())
    os.chdir(root)
    try:
        me = holder_id(root)
        if command == "take":
            code, result = take(name, over, me, root)
        elif command == "release":
            code, result = release(name, over, me)
        else:
            code, result = 0, {"claims": list(read(me).values())}
    except Unreachable as error:
        code, result = UNREACHABLE, {"result": "unreachable", "error": str(error)}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
