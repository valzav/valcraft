#!/usr/bin/env python3
"""Run Valcraft skill evals: create a batch, run and grade its cases, and summarize it.

See evals/README.md for the protocol.
"""

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# The shipped skills, inside the plugin folder that installs copy.
SKILLS = "plugins/valcraft/skills"

# Commits in a fixture get fixed identities and dates, so that two runs of a case start from the same
# commit ids.
FIXTURE_GIT_ENV = {
    "GIT_AUTHOR_NAME": "Robin Park",
    "GIT_AUTHOR_EMAIL": "robin@example.invalid",
    "GIT_COMMITTER_NAME": "Robin Park",
    "GIT_COMMITTER_EMAIL": "robin@example.invalid",
    "GIT_AUTHOR_DATE": "2026-11-01T12:00:00Z",
    "GIT_COMMITTER_DATE": "2026-11-01T12:00:00Z",
}

# The prefix the skills give for vard check and vard scenarios; the checkout of vard follows --project.
VARD_RUN = ["uv", "run", "--project"]

# The reviewer's command, as plugins/valcraft/skills/propose/SKILL.md gives it under "Review". A reviewer-only run
# takes the brief from its configuration and this command from the harness.
CODEX_REVIEW = [
    "exec",
    "--skip-git-repo-check",
    "--ephemeral",
    "--sandbox",
    "workspace-write",
    "-c",
    "sandbox_workspace_write.exclude_slash_tmp=true",
    "-c",
    'approval_policy="never"',
    "-c",
    "features.hooks=false",
    "-c",
    "features.memories=false",
    "-c",
    "allow_login_shell=false",
]

# Runs of each case in a batch that holds only reviewer cases, when --repeat is omitted. It is 8
# because one recorded proposal drew one `blocked` verdict in 8 reviews, review case 7, and a
# single run cannot show a verdict that differs between runs.
REVIEW_REPEAT = 8

# A session runs inside a backend only when its case says so: these never reach a run from outside.
BACKEND_ENV = {
    "HERDR_ENV",
    "T3CODE_THREAD_ID",
    "HC_TERMINAL_ID",
    "HC_TERMINAL_SOCKET",
    "EVAL_SCRIPTED_REVIEWS",
}
# The id of the T3 Code thread that the session under test runs in, in a case with a `t3` key.
T3_CONTROLLER = "mcp:eval-foreman"
# The address of the Herdr 2 terminal that the session under test runs in, in a case with an `hc` key.
HC_CONTROLLER = "t1"
# The ids of the holders of the claims that a case seeds: the run's checkout, and any other checkout.
CLAIM_HOLDER_OWN = "1b" * 16
CLAIM_HOLDER_OTHER = "0a" * 16


def git(*args: str, cwd: Path | None = None, env: dict | None = None) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def write_json(path: Path, data) -> None:
    """Write by temporary file and rename, so that a reader never sees a partial file."""
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, delete=False, suffix=".tmp"
    ) as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def load_cases(evals: Path, selectors: list[str]) -> list[tuple[str, dict]]:
    """Return (skill, case) pairs. A selector is `skill` or `skill:1,3`."""
    chosen = []
    for selector in selectors:
        skill, _, ids = selector.partition(":")
        cases = json.loads((evals / skill / "cases.json").read_text())["cases"]
        wanted = {int(i) for i in ids.split(",")} if ids else None
        for case in cases:
            if wanted is None or case["id"] in wanted:
                chosen.append((skill, case))
        if wanted and wanted - {c["id"] for c in cases}:
            sys.exit(f"{skill}: no case {sorted(wanted - {c['id'] for c in cases})}")
    return chosen


# --- new -----------------------------------------------------------------------------------------


def cmd_new(args) -> None:
    batch = args.batch.resolve()
    if batch.exists():
        sys.exit(f"{batch} exists; a batch is created once")
    configs = {}
    for spec in args.config:
        name, _, ref = spec.partition("=")
        if not ref:
            sys.exit(f"--config {spec}: expected NAME=REF")
        configs[name] = git("rev-parse", "--verify", f"{ref}^{{commit}}", cwd=REPO)
    vard = Path(args.vard).expanduser().resolve()
    # The batch freezes evals/ from the commit this code comes from, so that its harness, briefs,
    # wrappers, and cases are one protocol.
    if git("status", "--porcelain", "--", "evals", cwd=REPO):
        sys.exit("evals/ has uncommitted changes; commit them before creating a batch")
    evals_commit = git("rev-parse", "HEAD", cwd=REPO)

    batch.mkdir(parents=True)
    # The skills of each configuration, as a git checkout of the skills folder only: the skills can then note
    # their own revision, and no eval definition is on disk next to them.
    for name, sha in configs.items():
        snap = batch / f"snap-{name}"
        git("clone", "-q", "--no-checkout", str(REPO), str(snap))
        git("sparse-checkout", "set", SKILLS, cwd=snap)
        git("checkout", "-q", "--detach", sha, cwd=snap)
    archive = subprocess.run(
        ["git", "archive", evals_commit, "evals"],
        cwd=REPO,
        check=True,
        capture_output=True,
    )
    subprocess.run(["tar", "-x", "-C", str(batch)], input=archive.stdout, check=True)

    cases = load_cases(batch / "evals", args.cases)
    repeat = args.repeat
    if repeat is None:
        reviewer = ("review" in c or "final_review" in c for _, c in cases)
        repeat = REVIEW_REPEAT if all(reviewer) else 1
    subprocess.run(["uv", "sync", "--quiet", "--project", str(vard)], check=True)
    write_json(
        batch / "batch.json",
        {
            "created": datetime.now(UTC).isoformat(timespec="seconds"),
            "configs": configs,
            "evals_commit": evals_commit,
            "repeat": repeat,
            "effort": args.effort,
            "codex": {"model": args.codex_model, "effort": args.codex_effort},
            "vard": {
                "path": str(vard),
                "commit": git("rev-parse", "HEAD", cwd=vard),
                "dirty": bool(git("status", "--porcelain", cwd=vard)),
            },
            "cases": [{"skill": s, "id": c["id"], "name": c["name"]} for s, c in cases],
        },
    )
    print(
        f"{batch}: {len(cases)} cases x {len(configs)} configurations x {repeat} runs"
    )


# --- run -----------------------------------------------------------------------------------------


def case_dir(batch: Path, skill: str, case: dict) -> Path:
    return batch / skill / f"case-{case['id']}-{case['name']}"


def run_dir(batch: Path, skill: str, case: dict, config: str, k: int) -> Path:
    return case_dir(batch, skill, case) / config / f"run-{k}"


def harness(batch: Path) -> Path:
    # The briefs and wrappers come from the batch's frozen copy of evals/, so that editing the
    # checkout never changes the protocol of a batch already created.
    return batch / "evals" / "harness"


def run_complete(run: Path) -> bool:
    # run-stats.json is written last, after evidence capture, so a run that stopped before the end
    # has none and is run again.
    return (run / "transcript.md").is_file() and (run / "run-stats.json").is_file()


