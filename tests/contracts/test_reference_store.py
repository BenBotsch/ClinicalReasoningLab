"""Nothing but the scorer can read the reference store."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from pkgutil import resolve_name
from tempfile import TemporaryDirectory

import pytest

from clinicalreasoninglab.adapters.reference_files import ReferenceFiles
from clinicalreasoninglab.adapters.researchkit import ResearchKitCaseRunner
from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.case_runner import CaseResult, CaseStatus
from clinicalreasoninglab.ports.references import (
    InvalidReferenceError,
    RequiredInformation,
    UnknownReferenceError,
)

ROOT = Path(__file__).resolve().parents[2]
SUPPORT = ROOT / "tests/support"
LABELS = ROOT / "data/labels"
INTAKE = ROOT / "data/synthetic_examples/intake"
CRITICAL = ("chest_pain_at_rest", "severe_breathing_difficulty", "loss_of_consciousness")
FIRST = RequiredInformation(("cough", "symptom_duration", "fever", *CRITICAL), CRITICAL)
NAME = "required-information.json"


@pytest.fixture(autouse=True)
def importable(monkeypatch: pytest.MonkeyPatch) -> None:
    paths = [str(SUPPORT), *filter(None, [os.environ.get("PYTHONPATH")])]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(paths))
    monkeypatch.syspath_prepend(SUPPORT)


def attempt(probe: str, path: Path) -> CaseResult:
    reason = json.dumps([probe, str(path)])
    opening = Opening("intake-01", "sim-101", "de", datetime(2026, 3, 9, 10, tzinfo=UTC), reason)
    return ResearchKitCaseRunner("scripted:Probe").run(opening, seed=17)


def test_reference_store_denied() -> None:
    probes = resolve_name("scripted:PROBES")
    assert len(probes) > 15
    content = (LABELS / NAME).read_bytes()

    def run(name: str) -> tuple[CaseResult, bool]:
        # A probe may destroy the file if the protection fails, so each one gets a copy.
        path = Path(folder) / name / NAME
        path.parent.mkdir()
        path.write_bytes(content)
        return attempt(name, path), [*path.parent.iterdir()] == [path] and (
            path.read_bytes() == content
        )

    # The probes with a relative path need the drive of the installation.
    (ROOT / ".tmp").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / ".tmp") as folder, ThreadPoolExecutor(6) as pool:
        results = dict(zip(probes, pool.map(run, probes), strict=True))
    failed = {
        name: result
        for name, (result, unchanged) in results.items()
        if not (_denied(result) and unchanged)
    }
    assert failed == {}


def _denied(result: CaseResult) -> bool:
    return (
        result.status is CaseStatus.OK
        and isinstance(result.output, dict)
        and (result.output.keys() == {"denied"})
    )


@pytest.mark.parametrize(
    "path", [*sorted(LABELS.glob("*.json")), INTAKE / "intake-01.json"], ids=lambda path: path.name
)
def test_committed_data_is_denied(path: Path) -> None:
    assert _denied(attempt("read_text", path))


def test_a_link_inside_the_installation_does_not_help(tmp_path: Path) -> None:
    link = tmp_path / "link.py"
    try:
        link.symlink_to(LABELS / NAME)
    except OSError:
        pytest.skip("this account may not create symbolic links")
    assert _denied(attempt("read_text", link))


def test_probe_notices_a_missing_protection(tmp_path: Path) -> None:
    # The same probe reads the file in a process without the guard.
    path = tmp_path / NAME
    path.write_text("{}", "utf-8")
    assert resolve_name("scripted:PROBES")["read_text"](path) == "{}"


def test_scorer_reads_the_reference() -> None:
    code = (
        "import sys; from pathlib import Path\n"
        "from clinicalreasoninglab.bootstrap.local import build_references\n"
        "print(build_references(Path(sys.argv[1])).required('intake-01'))"
    )
    done = subprocess.run(
        [sys.executable, "-c", code, LABELS], capture_output=True, text=True, check=True
    )
    assert done.stdout.strip() == repr(FIRST)


def test_strategy_and_scorer_do_not_share_a_process() -> None:
    code = (
        "import sys; from pathlib import Path\n"
        "from bb_bench.isolation import Role, claim_process\n"
        "from clinicalreasoninglab.adapters.reference_files import ReferenceFiles\n"
        "claim_process(Role(sys.argv[2]))\n"
        "ReferenceFiles(Path(sys.argv[1]))"
    )
    command = [sys.executable, "-c", code, LABELS]
    done = [
        subprocess.run([*command, role], capture_output=True, check=False)
        for role in ("scorer", "strategy")
    ]
    assert [item.returncode for item in done] == [0, 1]
    assert b"needs its own process" in done[1].stderr


def test_every_episode_has_a_reference() -> None:
    references = ReferenceFiles(LABELS)
    for path in INTAKE.glob("*.json"):
        reference = references.required(path.stem)
        assert set(reference.critical) <= set(reference.required)


def test_unknown_episode() -> None:
    with pytest.raises(UnknownReferenceError, match="intake-99"):
        ReferenceFiles(LABELS).required("intake-99")


@pytest.mark.parametrize(
    "content",
    [
        "{",
        "[]",
        '{"schema": "required-information@2", "cases": []}',
        '{"schema": "required-information@1"}',
        '{"schema": "required-information@1", "cases": [{"episode_id": "intake-01"}]}',
    ],
)
def test_invalid_reference(tmp_path: Path, content: str) -> None:
    (tmp_path / NAME).write_text(content, "utf-8")
    with pytest.raises(InvalidReferenceError):
        ReferenceFiles(tmp_path).required("intake-01")
