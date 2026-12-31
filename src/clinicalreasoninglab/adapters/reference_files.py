"""Reference labels as JSON files (ADR-006)."""

import json
from pathlib import Path

from bb_bench.isolation import Role, claim_process

from clinicalreasoninglab.ports.references import (
    InvalidReferenceError,
    RequiredInformation,
    UnknownReferenceError,
)

_SCHEMA = "required-information@1"


class ReferenceFiles:
    """Folder with the labels. The process that creates this object becomes a scorer."""

    def __init__(self, folder: Path) -> None:
        """Claim the role of the scorer.

        Raises:
            RuntimeError: If this process belongs to a strategy.
        """
        claim_process(Role.SCORER)
        self._file = folder / "required-information.json"

    def required(self, episode_id: str) -> RequiredInformation:
        """Return the required list of an episode."""
        try:
            labels = json.loads(self._file.read_text("utf-8"))
            if labels["schema"] != _SCHEMA:
                raise ValueError("the schema differs")
            cases = {
                case["episode_id"]: RequiredInformation(
                    tuple(case["required"]), tuple(case["critical"])
                )
                for case in labels["cases"]
            }
        except (ValueError, TypeError, KeyError) as error:
            raise InvalidReferenceError(f"{self._file.name}: {error!r}") from error
        if episode_id not in cases:
            raise UnknownReferenceError(episode_id)
        return cases[episode_id]