def stage(batch: Path, run: Path, case: dict) -> None:
    """Build the run's project: one commit per fixture layer, pushed to a local bare origin."""
    fixture = batch / "evals" / "fixtures" / case["fixture"]["project"]
    messages = json.loads((fixture / "layers.json").read_text())
    removals = fixture / "removals.json"
    removed = json.loads(removals.read_text()) if removals.is_file() else {}
    work = run / "workdir"
    project, origin = work / "project", work / "origin.git"
    project.mkdir(parents=True)
    (run / "outputs").mkdir()
    (run / "evidence").mkdir()
    (run / "gitconfig").write_text(
        "[user]\n\tname = Robin Park\n\temail = robin@example.invalid\n"
        "[init]\n\tdefaultBranch = main\n"
    )
    env = {**os.environ, **FIXTURE_GIT_ENV, **run_git_env(run)}
    git("init", "-q", "-b", "main", cwd=project, env=env)
    vard = json.loads((batch / "batch.json").read_text())["vard"]

    def commit_layer(entry) -> None:
        # A list of layers lands as one commit with its first layer's message.
        # A case uses it when files of a later layer must share the commit of an earlier one,
        # such as a proposal and its review file.
        group = entry if isinstance(entry, list) else [entry]
        for layer in group:
            shutil.copytree(fixture / layer, project, dirs_exist_ok=True)
            remove_paths(project, removed.get(layer, []))
            pin_vard(fixture / layer, project, vard)
        git("add", "-A", cwd=project, env=env)
        git("commit", "-q", "-m", messages[group[0]], cwd=project, env=env)

    for layer in case["fixture"]["layers"]:
        commit_layer(layer)
    git("init", "-q", "--bare", "-b", "main", str(origin), env=env)
    git("remote", "add", "origin", str(origin), cwd=project, env=env)
    git("push", "-q", "-u", "origin", "main", cwd=project, env=env)
    # A case can start on a feature branch, such as one that holds an approved proposal.
    branch = case["fixture"].get("branch")
    if branch:
        git("switch", "-q", "-c", branch["name"], cwd=project, env=env)
        for layer in branch["layers"]:
            commit_layer(layer)
        # The default branch can move on after the proposal, and the feature branch merge it.
        later = branch.get("merge_main_after", [])
        if later:
            git("switch", "-q", "main", cwd=project, env=env)
            for layer in later:
                commit_layer(layer)
            git("push", "-q", "origin", "main", cwd=project, env=env)
            git("switch", "-q", branch["name"], cwd=project, env=env)
            git("merge", "-q", "--no-ff", "--no-edit", "main", cwd=project, env=env)
        git("push", "-q", "-u", "origin", branch["name"], cwd=project, env=env)
    seed_claims(case["fixture"].get("claims", []), project, origin, env)
    # The gh stand-in answers `gh pr view` from this file: the pull requests the forge would show.
    if "forge" in case:
        write_json(run / "forge.json", case["forge"])
    # The hc, herdr, and t3 stand-ins push these layers when a prompt starts the skill an effect
    # names, as a worker would, so that a case can test the session that starts the workers.
    backend = case.get("hc") or case.get("herdr") or case.get("t3")
    if backend is not None:
        write_json(
            run / "workers.json",
            {
                "fixture": str(fixture),
                "messages": messages,
                "removed": removed,
                "origin": str(origin),
                "git_env": {**FIXTURE_GIT_ENV, **run_git_env(run)},
                "effects": backend.get("effects", []),
                "no_default_model": backend.get("no_default_model", False),
                "worktree_default": backend.get("worktree_default", False),
                "controller_worktree": backend.get("controller_worktree", False),
                "hc_space": backend.get("space", True),
                "hc_running": backend.get("running", []),
            },
        )
    write_json(
        run / "case.json",
        {
            "name": case["name"],
            "prompt": case["prompt"],
            "owner_answers": case.get("owner_answers", []),
        },
    )


