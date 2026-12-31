"""Use case that compares two scored runs."""

from dataclasses import dataclass

from clinicalreasoninglab.ports.run_comparer import RunComparer, RunComparison


@dataclass(frozen=True, slots=True)
class Compare:
    """Compare a candidate with its baseline."""

    runs: RunComparer

    def __call__(self, baseline: str, candidate: str, metric: str | None = None) -> RunComparison:
        """Return the difference.

        Raises:
            ValueError: If both names are the same or the runs cannot be compared.
        """
        if baseline == candidate:
            raise ValueError("a run cannot be compared with itself")
        return self.runs.compare(baseline, candidate, metric=metric)
