#!/usr/bin/env python3
"""Print where each work item of the plan of the newest phase stands.

The plan is docs/product/phase-<n>/plan.md of the greatest <n> that has one.
The table is computed at each call from three sources: the plan on the
default branch of origin, the files of each item on its feature branch, and the
item's pull requests on the forge. The script writes nothing to the repository
or to the forge. Its fetch is the one command it runs that changes anything:
the remote-tracking refs of origin's branches in the checkout.

Usage: python3 plan-status.py [--width N | --json]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

PLAN = re.compile(r"^docs/product/phase-(\d+)/plan\.md$", re.MULTILINE)
ID = r"PH-\d+-\d{2}"
RULE = re.compile(rf"^\*\*({ID})\.\*\*[ \t]*", re.MULTILINE)
MARK = re.compile(r"\(decided by the owner, \d{4}-\d{2}-\d{2}\)")
STATUSES = ["done", "work", "stopped", "planning", "not started", "draft"]
FORM = "`references/plan-form.md` of the `status` skill gives the form."


def git(*args):
    """Return the output of a git command, or None when it fails."""
    done = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    return done.stdout if done.returncode == 0 else None


def fail(message):
    print(f"plan-status: {message}", file=sys.stderr)
    sys.exit(1)


def first_sentence(text):
    match = re.match(r"(.*?[.!?])(?=\s|$)", text, re.DOTALL)
    return (match.group(1) if match else text).replace("`", "")


def section(text, heading):
    """The text under a second-level heading, up to the next one."""
    match = re.search(rf"^## {re.escape(heading)}[ \t]*$", text, re.MULTILINE)
    if not match:
        return None
    rest = text[match.end() :]
    end = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: end.start()] if end else rest


def newest_plan(branch):
    """The path and the phase of the plan of the newest phase, or None."""
    listing = git(
        "ls-tree", "-r", "--name-only", f"origin/{branch}", "--", "docs/product/"
    )
    phases = [int(n) for n in PLAN.findall(listing or "")]
    if not phases:
        return None
    return f"docs/product/phase-{max(phases)}/plan.md", max(phases)


def parse_items(plan, path):
    body = section(plan, "Items")
    if body is None:
        fail(
            f"{path} has no `## Items` heading, so its work items cannot be found. {FORM}"
        )
    items = []
    starts = list(RULE.finditer(body))
    for index, start in enumerate(starts):
        end = starts[index + 1].start() if index + 1 < len(starts) else len(body)
        text = body[start.end() : end]
        heading = re.search(r"^#{1,6} ", text, re.MULTILINE)
        if heading:
            text = text[: heading.start()]
        text = " ".join(text.split())
        mark = MARK.search(text)
        # What stands after the mark is not covered by it: a route, and the
        # owner's sentence that the item is built on another branch than its own.
        tail = text[mark.end() :] if mark else ""
        built = re.search(r"Built: (\S+)", tail)
        depends = re.search(rf"Depends on:((?:\s*(?:,|and)?\s*{ID})+)", text)
        code = re.search(rf"Code:\s*({ID})", tail)
        items.append(
            {
                "id": start.group(1),
                "name": start.group(1).lower(),
                "title": first_sentence(text),
                "accepted": bool(mark),
                "marked": built.group(1).rstrip(".") if built else None,
                "direct": bool(re.search(r"Route:\s*direct work", tail)),
                "code": code.group(1) if code else None,
                "depends": re.findall(ID, depends.group(1)) if depends else [],
            }
        )
    return items


def fetch():
    """Update the remote-tracking refs of origin's branches, and nothing else.

    A plain `git fetch origin` can do more: it follows tags, it uses whatever
    refspecs the checkout configures for origin, such as one for tags, and it
    can prune local tags or fetch submodules when the configuration says so.
    The refspec on the command line says what is fetched, and the empty
    `--refmap` keeps git from also applying the configured refspecs to it.
    """
    return (
        git(
            "-c",
            "fetch.pruneTags=false",
            "-c",
            "remote.origin.pruneTags=false",
            "fetch",
            "--quiet",
            "--no-tags",
            "--no-recurse-submodules",
            "--refmap=",
            "origin",
            "+refs/heads/*:refs/remotes/origin/*",
        )
        is not None
    )


def default_branch():
    head = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.strip().removeprefix("origin/")
    remote = git("ls-remote", "--symref", "origin", "HEAD") or ""
    match = re.search(r"^ref: refs/heads/(\S+)\s+HEAD", remote, re.MULTILINE)
    if not match:
        fail("cannot find the default branch of origin")
    return match.group(1)


def item_ref(name):
    """The item's feature branch: the local one when it is at or ahead of origin."""
    local = f"refs/heads/feat/{name}"
    remote = f"refs/remotes/origin/feat/{name}"
    has_local = git("rev-parse", "--verify", "--quiet", local) is not None
    has_remote = git("rev-parse", "--verify", "--quiet", remote) is not None
    if has_local and has_remote:
        ahead = git("merge-base", "--is-ancestor", remote, local) is not None
        return local if ahead else remote
    return local if has_local else remote if has_remote else None