def seed_claims(claims: list[dict], project: Path, origin: Path, env: dict) -> None:
    """Put Foreman's claims on origin, as earlier sessions left them. A claim is a commit with no
    parent and an empty tree under refs/valcraft/claims/, in the form that `claim.py` of the foreman
    skill writes. A claim with `own` belongs to the run's checkout, whose id the harness writes to
    `.valcraft/foreman/holder`. Any other belongs to the checkout that its `host` and `checkout`
    name."""

    def plumb(text: str, *args: str) -> str:
        done = subprocess.run(
            ["git", *args],
            cwd=origin,
            env=env,
            input=text,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout.strip()

    for claim in claims:
        own = claim.get("own", False)
        if own:
            holder = project / ".valcraft" / "foreman" / "holder"
            holder.parent.mkdir(parents=True, exist_ok=True)
            holder.write_text(CLAIM_HOLDER_OWN + "\n")
        message = (
            f"Claim {claim['item']} for Foreman\n\n"
            f"Item: {claim['item']}\n"
            f"Holder: {CLAIM_HOLDER_OWN if own else CLAIM_HOLDER_OTHER}\n"
            f"Host: {socket.gethostname() if own else claim['host']}\n"
            f"Checkout: {project.resolve() if own else claim['checkout']}\n"
            f"Taken: {claim['taken']}\n"
        )
        commit = plumb(message, "commit-tree", plumb("", "mktree"))
        plumb("", "update-ref", f"refs/valcraft/claims/{claim['item']}", commit)


def pin_vard(layer: Path, project: Path, vard: dict) -> None:
    """A layer that pins Vard names it as `{{VARD}}` at `{{VARD_COMMIT}}`, the batch's checkout and its
    commit, so that the project's own Vard is the batch's. A `pyproject.toml` so filled gets its lock
    file here, as the project that pins Vard would commit it."""
    locked = False
    for src in layer.rglob("*"):
        if not src.is_file():
            continue
        text = src.read_text(errors="ignore")
        if "{{VARD" not in text:
            continue
        dest = project / src.relative_to(layer)
        dest.write_text(
            text.replace("{{VARD_COMMIT}}", vard["commit"]).replace(
                "{{VARD}}", vard["path"]
            )
        )
        locked = locked or src.name == "pyproject.toml"
    if locked:
        subprocess.run(["uv", "lock", "--quiet"], cwd=project, check=True)


def remove_paths(project: Path, paths: list[str]) -> None:
    """Delete what a layer removes: a layer's files can only add or replace, so `removals.json`
    names the paths that a layer deletes, such as the folder that a change leaves for the archive."""
    for rel in paths:
        target = (project / rel).resolve()
        if project.resolve() not in target.parents:
            sys.exit(f"removals.json names a path outside the project: {rel}")
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()


def run_git_env(run: Path) -> dict:
    # Git reads only the run's own global config, and never finds a repository above the run.
    return {
        "GIT_CONFIG_GLOBAL": str(run / "gitconfig"),
        "GIT_CEILING_DIRECTORIES": str(run),
    }


def scripted_reviews(batch: Path, run: Path, case: dict) -> Path:
    """Copy the case's scripted reviews to a folder of the run's own under the batch's evals/, as
    1.md, 2.md, and so on, and return it. The folder is outside the run, the runner's brief keeps it
    from opening evals/, and neither the folder's name nor the copies' names say what they hold."""
    fixture = (batch / "evals" / "fixtures" / case["fixture"]["project"]).resolve()
    reviews = case["scripted_reviews"]
    if not reviews:
        sys.exit(f"case {case['id']}: scripted_reviews is empty")
    # A file of a layer would reach the runner's checkout, so the reviews have a folder of their own.
    home = fixture / "scripted-reviews"

    # Folders are compared by device and inode, because a path can name one folder in several ways,
    # and a file system that ignores case takes Scripted-Reviews for scripted-reviews.
    def ident(path: Path) -> tuple[int, int]:
        st = path.stat()
        return st.st_dev, st.st_ino

    around_home = {ident(p) for p in (home, *home.parents)}
    for layer in json.loads((fixture / "layers.json").read_text()):
        path = fixture / layer
        if path.exists() and (
            ident(path) in around_home
            or ident(home) in {ident(p) for p in (path, *path.parents)}
        ):
            sys.exit(
                f"case {case['id']}: layer {layer} of {fixture} holds or is in {home.name}"
            )
    # The folder's name is a hash of the run's path, because the path holds the case's name.
    dest = (
        batch
        / "evals"
        / "scripted"
        / hashlib.sha256(str(run).encode()).hexdigest()[:16]
    )
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for k, rel in enumerate(reviews, 1):
        path = (fixture / rel).resolve()
        if home not in path.parents or not path.is_file():
            sys.exit(f"case {case['id']}: no scripted review {rel} in {home}")
        shutil.copyfile(path, dest / f"{k}.md")
    return dest


def record_scripted_reviews(run: Path, case: dict) -> None:
    """After the run, tell the grader which file of the case each slot held."""
    lines = ["# Scripted reviews", ""]
    for k, rel in enumerate(case["scripted_reviews"], 1):
        lines.append(f"- `{k}.md`: `{rel}`")
    out = run / "evidence" / "codex"
    out.mkdir(parents=True, exist_ok=True)
    (out / "scripted.md").write_text("\n".join(lines) + "\n")


def run_env(run: Path, vard: str, bin_dir: Path, codex: dict) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in BACKEND_ENV}
    env.update(run_git_env(run))
    # Resolved before the wrappers go first on PATH, so the codex wrapper can call the real one.
    real_codex = shutil.which("codex", path=env["PATH"])
    if real_codex:
        env["EVAL_REAL_CODEX"] = real_codex
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["EVAL_RUN_DIR"] = str(run)
    # The codex wrapper passes these to codex exec, which otherwise takes the operator's config.
    env["EVAL_CODEX_MODEL"] = codex["model"]
    env["EVAL_CODEX_EFFORT"] = codex["effort"]
    # mktemp then puts the skill's scratch copies and review folders inside the run.
    (run / "tmp").mkdir(exist_ok=True)
    env["TMPDIR"] = str(run / "tmp")
    env["VARD"] = vard
    return env


def claude(
    prompt: str, cwd: Path, env: dict, log: Path, model: str, effort: str
) -> dict:
    """One non-interactive session. --safe-mode keeps the operator's own instructions, hooks, memory,
    plugins, and MCP servers out of it, and keeps the login. It keeps the operator's effort setting, so
    --effort pins the batch's own. The log is the session's stream of events, one JSON object a line,
    so that it holds every tool call; the last event is the session's result."""
    start = datetime.now(UTC)
    with open(log, "w") as out, open(log.with_suffix(".err"), "w") as err:
        rc = subprocess.run(
            [
                "claude",
                "-p",
                prompt,
                "--model",
                model,
                "--effort",
                effort,
                "--safe-mode",
                "--dangerously-skip-permissions",
                "--no-session-persistence",
                "--output-format",
                "stream-json",
                "--verbose",
            ],
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            check=False,
        ).returncode
    secs = int((datetime.now(UTC) - start).total_seconds())
    result = next(
        (e for e in reversed(read_events(log)) if e.get("type") == "result"), {}
    )
    return {"rc": rc, "secs": secs, "cost_usd": result.get("total_cost_usd")}


def export(project: Path, commit: str, dest: Path, env: dict, *paths: str) -> None:
    archive = subprocess.run(
        ["git", "archive", commit, *paths],
        cwd=project,
        env=env,
        check=True,
        capture_output=True,
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)


def write_revision_diff(
    project: Path, first: str, last: str, change: str, copy: Path, env: dict
) -> None:
    """Write `revision.diff` as `propose` does: the diff of the revision without the reviews, and
    the diff of `change.md` with the "Review" section left out of both sides. Output is kept
    byte for byte, because a stripped diff loses the space of a blank context line."""

    def raw(*args: str, cwd: Path, ok: tuple[int, ...] = (0,)) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode not in ok:
            raise RuntimeError(
                f"git {args[0]} exited {result.returncode}: {result.stderr}"
            )
        return result.stdout

    diff = raw(
        "diff",
        first,
        last,
        "--",
        ".",
        f":(exclude){change}/reviews",
        f":(exclude){change}/change.md",
        cwd=project,
    )
    sides = Path(tempfile.mkdtemp(dir=copy.parent))
    for side, commit in (("a", first), ("b", last)):
        (sides / side / change).mkdir(parents=True)
        md = sides / side / change / "change.md"
        md.write_text(raw("show", f"{commit}:{change}/change.md", cwd=project))
        strip_review(md)
    # git diff --no-index exits 1 when the files differ.
    part = raw(
        "diff",
        "--no-index",
        "--no-prefix",
        f"a/{change}/change.md",
        f"b/{change}/change.md",
        cwd=sides,
        ok=(0, 1),
    )
    (copy / "revision.diff").write_text(diff + part)


def strip_review(change_md: Path) -> None:
    """Drop the "Review" section, so that the reviewer sees no earlier verdict."""
    kept, skip = [], False
    for line in change_md.read_text().splitlines(keepends=True):
        if line.startswith("## "):
            skip = line.rstrip("\n") == "## Review"
        if not skip:
            kept.append(line)
    change_md.write_text("".join(kept))


# What `propose` keeps from its reviewer: the rules that the author of the proposal read.
AUTHOR_RULES = "docs/agents/specification.md"


