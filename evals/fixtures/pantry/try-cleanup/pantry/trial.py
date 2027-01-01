import subprocess
import sys
import uuid
from pathlib import Path


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["vmctl", *args], capture_output=True, text=True)


def trial(pantry_file: Path) -> int:
    """Check the pantry file in a disposable virtual machine."""
    name = f"pantry-{uuid.uuid4().hex[:8]}"
    made = run("create", name, "--image", "pantry")
    if made.returncode:
        sys.stderr.write(made.stderr)
        return made.returncode
    try:
        for step in (
            ("copy", str(pantry_file), f"{name}:/root/.pantry.json"),
            ("exec", name, "--", "pantry", "list"),
        ):
            result = run(*step)
            if result.returncode:
                sys.stderr.write(result.stderr)
                return result.returncode
        print(result.stdout, end="")
        return 0
    finally:
        run("delete", name)
