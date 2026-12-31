"""Use case that asks the simulated patient one question."""

from dataclasses import dataclass

from clinicalreasoninglab.domain.patient_sim.answer import PatientAnswer
from clinicalreasoninglab.domain.patient_sim.wording import adds_no_fact, plain_text
from clinicalreasoninglab.ports.episodes import EpisodeSource
from clinicalreasoninglab.ports.patient import Paraphraser, PatientPort


@dataclass(frozen=True, slots=True)
class Reply:
    """Answer with its wording.

    Attributes:
        answer: Frozen facts. Only these belong in the record of an interview.
        text: Display of the answer.
        paraphrased: Whether the text differs from the plain wording.
    """

    answer: PatientAnswer
    text: str
    paraphrased: bool


@dataclass(frozen=True, slots=True)
class AskPatient:
    """Ask for a concept and vary the wording if there is a paraphraser."""

    episodes: EpisodeSource
    patient: PatientPort
    paraphraser: Paraphraser | None = None

    def __call__(self, episode_id: str, concept: str) -> Reply:
        """Return the answer. A paraphrase that changes a fact is replaced by the plain text."""
        language = self.episodes.opening(episode_id).language
        answer = self.patient.answer(episode_id, concept)
        text = plain_text(answer, language)
        if self.paraphraser is not None:
            other = self.paraphraser.paraphrase(text, language)
            if other != text and adds_no_fact(answer, other, language):
                return Reply(answer, other, True)
        return Reply(answer, text, False)
