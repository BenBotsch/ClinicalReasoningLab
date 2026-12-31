"""Episodes as JSON files, one file per episode (ADR-006)."""

import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.episodes import InvalidEpisodeError, UnknownEpisodeError

_SCHEMA = "clinical-episode@1"
# An ID becomes a file name, so it must not contain a path.
_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@contextmanager
def invalid_episode(episode_id: str) -> Iterator[None]:
    """Report malformed content as an `InvalidEpisodeError` that names the episode."""
    try:
        yield
    except KeyError as error:
        raise InvalidEpisodeError(f"{episode_id}: missing field {error}") from error
    except (ValueError, TypeError) as error:
        raise InvalidEpisodeError(f"{episode_id}: {error}") from error


def read_episode(folder: Path, episode_id: str) -> dict[str, Any]:
    """Return the whole episode including its hidden facts. Only adapters may call this.

    Raises:
        UnknownEpisodeError: If there is no such episode.
        InvalidEpisodeError: If the file is unreadable or has another schema or ID.
    """
    if not _NAME.fullmatch(episode_id):
        raise UnknownEpisodeError(episode_id)
    try:
        content = (folder / f"{episode_id}.json").read_bytes()
    except FileNotFoundError:
        raise UnknownEpisodeError(episode_id) from None
    with invalid_episode(episode_id):
        episode: dict[str, Any] = json.loads(content.decode("utf-8"))
        if episode["schema"] != _SCHEMA or episode["episode_id"] != episode_id:
            raise ValueError("the schema or the ID differs")
    return episode


class EpisodeFiles:
    """Folder with constructed episodes. Only the released start leaves this class."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def opening(self, episode_id: str) -> Opening:
        """Return the start of a visit without any hidden fact."""
        episode = read_episode(self._folder, episode_id)
        with invalid_episode(episode_id):
            return Opening(
                episode_id=episode_id,
                patient_group=episode["patient_group"],
                language=episode["language"],
                as_of=datetime.fromisoformat(episode["as_of"]),
                reason=episode["reason"],
            )
