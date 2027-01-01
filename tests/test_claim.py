"""Tests of plugins/valcraft/skills/foreman/scripts/claim.py.

Each test builds a bare origin and several checkouts of it in a temporary
folder, runs the program in a checkout as Foreman would, and reads its output
and origin's refs.

Run: python3 -m unittest discover tests
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "plugins/valcraft/skills/foreman/scripts/claim.py"
)
REF = "refs/valcraft/claims/"
ITEM = "ph-1-03"


def python_3_9():
    """A Python 3.9 on this machine, the oldest that the README promises, or None."""
    for candidate in ("python3.9", "/usr/bin/python3"):
        path = shutil.which(candidate)
        if not path:
            continue
        version = subprocess.run(
            [path, "-c", "import sys; print(sys.version_info[:2] == (3, 9))"],
            capture_output=True,
            text=True,
            check=False,
        )
        if version.stdout.strip() == "True":
            return path
    return None


OLDEST_PYTHON = python_3_9()

GIT = """#!/bin/sh
# Stand-in for git: before the first push, it runs the command in $BEFORE_PUSH,
# as another checkout that acts between this checkout's reading and its push.
# After that push, it runs the command in $AFTER_PUSH, as another checkout
# that acts between the push and this checkout's next reading. The file
# $PUSHED marks that the first push is over.
if [ "$1" = push ] && [ ! -e "$PUSHED" ]; then
  : > "$PUSHED"
  if [ -n "${BEFORE_PUSH:-}" ]; then
    sh -c "$BEFORE_PUSH" >/dev/null 2>&1 || exit 97
  fi
  "$REAL_GIT" "$@"
  code=$?
  if [ -n "${AFTER_PUSH:-}" ]; then
    sh -c "$AFTER_PUSH" >/dev/null 2>&1 || exit 98
  fi
  exit $code
fi
exec "$REAL_GIT" "$@"
"""


class Origin:
    """A bare origin with checkouts of it, in a temporary folder."""

    def __init__(self, tmp):
        self.tmp = Path(tmp).resolve()
        self.path = self.tmp / "origin.git"
        self.env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        self.git("init", "-q", "--bare", "-b", "main", str(self.path), cwd=self.tmp)
        first = self.checkout("first", clone=False)
        (first / "README.md").write_text("pantry\n")
        (first / ".gitignore").write_text(".valcraft/\n")
        self.git("add", "-A", cwd=first)
        self.git("commit", "-q", "-m", "Start", cwd=first)
        self.git("push", "-q", "-u", "origin", "main", cwd=first)

    def git(self, *args, cwd):
        done = subprocess.run(
            ["git", *args],
            cwd=cwd,
            env=self.env,
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout

    def checkout(self, name, clone=True):
        path = self.tmp / name
        if clone:
            self.git("clone", "-q", str(self.path), str(path), cwd=self.tmp)
        else:
            self.git("init", "-q", "-b", "main", str(path), cwd=self.tmp)
            self.git("remote", "add", "origin", str(self.path), cwd=path)
        return path

    def command(self, checkout, *args):
        """A shell command that runs the program in a checkout."""
        return f"cd {checkout} && {sys.executable} {SCRIPT} {' '.join(args)}"

    def start(self, checkout, *args, before_push=None, after_push=None):
        env = self.env
        if before_push or after_push:
            # The program's first push finds origin changed by `before_push`,
            # and its next reading finds origin changed by `after_push`.
            bin_dir = self.tmp / "bin"
            bin_dir.mkdir(exist_ok=True)
            (bin_dir / "git").write_text(GIT)
            (bin_dir / "git").chmod(0o755)
            pushed = self.tmp / "pushed"
            pushed.unlink(missing_ok=True)
            env = {
                **self.env,
                "REAL_GIT": shutil.which("git", path=self.env["PATH"]) or "git",
                "BEFORE_PUSH": before_push or "",
                "AFTER_PUSH": after_push or "",
                "PUSHED": str(pushed),
                "PATH": f"{bin_dir}{os.pathsep}{self.env['PATH']}",
            }
        return subprocess.Popen(
            [sys.executable, str(SCRIPT), *args],
            cwd=checkout,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def run(self, checkout, *args, before_push=None, after_push=None):
        """The program's exit code and its JSON output."""
        process = self.start(
            checkout, *args, before_push=before_push, after_push=after_push
        )
        out, err = process.communicate()
        if not out.strip():
            raise AssertionError(f"claim.py printed nothing: {err}")
        return process.returncode, json.loads(out)

    def refs(self):
        """Origin's claims: each item with its object id."""
        listed = self.git(
            "for-each-ref", "--format=%(refname) %(objectname)", REF, cwd=self.path
        )
        return {
            line.split()[0][len(REF) :]: line.split()[1] for line in listed.splitlines()
        }

    def message(self, item):
        return self.git("log", "-1", "--format=%B", REF + item, cwd=self.path)


class ClaimTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.origin = Origin(tmp.name)
        self.first = self.origin.tmp / "first"
        self.second = self.origin.checkout("second")

    def take(self, checkout, *args):
        return self.origin.run(checkout, "take", ITEM, *args)

    def test_take_puts_the_claim_on_origin(self):
        code, out = self.take(self.first)
        self.assertEqual((code, out["result"]), (0, "taken"))
        claim = out["claim"]
        self.assertEqual(self.origin.refs(), {ITEM: claim["object"]})
        self.assertEqual(claim["item"], ITEM)
        self.assertEqual(claim["checkout"], str(self.first))
        self.assertTrue(claim["host"])
        self.assertTrue(claim["taken"])
        self.assertTrue(claim["yours"])
        holder = (self.first / ".valcraft/foreman/holder").read_text().strip()
        self.assertEqual(claim["holder"], holder)
        self.assertIn(f"Holder: {holder}", self.origin.message(ITEM))

    def test_a_claim_is_no_branch_and_no_tag(self):
        self.take(self.first)
        heads = self.origin.git(
            "for-each-ref", "--format=%(refname)", cwd=self.origin.path
        )
        self.assertEqual(
            sorted(heads.split()), ["refs/heads/main", REF + ITEM], heads
        )
        fresh = self.origin.checkout("fresh")
        local = self.origin.git("for-each-ref", "--format=%(refname)", cwd=fresh)
        self.assertNotIn("claims", local)

    def test_a_later_session_in_the_checkout_holds_the_claim(self):
        _, first = self.take(self.first)
        code, again = self.take(self.first)
        self.assertEqual((code, again["result"]), (0, "held"))
        self.assertEqual(again["claim"]["object"], first["claim"]["object"])
        self.assertEqual(self.origin.refs(), {ITEM: first["claim"]["object"]})

    def test_another_checkout_is_refused_and_learns_the_holder(self):
        _, first = self.take(self.first)
        code, out = self.take(self.second)
        self.assertEqual((code, out["result"]), (1, "refused"))
        self.assertNotIn("changed", out)
        self.assertEqual(out["claim"]["checkout"], str(self.first))
        self.assertEqual(out["claim"]["holder"], first["claim"]["holder"])
        self.assertFalse(out["claim"]["yours"])
        self.assertEqual(self.origin.refs(), {ITEM: first["claim"]["object"]})

    def test_takes_at_the_same_moment_give_the_claim_to_one_checkout(self):
        checkouts = [self.origin.checkout(f"racer-{n}") for n in range(6)]
        processes = [self.origin.start(path, "take", ITEM) for path in checkouts]
        results = []
        for process in processes:
            out, err = process.communicate()
            self.assertTrue(out.strip(), err)
            results.append((process.returncode, json.loads(out)))
        winners = [out for code, out in results if code == 0]
        self.assertEqual(len(winners), 1, results)
        self.assertEqual(winners[0]["result"], "taken")
        held = winners[0]["claim"]
        self.assertEqual(self.origin.refs(), {ITEM: held["object"]})
        for code, out in results:
            if out is winners[0]:
                continue
            self.assertEqual((code, out["result"]), (1, "refused"), out)
            self.assertEqual(out["claim"]["object"], held["object"])
            self.assertEqual(out["claim"]["checkout"], held["checkout"])

    def test_a_take_loses_to_a_claim_that_arrives_before_its_push(self):
        # Both checkouts read origin without a claim. The second pushes first.
        code, out = self.origin.run(
            self.first,
            "take",
            ITEM,
            before_push=self.origin.command(self.second, "take", ITEM),
        )
        self.assertEqual((code, out["result"]), (1, "refused"), out)
        self.assertEqual(out["claim"]["checkout"], str(self.second))
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})

    def test_a_take_over_loses_to_one_that_arrives_before_its_push(self):
        _, first = self.take(self.first)
        shown = first["claim"]["object"]
        third = self.origin.checkout("third")
        code, out = self.origin.run(
            self.second,
            "take",
            ITEM,
            "--over",
            shown,
            before_push=self.origin.command(third, "take", ITEM, "--over", shown),
        )
        self.assertEqual((code, out["result"]), (1, "refused"), out)
        self.assertTrue(out["changed"])
        self.assertEqual(out["claim"]["checkout"], str(third))
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})

    def test_a_release_leaves_a_claim_that_was_taken_over_before_its_push(self):
        _, first = self.take(self.first)
        code, out = self.origin.run(
            self.first,
            "release",
            ITEM,
            before_push=self.origin.command(
                self.second, "take", ITEM, "--over", first["claim"]["object"]
            ),
        )
        self.assertEqual((code, out["result"]), (1, "refused"), out)
        self.assertEqual(out["claim"]["checkout"], str(self.second))
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})

    def test_a_take_over_replaces_the_claim_that_was_shown(self):
        _, first = self.take(self.first)
        code, out = self.take(self.second, "--over", first["claim"]["object"])
        self.assertEqual((code, out["result"]), (0, "taken"))
        self.assertEqual(out["claim"]["checkout"], str(self.second))
        self.assertTrue(out["claim"]["yours"])
        self.assertIn(str(self.first), out["claim"]["took_over_from"])
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})
        # The earlier holder now meets another checkout's claim.
        code, lost = self.take(self.first)
        self.assertEqual((code, lost["result"]), (1, "refused"))
        self.assertEqual(lost["claim"]["checkout"], str(self.second))

    def test_a_take_over_of_a_claim_that_changed_is_refused(self):
        _, first = self.take(self.first)
        third = self.origin.checkout("third")
        _, moved = self.take(third, "--over", first["claim"]["object"])
        code, out = self.take(self.second, "--over", first["claim"]["object"])
        self.assertEqual((code, out["result"]), (1, "refused"))
        self.assertTrue(out["changed"])
        self.assertEqual(out["claim"]["checkout"], str(third))
        self.assertEqual(self.origin.refs(), {ITEM: moved["claim"]["object"]})

    def test_the_holder_releases_its_claim(self):
        self.take(self.first)
        code, out = self.origin.run(self.first, "release", ITEM)
        self.assertEqual((code, out["result"]), (0, "released"))
        self.assertEqual(self.origin.refs(), {})
        code, out = self.origin.run(self.first, "release", ITEM)
        self.assertEqual((code, out["result"]), (0, "none"))
        # A released item is free for another checkout.
        code, out = self.take(self.second)
        self.assertEqual((code, out["result"]), (0, "taken"))

    def test_another_checkout_releases_only_the_claim_that_was_shown(self):
        _, first = self.take(self.first)
        held = first["claim"]["object"]
        code, out = self.origin.run(self.second, "release", ITEM)
        self.assertEqual((code, out["result"]), (1, "refused"))
        self.assertEqual(self.origin.refs(), {ITEM: held})
        code, out = self.origin.run(self.second, "release", ITEM, "--over", "0" * 40)
        self.assertEqual((code, out["result"]), (1, "refused"))
        self.assertTrue(out["changed"])
        self.assertEqual(self.origin.refs(), {ITEM: held})
        code, out = self.origin.run(self.second, "release", ITEM, "--over", held)
        self.assertEqual((code, out["result"]), (0, "released"))
        self.assertEqual(self.origin.refs(), {})

    def test_list_gives_every_claim_and_whose_it_is(self):
        self.take(self.first)
        self.origin.run(self.second, "take", "ph-1-04")
        code, out = self.origin.run(self.second, "list")
        self.assertEqual(code, 0)
        self.assertEqual(
            [(c["item"], c["yours"], c["checkout"]) for c in out["claims"]],
            [(ITEM, False, str(self.first)), ("ph-1-04", True, str(self.second))],
        )
        code, out = self.origin.run(self.origin.checkout("third"), "list")
        self.assertEqual([c["yours"] for c in out["claims"]], [False, False])

    def test_a_claim_in_another_form_counts_as_another_checkouts(self):
        def plumb(text, *args):
            return subprocess.run(
                ["git", *args],
                cwd=self.origin.path,
                env=self.origin.env,
                input=text,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()

        made = plumb("Taken by hand\n", "commit-tree", plumb("", "mktree"))
        self.origin.git("update-ref", REF + ITEM, made, cwd=self.origin.path)
        code, out = self.take(self.first)
        self.assertEqual((code, out["result"]), (1, "refused"))
        self.assertEqual(out["claim"]["object"], made)
        self.assertFalse(out["claim"]["yours"])
        self.assertIsNone(out["claim"]["holder"])

    def test_without_origin_there_is_no_claim(self):
        self.origin.git(
            "remote", "set-url", "origin", str(self.origin.tmp / "gone.git"), cwd=self.second
        )
        for args in (("take", ITEM), ("release", ITEM), ("list",)):
            code, out = self.origin.run(self.second, *args)
            self.assertEqual((code, out["result"]), (3, "unreachable"), args)
            self.assertTrue(out["error"])
        self.assertEqual(self.origin.refs(), {})

    def test_a_take_gets_an_item_that_was_taken_and_released_around_its_push(self):
        # The second checkout takes the claim before the first one's push, and
        # releases it before the first one reads origin again. Both readings of
        # the first checkout show no claim, and the item is free.
        code, out = self.origin.run(
            self.first,
            "take",
            ITEM,
            before_push=self.origin.command(self.second, "take", ITEM),
            after_push=self.origin.command(self.second, "release", ITEM),
        )
        self.assertEqual((code, out["result"]), (0, "taken"))
        self.assertEqual(out["claim"]["checkout"], str(self.first))
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})

    def ends(self, checkout, *args):
        """The exit code and the JSON output of a command that must end."""
        process = self.origin.start(checkout, *args)
        try:
            out, _ = process.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            self.fail(f"claim.py {' '.join(args)} did not end")
        return process.returncode, json.loads(out)

    def update_hook(self, script):
        """Give origin a hook that decides on each write of a ref."""
        hook = self.origin.path / "hooks" / "update"
        hook.write_text("#!/bin/sh\n" + script)
        hook.chmod(0o755)

    def refuse_claims(self):
        """Make origin refuse every write of a claim, as a rule of the forge would."""
        self.update_hook(
            'case "$1" in refs/valcraft/claims/*) '
            'echo "claims are closed" >&2; exit 1;; esac\n'
        )

    def test_an_origin_that_refuses_the_claim_is_an_error_not_a_race(self):
        self.refuse_claims()
        code, out = self.ends(self.first, "take", ITEM)
        self.assertEqual((code, out["result"]), (3, "unreachable"))
        self.assertIn("origin refused the claim twice", out["error"])
        self.assertIn("claims are closed", out["error"])
        self.assertEqual(self.origin.refs(), {})

    def test_an_origin_that_refuses_the_release_is_an_error_not_a_race(self):
        _, taken = self.take(self.first)
        self.refuse_claims()
        code, out = self.ends(self.first, "release", ITEM)
        self.assertEqual((code, out["result"]), (3, "unreachable"))
        self.assertEqual(self.origin.refs(), {ITEM: taken["claim"]["object"]})

    def test_a_take_gets_a_free_item_that_origin_refused_once(self):
        # Origin refuses the first write in its own words, as it does for one
        # of two pushes that arrive together, and the item is free afterwards.
        marker = self.origin.tmp / "refused-once"
        self.update_hook(
            f'[ -e "{marker}" ] && exit 0\n: > "{marker}"\n'
            'echo "cannot lock ref" >&2\nexit 1\n'
        )
        code, out = self.ends(self.first, "take", ITEM)
        self.assertEqual((code, out["result"]), (0, "taken"))
        self.assertTrue(marker.exists())
        self.assertEqual(self.origin.refs(), {ITEM: out["claim"]["object"]})

    def test_a_take_ends_when_origin_hides_the_claim_from_a_reading(self):
        # A reading shows no claim, and every push finds one: no progress.
        _, taken = self.take(self.second)
        self.origin.git(
            "config", "uploadpack.hideRefs", "refs/valcraft/claims", cwd=self.origin.path
        )
        code, out = self.ends(self.first, "take", ITEM)
        self.assertEqual((code, out["result"]), (3, "unreachable"))
        self.assertIn("stale info", out["error"])
        self.assertEqual(self.origin.refs(), {ITEM: taken["claim"]["object"]})

    def test_a_release_ends_when_origin_hides_the_claim_from_a_push(self):
        # A reading shows the claim, and every push finds none: no progress.
        _, taken = self.take(self.first)
        self.origin.git(
            "config", "receive.hideRefs", "refs/valcraft/claims", cwd=self.origin.path
        )
        code, out = self.ends(self.first, "release", ITEM)
        self.assertEqual((code, out["result"]), (3, "unreachable"))
        self.assertEqual(self.origin.refs(), {ITEM: taken["claim"]["object"]})

    @unittest.skipUnless(OLDEST_PYTHON, "no Python 3.9 on this machine")
    def test_the_program_runs_on_python_3_9(self):
        done = subprocess.run(
            [OLDEST_PYTHON, str(SCRIPT), "take", ITEM],
            cwd=self.first,
            env=self.origin.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["result"], "taken")

    def test_a_name_that_is_no_change_name_is_refused_as_usage(self):
        for name in ("PH-1-03", "ph-1-03/x", "../main", ""):
            process = self.origin.start(self.first, "take", name)
            _, err = process.communicate()
            self.assertEqual(process.returncode, 2, name)
            self.assertTrue(err)
        self.assertEqual(self.origin.refs(), {})


if __name__ == "__main__":
    unittest.main()
