"""Local setup with files and without any service."""

from pathlib import Path

from clinicalreasoninglab.adapters.episode_files import EpisodeFiles
from clinicalreasoninglab.adapters.opening_only import OpeningOnly
from clinicalreasoninglab.adapters.researchkit import (
    ResearchKitCaseRunner,
    ResearchKitRunComparer,
)
from clinicalreasoninglab.adapters.simulated_patient import SimulatedPatient
from clinicalreasoninglab.application.ask_patient import AskPatient
from clinicalreasoninglab.application.compare import Compare
from clinicalreasoninglab.application.run_case import RunCase


def build_run_case(episodes: Path) -> RunCase:
    """Return the use case for the episodes of a folder."""
    return RunCase(EpisodeFiles(episodes), ResearchKitCaseRunner(OpeningOnly))


def build_compare(runs: Path) -> Compare:
    """Return the use case for the scored runs of a folder."""
    return Compare(ResearchKitRunComparer(runs))


def build_ask_patient(episodes: Path) -> AskPatient:
    """Return the simulated patient with its plain wording. No language model is connected."""
    return AskPatient(EpisodeFiles(episodes), SimulatedPatient(episodes))
