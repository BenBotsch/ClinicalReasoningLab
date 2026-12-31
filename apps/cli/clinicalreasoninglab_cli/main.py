"""Commands for one constructed case and for the comparison of two runs.

Exit codes: 0 for success, 1 for an error or a failed case, 2 for wrong arguments and 3 for
runs that cannot be compared.
"""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from clinicalreasoninglab.bootstrap.local import build_compare, build_run_case
from clinicalreasoninglab.ports.case_runner import CaseStatus
from clinicalreasoninglab.ports.run_comparer import RunsNotComparableError

_EPISODES = Path("data/synthetic_examples/intake")
_CASE_NOTICE = (
    "Constructed case. No question was asked. No escalation rule was evaluated. "
    "This is no medical advice."
)
_COMPARISON_NOTICE = "The values describe the scored cases and show no clinical validity."
_ERROR, _BLOCKED = 1, 3


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code."""
    options = _parser().parse_args(arguments)
    try:
        code: int = options.command(options)
    except RunsNotComparableError as error:
        print("the runs cannot be compared", file=sys.stderr)
        for difference in error.differences:
            print(f"- {difference}", file=sys.stderr)
        return _BLOCKED
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return _ERROR
    return code


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="clinicalreasoninglab", description="Run constructed cases. No medical device."
    )
    commands = parser.add_subparsers(required=True, metavar="COMMAND")

    case = commands.add_parser("run-case", help="run one constructed case without any question")
    case.add_argument("episode", help="ID of the episode, for example intake-01")
    case.add_argument(
        "--episodes", type=Path, default=_EPISODES, help=f"folder (default: {_EPISODES.as_posix()})"
    )
    case.add_argument("--seed", type=int, default=17, help="seed of the strategy (default: 17)")
    case.set_defaults(command=_run_case)

    comparison = commands.add_parser("compare", help="compare two scored runs")
    comparison.add_argument("baseline", help="ID of the baseline run")
    comparison.add_argument("candidate", help="ID of the candidate run")
    comparison.add_argument("--runs", type=Path, default=Path("runs"), help="folder of all runs")
    comparison.add_argument("--metric", help="metric, required if the protocol has several")
    comparison.set_defaults(command=_compare)
    return parser


def _run_case(options: argparse.Namespace) -> int:
    result = build_run_case(options.episodes)(options.episode, seed=options.seed)
    _show({"episode_id": options.episode, **asdict(result), "notice": _CASE_NOTICE})
    return _ERROR if result.status is CaseStatus.FAILED else 0


def _compare(options: argparse.Namespace) -> int:
    result = build_compare(options.runs)(options.baseline, options.candidate, options.metric)
    _show({**asdict(result), "notice": _COMPARISON_NOTICE})
    return 0


def _show(content: dict[str, object]) -> None:
    # The JSON is plain ASCII, so it survives every encoding of a Windows console.
    print(json.dumps(content, indent=2))


if __name__ == "__main__":
    sys.exit(main())
