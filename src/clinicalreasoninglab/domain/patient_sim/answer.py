"""What a simulated patient says about one concept."""

from dataclasses import dataclass
from enum import StrEnum


class FactState(StrEnum):
    """State of a statement (ADR-006). A contradiction is derived and never stated."""

    REPORTED = "reported"
    DENIED = "denied"
    VERIFIED = "verified"
    UNKNOWN = "unknown"
    DECLINED = "declined"
    NOT_COLLECTED = "not_collected"


@dataclass(frozen=True, slots=True)
class Statement:
    """One frozen fact.

    Attributes:
        state: How the value is known, or why it is missing.
        value: Yes or no, a number or a word. None if the fact is missing.
        unit: Unit of a number. None if the source does not name one.
        source: Constructed person, device or document. None if the fact is missing.
    """

    state: FactState
    value: bool | int | float | str | None = None
    unit: str | None = None
    source: str | None = None


@dataclass(frozen=True, slots=True)
class PatientAnswer:
    """Complete answer to the question about one concept.

    Attributes:
        concept: Subject of the question.
        statements: At least one. Several statements may contradict each other.
    """

    concept: str
    statements: tuple[Statement, ...]
