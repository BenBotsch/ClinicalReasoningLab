"""Interview without any question."""

from typing import Any

from bb_bench import Answer


class OpeningOnly:
    """Control that knows only what the patient says first.

    It asks nothing and states nothing beyond the reason for the visit. The question policies
    of CL-02 have to find more than this.
    """

    def predict(self, data: Any, *, seed: int) -> Answer:
        """Return the record of an interview that ended before the first question."""
        return Answer({"reason": data["reason"], "questions": [], "observations": []})
