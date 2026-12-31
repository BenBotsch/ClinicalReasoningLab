"""German wording of an answer and the check of a paraphrase.

The structured answer is what counts. The text is a display of it (ADR-009).
"""

from clinicalreasoninglab.domain.patient_sim.answer import FactState, PatientAnswer, Statement

LABELS = {
    "abdominal_pain": "Bauchschmerzen",
    "alcohol_use": "Alkoholkonsum",
    "anticoagulant_use": "Einnahme von Gerinnungshemmern",
    "back_pain": "Rückenschmerzen",
    "blood_glucose": "Blutzucker",
    "body_temperature": "Körpertemperatur",
    "c_reactive_protein": "C-reaktives Protein",
    "chest_pain_at_rest": "Brustschmerzen in Ruhe",
    "chest_pain_on_exertion": "Brustschmerzen bei Belastung",
    "cough": "Husten",
    "diabetes": "Diabetes",
    "diarrhoea": "Durchfall",
    "dizziness": "Schwindel",
    "easy_bruising": "Neigung zu blauen Flecken",
    "fall": "Sturz",
    "family_history_bleeding": "Blutungsneigung in der Familie",
    "family_history_heart_disease": "Herzkrankheiten in der Familie",
    "fever": "Fieber",
    "fluid_intake": "Trinkmenge",
    "headache": "Kopfschmerzen",
    "hearing_loss": "Hörverlust",
    "heart_rate": "Puls",
    "known_allergy": "Bekannte Allergie",
    "leg_weakness": "Schwäche in den Beinen",
    "loss_of_consciousness": "Bewusstlosigkeit",
    "nausea": "Übelkeit",
    "neck_stiffness": "Nackensteifigkeit",
    "night_sweats": "Nachtschweiß",
    "nosebleed": "Nasenbluten",
    "occupational_exposure": "Schadstoffe bei der Arbeit",
    "occupational_strain": "Körperliche Belastung bei der Arbeit",
    "previous_abdominal_surgery": "Frühere Operation am Bauch",
    "previous_back_surgery": "Frühere Operation am Rücken",
    "severe_breathing_difficulty": "Schwere Atemnot",
    "sleep_duration": "Schlafdauer",
    "smoking": "Rauchen",
    "sputum": "Auswurf",
    "symptom_duration": "Dauer der Beschwerden",
    "travel_history": "Reisen",
    "visual_disturbance": "Sehstörungen",
    "vomiting": "Erbrechen",
    "weight_loss": "Gewichtsverlust",
    "witnessed_event": "Zeugen des Ereignisses",
}
_WORDS = {"reduced": "vermindert"}
_MISSING = {
    FactState.UNKNOWN: "weiß ich nicht",
    FactState.DECLINED: "möchte ich nicht sagen",
    FactState.NOT_COLLECTED: "keine Angabe",
}
# Words that state nothing about time, degree, certainty or negation. An addition needs a test.
_FILLER = frozenset(
    ("also", "das", "den", "der", "die", "es", "habe", "ich", "ist", "mein", "meine", "und")
)
_PUNCTUATION = ".,:;!"


def plain_text(answer: PatientAnswer, language: str) -> str:
    """Return the fixed wording of an answer.

    A concept without a label keeps its name.

    Raises:
        ValueError: If there is no wording for the language.
    """
    if language != "de":
        raise ValueError(f"no wording for the language {language!r}")
    return " ".join(f"{_label(answer)}: {_value(item)}." for item in answer.statements)


def adds_no_fact(answer: PatientAnswer, text: str, language: str) -> bool:
    """Check whether a paraphrase says the same as the plain text.

    Apart from a few filler words, the text must consist of the words of the plain text. The
    values must appear completely and in the same order. The check rejects many harmless
    sentences, because it does not understand any of them.
    """
    label = _tokens(_label(answer))
    found = _tokens(text)
    return set(label) <= set(found) and _values(found, label) == _values(
        _tokens(plain_text(answer, language)), label
    )


def _label(answer: PatientAnswer) -> str:
    return LABELS.get(answer.concept, answer.concept)


def _value(statement: Statement) -> str:
    value = statement.value
    if value is None:
        return _MISSING[statement.state]
    if isinstance(value, bool):
        return "ja" if value else "nein"
    if isinstance(value, str):
        return _WORDS.get(value, value)
    if statement.unit is None:
        return f"{value} ohne Einheit"
    if statement.unit == "d":
        return f"{value} {'Tag' if value == 1 else 'Tage'}"
    return f"{value} {statement.unit}"


def _tokens(text: str) -> list[str]:
    # Any other character stays part of its word, so "-3" and "ja?" are different words.
    return [word for part in text.casefold().split() if (word := part.strip(_PUNCTUATION))]


def _values(tokens: list[str], label: list[str]) -> list[str]:
    return [token for token in tokens if token not in label and token not in _FILLER]
