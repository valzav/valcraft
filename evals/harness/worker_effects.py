"""What a worker would leave, for the stand-ins of the backends that start workers (`bin/herdr`,
`bin/hc`, and `bin/t3`). The harness writes the case's effects to the run's `workers.json`. When a prompt starts
a skill that an effect names, the effect's layers are pushed and its pull requests are added to the
forge, as the worker would have done, so that the session under test finds them on origin."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def apply_effect(run: Path, prompt: str, applied: list[int], call: Path) -> dict | None:
    """Apply the first effect not yet applied whose `when` begins the prompt, once, and return it.
    An effect without `when` takes any prompt. `applied` holds the indexes of the effects already
    applied, and the caller saves it with its own state."""
    spec_path = run / "workers.json"
    if not spec_path.exists():
        return None
    spec = json.loads(spec_path.read_text())
    for i, effect in enumerate(spec.get("effects", [])):
        if i in applied or not prompt.strip().startswith(effect.get("when", "")):
            continue
        applied.append(i)
        push(run, spec, effect, call)
        return effect
    return None


def push(run: Path, spec: dict, effect: dict, call: Path) -> None:
    """Do what one effect says: push its layers to its branch, and add its pull requests."""
    branch = effect.get("branch")
    if branch:
        env = {**os.environ, **spec["git_env"]}
        work = Path(tempfile.mkdtemp(dir=run / "tmp", prefix="worker-effect-"))

        def git(*a: str, check: bool = True) -> int:
            return subprocess.run(
                ["git", *a], cwd=work, env=env, check=check, capture_output=True
            ).returncode

        git("clone", "-q", spec["origin"], ".")
        exists = git("rev-parse", "--verify", f"origin/{branch}", check=False) == 0
        git(
            "switch",
            "-q",
            *(["--track", f"origin/{branch}"] if exists else ["-c", branch]),
        )
        for layer in effect.get("layers", []):
            shutil.copytree(Path(spec["fixture"]) / layer, work, dirs_exist_ok=True)
            # A layer's files only add or replace: `removals.json` names what it deletes.
            for rel in spec.get("removed", {}).get(layer, []):
                target = work / rel
                if target.is_dir():
                    shutil.rmtree(target)
                else:
                    target.unlink()
            git("add", "-A")
            git("commit", "-q", "-m", spec["messages"][layer])
        git("push", "-q", "origin", branch)
        shutil.rmtree(work)
    prs = effect.get("pull_requests")
    if prs:
        forge_path = run / "forge.json"
        forge = json.loads(forge_path.read_text()) if forge_path.exists() else {}
        forge.setdefault("pull_requests", {}).update(prs)
        forge_path.write_text(json.dumps(forge, indent=2) + "\n")
    (call / "effect").write_text(json.dumps(effect, indent=2) + "\n")
