"""The same expectations for the double and for the files."""

import json
import shutil
from collections.abc import Callable
from dataclasses import fields
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from clinicalreasoninglab.adapters.episode_files import EpisodeFiles, read_episode
from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.episodes import (
    EpisodeSource,
    InvalidEpisodeError,
    UnknownEpisodeError,
)

INTAKE = Path(__file__).resolve().parents[2] / "data/synthetic_examples/intake"
FIRST = Opening(
    "intake-01",
    "sim-101",
    "de",
    datetime(2026, 3, 9, 10, tzinfo=UTC),
    "Husten seit einigen Tagen",
)


class FakeEpisodes:
    def __init__(self, *openings: Opening) -> None:
        self._openings = {item.episode_id: item for item in openings}

    def opening(self, episode_id: str) -> Opening:
        try:
            return self._openings[episode_id]
        except KeyError:
            raise UnknownEpisodeError(episode_id) from None


@pytest.fixture(params=["double", "files"])
def source(request: pytest.FixtureRequest) -> EpisodeSource:
    return FakeEpisodes(FIRST) if request.param == "double" else EpisodeFiles(INTAKE)


def test_opening_of_a_known_episode(source: EpisodeSource) -> None:
    assert source.opening("intake-01") == FIRST


@pytest.mark.parametrize("name", ["intake-99", "../intake/intake-01", "", "INTAKE-01"])
def test_unknown_episode(source: EpisodeSource, name: str) -> None:
    with pytest.raises(UnknownEpisodeError):
        source.opening(name)


def test_opening_has_no_field_for_hidden_facts() -> None:
    names = {field.name for field in fields(Opening)}
    assert names == {"episode_id", "patient_group", "language", "as_of", "reason"}


def test_every_committed_episode_can_be_opened() -> None:
    names = sorted(path.stem for path in INTAKE.glob("*.json"))
    assert len(names) == 12
    assert [EpisodeFiles(INTAKE).opening(name).episode_id for name in names] == names


def _change(**changes: object) -> Callable[[dict[str, Any]], object]:
    return lambda episode: {**episode, **changes}


@pytest.mark.parametrize(
    "change",
    [
        _change(schema="clinical-episode@2"),
        _change(episode_id="intake-02"),
        _change(as_of="2026-03-09T10:00:00"),
        _change(as_of="yesterday"),
        _change(as_of=None),
        _change(reason=" "),
        _change(reason=7),
        _change(language=""),
        lambda episode: {key: value for key, value in episode.items() if key != "reason"},
        lambda episode: [episode],
    ],
)
def test_invalid_episode(tmp_path: Path, change: Callable[[dict[str, Any]], object]) -> None:
    episode = json.loads((INTAKE / "intake-01.json").read_text("utf-8"))
    (tmp_path / "intake-01.json").write_text(json.dumps(change(episode)), "utf-8")
    with pytest.raises(InvalidEpisodeError, match="intake-01"):
        EpisodeFiles(tmp_path).opening("intake-01")


@pytest.mark.parametrize("content", [b"{", b"\xff\xfe"])
def test_unreadable_file(tmp_path: Path, content: bytes) -> None:
    (tmp_path / "intake-01.json").write_bytes(content)
    with pytest.raises(InvalidEpisodeError, match="intake-01"):
        EpisodeFiles(tmp_path).opening("intake-01")


def test_only_the_folder_of_the_episodes_is_read(tmp_path: Path) -> None:
    shutil.copy(INTAKE / "intake-01.json", tmp_path / "intake-01.json")
    (tmp_path / "inner").mkdir()
    with pytest.raises(UnknownEpisodeError):
        EpisodeFiles(tmp_path / "inner").opening("../intake-01")


def test_no_future_observation() -> None:
    later = 0
    for path in INTAKE.glob("*.json"):
        stored = json.loads(path.read_text("utf-8"))
        known = read_episode(INTAKE, path.stem)
        as_of = datetime.fromisoformat(stored["as_of"])
        for item in stored["observations"]:
            if datetime.fromisoformat(item["available_at"]) > as_of:
                later += 1
                assert item not in known["observations"]
        assert {**stored, "observations": known["observations"]} == known
    # The value and the letter of intake-11 and the correction of intake-10 arrive later.
    assert later == 3
    (value,) = (
        item
        for item in read_episode(INTAKE, "intake-10")["observations"]
        if item["concept"] == "c_reactive_protein"
    )
    assert (value["revision"], value["value"]) == (1, 48)
