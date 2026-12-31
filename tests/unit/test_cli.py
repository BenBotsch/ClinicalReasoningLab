"""Output and exit codes of the command line."""

import json
from pathlib import Path

import pytest

from clinicalreasoninglab.application.compare import Compare
from clinicalreasoninglab.ports.case_runner import CaseResult, CaseStatus
from clinicalreasoninglab.ports.run_comparer import (
    RunComparison,
    RunsNotComparableError,
    UnknownRunError,
)
from clinicalreasoninglab_cli import main as cli

INTAKE = Path(__file__).resolve().parents[2] / "data/synthetic_examples/intake"
RESULT = RunComparison("recall@1", "1", 0.5, 0.75, 0.25, (0.1, 0.4), None, 10, 12, "candidate")


class FakeComparer:
    def compare(self, baseline: str, candidate: str, *, metric: str | None) -> RunComparison:
        if candidate == "unknown":
            raise UnknownRunError(candidate)
        if candidate == "other":
            raise RunsNotComparableError(["protocol", "split"])
        return RESULT


def test_run_case_prints_one_record(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["run-case", "intake-04", "--episodes", str(INTAKE)]) == 0
    output = json.loads(capsys.readouterr().out)
    episode = json.loads((INTAKE / "intake-04.json").read_text("utf-8"))
    assert output["episode_id"] == "intake-04"
    assert output["status"] == "ok"
    assert output["output"] == {"reason": episode["reason"], "questions": [], "observations": []}
    assert "No escalation rule was evaluated" in output["notice"]


def test_run_case_reveals_no_hidden_fact(capsys: pytest.CaptureFixture[str]) -> None:
    for path in INTAKE.glob("*.json"):
        assert cli.main(["run-case", path.stem, "--episodes", str(INTAKE)]) == 0
        text = capsys.readouterr().out
        episode = json.loads(path.read_text("utf-8"))
        assert episode["patient_group"] not in text
        for item in [*episode["observations"], *episode["missing"]]:
            assert item["concept"] not in text


def test_unknown_episode(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["run-case", "intake-99", "--episodes", str(INTAKE)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "error: unknown episode 'intake-99'\n"


@pytest.mark.parametrize(("status", "code"), [("ok", 0), ("abstain", 0), ("failed", 1)])
def test_only_a_failed_case_is_an_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], status: str, code: int
) -> None:
    result = CaseResult(CaseStatus(status), reason_code="reason")
    monkeypatch.setattr(cli, "build_run_case", lambda episodes: lambda episode, seed: result)
    assert cli.main(["run-case", "intake-01"]) == code
    assert json.loads(capsys.readouterr().out)["status"] == status


def test_missing_arguments() -> None:
    with pytest.raises(SystemExit) as error:
        cli.main([])
    assert error.value.code == 2


@pytest.fixture
def fake_compare(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "build_compare", lambda runs: Compare(FakeComparer()))


@pytest.mark.usefixtures("fake_compare")
def test_compare_prints_groups_and_interval(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["compare", "a", "b"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["difference"] == 0.25
    assert output["interval"] == [0.1, 0.4]
    assert output["groups"] == 10
    assert "no clinical validity" in output["notice"]


@pytest.mark.usefixtures("fake_compare")
def test_compare_exit_codes(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["compare", "a", "unknown"]) == 1
    assert "unknown run 'unknown'" in capsys.readouterr().err
    assert cli.main(["compare", "a", "other"]) == 3
    assert capsys.readouterr().err.splitlines()[1:] == ["- protocol", "- split"]


def test_compare_with_itself_is_refused() -> None:
    with pytest.raises(ValueError, match="itself"):
        Compare(FakeComparer())("a", "a")
