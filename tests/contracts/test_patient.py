"""The same expectations for the double and for the simulated patient."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from clinicalreasoninglab.adapters.simulated_patient import SimulatedPatient
from clinicalreasoninglab.domain.patient_sim.answer import FactState, PatientAnswer, Statement
from clinicalreasoninglab.ports.episodes import InvalidEpisodeError, UnknownEpisodeError
from clinicalreasoninglab.ports.patient import PatientPort

ROOT = Path(__file__).resolve().parents[2]
INTAKE = ROOT / "data/synthetic_examples/intake"
NAMES = sorted(path.stem for path in INTAKE.glob("*.json"))
NOTHING = Statement(FactState.NOT_COLLECTED)
KNOWN = {
    ("intake-09", "fever"): (Statement(FactState.DENIED, False, None, "sim-patient-1"),),
    ("intake-09", "symptom_duration"): (
        Statement(FactState.REPORTED, 3, "d", "sim-patient-1"),
        Statement(FactState.REPORTED, 10, "d", "sim-form-1"),
    ),
    ("intake-09", "alcohol_use"): (Statement(FactState.DECLINED),),
    ("intake-09", "family_history_bleeding"): (Statement(FactState.UNKNOWN),),
}


class FakePatient:
    def answer(self, episode_id: str, concept: str) -> PatientAnswer:
        if episode_id not in NAMES:
            raise UnknownEpisodeError(episode_id)
        return PatientAnswer(concept, KNOWN.get((episode_id, concept), (NOTHING,)))


@pytest.fixture(params=["double", "simulator"])
def patient(request: pytest.FixtureRequest) -> PatientPort:
    return FakePatient() if request.param == "double" else SimulatedPatient(INTAKE)


@pytest.mark.parametrize("key", KNOWN)
def test_answer_comes_from_the_facts(patient: PatientPort, key: tuple[str, str]) -> None:
    assert patient.answer(*key) == PatientAnswer(key[1], KNOWN[key])


def test_missing_fact_is_not_invented(patient: PatientPort) -> None:
    assert patient.answer("intake-01", "tooth_pain").statements == (NOTHING,)


@pytest.mark.parametrize("name", ["intake-99", "../intake/intake-01", ""])
def test_unknown_episode(patient: PatientPort, name: str) -> None:
    with pytest.raises(UnknownEpisodeError):
        patient.answer(name, "fever")


def _concepts(name: str) -> list[str]:
    episode = json.loads((INTAKE / f"{name}.json").read_text("utf-8"))
    return sorted({item["concept"] for item in episode["observations"] + episode["missing"]})


@pytest.mark.parametrize("name", NAMES)
def test_consistent_answer(name: str) -> None:
    concepts = _concepts(name)
    patient = SimulatedPatient(INTAKE)
    first = {concept: patient.answer(name, concept) for concept in concepts}
    # Neither the order, a repetition nor a new simulator changes an answer.
    again = {concept: patient.answer(name, concept) for concept in reversed(concepts)}
    replay = SimulatedPatient(INTAKE)
    assert first == again == {concept: replay.answer(name, concept) for concept in concepts}


def _copy(folder: Path, change: Callable[[dict[str, Any]], object], name: str) -> None:
    episode = json.loads((INTAKE / f"{name}.json").read_text("utf-8"))
    change(episode)
    (folder / f"{name}.json").write_text(json.dumps(episode), "utf-8")


def _flip_fever(episode: dict[str, Any]) -> None:
    (fever,) = (item for item in episode["observations"] if item["concept"] == "fever")
    fever.update(state="reported", value=True)


def test_facts_are_frozen_after_the_first_question(tmp_path: Path) -> None:
    _copy(tmp_path, lambda episode: None, "intake-09")
    patient = SimulatedPatient(tmp_path)
    before = patient.answer("intake-09", "fever")
    _copy(tmp_path, _flip_fever, "intake-09")
    assert patient.answer("intake-09", "fever") == before
    assert SimulatedPatient(tmp_path).answer("intake-09", "fever") != before


def test_patient_does_not_know_the_future() -> None:
    patient = SimulatedPatient(INTAKE)
    # The letter about a loss of consciousness and the value of intake-11 arrive later.
    assert patient.answer("intake-11", "loss_of_consciousness").statements == (
        Statement(FactState.UNKNOWN),
    )
    assert [
        item.value for item in patient.answer("intake-11", "c_reactive_protein").statements
    ] == [None]
    # Revision 2 of this value is released after the as-of date.
    (value,) = patient.answer("intake-10", "c_reactive_protein").statements
    assert value.value == 48


@pytest.mark.parametrize("step", [1, -1])
def test_latest_known_revision_replaces_the_older_one(tmp_path: Path, step: int) -> None:
    def move(episode: dict[str, Any]) -> None:
        episode["as_of"] = "2026-03-17T13:00:00Z"
        episode["observations"] = episode["observations"][::step]

    _copy(tmp_path, move, "intake-10")
    (value,) = SimulatedPatient(tmp_path).answer("intake-10", "c_reactive_protein").statements
    assert value.value == 84


def test_missing_unit_stays_missing() -> None:
    (value,) = SimulatedPatient(INTAKE).answer("intake-08", "body_temperature").statements
    assert isinstance(value.value, float)
    assert value.unit is None


def _set(**changes: object) -> Callable[[dict[str, Any]], object]:
    return lambda episode: episode["observations"][0].update(changes)


@pytest.mark.parametrize(
    "change",
    [
        _set(state="maybe"),
        _set(state="unknown"),
        _set(state="denied", value=True),
        _set(value=None),
        _set(available_at="2026-03-09T08:00:00"),
        _set(available_at=None),
        lambda episode: episode["observations"][0].pop("source"),
        lambda episode: episode.pop("missing"),
        lambda episode: episode.update(observations=None),
        lambda episode: episode["missing"].append({"concept": "tooth_pain", "state": "reported"}),
    ],
)
def test_invalid_facts(tmp_path: Path, change: Callable[[dict[str, Any]], object]) -> None:
    _copy(tmp_path, change, "intake-01")
    with pytest.raises(InvalidEpisodeError, match="intake-01"):
        SimulatedPatient(tmp_path).answer("intake-01", "cough")


@pytest.mark.parametrize("concept", ["", "Fever", "chest pain", "tooth-pain"])
def test_malformed_concept(concept: str) -> None:
    with pytest.raises(ValueError, match="concept"):
        SimulatedPatient(INTAKE).answer("intake-01", concept)
