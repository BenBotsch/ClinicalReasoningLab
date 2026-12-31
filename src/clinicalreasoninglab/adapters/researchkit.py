"""Ports on top of the runner and the comparison of ResearchKit."""

import json
from collections.abc import Callable
from datetime import UTC
from pathlib import Path

from bb_bench import Case, ComparisonBlockedError, FailureReason, Strategy, compare
from bb_bench.isolation import network_blocked, random_state_restored
from bb_bench.strategy import predict_case, prepare
from bb_bench.workflow import StoredRun, find_run
from bb_contracts import Reference, RunId

from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.case_runner import CaseResult, CaseStatus
from clinicalreasoninglab.ports.run_comparer import (
    RunComparison,
    RunsNotComparableError,
    UnknownRunError,
)

_RUN = RunId("run-case")


class ResearchKitCaseRunner:
    """Runs a strategy like the benchmark does, but for one case and without storing a run."""

    def __init__(self, create: Callable[[], Strategy]) -> None:
        self._create = create

    def run(self, opening: Opening, *, seed: int) -> CaseResult:
        """Run the strategy with a blocked network. Its errors lead to a failed result."""
        case = Case.from_record(
            {
                "id": opening.episode_id,
                "group": opening.patient_group,
                "language": opening.language,
                "as_of": opening.as_of.astimezone(UTC).isoformat().replace("+00:00", "Z"),
                "reason": opening.reason,
            },
            id_field="id",
            group_field="group",
            inputs=("language", "as_of", "reason"),
        )
        with random_state_restored(), network_blocked():
            strategy = prepare(_RUN, self._create, (), seed)
            if isinstance(strategy, FailureReason):
                return CaseResult(CaseStatus.FAILED, reason_code=strategy.value)
            result = predict_case(_RUN, strategy, case, seed)
        output = None if result.value_json is None else json.loads(result.value_json)
        return CaseResult(CaseStatus(result.status.value), output, result.reason_code)


class ResearchKitRunComparer:
    """Compares runs that the command `research run` has stored in a folder."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def compare(self, baseline: str, candidate: str, *, metric: str | None) -> RunComparison:
        """Compare two runs on the same cases and resample whole groups."""
        first, second = self._find(baseline), self._find(candidate)
        try:
            result = compare(
                first.folder, second.folder, protocol=first.protocol, metric=_metric(first, metric)
            )
        except ComparisonBlockedError as error:
            raise RunsNotComparableError(error.differences) from error
        return RunComparison(
            metric=str(result.metric.ref),
            unit=result.metric.unit,
            baseline=result.baseline.estimate,
            candidate=result.candidate.estimate,
            difference=result.difference,
            interval=result.interval,
            reason_code=result.reason_code,
            groups=result.groups,
            cases=result.cases,
            better=result.better,
        )

    def _find(self, name: str) -> StoredRun:
        try:
            folder = self._folder / RunId(name).value
        except ValueError:
            raise UnknownRunError(name) from None
        if not folder.is_dir():
            raise UnknownRunError(name)
        return find_run(self._folder, name)


def _metric(run: StoredRun, name: str | None) -> Reference:
    if name is not None:
        return Reference.parse(name)
    metrics = [item.ref for item in run.protocol.metric_specs]
    if len(metrics) > 1:
        raise ValueError(f"choose one metric of {', '.join(map(str, metrics))}")
    return metrics[0]