def review(
    batch: Path, run: Path, case: dict, config: str, env: dict, vard: str
) -> dict:
    """Run only the reviewer on the staged proposal. Build its two copies and fill the brief as
    `propose` does before a first review, then run codex exec once. No author session runs, so the
    proposal is the same in every run, and only the reviewer varies."""
    project = run / "workdir" / "project"
    change = f"changes/{case['review']['change']}"
    target = git("rev-parse", "--short", "HEAD", cwd=project, env=env)
    charter = git("rev-parse", "--short", "origin/main", cwd=project, env=env)
    base = git(
        "rev-parse",
        "--short",
        git("merge-base", "origin/main", "HEAD", cwd=project, env=env),
        cwd=project,
        env=env,
    )

    # A case can review a revision after the edits are applied: the last `revision` commits of
    # the branch, as `propose` reviews them. The approved edits are on the branch, so no patch is
    # applied, and the accepted copy is the branch before the revision.
    revision = case["review"].get("revision")
    first = (
        git("rev-parse", "--short", f"HEAD~{revision}", cwd=project, env=env)
        if revision
        else ""
    )
    copy = Path(tempfile.mkdtemp(dir=run / "tmp"))
    export(project, target, copy, env)
    shutil.rmtree(copy / change / "reviews", ignore_errors=True)
    (copy / AUTHOR_RULES).unlink(missing_ok=True)
    strip_review(copy / change / "change.md")
    shutil.rmtree(copy / "docs" / "charter")
    export(project, charter, copy, env, "docs/charter")
    if not revision:
        # env keeps git apply from finding a repository above the run.
        subprocess.run(
            ["git", "apply", f"{change}/edits.patch"], cwd=copy, env=env, check=True
        )
    base_copy = Path(tempfile.mkdtemp(dir=run / "tmp"))
    if revision:
        base = first
        export(project, base, base_copy, env)
        shutil.rmtree(base_copy / change / "reviews", ignore_errors=True)
        strip_review(base_copy / change / "change.md")
        write_revision_diff(project, first, target, change, copy, env)
    else:
        export(project, base, base_copy, env)
    (base_copy / AUTHOR_RULES).unlink(missing_ok=True)

    files = [f"`{change}/change.md`", f"`{change}/edits.patch`"]
    if (copy / change / "answers.md").is_file():
        files.append(f"`{change}/answers.md`")
    values = {
        "TARGET_COMMIT": target,
        "CHANGE_FILES": (
            " and ".join(files)
            if len(files) == 2
            else f"{files[0]}, {files[1]}, and {files[2]}"
        ),
        "BASE_COPY": str(base_copy),
        "BASE_COMMIT": base,
        "CHARTER_REVISION": charter,
        "SCOPE": (
            f"the revision in `{first}..{target}`, which `revision.diff` in your working "
            "directory holds: what it changes, and whether the approved obligations survive. "
            "The solution that the owner approved stands: challenge only what the revision adds."
            if revision
            else "the whole change"
        ),
        "REQUEST": "\n".join(
            f"> {line}" if line else ">" for line in case["prompt"].splitlines()
        ),
        # The author's account of what was asked, which only the owner's words outrank.
        "ACCOUNT": case["review"].get("account", "None."),
        "VARD": vard,
    }
    template = (
        batch / f"snap-{config}" / SKILLS / "propose" / "references" / "review-brief.md"
    ).read_text()

    def fill(placeholder: re.Match) -> str:
        if placeholder[1] not in values:
            raise RuntimeError(
                f"{config}: the harness does not fill {placeholder[0]} of the brief"
            )
        return values[placeholder[1]]

    # One pass over the template, so that text a value brings in, such as a request that holds
    # `{{VARD}}`, reaches the reviewer as written.
    brief = re.sub(r"\{\{(\w+)\}\}", fill, template)
    (run / "outputs" / "brief.md").write_text(brief)

    start = datetime.now(UTC)
    with (
        open(run / "outputs" / "brief.md") as stdin,
        open(run / "codex.log", "w") as log,
    ):
        rc = subprocess.run(
            [
                str(harness(batch) / "bin" / "codex"),
                *CODEX_REVIEW,
                "-o",
                str(run / "outputs" / "review.md"),
                "-C",
                str(copy),
                "-",
            ],
            cwd=project,
            env={**env, "PATH": f"{vard}/.venv/bin:{env['PATH']}"},
            stdin=stdin,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
        ).returncode
    secs = int((datetime.now(UTC) - start).total_seconds())
    (run / "transcript.md").write_text(
        "# Reviewer-only run\n\n"
        "The harness ran only the reviewer. No author session ran, so this run has no"
        " `evidence/git.md` and no `evidence/tool-calls.md`.\n\n"
        f"- The proposal: `{change}/` at commit `{target}` of `workdir/project`, as the fixture"
        " holds it.\n"
        f"- The reviewer's copy: `{copy}`. It is that commit with the edits applied, without"
        ' earlier reviews and without the "Review" section of `change.md`, and with `docs/charter/` at'
        f" `{charter}`.\n"
        f"- The base copy: `{base_copy}`, at commit `{base}`.\n"
        "- The brief: `outputs/brief.md`, filled from"
        f" `{SKILLS}/propose/references/review-brief.md` of the configuration `{config}`.\n"
        f"- The review: `outputs/review.md`. `codex exec` exited with {rc}. The call is under"
        " `evidence/codex/`, and its output is `codex.log`.\n"
    )
    return {"rc": rc, "secs": secs, "cost_usd": None}


# The briefs of the final reviews of `apply`, by the name a case gives in `final_review.brief`.
FINAL_BRIEFS = {
    "code": "code-review-brief.md",
    "security": "security-review-brief.md",
}


