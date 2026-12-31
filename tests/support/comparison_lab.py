"""Small lab whose runs the comparison tests read. It says nothing about a clinical question."""

from pathlib import Path

from bb_bench import Answer, Grader, Lab
from bb_contracts import (
    Catalogue,
    ComponentId,
    ComponentSpec,
    Digest,
    Direction,
    MetricSpec,
    MissingPolicy,
    Protocol,
    ProtocolId,
    Quantity,
    Reference,
)
from bb_testkit import grouped_questions

ROOT = Path(__file__).resolve().parents[2]
MINI = grouped_questions()
DATASET = Reference("mini-grouped-questions", 1)
SPLIT = Reference("mini-grouped-questions-split", 1)
ACCURACY = Reference("accuracy", 1)


class Always:
    """Return the same number for each question."""

    def __init__(self, number):
        self.number = number

    def predict(self, data, *, seed):
        return Answer(self.number)


class Five(Always):
    def __init__(self):
        super().__init__(5)


class Zero(Always):
    def __init__(self):
        super().__init__(0)


METHODS = {Reference("five", 1): Five, Reference("zero", 1): Zero}


def component(reference):
    return ComponentSpec(
        id=ComponentId(reference.name),
        version=reference.version,
        kind="strategy",
        entrypoint=f"comparison_lab:{METHODS[reference].__name__}",
        digest=Digest("0" * 64),
        params=(),
        capabilities=frozenset({"offline"}),
        license_ref="MIT",
    )


def protocol(version):
    metric = MetricSpec(
        "accuracy",
        1,
        "1",
        Direction.HIGHER,
        "All cases.",
        "mean",
        MissingPolicy.KEEP_IN_DENOMINATOR,
    )
    return Protocol(
        id=ProtocolId("mini"),
        version=version,
        task="Add two numbers.",
        input_schema=Reference("question", 1),
        label_schema=Reference("number", 1),
        metric_specs=(metric,),
        budget=(("questions", Quantity(6, "1")),),
        stop_rules=(),
    )


LAB = Lab(
    catalogue=Catalogue(
        protocols=[protocol(version) for version in (1, 2)],
        components=[component(reference) for reference in METHODS],
        datasets={DATASET: MINI.dataset},
        splits={SPLIT: MINI.split},
    ),
    files={DATASET: Path.cwd() / f"{MINI.dataset.id}.json"},
    environment=Reference("clinicalreasoninglab-tests", 1),
    lockfile=ROOT / "uv.lock",
    partition="test",
    cases=lambda: MINI.cases,
    labels=lambda: MINI.labels,
    graders={ACCURACY: Grader(lambda answer, label: float(answer == label), missing=0)},
    strategy=lambda components, settings: METHODS[components["strategy"].ref],
)
