"""Access to the released part of an episode."""

from typing import Protocol

from clinicalreasoninglab.domain.encounter.opening import Opening


class UnknownEpisodeError(ValueError):
    """No episode has this ID."""

    def __init__(self, episode_id: str) -> None:
        super().__init__(f"unknown episode {episode_id!r}")


class InvalidEpisodeError(ValueError):
    """The stored episode does not follow its schema."""


class EpisodeSource(Protocol):
    """Source of constructed episodes."""

    def opening(self, episode_id: str) -> Opening:
        """Return the start of a visit without any hidden fact.

        Raises:
            UnknownEpisodeError: If there is no such episode.
            InvalidEpisodeError: If the episode cannot be read.
        """
        ...