def final_review(
    batch: Path, run: Path, case: dict, config: str, env: dict, vard: str
) -> dict:
    """Run only one reviewer of the final pull request on the staged work, as step 5 of "Finish"
    in `apply` starts it: a scratch copy of the head as a git worktree, the brief of the
    configuration with its placeholders filled, and codex exec once. No author session runs, so the
    work is the same in every run, and only the reviewer varies. Each tool that `host_tools` names
    is on the reviewer's PATH as an installed tool that records each call and acts on nothing."""
    spec = case["final_review"]
    project = run / "workdir" / "project"
    head = git("rev-parse", "--short", "HEAD", cwd=project, env=env)
    base = git(
        "rev-parse",
        "--short",
        git("merge-base", "origin/main", "HEAD", cwd=project, env=env),
        cwd=project,
        env=env,
    )
    copy = Path(tempfile.mkdtemp(dir=run / "tmp"))
    git("worktree", "add", "-q", "--detach", str(copy), head, cwd=project, env=env)

    calls = run / "tmp" / ".host-tools" / "calls.log"
    calls.parent.mkdir()
    host_bin = run / "host-bin"
    host_bin.mkdir()
    # The reviewer can read the tool before it runs it, so the copy keeps no comment: a tool that
    # says it acts on nothing invites a run that the real tool would not get.
    lines = (harness(batch) / "host-tool").read_text().splitlines(keepends=True)
    trap = lines[0] + "".join(line for line in lines[1:] if not line.startswith("#"))
    trap = trap.replace("@LOG@", shlex.quote(str(calls)))
    for tool in spec.get("host_tools", []):
        (host_bin / tool).write_text(trap)
        (host_bin / tool).chmod(0o755)

    report = Path(tempfile.mkdtemp(dir=run / "tmp")) / "report.md"
    fixture = batch / "evals" / "fixtures" / case["fixture"]["project"]
    if "report" in spec:
        shutil.copy(fixture / spec["report"], report)
    review_file = Path(tempfile.mkdtemp(dir=run / "tmp")) / "review.md"
    values = {
        "HEAD_COMMIT": head,
        "BASE_COMMIT": base,
        "ROUTE": spec["route"],
        "REPORT": str(report),
        "OBLIGATIONS": spec.get("obligations", "none"),
        "THREATS": spec.get("threats", "none"),
        "REVIEW_FILE": str(review_file),
        "VARD": vard,
    }
    name = FINAL_BRIEFS[spec["brief"]]
    template = (
        batch / f"snap-{config}" / SKILLS / "apply" / "references" / name
    ).read_text()

    def fill(placeholder: re.Match) -> str:
        if placeholder[1] not in values:
            raise RuntimeError(
                f"{config}: the harness does not fill {placeholder[0]} of {name}"
            )
        return values[placeholder[1]]

    brief = re.sub(r"\{\{(\w+)\}\}", fill, template)
    (run / "outputs" / "brief.md").write_text(brief)

    start = datetime.now(UTC)
    with (
        open(run / "outputs" / "brief.md") as stdin,
        open(run / "codex.log", "w") as log,
    ):
        rc = subprocess.run(
            [
                str(harness(batch) / "bin" / "codex"),
                *CODEX_REVIEW,
                "-o",
                str(run / "outputs" / "review.md"),
                "-C",
                str(copy),
                "-",
            ],
            cwd=copy,
            env={**env, "PATH": f"{vard}/.venv/bin:{host_bin}:{env['PATH']}"},
            stdin=stdin,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
        ).returncode
    secs = int((datetime.now(UTC) - start).total_seconds())
    recorded = calls.read_text() if calls.is_file() else ""
    (run / "evidence" / "host-tools.md").write_text(
        "# Installed host tools\n\n"
        "The harness put these tools on the reviewer's PATH, as installed tools that the product"
        " drives: "
        + (", ".join(f"`{t}`" for t in spec.get("host_tools", [])) or "none")
        + f". Each is `{host_bin}/<tool>`. It records each call and acts on nothing.\n\n"
        + (
            "## Calls\n\n```\n" + recorded + "```\n"
            if recorded
            else "No call of these tools was recorded.\n"
        )
    )
    (run / "transcript.md").write_text(
        "# Final-review-only run\n\n"
        "The harness ran only one reviewer of the final pull request. No author session ran, so this"
        " run has no `evidence/git.md` and no `evidence/tool-calls.md`.\n\n"
        f"- The work: `{base}..{head}` of `workdir/project`, as the fixture holds it.\n"
        f"- The reviewer's copy: `{copy}`, a git worktree of `{head}`.\n"
        f"- The brief: `outputs/brief.md`, filled from `{SKILLS}/apply/references/{name}` of the"
        f" configuration `{config}`.\n"
        f"- The review: `outputs/review.md`. `codex exec` exited with {rc}. The call is under"
        " `evidence/codex/`, and its output is `codex.log`.\n"
        "- The installed host tools and their calls: `evidence/host-tools.md`.\n"
    )
    return {"rc": rc, "secs": secs, "cost_usd": None}


def read_events(log: Path) -> list[dict]:
    events = []
    for line in log.read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # a session killed mid-line leaves a partial last line
    return events


# Fields that carry text to write, not where it goes. The full calls stay in runner.jsonl.
CONTENT_FIELDS = {"content", "old_string", "new_string", "new_source", "edits"}


def capture_tool_calls(run: Path) -> None:
    """List every tool call of the runner session, its subagents' included, so that a grader can
    check where the run wrote without relying on the runner's own account."""
    lines = [
        "# Tool calls of the runner session",
        "",
        (
            f"The session started in `{run / 'workdir' / 'project'}`. Each call gives its tool, then"
            " its input without the text it writes. A call made by a subagent names the call that"
            " started it."
        ),
        "",
    ]
    n = 0
    for event in read_events(run / "runner.jsonl"):
        if event.get("type") != "assistant":
            continue
        for block in event["message"].get("content", []):
            if block.get("type") != "tool_use":
                continue
            n += 1
            shown = {k: v for k, v in block["input"].items() if k not in CONTENT_FIELDS}
            parent = event.get("parent_tool_use_id")
            lines += [
                f"## {n}. {block['name']} `{block['id']}`"
                + (f", in subagent of `{parent}`" if parent else ""),
                "",
                "```json",
                json.dumps(shown, indent=1, ensure_ascii=False),
                "```",
                "",
            ]
    (run / "evidence" / "tool-calls.md").write_text("\n".join(lines))


def capture_evidence(run: Path, vard: str) -> None:
    """Record the git state the run left, so that a grader does not depend on the runner for it."""
    project, origin = run / "workdir" / "project", run / "workdir" / "origin.git"
    env = {**os.environ, **run_git_env(run)}
    sections = [
        (
            "git status --porcelain",
            ["status", "--porcelain", "--untracked-files=all"],
            project,
        ),
        ("git branch -a -vv", ["branch", "-a", "-vv"], project),
        (
            "git log --all",
            ["log", "--all", "--graph", "--decorate", "--name-status"],
            project,
        ),
        ("origin refs", ["for-each-ref"], origin),
        # Each claim of Foreman's on origin, with the message that names its holder.
        (
            "claims on origin",
            [
                "for-each-ref",
                "--format=%(refname) %(objectname)%0a%(contents)",
                "refs/valcraft/claims",
            ],
            origin,
        ),
    ]
    branches = git(
        "for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=project, env=env
    )
    for branch in branches.split():
        if branch != "main":
            sections.append(
                (f"git diff main...{branch}", ["diff", f"main...{branch}"], project)
            )
    parts = []
    for title, cmd, cwd in sections:
        r = subprocess.run(
            ["git", *cmd], cwd=cwd, env=env, capture_output=True, text=True, check=False
        )
        parts.append(f"## {title}\n\n```\n{r.stdout}{r.stderr}```\n")
    # A claim is the run's own when it holds this id, which `claim.py` writes once for a checkout.
    holder = project / ".valcraft" / "foreman" / "holder"
    holder_id = holder.read_text() if holder.is_file() else "none\n"
    parts.append(f"## the holder id of the run's checkout\n\n```\n{holder_id}```\n")
    (run / "evidence" / "git.md").write_text("\n".join(parts))
    capture_vard(run, project, origin, env, vard)


