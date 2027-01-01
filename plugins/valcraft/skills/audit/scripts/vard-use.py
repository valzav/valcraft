#!/usr/bin/env python3
"""Print what a project uses of Vard, declaration by declaration.

The table is the start of the second pass of the skill `audit`. It joins four
sources: `vard.toml`, the graph of `vard graph`, the plan of `vard cases`, and the
tracked files that name a Vard command. It judges nothing: it shows which
events have a scenario, an element, and a case, which states the state map
reads, what `[drive]` and `[plugins]` turn on, and where the repository names
each command. The script runs `vard graph` and `vard cases`, which write nothing,
and writes nothing itself.

Usage: uv run --project "$VARD" python vard-use.py [--json]

`uv run` gives it Python 3.11 or later, and puts the `vard` of the same environment on
`PATH`. In a project that runs Vard from its own pin, leave `--project "$VARD"` out.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from typing import NoReturn

try:
    import tomllib
except ImportError:  # Python before 3.11
    print(
        "vard-use: this Python has no tomllib. Run it with uv run, as the skill audit says.",
        file=sys.stderr,
    )
    sys.exit(2)

COMMANDS = [
    "check",
    "scenarios",
    "drive",
    "verify",
    "decide",
    "compare",
    "snapshot",
    "cases",
    "journeys",
    "generate",
    "graph",
    "requirements",
    "docs",
]
NAMES = re.compile(r"\bvard\s+(" + "|".join(COMMANDS) + r")\b")
DRIVE_KEYS = ["map", "read", "load", "send", "perform", "sqlite"]
HISTORY = "changes/"


def fail(message) -> NoReturn:
    print(f"vard-use: {message}", file=sys.stderr)
    sys.exit(2)


def project_folder():
    """The nearest folder at or above the current one that holds vard.toml."""
    folder = os.getcwd()
    while True:
        if os.path.isfile(os.path.join(folder, "vard.toml")):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            fail("no vard.toml here or above. The project has no Vard specification.")
        folder = parent


def vard(folder, *args):
    """The JSON that a Vard command prints, or the text of its error."""
    done = subprocess.run(
        ["vard", *args], cwd=folder, capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        return None, done.stderr.strip() or f"exit {done.returncode}"
    try:
        return json.loads(done.stdout), None
    except ValueError:
        return None, "its output is not JSON"


def kind_of(node_id):
    return node_id.split("#", 1)[1].split(".", 1)[0] if "#" in node_id else "file"


def declared_element(node_id):
    """Whether a node is an element that a file declares at its top.

    The graph also has a node for each element term of a description, such as
    `specs/ui_kit.vard#element.form`. A declared element has its kind before its
    name, as `specs/ui.vard#element.form.NewCustomerForm`, and only it is a part
    of the project's interface.
    """
    return kind_of(node_id) == "element" and "." in node_id.split("#element.", 1)[1]


def place(node):
    return f"{node['source_file']}:{node['source_location'].lstrip('L')}"


def named_commands(folder):
    """For each Vard command, the tracked files of the repository that name it.

    The paths start at the top of the repository, which may lie above the folder
    of vard.toml: a file there may run a command in the project. Returns the files
    with the count of their lines that name the command, and the folder of
    changes that is not read.
    """
    top = subprocess.run(
        ["git", "-C", folder, "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if top.returncode != 0:
        return None, None
    top = os.path.realpath(top.stdout.strip())
    inside = os.path.relpath(os.path.realpath(folder), top)
    history = HISTORY if inside == "." else f"{inside}/{HISTORY}"
    listing = subprocess.run(
        ["git", "-C", top, "ls-files", "-z"], capture_output=True, check=False
    )
    if listing.returncode != 0:
        return None, None
    found = {command: {} for command in COMMANDS}
    for path in sorted(set(filter(None, listing.stdout.decode().split("\0")))):
        if path.startswith(history):
            continue
        try:
            with open(os.path.join(top, path), encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError):
            continue  # a deleted file, a link to a folder, or a file that is no text
        for line in text.splitlines():
            for command in set(NAMES.findall(line)):
                found[command][path] = found[command].get(path, 0) + 1
    return found, history


def event_sent(plan, nodes, sends, element_id, name):
    """The id of the event of that name that an element of the plan sends.

    The plan names an event without its file, and two files may each declare
    an event of one name. The graph ties each declared element to the events
    that it and the elements inside it send, so the element decides. Returns
    None when the graph gives no such event, or more than one.
    """
    elements = {element["id"]: element for element in plan["elements"]}
    element = elements.get(element_id)
    while element and "name" not in element:
        element = elements.get(element.get("inside"))
    if not element:
        return None
    declared = {
        node_id
        for node_id, node in nodes.items()
        if declared_element(node_id)
        and node["source_file"] == element["file"]
        and node["label"] == element["name"]
    }
    found = {
        edge["target"]
        for edge in sends
        if edge["source"] in declared and nodes[edge["target"]]["label"] == name
    }
    return found.pop() if len(found) == 1 else None


def collect(folder):
    try:
        with open(os.path.join(folder, "vard.toml"), "rb") as handle:
            config = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as error:
        fail(f"vard.toml could not be read: {error}")
    project = config.get("project")
    if project is not None and not isinstance(project, dict):
        fail("`project` of vard.toml is no table.")
    if not project:
        fail(
            "vard.toml has no [project] table. The project has no root: `spec` writes one."
        )

    graph, problem = vard(folder, "graph")
    if graph is None:
        fail(f"`vard graph` gave no graph, so nothing is computed:\n{problem}")
    cases, cases_problem = vard(folder, "cases")

    nodes = {node["id"]: node for node in graph["nodes"]}
    by_relation = {}
    for edge in graph["edges"]:
        by_relation.setdefault(edge["relation"], []).append(edge)

    def count_into(relation, target):
        return sum(
            1 for edge in by_relation.get(relation, []) if edge["target"] == target
        )

    drive = config.get("drive")
    states_read = None
    map_problem = None
    if drive and drive.get("map"):
        try:
            with open(os.path.join(folder, drive["map"]), "rb") as handle:
                states_read = set(tomllib.load(handle).get("states", {}))
        except (OSError, tomllib.TOMLDecodeError) as error:
            map_problem = str(error)

    counts = {"cases": {}, "uncovered": {}}
    unplaced = {"cases": 0, "uncovered": 0}
    if cases is not None:
        sends = by_relation.get("sends", [])
        entries = [
            ("cases", case["path"][-1]["element"], case["sends"]["event"])
            for case in cases["cases"]
        ] + [
            ("uncovered", entry["element"], entry["event"])
            for entry in cases["uncovered"]
        ]
        for part, element_id, name in entries:
            event = event_sent(cases, nodes, sends, element_id, name)
            if event is None:
                unplaced[part] += 1
            else:
                counts[part][event] = counts[part].get(event, 0) + 1

    events = []
    for node_id, node in nodes.items():
        if kind_of(node_id) != "event":
            continue
        row = {
            "event": node["label"],
            "place": place(node),
            "scenarios": count_into("tests", node_id),
            "elements": count_into("sends", node_id),
        }
        if cases is not None:
            row["cases"] = counts["cases"].get(node_id, 0)
            row["uncovered"] = counts["uncovered"].get(node_id, 0)
        events.append(row)

    states = []
    for node_id, node in nodes.items():
        if kind_of(node_id) != "state":
            continue
        row = {
            "state": node["label"],
            "place": place(node),
            "written_by": count_into("writes", node_id),
        }
        if states_read is not None:
            row["in_state_map"] = node["label"] in states_read
        states.append(row)

    named, history = named_commands(folder)
    generated = {}
    listed = os.path.join(folder, "vard.generated.json")
    if os.path.isfile(listed):
        try:
            with open(listed, encoding="utf-8") as handle:
                generated = {
                    name: len(files) for name, files in json.load(handle).items()
                }
        except (OSError, ValueError, AttributeError, TypeError):
            generated = None

    return {
        "folder": folder,
        "project": {
            "notation": project.get("notation"),
            "roots": project.get("roots", []),
            "files": sum(1 for node_id in nodes if kind_of(node_id) == "file"),
        },
        "drive": None
        if drive is None
        else {
            "keys": [key for key in DRIVE_KEYS if key in drive],
            "failing": [
                {key: entry.get(key) for key in ("file", "scenario", "line", "reason")}
                for entry in drive.get("failing", [])
            ],
            "map_problem": map_problem,
        },
        "plugins": {name: None for name in config.get("plugins", {})}
        if generated is None
        else {name: generated.get(name, 0) for name in config.get("plugins", {})},
        "events": events,
        "states": states,
        "journeys": sum(1 for node_id in nodes if kind_of(node_id) == "journey"),
        "elements": sum(1 for node_id in nodes if declared_element(node_id)),
        "cases_problem": cases_problem,
        "uncovered": [] if cases is None else cases["uncovered"],
        "unplaced": unplaced,
        "named": named,
        "not_read": history,
    }


def table(rows, header):
    widths = [
        max(len(str(row[i])) for row in [header, *rows]) for i in range(len(header))
    ]
    lines = []
    for row in [header, *rows]:
        cells = [str(cell).ljust(width) for cell, width in zip(row, widths)]
        lines.append("  " + "  ".join(cells).rstrip())
    return lines


def render(facts):
    project, drive = facts["project"], facts["drive"]
    out = [f"Vard use of {os.path.basename(facts['folder'])}", "", "vard.toml"]
    out.append(
        f"  [project]  notation {project['notation']}, roots {', '.join(project['roots'])}, "
        f"{project['files']} files in the graph"
    )
    if drive is None:
        out.append("  [drive]    absent: `vard drive` cannot run the implementation")
    else:
        absent = [
            key for key in ("load", "send", "perform") if key not in drive["keys"]
        ]
        line = f"  [drive]    {', '.join(drive['keys']) or 'no key'}"
        if absent:
            line += f"; absent: {', '.join(absent)}"
        out.append(line)
        if drive["map_problem"]:
            out.append(
                f"             the state map could not be read: {drive['map_problem']}"
            )
        out.append(f"             lines known to fail: {len(drive['failing'])}")
        for entry in drive["failing"]:
            where = entry["line"] or "the correct case"
            out.append(
                f"               {entry['file']}: {entry['scenario']}: {where}"
                f" ({entry['reason']})"
            )
    if not facts["plugins"]:
        out.append("  [plugins]  absent: `vard generate` writes no file of the project")
    else:
        parts = [
            f"{name} ({'list not readable' if count is None else f'{count} generated files'})"
            for name, count in facts["plugins"].items()
        ]
        out.append(f"  [plugins]  {', '.join(parts)}")

    out += ["", f"Events: {len(facts['events'])}"]
    has_cases = facts["cases_problem"] is None
    header = ["event", "declared at", "scenarios", "elements that send it"]
    if has_cases:
        header += ["cases", "uncovered"]
    rows = []
    for row in facts["events"]:
        cells = [row["event"], row["place"], row["scenarios"], row["elements"]]
        if has_cases:
            cells += [row["cases"], row["uncovered"]]
        rows.append(cells)
    if rows:
        out += table(rows, header)
    for part, what in (("cases", "cases"), ("uncovered", "uncovered entries")):
        if facts["unplaced"][part]:
            out.append(
                f"  {facts['unplaced'][part]} {what} of the plan are in no row: the graph"
                " does not tie their element to one event of that name"
            )
    if not has_cases:
        out.append(
            f"  `vard cases` gave no plan, so no case is counted: {facts['cases_problem']}"
        )

    out += ["", f"States: {len(facts['states'])}"]
    header = ["state", "declared at", "events that write it"]
    with_map = any("in_state_map" in row for row in facts["states"])
    if with_map:
        header.append("in the state map")
    rows = []
    for row in facts["states"]:
        cells = [row["state"], row["place"], row["written_by"]]
        if with_map:
            cells.append("yes" if row["in_state_map"] else "no")
        rows.append(cells)
    if rows:
        out += table(rows, header)

    out += [
        "",
        f"Declared elements: {facts['elements']}. Journeys: {facts['journeys']}.",
    ]

    if facts["uncovered"]:
        out += ["", f"Uncovered, as `vard cases` lists it: {len(facts['uncovered'])}"]
        for entry in facts["uncovered"]:
            what = (
                f"code {entry['code']} of {entry['event']}"
                if entry.get("code")
                else entry["event"]
            )
            reason = entry.get("reason")
            if isinstance(reason, list):
                reason = "; ".join(reason)
            out.append(f"  {entry['file']}:{entry['line']}: {what}: {reason}")

    out += ["", "Tracked files that name a Vard command, with the lines that name it"]
    if facts["named"] is None:
        out.append("  not computed: the folder is in no git repository")
    else:
        width = max(len(command) for command in COMMANDS)
        for command in COMMANDS:
            files = facts["named"][command]
            listed = ", ".join(f"{path} ({count})" for path, count in files.items())
            out.append(f"  {command.ljust(width)}  {listed or 'none'}")
        out.append(
            f"  Paths start at the top of the repository. Files under {facts['not_read']}"
            " are not read. A file that names a command may not run it."
        )
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print the facts as JSON")
    args = parser.parse_args()
    if not shutil.which("vard"):
        fail("no vard on PATH. Run this program with uv run, as the skill audit says.")
    facts = collect(project_folder())
    print(json.dumps(facts, indent=2) if args.json else render(facts))


if __name__ == "__main__":
    main()
