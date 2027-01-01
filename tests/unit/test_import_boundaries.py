"""Each layer must import only the layers below it and the packages it may use."""

import ast
import sys
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parents[2] / "src" / "controlsystemslab"

# A layer may import the layers named here. A new folder needs a rule of its own.
LAYERS = {
    "domain": {"domain"},
    "ports": {"domain", "ports"},
    "application": {"domain", "ports", "application"},
    "adapters": {"domain", "ports", "adapters"},
    # The composition root is the only place that knows every layer.
    "bootstrap": {"domain", "ports", "application", "adapters", "bootstrap"},
}

# Adding a third-party import means adding it here and to the dependencies of the package.
# A vendor SDK never belongs here, it is wrapped by an adapter.
ALLOWED = frozenset({"bb_contracts", "numpy", "scipy"})


def foreign_imports(source: str, layer: str) -> set[str]:
    """Return the imported modules that a layer must not use."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            # A relative import could leave the layer unnoticed, so it is always reported.
            found.add("." * node.level + (node.module or ""))
    return {name for name in found if not _is_permitted(name, layer)}


def _is_permitted(name: str, layer: str) -> bool:
    package, _, rest = name.partition(".")
    if package == PACKAGE.name:
        return rest.partition(".")[0] in LAYERS[layer]
    if not package:
        return False
    # Only adapters may wrap a vendor SDK.
    return layer == "adapters" or package in sys.stdlib_module_names | ALLOWED


def forbidden(layer: str) -> dict[Path, set[str]]:
    """Return the files of a layer with imports it must not use."""
    files = sorted((PACKAGE / layer).rglob("*.py"))
    assert files
    found = {path: foreign_imports(path.read_text(encoding="utf-8"), layer) for path in files}
    return {path: extra for path, extra in found.items() if extra}


def test_domain_import_boundary() -> None:
    assert forbidden("domain") == {}


@pytest.mark.parametrize("layer", [name for name in LAYERS if name != "domain"])
def test_layer_import_boundary(layer: str) -> None:
    assert forbidden(layer) == {}


def test_every_folder_has_a_rule() -> None:
    folders = {path.relative_to(PACKAGE).parts[0] for path in PACKAGE.glob("*/**/*.py")}
    assert folders == set(LAYERS)


@pytest.mark.parametrize(
    ("layer", "expected"),
    [
        ("domain", {"torch.nn", "openai", "ports.clock", "application", "adapters"}),
        ("ports", {"torch.nn", "openai", "application", "adapters"}),
        ("application", {"torch.nn", "openai", "adapters"}),
        ("adapters", {"application"}),
        ("bootstrap", {"torch.nn", "openai"}),
    ],
)
def test_forbidden_imports_are_detected(layer: str, expected: set[str]) -> None:
    source = """
import json
import numpy as np
import torch.nn
from controlsystemslab.domain.plants import pt1
from controlsystemslab.ports.clock import Clock
from controlsystemslab.application import run_study
from controlsystemslab.adapters import store
from controlsystemslab import adapters
from ..adapters import other

def late():
    from openai import OpenAI
"""
    own = {"ports.clock", "application", "adapters"}
    names = {f"{PACKAGE.name}.{name}" if name in own else name for name in expected}
    # The name of the package alone and a relative import hide the layer.
    assert foreign_imports(source, layer) == names | {PACKAGE.name, "..adapters"}
