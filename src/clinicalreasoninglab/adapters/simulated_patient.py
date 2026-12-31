"""Simulated patient on top of the hidden facts of ResearchKit."""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from bb_contracts import Reference
from bb_interview import Question, State
from bb_testkit import Fact, HiddenFacts

from clinicalreasoninglab.adapters.episode_files import invalid_episode, read_episode
from clinicalreasoninglab.domain.patient_sim.answer import FactState, PatientAnswer, Statement

_CONCEPT = re.compile(r"[a-z]+(?:_[a-z]+)*")
# ResearchKit needs an origin for every fact, but the episode names none for a missing one.
_NO_SOURCE = "episode"


class SimulatedPatient:
    """Answers from the files of the episodes.

    The facts of an episode are read with its first question and stay in memory, so a later
    change of the file does not change an answer. They never leave this class as a whole.
    """

    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._facts: dict[str, HiddenFacts] = {}

    def answer(self, episode_id: str, concept: str) -> PatientAnswer:
        """Return all statements about the concept that are known at the as-of date."""
        if not _CONCEPT.fullmatch(concept):
            raise ValueError(f"malformed concept {concept!r}")
        if episode_id not in self._facts:
            episode = read_episode(self._folder, episode_id)
            with invalid_episode(episode_id):
                self._facts[episode_id] = _hidden_facts(episode)
        question = Question(Reference(f"ask-{concept.replace('_', '-')}", 1), concept)
        found = self._facts[episode_id].answer(question)
        return PatientAnswer(concept, tuple(_statement(fact) for fact in found))


def _hidden_facts(episode: dict[str, Any]) -> HiddenFacts:
    as_of = datetime.fromisoformat(episode["as_of"])
    latest: dict[str, dict[str, Any]] = {}
    for item in episode["observations"]:
        known = latest.get(item["id"])
        if datetime.fromisoformat(item["available_at"]) <= as_of and (
            known is None or item["revision"] > known["revision"]
        ):
            latest[item["id"]] = item
    observed = [
        Fact.of(
            item["concept"],
            State(item["state"]),
            item["source"],
            _with_unit(item["value"], item["unit"]),
        )
        for item in latest.values()
    ]
    missing = [
        Fact.of(item["concept"], State(item["state"]), _NO_SOURCE) for item in episode["missing"]
    ]
    return HiddenFacts((*observed, *missing))


def _with_unit(value: object, unit: object) -> object:
    # A number without its unit could be misread, so both form one value. The unit may be null.
    if isinstance(value, int | float) and not isinstance(value, bool):
        return {"value": value, "unit": unit}
    return value


def _statement(fact: Fact) -> Statement:
    state = FactState(fact.state.value)
    if fact.value_json is None:
        return Statement(state)
    value = json.loads(fact.value_json)
    if isinstance(value, dict):
        return Statement(state, value["value"], value["unit"], fact.origin)
    return Statement(state, value, None, fact.origin)