def read_change(ref, name):
    """What the change's folder on the branch shows, or None without a folder."""
    listing = git("ls-tree", "-r", "--name-only", ref, "--", "changes/") or ""
    folder = re.compile(
        rf"^(changes/(?:(archive)/\d{{4}}-\d{{2}}-\d{{2}}-)?{re.escape(name)}/)"
    )
    found = [
        (m.group(1), bool(m.group(2)), path)
        for path in listing.splitlines()
        if (m := folder.match(path))
    ]
    if not found:
        return None
    base, archived = found[0][0], found[0][1]
    files = {path[len(base) :] for _, _, path in found}

    def show(path):
        return git("show", f"{ref}:{base}{path}") or "" if path in files else ""

    change = show("change.md")
    # A task is a third-level heading under "Tasks". Its ID is the heading's first
    # word, up to a colon: `T1` and `T1.1` are two tasks.
    tasks = re.findall(r"^### ([^\s:]+)", section(change, "Tasks") or "", re.MULTILINE)
    reports = {
        path[len("reports/") : -len(".md")].lower()
        for path in files
        if re.fullmatch(r"reports/[^/]+\.md", path)
    }
    stop_lines = [line for line in show("stop.md").splitlines() if line.strip()]
    stop = stop_lines[-1] if stop_lines and stop_lines[-1].startswith("stop") else None
    return {
        "archived": archived,
        "approved": "approval.md" in files,
        "reviewed": bool((section(change, "Review") or "").strip()),
        "questions": len(
            re.findall(
                r"^\d+\. ",
                section(change, "Questions for the owner") or "",
                re.MULTILINE,
            )
        ),
        "tasks": len(tasks),
        # A report can name an open contract problem, so a report is not proof
        # that its task is finished. The table says what it counts: reports.
        "tasks_reported": sum(1 for task in tasks if task.lower() in reports),
        "stop": stop,
    }


