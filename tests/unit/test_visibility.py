"""Which version of an observation is known at a date."""

from datetime import UTC, datetime
from itertools import permutations

import pytest

from clinicalreasoninglab.domain.encounter.visibility import Version, latest_known


def at(hour: int) -> datetime:
    return datetime(2026, 3, 9, hour, tzinfo=UTC)


FIRST, CORRECTED, OTHER = (
    Version("o1", 1, at(11)),
    Version("o1", 2, at(13)),
    Version("o2", 1, at(9)),
)


@pytest.mark.parametrize(
    ("hour", "known"),
    [
        (8, set()),
        (10, {OTHER}),
        (11, {OTHER, FIRST}),
        (12, {OTHER, FIRST}),
        (13, {OTHER, CORRECTED}),
    ],
)
def test_no_future_version(hour: int, known: set[Version]) -> None:
    for order in permutations([FIRST, CORRECTED, OTHER]):
        assert latest_known(order, at(hour)) == known


def test_repeated_revision_is_rejected() -> None:
    with pytest.raises(ValueError, match="o1"):
        latest_known([FIRST, Version("o1", 1, at(12))], at(13))


def test_time_zone_is_required() -> None:
    with pytest.raises(ValueError, match="time zone"):
        Version("o1", 1, datetime(2026, 3, 9))
    with pytest.raises(ValueError, match="time zone"):
        latest_known([FIRST], datetime(2026, 3, 9))
