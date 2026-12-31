"""Access to the reference labels, for the scorer only (ADR-001)."""

from dataclasses import dataclass
from typing import Protocol


class UnknownReferenceError(ValueError):
    """No reference belongs to this episode."""

    def __init__(self, episode_id: str) -> None:
        super().__init__(f"no reference for episode {episode_id!r}")


class InvalidReferenceError(ValueError):
    """The stored reference does not follow its schema."""


@dataclass(frozen=True, slots=True)
class RequiredInformation:
    """Concepts that an interview has to find out.

    Attributes:
        required: All concepts of the list.
        critical: Those whose omission counts as critical.
    """

    required: tuple[str, ...]
    critical: tuple[str, ...]


class ReferenceSource(Protocol):
    """Reference store. A use case with an interview or a report must not get this port."""

    def required(self, episode_id: str) -> RequiredInformation:
        """Return the required list of an episode.

        Raises:
            UnknownReferenceError: If the episode has no reference.
            InvalidReferenceError: If the reference cannot be read.
        """
        ...
