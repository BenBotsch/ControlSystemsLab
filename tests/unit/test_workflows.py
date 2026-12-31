"""The workflows must keep minimal rights and immutable references."""

import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"


def problems(text: str) -> list[str]:
    """Return the violations of one workflow.

    The check reads lines instead of parsing YAML, which needs no further package.
    """
    found = []
    if not re.search(r"^permissions:\n  contents: read\n(?! )", text, re.M):
        found.append("the default permission is not contents: read")
    for reference in re.findall(r"^\s*(?:-\s+)?uses:\s*(\S+)", text, re.M):
        if not reference.startswith("./") and not re.search(r"@[0-9a-f]{40}$", reference):
            found.append(f"{reference} is not pinned to a full commit SHA")
    if re.search(r"secrets:\s*[\"']?inherit|toJSON\(\s*secrets\s*\)", text, re.I):
        found.append("all secrets are passed on")
    return found


def test_workflows_follow_the_rules() -> None:
    files = sorted([*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml")])
    assert files
    assert {path.name: problems(path.read_text(encoding="utf-8")) for path in files} == {
        path.name: [] for path in files
    }


def test_every_permitted_python_is_tested() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    limits = re.fullmatch(r">=3\.(\d+),<3\.(\d+)", project["requires-python"])
    assert limits
    permitted = [f"3.{minor}" for minor in range(int(limits[1]), int(limits[2]))]

    workflow = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
    job = re.search(r"^  tests:\n(?:    .*\n|\n)+", workflow, re.M)
    assert job
    matrix = re.search(r"^        python: \[(.*)\]$", job[0], re.M)
    assert matrix
    assert re.findall(r'"([^"]+)"', matrix[1]) == permitted
    # Without this variable uv would take the version from .python-version.
    assert "UV_PYTHON: ${{ matrix.python }}" in job[0]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("contents: read", "contents: write", "default permission"),
        ("contents: read\n", "contents: read\n  id-token: write\n", "default permission"),
        ("@" + "a" * 40, "@v7", "not pinned"),
        ("@" + "a" * 40, "@" + "a" * 7, "not pinned"),
        ("secrets: {}", "secrets: inherit", "all secrets"),
        ("secrets: {}", "env: ${{ toJSON(secrets) }}", "all secrets"),
    ],
)
def test_violation_is_detected(old: str, new: str, expected: str) -> None:
    valid = (
        "permissions:\n  contents: read\n\njobs:\n  a:\n"
        f"    uses: owner/repository/.github/workflows/a.yml@{'a' * 40} # v1\n"
        "    secrets: {}\n"
    )
    assert problems(valid) == []

    (problem,) = problems(valid.replace(old, new))

    assert expected in problem
