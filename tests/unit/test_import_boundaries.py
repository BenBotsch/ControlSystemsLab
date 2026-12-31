"""The domain must import only the standard library, the allowed packages and itself."""

import ast
import sys
from pathlib import Path

DOMAIN = Path(__file__).resolve().parents[2] / "src" / "controlsystemslab" / "domain"
OWN = "controlsystemslab.domain"

# Adding a third-party import means adding it here and to the dependencies of the package.
# A vendor SDK never belongs here, it is wrapped by an adapter.
ALLOWED = frozenset({"bb_contracts", "numpy", "scipy"})


def foreign_imports(source: str) -> set[str]:
    """Return the imported modules that the domain must not use."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            # A relative import could leave the domain unnoticed, so it is always reported.
            found.add("." * node.level + (node.module or ""))
    return {
        name
        for name in found
        if name != OWN
        and not name.startswith(f"{OWN}.")
        and name.partition(".")[0] not in sys.stdlib_module_names | ALLOWED
    }


def test_domain_import_boundary() -> None:
    files = sorted(DOMAIN.rglob("*.py"))
    assert files
    found = {path: foreign_imports(path.read_text(encoding="utf-8")) for path in files}
    assert {path: extra for path, extra in found.items() if extra} == {}


def test_forbidden_imports_are_detected() -> None:
    source = """
import json
import torch.nn
from controlsystemslab.domain.plants import pt1
from controlsystemslab.adapters import store
from controlsystemslab import adapters
from ..adapters import other

def late():
    from openai import OpenAI
"""
    assert foreign_imports(source) == {
        "torch.nn",
        "controlsystemslab.adapters",
        "controlsystemslab",
        "..adapters",
        "openai",
    }
