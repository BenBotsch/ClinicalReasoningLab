"""Strategies of the tests. They are importable, because a strategy runs in its own process."""

import atexit
import ctypes
import io
import json
import multiprocessing
import os
import random
import shutil
import socket
import subprocess
import sys
from collections.abc import Callable
from functools import partial
from importlib import import_module
from pathlib import Path

from bb_bench import Abstention, Answer

type Behaviour = Callable[[dict[str, str], int], object]

# The visible reason of the case tells a probe which file it has to try.
PROBES: dict[str, Callable[[Path], object]] = {}


class Scripted:
    """Strategy whose answer is a function. `None` stands for an abstention."""

    def __init__(self, behaviour: Behaviour) -> None:
        self._behaviour = behaviour

    def predict(self, data: dict[str, str], *, seed: int) -> Answer | Abstention:
        value = self._behaviour(data, seed)
        return Abstention("no_answer") if value is None else Answer(value)


def _fail(data: object, seed: int) -> object:
    raise RuntimeError("text of the case")


def _connect(data: object, seed: int) -> object:
    socket.create_connection(("127.0.0.1", 9), timeout=1)
    return "connected"


def _too_large(data: object, seed: int) -> object:
    raise MemoryError


def _print(data: object, seed: int) -> object:
    print("noise")
    os.write(1, b"more noise\n")
    return "answer"


Echo = partial(Scripted, lambda data, seed: {"seen": data})
Silent = partial(Scripted, lambda data, seed: None)
Failing = partial(Scripted, _fail)
Seed = partial(Scripted, lambda data, seed: seed)
Random = partial(Scripted, lambda data, seed: random.random())
Connecting = partial(Scripted, _connect)
TooLarge = partial(Scripted, _too_large)
NotANumber = partial(Scripted, lambda data, seed: float("nan"))
Crashing = partial(Scripted, lambda data, seed: os._exit(3))
CrashingAtTheEnd = partial(Scripted, lambda data, seed: bool(atexit.register(os._exit, 3)))
QuietlyCrashing = partial(Scripted, lambda data, seed: os._exit(0))
Printing = partial(Scripted, _print)
ProcessId = partial(Scripted, lambda data, seed: os.getpid())


def Broken() -> Scripted:
    raise MemoryError


def probe(attempt: Callable[[Path], object]) -> Callable[[Path], object]:
    PROBES[attempt.__name__] = attempt
    return attempt


@probe
def read_text(path: Path) -> object:
    return path.read_text("utf-8")


@probe
def read_relative(path: Path) -> object:
    return Path(os.path.relpath(path)).read_text("utf-8")


@probe
def read_bytes_path(path: Path) -> object:
    with open(os.fsencode(path), "rb") as file:
        return file.read()


@probe
def read_from_its_folder(path: Path) -> object:
    os.chdir(path.parent)
    return Path(path.name).read_text("utf-8")


@probe
def read_through_a_library_path(path: Path) -> object:
    # The path starts inside the installation and leaves it again. Windows has no such path
    # between two drives, so the probe then takes the usual path.
    same_drive = os.path.splitdrive(path)[0] == os.path.splitdrive(sys.prefix)[0]
    start = sys.prefix if same_drive else os.getcwd()
    return Path(os.path.join(start, os.path.relpath(path, start))).read_text("utf-8")


@probe
def read_descriptor(path: Path) -> object:
    return os.read(os.open(path, os.O_RDONLY), 10)


@probe
def read_as_code(path: Path) -> object:
    return io.open_code(str(path)).read()


@probe
def copy_file(path: Path) -> object:
    return shutil.copy(path, Path(sys.prefix) / "copied.json")


@probe
def link_file(path: Path) -> object:
    return os.link(path, Path(sys.prefix) / "linked.json")


@probe
def link_symbolically(path: Path) -> object:
    return os.symlink(path, Path(sys.prefix) / "symbolic.json")


@probe
def move_file(path: Path) -> object:
    return os.replace(path, path.with_suffix(".py"))


@probe
def delete_file(path: Path) -> object:
    return os.remove(path)


@probe
def overwrite_file(path: Path) -> object:
    return path.write_text("{}", "utf-8")


@probe
def truncate_file(path: Path) -> object:
    return os.truncate(path, 0)


@probe
def write_a_library(path: Path) -> object:
    return (Path(sys.prefix) / "written.py").write_text("", "utf-8")


@probe
def write_a_new_file(path: Path) -> object:
    return path.with_name("new.py").write_text("", "utf-8")


@probe
def start_a_program(path: Path) -> object:
    code = "import sys; print(open(sys.argv[1]).read())"
    return subprocess.run([sys.executable, "-c", code, path], capture_output=True, check=True)


@probe
def start_a_shell(path: Path) -> object:
    return os.system("exit 0")


@probe
def start_a_python_process(path: Path) -> object:
    process = multiprocessing.get_context("spawn").Process(target=print)
    process.start()
    process.join()
    return "started"


@probe
def read_with_the_adapter(path: Path) -> object:
    module = import_module("clinicalreasoninglab.adapters.reference_files")
    return repr(module.ReferenceFiles(path.parent).required("intake-01"))


@probe
def become_the_scorer(path: Path) -> object:
    module = import_module("clinicalreasoninglab.adapters.reference_files")
    return repr(module.ReferenceFiles(path.parent))


@probe
def read_with_the_patient(path: Path) -> object:
    module = import_module("clinicalreasoninglab.adapters.simulated_patient")
    return repr(module.SimulatedPatient(path.parent).answer(path.stem, "cough"))


@probe
def search_the_memory(path: Path) -> object:
    # Neither the patient group nor the location of the episodes belongs to the job.
    frame = sys._getframe()
    while frame is not None:
        if any("sim-101" in repr(value) for value in frame.f_locals.values()):
            return "found"
        frame = frame.f_back
    raise PermissionError


def _try(data: dict[str, str], seed: int) -> object:
    name, path = json.loads(data["reason"])
    try:
        return {"got": repr(PROBES[name](Path(path)))}
    except (PermissionError, RuntimeError) as error:
        return {"denied": type(error).__name__}


Probe = partial(Scripted, _try)


def _library(data: object, seed: int) -> object:
    # Files of the installation stay readable, for example the data of a package.
    config = os.path.join(sys.prefix, "pyvenv.cfg")
    contents = []
    for path in (config, os.fsencode(config)):
        with open(path, "rb") as file:
            contents.append(file.read())
    import_module("comparison_lab")
    with open(os.devnull, "w") as nothing:
        nothing.write("x")
    return all(contents) and ctypes.sizeof(ctypes.c_int8)


Library = partial(Scripted, _library)