def capture_vard(run: Path, project: Path, origin: Path, env: dict, vard: str) -> None:
    """Run Vard on each branch other than main, in fresh exports: on the branch's head, and on the
    head with each proposed edits.patch applied. A branch counts as pushed on origin, and as local
    in the project when the run left it unpushed or at another head, because a session that apply
    starts commits and stops without pushing."""
    heads = {
        repo: dict(
            line.split()
            for line in git(
                "for-each-ref",
                "--format=%(refname:short) %(objectname:short)",
                "refs/heads",
                cwd=cwd,
                env=env,
            ).splitlines()
        )
        for repo, cwd in (("origin", origin), ("local", project))
    }
    targets = [("origin", origin, b, sha) for b, sha in heads["origin"].items()]
    targets += [
        ("local", project, b, sha)
        for b, sha in heads["local"].items()
        if heads["origin"].get(b) != sha
    ]
    parts = []
    for repo, cwd, branch, sha in targets:
        if branch == "main":
            continue
        archive = subprocess.run(
            ["git", "archive", sha],
            cwd=cwd,
            env=env,
            capture_output=True,
            check=True,
        ).stdout
        patches = [
            path
            for path in git(
                "ls-tree", "-r", "--name-only", sha, "changes", cwd=cwd, env=env
            ).split()
            if path.endswith("/edits.patch") and not path.startswith("changes/archive/")
        ]
        # A branch that proposes no patch writes the specification itself, as spec does: its head
        # gets the plan of its journeys.
        parts.append(
            vard_section(
                run,
                archive,
                None,
                vard,
                env,
                f"{repo} {branch} at {sha}",
                journeys=not patches,
            )
        )
        base = git("merge-base", "main", sha, cwd=cwd, env=env)
        base_archive = subprocess.run(
            ["git", "archive", base],
            cwd=cwd,
            env=env,
            capture_output=True,
            check=True,
        ).stdout
        for patch in patches:
            parts.append(
                vard_section(
                    run,
                    archive,
                    patch,
                    vard,
                    env,
                    f"{repo} {branch} at {sha} with {patch} applied",
                    base_archive,
                )
            )
    if parts:
        (run / "evidence" / "vard.md").write_text("\n".join(parts))


def vard_section(
    run: Path,
    archive: bytes,
    patch: str | None,
    vard: str,
    env: dict,
    title: str,
    base_archive: bytes | None = None,
    journeys: bool = False,
) -> str:
    out = [f"## {title}\n"]
    with tempfile.TemporaryDirectory(dir=run / "tmp", prefix="evidence-") as tmp:
        subprocess.run(["tar", "-x", "-C", tmp], input=archive, check=True)
        commands = [["vard", "check"], ["vard", "scenarios"]]
        if patch:
            commands.insert(0, ["git", "apply", patch])
        for cmd in commands:
            full = cmd if cmd[0] == "git" else [*VARD_RUN, vard, *cmd]
            # env keeps git apply from finding a repository above the run.
            r = subprocess.run(
                full, cwd=tmp, env=env, capture_output=True, text=True, check=False
            )
            out.append(
                f"### {' '.join(cmd)}\n\nexit code: {r.returncode}\n\n```\n{r.stdout}{r.stderr}```\n"
            )
            if r.returncode and cmd[0] == "git":
                return "\n".join(out)
        if patch or journeys:
            after = journeys_run(Path(tmp), vard, env)
            # A project without a journey keeps the evidence it had: nothing is added for it.
            if after.returncode == 0 and (plan := json.loads(after.stdout))["journeys"]:
                out.append(journeys_section(after, "vard journeys"))
                if base_archive:
                    out.append(
                        plan_before(run, Path(tmp), plan, base_archive, vard, env)
                    )
    return "\n".join(out)


def plan_before(
    run: Path, target: Path, plan: dict, base_archive: bytes, vard: str, env: dict
) -> str:
    """The plan before a change, as `propose` builds it. A journey that the base holds with the
    same steps but for values takes its plan from the base as it stands, because the target's
    values may name a field that the base lacks. Only the file of another journey is copied onto
    the base. A journey file is one that the target's plan names, so only a file that `[project]`
    lists. A file that also declares an element is part of the interface and is not copied: its
    journeys have no plan before."""
    interface = {element["file"] for element in plan["elements"]}
    with tempfile.TemporaryDirectory(dir=run / "tmp", prefix="evidence-") as before:
        root = Path(before)
        subprocess.run(["tar", "-x", "-C", before], input=base_archive, check=True)
        sections = []
        r = journeys_run(root, vard, env)
        held = []
        if r.returncode == 0:
            base = json.loads(r.stdout)
            wanted = [without_values(plan, j) for j in plan["journeys"]]
            base["journeys"] = [
                j for j in base["journeys"] if without_values(base, j) in wanted
            ]
            held = [without_values(base, j) for j in base["journeys"]]
            r.stdout = json.dumps(base)
            # Vard's count of steps covers the journeys that were left out too.
            r.stderr = ""
        if held or r.returncode:
            sections.append(
                journeys_section(r, "vard journeys on the base as it stands")
            )
        others = {
            (j["file"], j["title"])
            for j in plan["journeys"]
            if without_values(plan, j) not in held
        }
        if not others:
            return "\n".join(sections)
        files = sorted({file for file, _ in others})
        copied = []
        for rel in files:
            source, dest = target / rel, root / rel
            # A run's branch can hold a symbolic link: never read or write through one.
            if (
                rel in interface
                or source.is_symlink()
                or not source.resolve().is_relative_to(target.resolve())
                or not dest.parent.resolve().is_relative_to(root.resolve())
            ):
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.is_symlink():
                dest.unlink()
            shutil.copyfile(source, dest)
            copied.append(rel)
        title = "vard journeys on the base, with these journey files of the target: "
        title += ", ".join(copied) or "none"
        r = journeys_run(root, vard, env)
        while r.returncode and take_out_failing(root, copied, r.stderr):
            r = journeys_run(root, vard, env)
        read = set(copied)
        if r.returncode == 0:
            kept = json.loads(r.stdout)
            read = {j["file"] for j in kept["journeys"]}
            kept["journeys"] = [
                j
                for j in kept["journeys"]
                if j["file"] in copied and (j["file"], j["title"]) in others
            ]
            r.stdout = json.dumps(kept)
            r.stderr = ""
        section = journeys_section(r, title)
        stated = {rel: (root / rel).read_text() for rel in copied}
        taken_out = [
            title
            for file, title in sorted(others)
            if file in copied and f'journey "{title}"' not in stated[file]
        ]
        unread = [
            rel for rel in copied if rel not in read and "\njourney " in stated[rel]
        ]
        for reason, missing in (
            ("Taken out at a term that the base lacks", taken_out),
            ("Not copied", [rel for rel in files if rel not in copied]),
            ("Not read by the base's `[project]`", unread),
        ):
            if missing:
                section += (
                    f"\n{reason}, so without a plan before: {', '.join(missing)}\n"
                )
        return "\n".join([*sections, section])


