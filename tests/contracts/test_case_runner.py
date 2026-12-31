"""The same expectations for the double and for the runner on top of ResearchKit."""

import random
import socket
from collections.abc import Callable
from datetime import UTC, datetime
from functools import partial

import pytest
from bb_bench import Abstention, Answer
from bb_testkit import StrategyContract

from clinicalreasoninglab.adapters.opening_only import OpeningOnly
from clinicalreasoninglab.adapters.researchkit import ResearchKitCaseRunner
from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.case_runner import CaseResult, CaseRunner, CaseStatus

OPENING = Opening("intake-01", "sim-101", "de", datetime(2026, 3, 9, 10, tzinfo=UTC), "Husten")
VISIBLE = {"as_of": "2026-03-09T10:00:00Z", "language": "de", "reason": "Husten"}

type Behaviour = Callable[[object, int], object]


class Scripted:
    """Strategy whose answer is a function. `None` stands for an abstention."""

    def __init__(self, behaviour: Behaviour) -> None:
        self._behaviour = behaviour

    def predict(self, data: object, *, seed: int) -> Answer | Abstention:
        value = self._behaviour(data, seed)
        return Abstention("no_answer") if value is None else Answer(value)


class FakeCaseRunner:
    def __init__(self, behaviour: Behaviour) -> None:
        self._behaviour = behaviour

    def run(self, opening: Opening, *, seed: int) -> CaseResult:
        try:
            value = self._behaviour(dict(VISIBLE), seed)
        except Exception:
            return CaseResult(CaseStatus.FAILED, reason_code="strategy_error")
        if value is None:
            return CaseResult(CaseStatus.ABSTAIN, reason_code="no_answer")
        return CaseResult(CaseStatus.OK, value)


type Create = Callable[[Behaviour], CaseRunner]


@pytest.fixture(params=["double", "researchkit"])
def create(request: pytest.FixtureRequest) -> Create:
    if request.param == "double":
        return FakeCaseRunner
    return lambda behaviour: ResearchKitCaseRunner(partial(Scripted, behaviour))


def test_contract_double_and_real(create: Create) -> None:
    result = create(lambda data, seed: {"seen": data}).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.OK, {"seen": VISIBLE})


def test_abstention_keeps_its_reason(create: Create) -> None:
    result = create(lambda data, seed: None).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.ABSTAIN, reason_code="no_answer")


def test_error_becomes_a_failed_case(create: Create) -> None:
    def fail(data: object, seed: int) -> object:
        raise RuntimeError("text of the case")

    result = create(fail).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.FAILED, reason_code="strategy_error")


def test_same_seed_leads_to_the_same_result(create: Create) -> None:
    runner = create(lambda data, seed: seed)
    assert runner.run(OPENING, seed=17) == runner.run(OPENING, seed=17)


def _connect(data: object, seed: int) -> object:
    socket.create_connection(("127.0.0.1", 9), timeout=1)
    return "connected"


def _too_large(data: object, seed: int) -> object:
    raise MemoryError


@pytest.mark.parametrize(
    ("behaviour", "reason"),
    [
        (_connect, "network_blocked"),
        (_too_large, "resource_out_of_memory"),
        (lambda data, seed: float("nan"), "invalid_output"),
    ],
)
def test_researchkit_names_the_cause(behaviour: Behaviour, reason: str) -> None:
    result = ResearchKitCaseRunner(partial(Scripted, behaviour)).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.FAILED, reason_code=reason)


def test_strategy_that_cannot_be_created_fails() -> None:
    def broken() -> Scripted:
        raise MemoryError

    result = ResearchKitCaseRunner(broken).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.FAILED, reason_code="resource_out_of_memory")


def test_global_random_state_is_restored() -> None:
    before = random.getstate()
    ResearchKitCaseRunner(partial(Scripted, lambda data, seed: random.random())).run(
        OPENING, seed=17
    )
    assert random.getstate() == before


class TestOpeningOnly(StrategyContract):
    inputs = (VISIBLE, {**VISIBLE, "reason": "Schwindel"})

    def factory(self) -> type[OpeningOnly]:
        return OpeningOnly

    def test_no_finding_is_invented(self) -> None:
        answer = OpeningOnly().predict(VISIBLE, seed=1)
        assert answer.value == {"reason": "Husten", "questions": [], "observations": []}
