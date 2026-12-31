"""Process of one strategy, which can read installed code and no data (ADR-010).

`run_isolated` starts this module as a program. The program gets the visible input through its
standard input, so nothing else of the calling process reaches the strategy.
"""

import json
import os
import subprocess
import sys
from functools import partial
from importlib.machinery import all_suffixes
from pkgutil import resolve_name
from typing import Any

from bb_bench import Case, FailureReason, Strategy
from bb_bench.isolation import Role, claim_process, network_blocked
from bb_bench.strategy import failed_case, predict_case, prepare
from bb_contracts import CaseId, GroupId, Prediction, RunId

_RUN = RunId("run-case")
_WRITING = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
# Another process would not have the guard, and a moved or linked file could get a readable path.
_REFUSED = {
    "_winapi.CreateFile",
    "_winapi.CreateJunction",
    "_winapi.CreateProcess",
    "os.chmod",
    "os.chown",
    "os.exec",
    "os.fork",
    "os.forkpty",
    "os.link",
    "os.mkdir",
    "os.posix_spawn",
    "os.remove",
    "os.rename",
    "os.rmdir",
    "os.spawn",
    "os.startfile",
    "os.startfile/2",
    "os.symlink",
    "os.system",
    "os.truncate",
    "pty.spawn",
    "subprocess.Popen",
}


class AccessDeniedError(PermissionError):
    """A strategy tried to reach something outside its input."""


def run_isolated(entrypoint: str, case: Case, *, seed: int) -> Prediction:
    """Answer one case in a new process.

    Args:
        entrypoint: Class or function without arguments, for example `package.module:Name`.
            It has to be approved code, never text of a user.
        case: Visible input. The group is not passed on.
        seed: Seed of the run.
    """
    job = {"entrypoint": entrypoint, "id": str(case.id), "input": case.input_json, "seed": seed}
    # Both options keep the current folder out of the search for modules.
    option = "-I" if sys.flags.isolated else "-P"
    done = subprocess.run(
        [sys.executable, option, "-B", "-m", __name__],
        input=json.dumps(job).encode(),
        stdout=subprocess.PIPE,
        check=False,
    )
    # A strategy can end its process with any exit code, so only a complete answer counts.
    if done.returncode != 0 or not done.stdout:
        return failed_case(_RUN, case, FailureReason.CRASH)
    return Prediction.from_json(json.loads(done.stdout))


def _serve() -> None:
    job = json.loads(sys.stdin.buffer.read())
    # The strategy may print, so the answer gets a descriptor of its own.
    with os.fdopen(os.dup(1), "wb") as answers:
        os.dup2(2, 1)
        claim_process(Role.STRATEGY)
        _guard_files()
        with network_blocked():
            prediction = _answer(job)
        answers.write(json.dumps(prediction.to_json()).encode())


def _answer(job: dict[str, Any]) -> Prediction:
    case = Case(CaseId(job["id"]), GroupId(job["id"]), job["input"])
    strategy = prepare(_RUN, partial(_create, job["entrypoint"]), (), job["seed"])
    if isinstance(strategy, FailureReason):
        return failed_case(_RUN, case, strategy)
    return predict_case(_RUN, strategy, case, job["seed"])


def _create(entrypoint: str) -> Strategy:
    strategy: Strategy = resolve_name(entrypoint)()
    return strategy


def _guard_files() -> None:
    """Refuse other files and processes until this process ends.

    Only calls that Python reports are covered. Native code can still open a file.
    """
    installation = tuple(_real(path) + os.sep for path in {sys.prefix, sys.base_prefix})
    code = tuple(all_suffixes())
    nothing = os.path.normcase(os.devnull)

    def readable(path: str) -> bool:
        real = _real(path)
        return real.endswith(code) or real.startswith(installation)

    def check(event: str, args: tuple[Any, ...]) -> None:
        if event in _REFUSED:
            raise AccessDeniedError(f"{event} is refused in the process of a strategy")
        # A number is a descriptor, which was checked when it was opened.
        if event != "open" or isinstance(args[0], int):
            return
        path = os.fsdecode(args[0])
        if os.path.normcase(path) == nothing:
            return
        if args[2] & _WRITING or not readable(path):
            raise AccessDeniedError("a strategy can only read installed code")

    # `multiprocessing` uses this function on Linux, and Python does not report it.
    if sys.platform != "win32":
        import _posixsubprocess  # noqa: PLC0415

        _posixsubprocess.fork_exec = _refuse_process
    sys.addaudithook(check)


def _refuse_process(*args: object) -> int:
    raise AccessDeniedError("a new process is refused in the process of a strategy")


def _real(path: str) -> str:
    return os.path.normcase(os.path.realpath(path))


if __name__ == "__main__":
    _serve()