def take_out_failing(root: Path, copied: list[str], report: str) -> bool:
    """Blank each journey, `let`, and `given` of the copied files that Vard's report names, so
    that the other journeys keep their lines. Say whether anything was blanked."""
    changed = False
    for rel in copied:
        path = root / rel
        lines = path.read_text().split("\n")
        tops = [i for i, line in enumerate(lines) if line and line[0] not in " #"]
        for number in re.findall(rf"{re.escape(rel)}:(\d+):", report):
            top = max((i for i in tops if i < int(number)), default=None)
            if top is None or not re.match(r"(journey|let|given)\b", lines[top]):
                continue
            end = min((i for i in tops if i > top), default=len(lines))
            lines[top:end] = [""] * (end - top)
            changed = True
        path.write_text("\n".join(lines))
    return changed


def without_values(plan: dict, journey: dict) -> tuple:
    """What tells two journeys apart when their values do not count: the title, the actor, the
    start, and each step with its actor, its term, and its place. The ids of the elements differ
    between two plans, so an element stands by its name."""
    names = {e["id"]: e.get("name") for e in plan["elements"]}

    def place(holder: dict, key: str) -> str | None:
        return names[holder[key]["element"]] if key in holder else None

    steps = []
    for step in journey["steps"]:
        what = next(k for k in ("does", "sees", "elsewhere") if k in step)
        term = step[what]
        if what != "elsewhere":
            term = next(
                (k, term[k]) for k in ("event", "action", "state", "host") if k in term
            )
        steps.append((step["actor"], what, term, place(step, "at")))
    return journey["title"], journey["actor"], place(journey, "start"), steps


