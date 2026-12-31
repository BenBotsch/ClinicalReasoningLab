"""Build the wheel, install it into an empty environment and use it outside the repository."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INTAKE = ROOT / "data/synthetic_examples/intake"
# Every socket of the calling process is an error here. The strategy has its own process, which
# blocks the network itself.
OFFLINE = """
import sys

def refuse(event, args):
    if event.startswith("socket."):
        raise RuntimeError(f"network access: {event}")

sys.addaudithook(refuse)
import clinicalreasoninglab
import clinicalreasoninglab_cli.main as cli

print(clinicalreasoninglab.__file__, cli.__file__, sep="\\n", file=sys.stderr)
sys.exit(cli.main(sys.argv[1:]))
"""


def run(*command: str | Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    hidden = {"PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT"}
    done = subprocess.run(
        [str(part) for part in command],
        cwd=cwd,
        env={key: value for key, value in os.environ.items() if key not in hidden},
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return done


def test_installed_wheel_runs_case(tmp_path: Path) -> None:
    # Without --wheel the wheel is built from the source archive, which is checked as well.
    run("uv", "build", "--out-dir", tmp_path / "dist", cwd=ROOT)
    (wheel,) = (tmp_path / "dist").glob("*.whl")
    locked = tmp_path / "requirements.txt"
    export = ["uv", "export", "--frozen", "--no-dev", "--no-emit-project", "--no-hashes"]
    run(*export, "-o", locked, cwd=ROOT)
    environment, away = tmp_path / "environment", tmp_path / "away"
    away.mkdir()
    run("uv", "venv", "--no-project", "--python", sys.executable, environment, cwd=away)
    scripts = environment / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    # The wheel comes with its declared dependencies only, so a missing one is noticed.
    install = ["uv", "pip", "install", "--python", python]
    run(*install, "--no-deps", "-r", locked, cwd=away)
    run(*install, "--no-deps", wheel, cwd=away)
    run("uv", "pip", "check", "--python", python, cwd=away)

    (away / "offline.py").write_text(OFFLINE, "utf-8")
    arguments = ["run-case", "intake-01", "--episodes", INTAKE]
    offline = run(python, "-I", away / "offline.py", *arguments, cwd=away)
    for line in offline.stderr.splitlines():
        assert Path(line).resolve().is_relative_to(environment.resolve())
    assert json.loads(offline.stdout)["status"] == "ok"

    command = run(scripts / "clinicalreasoninglab", *arguments, cwd=away)
    assert command.stdout == offline.stdout
