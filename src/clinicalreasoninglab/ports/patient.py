"""Access to the answers of a simulated patient."""

from typing import Protocol

from clinicalreasoninglab.domain.patient_sim.answer import PatientAnswer


class PatientPort(Protocol):
    """Answer service, the only component that knows the hidden facts."""

    def answer(self, episode_id: str, concept: str) -> PatientAnswer:
        """Return what the patient of an episode knows about a concept at the as-of date.

        The same question always gets the same answer. A missing fact is never invented.

        Raises:
            UnknownEpisodeError: If there is no such episode.
            InvalidEpisodeError: If the episode cannot be read.
            ValueError: If the concept is malformed.
        """
        ...


class Paraphraser(Protocol):
    """Optional language model that varies the wording."""

    def paraphrase(self, text: str, language: str) -> str:
        """Return the same statement in other words. It gets no other fact of the episode."""
        ...