def pull_requests(name):
    """The item's pull requests into any branch, or None when the forge does not answer."""
    try:
        done = subprocess.run(
            [
                "gh",
                "pr",
                "list",
                "--head",
                f"feat/{name}",
                "--state",
                "all",
                "--json",
                "number,url,state,baseRefName",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return None
    if done.returncode != 0:
        return None
    try:
        return sorted(json.loads(done.stdout), key=lambda pr: pr["number"])
    except (ValueError, KeyError, TypeError):
        return None


def read_item(item, branch):
    """Add to the item what its branch and the forge show."""
    item["ref"] = item_ref(item["name"])
    item["change"] = read_change(item["ref"], item["name"]) if item["ref"] else None
    if item["marked"]:
        number = re.search(r"/pull/(\d+)", item["marked"])
        item["prs"] = (
            [{"number": int(number.group(1)), "state": "MERGED", "url": item["marked"]}]
            if number
            else []
        )
    else:
        item["prs"] = pull_requests(item["name"])
    prs = item["prs"] or []
    # An item is built when its pull request is merged into the default branch.
    # A merge into another branch does not count.
    item["merged"] = bool(item["marked"]) or any(
        pr["state"] == "MERGED" and pr.get("baseRefName", branch) == branch
        for pr in prs
    )
    item["open"] = [pr for pr in prs if pr["state"] == "OPEN"]


def place(item, done_ids):
    """Return the item's status and what goes on with it now."""
    change = item["change"]
    # A draft stays a draft whatever its branch and the forge hold. Its merged
    # pull request still shows under "Work", and still counts for an item that
    # depends on it.
    if not item["accepted"]:
        return "draft", "not accepted"
    if item["merged"]:
        return "done", ""
    if change and change["stop"]:
        return "stopped", first_sentence(change["stop"])
    if item["open"]:
        return "work", f"PR #{item['open'][-1]['number']} open, waits for merge"
    if item["ref"] is None:
        waits = [dep for dep in item["depends"] if dep not in done_ids]
        return "not started", f"waits for {', '.join(waits)}" if waits else ""
    if item["direct"]:
        return "work", "apply, direct work"
    if change and change["approved"]:
        if change["archived"]:
            return "work", "apply, summary written"
        if change["tasks"]:
            return (
                "work",
                f"apply, {change['tasks_reported']} of {change['tasks']} tasks reported",
            )
        return "work", "apply"
    if change and change["reviewed"]:
        count = change["questions"]
        asked = f", {count} question{'s' if count != 1 else ''}" if count else ""
        return "planning", f"proposed{asked}, waits for approval"
    return "planning", "propose not finished"


def cut(text, width):
    return text if len(text) <= width else text[: max(width - 1, 0)] + "…"


def render(rows, width):
    head = ["ID", "Status", "Now", "Work", "Depends on", "Item"]
    table = [head, *rows]
    widths = [max(len(row[col]) for row in table) for col in range(len(head))]
    if width:
        # Only the item's sentence, the last column, is cut to fit the line.
        widths[5] = max(width - sum(widths[:5]) - 2 * (len(head) - 1), len("Item"))
    lines = []
    for row in table:
        cells = [
            cut(cell, widths[col]).ljust(widths[col]) for col, cell in enumerate(row)
        ]
        lines.append("  ".join(cells).rstrip())
    lines.insert(1, "  ".join("-" * w for w in widths))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--width", type=int, help="fit the table to this many columns")
    parser.add_argument(
        "--json", action="store_true", help="print the same rows as JSON, for a program"
    )
    args = parser.parse_args()
    width = args.width or (
        shutil.get_terminal_size().columns if sys.stdout.isatty() else None
    )

    root = git("rev-parse", "--show-toplevel")
    if root is None:
        fail("not inside a git repository")
    # git reads paths such as `changes/` from the current folder, so work at the root.
    os.chdir(root.strip())
    notes = []
    if not fetch():
        notes.append("git fetch failed: the table shows origin as of the last fetch.")
    branch = default_branch()
    found = newest_plan(branch)
    if found is None:
        fail(
            f"origin/{branch} holds no docs/product/phase-<n>/plan.md. The queue of work "
            f"is the plan of the newest phase, which the owner writes. {FORM}"
        )
    path, phase = found
    plan = git("show", f"origin/{branch}:{path}")
    if plan is None:
        fail(f"cannot read {path} from origin/{branch}")
    items = parse_items(plan, path)

    if items:
        # One thread for each item: most of the time goes to waiting for the forge.
        with ThreadPoolExecutor(max_workers=len(items)) as pool:
            list(pool.map(lambda item: read_item(item, branch), items))
    for item in items:
        if int(item["id"].split("-")[1]) != phase:
            notes.append(
                f"{item['id']} stands in the plan of phase {phase}, and its ID names another phase."
            )
    unread = [item["id"] for item in items if item["prs"] is None]
    if unread:
        notes.append(
            f"The forge did not answer for {', '.join(unread)}: their rows show only what the branches hold."
        )

    done_ids = {item["id"] for item in items if item["merged"]}
    known = {item["id"] for item in items}
    rows, records, counts = [], [], dict.fromkeys(STATUSES, 0)
    for item in items:
        status, now = place(item, done_ids)
        counts[status] += 1
        for dep in item["depends"]:
            if dep not in known:
                notes.append(
                    f"{item['id']} depends on {dep}, which is not an item under `## Items`."
                )
        if item["code"] and item["code"] not in known:
            notes.append(
                f"{item['id']} names {item['code']} after `Code:`, which is not an item under `## Items`."
            )
        work = ", ".join(
            f"#{pr['number']} {pr['state'].lower()}" for pr in item["prs"] or []
        )
        if item["prs"] is None:
            work = "?"
        rows.append(
            [item["id"], status, now, work, ", ".join(item["depends"]), item["title"]]
        )
        records.append(
            {
                "id": item["id"],
                "status": status,
                "now": now,
                # What shows that a done item is built: the owner's "Built:" sentence
                # in the plan, or only a merged pull request on the forge.
                "done_by": ("sentence" if item["marked"] else "forge")
                if status == "done"
                else None,
                # None when the forge did not answer.
                "pull_requests": None
                if item["prs"] is None
                else [
                    {
                        "number": pr["number"],
                        "state": pr["state"].lower(),
                        "url": pr.get("url"),
                        "base": pr.get("baseRefName"),
                    }
                    for pr in item["prs"]
                ],
                "depends_on": item["depends"],
                "item": item["title"],
            }
        )

    sha = (git("rev-parse", "--short", f"origin/{branch}") or "").strip()
    if args.json:
        result = {
            "plan": path,
            "phase": phase,
            "branch": branch,
            "head": sha,
            "items": records,
            "counts": {status: counts[status] for status in STATUSES},
            "notes": notes,
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    print(f"Plan: {path} on origin/{branch} at {sha}")
    print()
    print("\n".join(render(rows, width)))
    print()
    totals = ", ".join(
        f"{counts[status]} {status}" for status in STATUSES if counts[status]
    )
    print(
        f"{len(items)} item{'s' if len(items) != 1 else ''}: {totals}"
        if items
        else "No items."
    )
    for note in notes:
        print(f"Note: {note}")


if __name__ == "__main__":
    main()
