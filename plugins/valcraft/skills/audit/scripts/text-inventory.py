#!/usr/bin/env python3
"""List the text of a repository that is written for agents, with its size.

The list is the scope of the first pass of the skill `audit`. It holds every
file that git tracks and that is text for a reader: the instructions for agents,
the files of skills, the rules of tools, the owner's documents under
docs/charter/ and docs/product/, every other document, and the `>` lines of the
Vard specification. It also counts the documents under changes/, which the
audit leaves out. The script reads the working tree and writes nothing.

Usage: python3 text-inventory.py [--json]
"""

import argparse
import json
import os
import subprocess
import sys
from typing import NoReturn

DOCUMENT = (".md", ".mdc", ".mdx", ".rst", ".adoc")
RULE_TEXT = DOCUMENT + (".txt",)
INSTRUCTIONS = {
    "agents.md",
    "agents.override.md",
    "claude.md",
    "gemini.md",
    "copilot-instructions.md",
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
}
RULE_FOLDERS = (
    ".cursor/",
    ".claude/",
    ".codex/",
    ".agents/",
    ".windsurf/",
    ".clinerules/",
    ".github/instructions/",
)
OWNERS = ("docs/charter/", "docs/product/")
LEFT_OUT = (("changes/", "a change folder is the record of one change"),)
GROUPS = [
    "instructions",
    "skills",
    "rules",
    "owner's documents",
    "documents",
    "specification prose",
]


def fail(message) -> NoReturn:
    print(f"text-inventory: {message}", file=sys.stderr)
    sys.exit(1)


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, check=False)
    if done.returncode != 0:
        fail(done.stderr.decode(errors="replace").strip() or "git failed")
    return done.stdout.decode()


def tracked(top):
    """Each tracked path under the top folder."""
    return sorted(set(filter(None, git("-C", top, "ls-files", "-z").split("\0"))))


def group_of(path, skill_folders):
    """The group of a path, or None for a file that is no text for a reader.

    A file under a folder of the owner's documents is one of them whatever its
    name, so that the audit never treats it as a file that it may ask to change.
    """
    lower = path.lower()
    name = lower.rsplit("/", 1)[-1]
    if lower.endswith(".vard"):
        return "specification prose"
    if name in INSTRUCTIONS:
        group = "instructions"
    elif lower.endswith(DOCUMENT) and any(path.startswith(f) for f in skill_folders):
        group = "skills"
    elif lower.endswith(RULE_TEXT) and any(
        lower.startswith(f) or f"/{f}" in lower for f in RULE_FOLDERS
    ):
        group = "rules"
    elif lower.endswith(DOCUMENT):
        group = "documents"
    else:
        return None
    return "owner's documents" if path.startswith(OWNERS) else group


def measure(top, path, group):
    """The bytes and the lines of a file, or of its `>` lines for a .vard file."""
    with open(os.path.join(top, path), "rb") as handle:
        lines = handle.read().splitlines(keepends=True)
    if group == "specification prose":
        lines = [line for line in lines if line.lstrip().startswith(b">")]
    return sum(len(line) for line in lines), len(lines)


def inventory(top):
    paths = tracked(top)
    skill_folders = sorted(
        path[: -len("SKILL.md")] for path in paths if path.endswith("/SKILL.md")
    )
    rows, left_out = [], []
    for path in paths:
        group = group_of(path, skill_folders)
        if group is None:
            continue
        reason = next(
            (why for prefix, why in LEFT_OUT if path.startswith(prefix)), None
        )
        if reason and group != "specification prose":
            left_out.append({"path": path, "reason": reason})
            continue
        full = os.path.join(top, path)
        if os.path.islink(full):
            rows.append({"group": group, "path": path, "link": os.readlink(full)})
            continue
        if not os.path.isfile(full):
            continue  # tracked, and deleted in the working tree
        size, lines = measure(top, path, group)
        if size:
            rows.append({"group": group, "path": path, "bytes": size, "lines": lines})
    rows.sort(
        key=lambda row: (GROUPS.index(row["group"]), -row.get("bytes", 0), row["path"])
    )
    return rows, left_out


def render(rows, left_out):
    out = []
    for group in GROUPS:
        members = [row for row in rows if row["group"] == group]
        if not members:
            continue
        total = sum(row.get("bytes", 0) for row in members)
        note = ", the `>` lines of each file" if group == "specification prose" else ""
        out.append(f"{group}: {len(members)} files, {total} bytes{note}")
        for row in members:
            if "link" in row:
                out.append(f"  {'link':>8}        {row['path']} -> {row['link']}")
            else:
                out.append(f"  {row['bytes']:>8} {row['lines']:>6} {row['path']}")
        out.append("")
    total = sum(row.get("bytes", 0) for row in rows)
    out.append(
        f"total: {len(rows)} files, {total} bytes. The columns are bytes, lines, and path."
    )
    if left_out:
        out.append("")
        out.append(f"left out: {len(left_out)} files")
        for prefix, why in LEFT_OUT:
            count = sum(1 for row in left_out if row["path"].startswith(prefix))
            if count:
                out.append(f"  {count:>8} under {prefix}: {why}")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print the rows as JSON")
    args = parser.parse_args()
    top = git("rev-parse", "--show-toplevel").strip()
    rows, left_out = inventory(top)
    if args.json:
        print(json.dumps({"files": rows, "left_out": left_out}, indent=2))
    else:
        print(render(rows, left_out))


if __name__ == "__main__":
    main()
