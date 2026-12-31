"""Execution of one interview strategy on one case."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from clinicalreasoninglab.domain.encounter.opening import Opening


class CaseStatus(StrEnum):
    """Outcome of a case."""

    OK = "ok"
    ABSTAIN = "abstain"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class CaseResult:
    """Result of one case.

    Attributes:
        status: Outcome. A technical failure is never an abstention.
        output: Record of the interview as JSON value, if there is one.
        reason_code: Reason for a missing record.
    """

    status: CaseStatus
    output: object = None
    reason_code: str | None = None


class CaseRunner(Protocol):
    """Runner with a fixed strategy."""

    def run(self, opening: Opening, *, seed: int) -> CaseResult:
        """Run the strategy without access to the network or to stored data.

        Its errors lead to a failed result.
        """
        ...
