"""Comparison of two scored runs."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


class UnknownRunError(ValueError):
    """No run has this ID."""

    def __init__(self, run_id: str) -> None:
        super().__init__(f"unknown run {run_id!r}")


class RunsNotComparableError(ValueError):
    """Two runs do not fit together.

    Attributes:
        differences: Every reason.
    """

    def __init__(self, differences: Sequence[str]) -> None:
        super().__init__(f"the runs cannot be compared: {'; '.join(differences)}")
        self.differences = tuple(differences)


@dataclass(frozen=True, slots=True)
class RunComparison:
    """Difference between two runs, candidate minus baseline.

    Attributes:
        metric: Name and version of the metric.
        unit: Unit of all values.
        baseline: Value of the baseline.
        candidate: Value of the candidate.
        difference: Candidate minus baseline.
        interval: Bounds of the 95 percent interval over patient groups, if there is one.
        reason_code: Reason for a missing interval.
        groups: Number of independent groups.
        cases: Number of cases.
        better: `baseline`, `candidate` or None if the interval shows no difference.
    """

    metric: str
    unit: str
    baseline: float
    candidate: float
    difference: float
    interval: tuple[float, float] | None
    reason_code: str | None
    groups: int
    cases: int
    better: str | None


class RunComparer(Protocol):
    """Reader of scored runs."""

    def compare(self, baseline: str, candidate: str, *, metric: str | None) -> RunComparison:
        """Compare two runs on the same cases.

        Args:
            baseline: ID of the baseline run.
            candidate: ID of the candidate run.
            metric: Metric such as `recall@1`. It may be missing if the protocol has only one.

        Raises:
            UnknownRunError: If a run does not exist.
            RunsNotComparableError: If the runs differ in their protocol, split or cases.
            ValueError: If a run is not scored, was changed or has no such metric.
        """
        ...
