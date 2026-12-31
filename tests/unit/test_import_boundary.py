"""Which layer may import what. An addition to the lists is a decision about the architecture."""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "src/clinicalreasoninglab"
CLI = ROOT / "apps/cli/clinicalreasoninglab_cli"

LAB = "clinicalreasoninglab"
PLAIN = ("collections", "dataclasses", "datetime", "enum", "re", "typing")
ALLOWED = {
    "domain": (*PLAIN, f"{LAB}.domain"),
    "ports": (*PLAIN, f"{LAB}.domain"),
    "application": (*PLAIN, f"{LAB}.domain", f"{LAB}.ports"),
}
FORBIDDEN = {
    "adapters": (f"{LAB}.application", f"{LAB}.bootstrap", "clinicalreasoninglab_cli"),
    "bootstrap": ("clinicalreasoninglab_cli",),
}


def imported(source: str) -> list[str]:
    """Return the full names of all imports. A relative import starts with a dot."""
    names: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            module = "." * node.level + (node.module or "")
            names += [f"{module}.{alias.name}" for alias in node.names]
    return names


def below(name: str, packages: tuple[str, ...]) -> bool:
    return any(name == package or name.startswith(f"{package}.") for package in packages)


def imports_of(folder: Path) -> list[tuple[str, str]]:
    files = sorted(folder.rglob("*.py"))
    assert files, f"{folder} contains no module"
    return [(path.name, name) for path in files for name in imported(path.read_text("utf-8"))]


@pytest.mark.parametrize("layer", ALLOWED)
def test_domain_import_boundary(layer: str) -> None:
    wrong = [item for item in imports_of(PACKAGE / layer) if not below(item[1], ALLOWED[layer])]
    assert wrong == []


@pytest.mark.parametrize("layer", FORBIDDEN)
def test_outer_layers_do_not_import_upwards(layer: str) -> None:
    wrong = [item for item in imports_of(PACKAGE / layer) if below(item[1], FORBIDDEN[layer])]
    assert wrong == []


def test_only_bootstrap_knows_the_adapters() -> None:
    folders = [PACKAGE / "domain", PACKAGE / "ports", PACKAGE / "application", CLI]
    adapters = (f"{LAB}.adapters", "bb_bench", "bb_contracts", "bb_interview", "bb_testkit")
    wrong = [item for folder in folders for item in imports_of(folder) if below(item[1], adapters)]
    assert wrong == []


@pytest.mark.parametrize(
    "source",
    [
        "import sqlite3",
        "import anthropic",
        "from fhir.resources import observation",
        "from argparse import ArgumentParser",
        "from clinicalreasoninglab import adapters",
        "from ..adapters import episode_files",
        "def late():\n    import socket",
    ],
)
def test_boundary_notices(source: str) -> None:
    assert not all(below(name, ALLOWED["domain"]) for name in imported(source))
