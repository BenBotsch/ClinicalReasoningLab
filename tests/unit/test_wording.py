"""Plain wording of an answer and the check of a paraphrase."""

import json
from pathlib import Path

import pytest

from clinicalreasoninglab.adapters.episode_files import EpisodeFiles
from clinicalreasoninglab.adapters.simulated_patient import SimulatedPatient
from clinicalreasoninglab.application.ask_patient import AskPatient
from clinicalreasoninglab.domain.patient_sim.answer import FactState, PatientAnswer, Statement
from clinicalreasoninglab.domain.patient_sim.wording import LABELS, adds_no_fact, plain_text

INTAKE = Path(__file__).resolve().parents[2] / "data/synthetic_examples/intake"


def answer(concept: str, *statements: Statement) -> PatientAnswer:
    return PatientAnswer(concept, statements)


YES = answer("fever", Statement(FactState.REPORTED, True, None, "sim-patient-1"))
NO = answer("fever", Statement(FactState.DENIED, False, None, "sim-patient-1"))
DAYS = answer("symptom_duration", Statement(FactState.REPORTED, 3, "d", "sim-patient-1"))
BOTH = answer(
    "blood_glucose",
    Statement(FactState.VERIFIED, 5.5, "mmol/L", "sim-device-1"),
    Statement(FactState.VERIFIED, 99, "mg/dL", "sim-device-2"),
)


@pytest.mark.parametrize(
    ("given", "text"),
    [
        (YES, "Fieber: ja."),
        (NO, "Fieber: nein."),
        (DAYS, "Dauer der Beschwerden: 3 Tage."),
        (answer("fever", Statement(FactState.UNKNOWN)), "Fieber: weiß ich nicht."),
        (answer("fever", Statement(FactState.DECLINED)), "Fieber: möchte ich nicht sagen."),
        (answer("fever", Statement(FactState.NOT_COLLECTED)), "Fieber: keine Angabe."),
        (answer("heart_rate", Statement(FactState.VERIFIED, 88, "/min", "a")), "Puls: 88 /min."),
        (
            answer("body_temperature", Statement(FactState.VERIFIED, 38.4, None, "a")),
            "Körpertemperatur: 38.4 ohne Einheit.",
        ),
        (
            answer("fluid_intake", Statement(FactState.REPORTED, "low", None, "a")),
            "Trinkmenge: low.",
        ),
        (answer("tooth_pain", Statement(FactState.NOT_COLLECTED)), "tooth_pain: keine Angabe."),
        (
            answer("symptom_duration", Statement(FactState.REPORTED, 1, "d", "a")),
            "Dauer der Beschwerden: 1 Tag.",
        ),
        (
            answer("fluid_intake", Statement(FactState.REPORTED, "reduced", None, "a")),
            "Trinkmenge: vermindert.",
        ),
        (BOTH, "Blutzucker: 5.5 mmol/L. Blutzucker: 99 mg/dL."),
    ],
)
def test_plain_text(given: PatientAnswer, text: str) -> None:
    assert plain_text(given, "de") == text
    assert adds_no_fact(given, text, "de")


def test_other_language_has_no_wording() -> None:
    with pytest.raises(ValueError, match="'fr'"):
        plain_text(YES, "fr")


def test_every_concept_of_the_fixtures_has_a_label() -> None:
    episodes = [json.loads(path.read_text("utf-8")) for path in INTAKE.glob("*.json")]
    concepts = {x["concept"] for e in episodes for x in e["observations"] + e["missing"]}
    assert concepts <= LABELS.keys()
    assert len(set(LABELS.values())) == len(LABELS)


@pytest.mark.parametrize(
    ("given", "text"),
    [
        (YES, "Ja, ich habe Fieber."),
        (NO, "Also Fieber, nein!"),
        (DAYS, "Die Dauer der Beschwerden ist 3 Tage."),
        (BOTH, "Mein Blutzucker ist 5.5 mmol/L und 99 mg/dL."),
    ],
)
def test_harmless_paraphrase_is_accepted(given: PatientAnswer, text: str) -> None:
    assert adds_no_fact(given, text, "de")


@pytest.mark.parametrize(
    ("given", "text"),
    [
        (YES, "Fieber: ja. Husten: ja."),
        (YES, "Ja, ich habe hohes Fieber."),
        (YES, "Ja, ich habe seit gestern Fieber."),
        (YES, "Ja, ich habe 39 Fieber."),
        (YES, "Fieber: nein."),
        (YES, "Fieber: ja, nein."),
        (YES, "Fieber: ja?"),
        (YES, "Ja."),
        (YES, "Fieber."),
        (YES, ""),
        (NO, "Ich habe Fieber."),
        (DAYS, "Dauer der Beschwerden: 30 Tage."),
        (DAYS, "Dauer der Beschwerden: -3 Tage."),
        (DAYS, "Dauer der Beschwerden: 3."),
        (DAYS, "Dauer der Beschwerden: 3 Wochen."),
        (BOTH, "Blutzucker: 99 mmol/L und 5.5 mg/dL."),
        (BOTH, "Blutzucker: 5.5 mmol/L."),
    ],
)
def test_changed_fact_is_rejected(given: PatientAnswer, text: str) -> None:
    assert not adds_no_fact(given, text, "de")


class Scripted:
    """Stands for a language model and records what it receives."""

    def __init__(self, change: str) -> None:
        self.change = change
        self.received: list[tuple[str, str]] = []

    def paraphrase(self, text: str, language: str) -> str:
        self.received.append((text, language))
        return self.change.format(text)


def ask(model: Scripted | None = None) -> AskPatient:
    return AskPatient(EpisodeFiles(INTAKE), SimulatedPatient(INTAKE), model)


def test_paraphrase_adds_no_fact() -> None:
    model = Scripted("{} Und Husten: ja.")
    reply = ask(model)("intake-09", "fever")
    assert reply == ask()("intake-09", "fever")
    assert (reply.text, reply.paraphrased) == ("Fieber: nein.", False)


def test_accepted_paraphrase_changes_only_the_text() -> None:
    model = Scripted("Also, {}")
    reply = ask(model)("intake-09", "fever")
    assert (reply.text, reply.paraphrased) == ("Also, Fieber: nein.", True)
    assert reply.answer == ask()("intake-09", "fever").answer


def test_model_receives_nothing_but_the_plain_text() -> None:
    model = Scripted("{}")
    assert ask(model)("intake-09", "fever").paraphrased is False
    assert model.received == [("Fieber: nein.", "de")]
