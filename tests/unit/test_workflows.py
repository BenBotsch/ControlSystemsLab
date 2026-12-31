"""The workflows must keep minimal rights and immutable references."""

import re
from pathlib import Path

import pytest

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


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
