"""The same expectations for the double and for the comparison of ResearchKit."""

import json
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from statistics import fmean

import pytest
from bb_testkit import damage_file, grouped_questions

from clinicalreasoninglab.adapters.researchkit import ResearchKitRunComparer
from clinicalreasoninglab.ports.run_comparer import (
    RunComparer,
    RunComparison,
    RunsNotComparableError,
    UnknownRunError,
)

SUPPORT = Path(__file__).resolve().parents[1] / "support"
# One of three sums is five, and every sum is asked twice.
ZERO, FIVE, OTHER = "first.zero.s17.a1", "first.five.s17.a1", "second.zero.s17.a1"


class FakeComparer:
    def __init__(self, runs: Mapping[str, tuple[str, list[float]]]) -> None:
        self._runs = runs

    def compare(self, baseline: str, candidate: str, *, metric: str | None) -> RunComparison:
        for name in (baseline, candidate):
            if name not in self._runs:
                raise UnknownRunError(name)
        (first, old), (second, new) = self._runs[baseline], self._runs[candidate]
        if first != second:
            raise RunsNotComparableError(["protocol"])
        return RunComparison(
            metric=metric or "accuracy@1",
            unit="1",
            baseline=fmean(old),
            candidate=fmean(new),
            difference=fmean(new) - fmean(old),
            interval=None,
            reason_code="too_few_groups",
            groups=len(old),
            cases=2 * len(old),
            better=None,
        )


@pytest.fixture(scope="session")
def runs(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Execute and score two small studies in other processes."""
    folder = tmp_path_factory.mktemp("comparison")
    grouped_questions().write(folder)
    for study, version in (("first", 1), ("second", 2)):
        plan = {
            "schema_version": "1.0",
            "study_id": study,
            "protocol": f"mini@{version}",
            "dataset": "mini-grouped-questions@1",
            "split": "mini-grouped-questions-split@1",
            "variants": [{"id": name, "strategy": f"{name}@1"} for name in ("zero", "five")],
            "fixed": {},
            "seeds": [17],
            "primary": "accuracy@1",
            "resampling_unit": "group",
            "failure_policy": "keep_in_denominator",
            "network": "disabled",
        }
        (folder / f"{study}.json").write_text(json.dumps(plan), "utf-8")
        command = [sys.executable, "-m", "bb_bench.cli", "run", f"{study}.json", "--offline"]
        done = subprocess.run(
            [*command, "--lab", "comparison_lab:LAB"],
            cwd=folder,
            env={**os.environ, "PYTHONPATH": str(SUPPORT)},
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
    return folder / "runs"


@pytest.fixture(params=["double", "researchkit"])
def comparer(request: pytest.FixtureRequest) -> RunComparer:
    if request.param == "researchkit":
        return ResearchKitRunComparer(request.getfixturevalue("runs"))
    return FakeComparer(
        {ZERO: ("mini@1", [0, 0, 0]), FIVE: ("mini@1", [1, 0, 0]), OTHER: ("mini@2", [0, 0, 0])}
    )


def test_contract_double_and_real(comparer: RunComparer) -> None:
    result = comparer.compare(ZERO, FIVE, metric=None)
    assert (result.metric, result.unit) == ("accuracy@1", "1")
    assert (result.groups, result.cases) == (3, 6)
    assert (result.baseline, result.candidate) == pytest.approx((0, 1 / 3))
    assert result.difference == pytest.approx(1 / 3)
    assert (result.interval is None) == (result.reason_code is not None)


def test_difference_is_candidate_minus_baseline(comparer: RunComparer) -> None:
    forward = comparer.compare(ZERO, FIVE, metric="accuracy@1")
    backward = comparer.compare(FIVE, ZERO, metric="accuracy@1")
    assert forward.difference == pytest.approx(-backward.difference)


@pytest.mark.parametrize("name", ["first.none.s17.a1", "../runs", ""])
def test_unknown_run(comparer: RunComparer, name: str) -> None:
    with pytest.raises(UnknownRunError):
        comparer.compare(ZERO, name, metric=None)
    with pytest.raises(UnknownRunError):
        comparer.compare(name, ZERO, metric=None)


def test_other_protocol_blocks_the_comparison(comparer: RunComparer) -> None:
    with pytest.raises(RunsNotComparableError) as error:
        comparer.compare(ZERO, OTHER, metric=None)
    assert error.value.differences


def test_changed_file_is_noticed(runs: Path, tmp_path: Path) -> None:
    copy = tmp_path / "runs"
    for name in (ZERO, FIVE):
        (copy / name).mkdir(parents=True)
        for file in (runs / name).iterdir():
            (copy / name / file.name).write_bytes(file.read_bytes())
    damage_file(copy / FIVE / "grades.jsonl")
    with pytest.raises(ValueError, match=r"changed|digest"):
        ResearchKitRunComparer(copy).compare(ZERO, FIVE, metric=None)
