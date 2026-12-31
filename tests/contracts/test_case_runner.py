"""The same expectations for the double and for the runner on top of ResearchKit."""

import os
import random
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from pkgutil import resolve_name

import pytest
from bb_bench import Answer
from bb_testkit import StrategyContract

from clinicalreasoninglab.adapters.opening_only import OpeningOnly
from clinicalreasoninglab.adapters.researchkit import ResearchKitCaseRunner
from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.case_runner import CaseResult, CaseRunner, CaseStatus

SUPPORT = Path(__file__).resolve().parents[1] / "support"
OPENING = Opening("intake-01", "sim-101", "de", datetime(2026, 3, 9, 10, tzinfo=UTC), "Hüsteln")
VISIBLE = {"as_of": "2026-03-09T10:00:00Z", "language": "de", "reason": "Hüsteln"}


@pytest.fixture(autouse=True)
def importable(monkeypatch: pytest.MonkeyPatch) -> None:
    paths = [str(SUPPORT), *filter(None, [os.environ.get("PYTHONPATH")])]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(paths))
    monkeypatch.syspath_prepend(SUPPORT)


class FakeCaseRunner:
    def __init__(self, entrypoint: str) -> None:
        self._strategy = resolve_name(entrypoint)()

    def run(self, opening: Opening, *, seed: int) -> CaseResult:
        try:
            result = self._strategy.predict(dict(VISIBLE), seed=seed)
        except Exception:
            return CaseResult(CaseStatus.FAILED, reason_code="strategy_error")
        if isinstance(result, Answer):
            return CaseResult(CaseStatus.OK, result.value)
        return CaseResult(CaseStatus.ABSTAIN, reason_code=result.reason_code)


type Create = Callable[[str], CaseRunner]


@pytest.fixture(params=[FakeCaseRunner, ResearchKitCaseRunner], ids=["double", "researchkit"])
def create(request: pytest.FixtureRequest) -> Create:
    runner: Create = request.param
    return runner


def test_contract_double_and_real(create: Create) -> None:
    result = create("scripted:Echo").run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.OK, {"seen": VISIBLE})


def test_abstention_keeps_its_reason(create: Create) -> None:
    result = create("scripted:Silent").run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.ABSTAIN, reason_code="no_answer")


def test_error_becomes_a_failed_case(create: Create) -> None:
    result = create("scripted:Failing").run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.FAILED, reason_code="strategy_error")


def test_same_seed_leads_to_the_same_result(create: Create) -> None:
    runner = create("scripted:Seed")
    first = runner.run(OPENING, seed=17)
    assert first == runner.run(OPENING, seed=17) != runner.run(OPENING, seed=18)


@pytest.mark.parametrize(
    ("strategy", "reason"),
    [
        ("scripted:Connecting", "network_blocked"),
        ("scripted:TooLarge", "resource_out_of_memory"),
        ("scripted:NotANumber", "invalid_output"),
        ("scripted:Broken", "resource_out_of_memory"),
        ("scripted:Missing", "strategy_error"),
        ("no_such_module:Strategy", "strategy_error"),
        ("scripted:Crashing", "strategy_crashed"),
        ("scripted:CrashingAtTheEnd", "strategy_crashed"),
        ("scripted:QuietlyCrashing", "strategy_crashed"),
    ],
)
def test_researchkit_names_the_cause(strategy: str, reason: str) -> None:
    result = ResearchKitCaseRunner(strategy).run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.FAILED, reason_code=reason)


def test_output_of_a_strategy_does_not_change_the_result() -> None:
    result = ResearchKitCaseRunner("scripted:Printing").run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.OK, "answer")


def test_strategy_runs_in_its_own_process() -> None:
    result = ResearchKitCaseRunner("scripted:ProcessId").run(OPENING, seed=17)
    assert result.status is CaseStatus.OK
    assert result.output != os.getpid()


def test_strategy_can_use_installed_code() -> None:
    result = ResearchKitCaseRunner("scripted:Library").run(OPENING, seed=17)
    assert result == CaseResult(CaseStatus.OK, 1)


def test_random_state_of_the_caller_stays() -> None:
    before = random.getstate()
    ResearchKitCaseRunner("scripted:Random").run(OPENING, seed=17)
    assert random.getstate() == before


class TestOpeningOnly(StrategyContract):
    inputs = (VISIBLE, {**VISIBLE, "reason": "Schwindel"})

    def factory(self) -> type[OpeningOnly]:
        return OpeningOnly

    def test_no_finding_is_invented(self) -> None:
        answer = OpeningOnly().predict(VISIBLE, seed=1)
        assert answer.value == {"reason": "Hüsteln", "questions": [], "observations": []}
