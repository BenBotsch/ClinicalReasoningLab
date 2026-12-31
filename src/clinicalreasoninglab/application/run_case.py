"""Use case that runs one constructed case."""

from dataclasses import dataclass

from clinicalreasoninglab.ports.case_runner import CaseResult, CaseRunner
from clinicalreasoninglab.ports.episodes import EpisodeSource


@dataclass(frozen=True, slots=True)
class RunCase:
    """Give the opening of an episode to the strategy of the runner."""

    episodes: EpisodeSource
    runner: CaseRunner

    def __call__(self, episode_id: str, *, seed: int) -> CaseResult:
        """Run the case. The strategy never gets the episode itself."""
        return self.runner.run(self.episodes.opening(episode_id), seed=seed)