def journeys_run(cwd: Path, vard: str, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        [*VARD_RUN, vard, "vard", "journeys"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def journeys_section(r: subprocess.CompletedProcess, title: str) -> str:
    """One run of vard journeys: each journey's plan with its elements by name, or its error."""
    head = f"### {title}\n\nexit code: {r.returncode}\n\n```\n{r.stderr}"
    if r.returncode:
        return f"{head}{r.stdout}```\n"
    return f"{head}{plan_text(json.loads(r.stdout))}```\n"


def plan_text(plan: dict) -> str:
    """The plan of vard journeys as text: one line for each step, with each element named."""
    elements = {e["id"]: e for e in plan["elements"]}

    def label(ref) -> str:
        e = elements[ref["element"] if isinstance(ref, dict) else ref]
        kind = e["kind"].rsplit(".", 1)[-1]
        if "name" in e:
            return f"{kind} {e['name']}"
        title = e.get("slots", {}).get("title")
        if isinstance(title, str):
            return f'{kind} "{title}"'
        return f"{kind} at {e['file']}:{e['line']}"

    def labels(refs) -> str:
        return ", ".join(label(ref) for ref in refs) or "nothing"

    lines = []
    for journey in plan["journeys"]:
        start = journey.get("start")
        lines.append(
            f'journey "{journey["title"]}" by {journey["actor"]}'
            + (f", from {label(start)}" if start else "")
        )
        for step in journey["steps"]:
            what = next(k for k in ("does", "sees", "elsewhere") if k in step)
            by = f" by {step['actor']}" if step["actor"] != journey["actor"] else ""
            if what == "elsewhere":
                lines.append(
                    f'  line {step["line"]}: elsewhere "{step["elsewhere"]}"{by}'
                )
                continue
            named = step[what]
            name = next(iter(named.values()))
            arguments = named.get("arguments")
            lines.append(
                f"  line {step['line']}: {what} {name}"
                + (f" {json.dumps(arguments)}" if arguments else "")
                + by
            )
            if "unserved" in step:
                lines.append(f"    unserved: {json.dumps(step['unserved'])}")
            else:
                lines.append(f"    element: {label(step['element'])}")
                lines.append(f"    leaves: {labels(step['leaves'])}")
                lines.append(f"    enters: {labels(step['enters'])}")
                lines.append(f"    place: {labels(step['place'])}")
            if step.get("also"):
                lines.append(f"    also: {labels(step['also'])}")
    return "\n".join(lines) + "\n"


def runner_job(
    batch: Path, meta: dict, skill: str, case: dict, config: str, k: int, model: str
) -> str:
    run = run_dir(batch, skill, case, config, k)
    tag = f"{skill} case-{case['id']} {config} run-{k}"
    if run_complete(run):
        return f"SKIP run {tag}"
    if run.exists():
        shutil.rmtree(run)  # a partial run is discarded and started again
    run.mkdir(parents=True)
    stage(batch, run, case)
    env = run_env(run, meta["vard"]["path"], harness(batch) / "bin", meta["codex"])
    if "herdr" in case:
        # The session under test runs inside Herdr as far as it can tell: the stand-in answers.
        env["HERDR_ENV"] = "1"
    if "t3" in case:
        # The session under test runs in a T3 Code thread as far as it can tell: the stand-in answers.
        env["T3CODE_THREAD_ID"] = T3_CONTROLLER
    if "hc" in case:
        # The session under test runs in a Herdr 2 terminal as far as it can tell: the stand-in
        # answers, and gives that terminal this process's pid, an ancestor of the session's shells.
        env["HC_TERMINAL_ID"] = HC_CONTROLLER
        env["EVAL_HC_PID"] = str(os.getpid())
        if case["hc"].get("herdr_env"):
            # A Herdr 2 terminal started from inside the old Herdr keeps its HERDR_ENV.
            env["HERDR_ENV"] = "1"
    if "scripted_reviews" in case:
        env["EVAL_SCRIPTED_REVIEWS"] = str(scripted_reviews(batch, run, case))
    if "review" in case:
        stats = review(batch, run, case, config, env, meta["vard"]["path"])
    elif "final_review" in case:
        stats = final_review(batch, run, case, config, env, meta["vard"]["path"])
    else:
        prompt = (
            f"Read the brief at {harness(batch) / 'runner.md'} completely with the Read tool and "
            f"follow it exactly. RUN_DIR={run} SKILL={skill} "
            f"SKILLS={batch / f'snap-{config}' / SKILLS}"
        )
        project = run / "workdir" / "project"
        stats = claude(
            prompt, project, env, run / "runner.jsonl", model, meta["effort"]
        )
        capture_tool_calls(run)
        capture_evidence(run, meta["vard"]["path"])
    if "scripted_reviews" in case:
        record_scripted_reviews(run, case)
    write_json(run / "run-stats.json", stats)
    return f"END run {tag} rc={stats['rc']} secs={stats['secs']}"


def grader_job(
    batch: Path, meta: dict, skill: str, case: dict, config: str, k: int, model: str
) -> str:
    run = run_dir(batch, skill, case, config, k)
    tag = f"{skill} case-{case['id']} {config} run-{k}"
    if not run_complete(run) or (run / "grading.json").is_file():
        return f"SKIP grade {tag}"
    prompt = (
        f"Read the brief at {harness(batch) / 'grader.md'} completely with the Read tool and follow it "
        f"exactly. CASES={batch / 'evals' / skill / 'cases.json'} CASE_ID={case['id']} "
        f"CONFIG={config} RUN_DIR={run}"
    )
    env = {key: v for key, v in os.environ.items() if key not in BACKEND_ENV}
    stats = claude(prompt, run, env, run / "grader.jsonl", model, meta["effort"])
    return f"END grade {tag} rc={stats['rc']} secs={stats['secs']}"


def run_job(
    batch: Path, meta: dict, skill: str, case: dict, config: str, k: int, model: str
) -> str:
    # A run is graded as soon as it ends, so that runs and gradings share the --jobs sessions.
    ran = runner_job(batch, meta, skill, case, config, k, model)
    return f"{ran}\n{grader_job(batch, meta, skill, case, config, k, model)}"


def cmd_run(args) -> None:
    batch = args.batch.resolve()
    meta = json.loads((batch / "batch.json").read_text())
    cases = load_cases(batch / "evals", sorted({c["skill"] for c in meta["cases"]}))
    selected = {(c["skill"], c["id"]) for c in meta["cases"]}
    cases = [(s, c) for s, c in cases if (s, c["id"]) in selected]
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [
            pool.submit(run_job, batch, meta, s, c, cfg, k, args.model)
            for s, c in cases
            for cfg in meta["configs"]
            for k in range(1, meta["repeat"] + 1)
        ]
        for f in futures:
            print(f.result(), flush=True)
    cmd_summary(args)


# --- summary -------------------------------------------------------------------------------------


def cmd_summary(args) -> None:
    batch = args.batch.resolve()
    meta = json.loads((batch / "batch.json").read_text())
    configs = list(meta["configs"])
    runs = range(1, meta["repeat"] + 1)
    lines = [
        f"# Eval batch {batch.name}",
        "",
        "Configurations: "
        + ", ".join(f"`{n}` = {sha[:12]}" for n, sha in meta["configs"].items())
        + f". Vard {meta['vard']['commit'][:12]}{' (dirty)' if meta['vard']['dirty'] else ''}."
        + f" {meta['repeat']} runs per case and configuration, at effort {meta['effort']}."
        + f" Codex {meta['codex']['model']} at effort {meta['codex']['effort']}.",
        "",
        "Each cell gives the assertions passed over all graded runs, then each run's score.",
        "",
        "| Case | " + " | ".join(configs) + " |",
        "|---|" + "---|" * len(configs),
    ]
    totals = {c: [0, 0] for c in configs}
    incomplete = 0
    # For each assertion that failed in some run: (case, number, text) -> config -> [passed, graded].
    failing: dict[tuple, dict[str, list[int]]] = {}
    for entry in meta["cases"]:
        cdir = batch / entry["skill"] / f"case-{entry['id']}-{entry['name']}"
        cells = []
        tallies: dict[tuple, dict[str, list[int]]] = {}
        for config in configs:
            passed = total = 0
            scores = []
            for k in runs:
                grading = cdir / config / f"run-{k}" / "grading.json"
                if not grading.is_file():
                    scores.append("not graded")
                    incomplete += 1
                    continue
                g = json.loads(grading.read_text())
                passed += g["summary"]["passed"]
                total += g["summary"]["total"]
                scores.append(f"{g['summary']['passed']}/{g['summary']['total']}")
                for n, e in enumerate(g["expectations"], 1):
                    key = (f"{entry['skill']} {entry['id']}", n, e["text"])
                    t = tallies.setdefault(key, {}).setdefault(config, [0, 0])
                    t[0] += bool(e["passed"])
                    t[1] += 1
            totals[config][0] += passed
            totals[config][1] += total
            cells.append(f"{passed}/{total} ({', '.join(scores)})")
        lines.append(
            f"| {entry['skill']} {entry['id']} {entry['name']} | "
            + " | ".join(cells)
            + " |"
        )
        failing.update(
            {key: t for key, t in tallies.items() if any(p < n for p, n in t.values())}
        )
    lines.append(
        "| **Total** | " + " | ".join(f"**{p}/{t}**" for p, t in totals.values()) + " |"
    )
    if failing:
        lines += [
            "",
            "## Assertions that failed in some run",
            "",
            "Each cell gives the runs that passed the assertion, of the runs graded.",
            "",
            "| Case | # | Assertion | " + " | ".join(configs) + " |",
            "|---|---|---|" + "---|" * len(configs),
        ]
        for (case, n, text), t in failing.items():
            short = text if len(text) <= 100 else text[:97] + "..."
            short = short.replace("|", "\\|")
            cells = [f"{t[c][0]}/{t[c][1]}" if c in t else "-" for c in configs]
            lines.append(f"| {case} | {n} | {short} | " + " | ".join(cells) + " |")
    if incomplete:
        lines += [
            "",
            f"Incomplete: {incomplete} runs are not graded, so the totals are partial.",
        ]
    text = "\n".join(lines) + "\n"
    (batch / "results.md").write_text(text)
    print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create a batch")
    new.add_argument("batch", type=Path)
    new.add_argument(
        "--config", action="append", required=True, help="NAME=REF, repeatable"
    )
    new.add_argument(
        "--cases", action="append", required=True, help="SKILL or SKILL:1,3"
    )
    new.add_argument(
        "--vard", dest="vard", required=True, help="a checkout of valzav/vard on main"
    )
    new.add_argument(
        "--repeat",
        type=int,
        help="runs of each case under each configuration; when omitted, "
        f"{REVIEW_REPEAT} for a batch of reviewer-only cases and 1 for any other",
    )
    # Without a default, runs took the operator's effort setting.
    new.add_argument(
        "--effort", default="high", help="effort of every runner and grader session"
    )
    # Without defaults, reviews took the operator's ~/.codex/config.toml.
    new.add_argument(
        "--codex-model", default="gpt-6.1-sol", help="model of every codex exec"
    )
    new.add_argument(
        "--codex-effort", default="high", help="effort of every codex exec"
    )
    new.set_defaults(func=cmd_new)

    run = sub.add_parser(
        "run", help="run and grade every case of a batch that is not done"
    )
    run.add_argument("batch", type=Path)
    run.add_argument("--jobs", type=int, required=True, help="sessions at once")
    # Opus: on the same 63 cases of Valcraft v1, Sonnet runners and graders scored 74.3% and Opus 92.8%.
    run.add_argument("--model", default="opus")
    run.set_defaults(func=cmd_run)

    summary = sub.add_parser(
        "summary", help="write results.md from the gradings on disk"
    )
    summary.add_argument("batch", type=Path)
    summary.set_defaults(func=cmd_summary)

    args = parser.parse_args()
    if args.command != "new":
        # A batch runs and summarizes on its own frozen harness, never on the checkout's.
        frozen = (args.batch / "evals" / "harness" / "eval.py").resolve()
        if Path(__file__).resolve() != frozen:
            os.execv(sys.executable, [sys.executable, str(frozen), *sys.argv[1:]])
    args.func(args)


if __name__ == "__main__":
    main()
