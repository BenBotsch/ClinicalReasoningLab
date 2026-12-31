"""Which version of an observation is known at a date (ADR-002, ADR-004)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Version:
    """Identity and release of one version of an observation.

    Attributes:
        id: Observation.
        revision: Number of the version. A higher one corrects a lower one.
        available_at: Time of the release, which may be later than the collection.
    """

    id: str
    revision: int
    available_at: datetime

    def __post_init__(self) -> None:
        if self.available_at.utcoffset() is None:
            raise ValueError(f"{self.id}: available_at has no time zone")


def latest_known(versions: Iterable[Version], cutoff: datetime) -> frozenset[Version]:
    """Return the highest revision of each observation that was released by the cutoff.

    Raises:
        ValueError: If the cutoff has no time zone or a revision appears twice.
    """
    if cutoff.utcoffset() is None:
        raise ValueError("the cutoff has no time zone")
    seen: set[tuple[str, int]] = set()
    latest: dict[str, Version] = {}
    for version in versions:
        key = (version.id, version.revision)
        if key in seen:
            raise ValueError(f"{version.id}: revision {version.revision} appears twice")
        seen.add(key)
        known = latest.get(version.id)
        if version.available_at <= cutoff and (known is None or version.revision > known.revision):
            latest[version.id] = version
    return frozenset(latest.values())
