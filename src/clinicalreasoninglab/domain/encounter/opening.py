"""What an interview knows before the first question."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Opening:
    """Released start of a visit. It has no field for a hidden fact.

    Attributes:
        episode_id: Constructed episode.
        patient_group: Unit of every split. A strategy does not get it.
        language: Language of the interview.
        as_of: Date up to which information counts.
        reason: Reason for the visit in the words of the patient.
    """

    episode_id: str
    patient_group: str
    language: str
    as_of: datetime
    reason: str

    def __post_init__(self) -> None:
        for name in ("episode_id", "patient_group", "language", "reason"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is no text or empty")
        if self.as_of.utcoffset() is None:
            raise ValueError("as_of has no time zone")
