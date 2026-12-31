"""Episodes as JSON files, one file per episode (ADR-006)."""

import json
import re
from datetime import datetime
from pathlib import Path

from clinicalreasoninglab.domain.encounter.opening import Opening
from clinicalreasoninglab.ports.episodes import InvalidEpisodeError, UnknownEpisodeError

_SCHEMA = "clinical-episode@1"
# An ID becomes a file name, so it must not contain a path.
_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class EpisodeFiles:
    """Folder with constructed episodes. Only the released start leaves this class."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def opening(self, episode_id: str) -> Opening:
        """Return the start of a visit without any hidden fact."""
        if not _NAME.fullmatch(episode_id):
            raise UnknownEpisodeError(episode_id)
        try:
            content = (self._folder / f"{episode_id}.json").read_bytes()
        except FileNotFoundError:
            raise UnknownEpisodeError(episode_id) from None
        try:
            episode = json.loads(content.decode("utf-8"))
            if episode["schema"] != _SCHEMA or episode["episode_id"] != episode_id:
                raise ValueError("the schema or the ID differs")
            return Opening(
                episode_id=episode_id,
                patient_group=episode["patient_group"],
                language=episode["language"],
                as_of=datetime.fromisoformat(episode["as_of"]),
                reason=episode["reason"],
            )
        except KeyError as error:
            raise InvalidEpisodeError(f"{episode_id}: missing field {error}") from error
        except (ValueError, TypeError) as error:
            raise InvalidEpisodeError(f"{episode_id}: {error}") from error
