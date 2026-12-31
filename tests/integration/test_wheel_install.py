"""The built wheel must work in a fresh environment without the source tree."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src"

# Imports every installed module, so a missing file or dependency fails.
PROBE = """
import importlib, json, pkgutil
import controlsystemslab as package
names = [m.name for m in pkgutil.walk_packages(package.__path__, "controlsystemslab.")]
for name in names:
    importlib.import_module(name)
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop
output = run_reference_loop().final_output
print(json.dumps({"file": package.__file__, "names": names, "output": output}))
"""


def run(*command: str | Path, cwd: Path) -> str:
    """Run a command outside the project environment and return its output."""
    env = {k: v for k, v in os.environ.items() if k not in {"VIRTUAL_ENV", "PYTHONPATH"}}
    result = subprocess.run(
        [str(part) for part in command],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=300,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def source_modules() -> set[str]:
    """Return the names of all modules below the package in the source tree."""
    paths = (path.relative_to(SOURCE).with_suffix("") for path in SOURCE.rglob("*.py"))
    names = {".".join(path.parts).removesuffix(".__init__") for path in paths}
    return names - {"controlsystemslab"}


@pytest.mark.network
def test_clean_wheel_install(tmp_path: Path) -> None:
    uv = shutil.which("uv")
    assert uv, "uv is required to build the wheel"
    locked = tmp_path / "constraints.txt"
    run(uv, "build", "--wheel", "--out-dir", tmp_path / "dist", ROOT, cwd=tmp_path)
    export = ("export", "--locked", "--no-dev", "--no-emit-project", "--no-hashes")
    run(uv, *export, "--project", ROOT, "-o", locked, cwd=tmp_path)
    (wheel,) = (tmp_path / "dist").glob("*.whl")
    venv = tmp_path / "venv"
    run(uv, "venv", "--no-project", "--python", "3.12", venv, cwd=tmp_path)
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

    # The dependencies come from the metadata of the wheel, the lockfile only fixes their versions.
    run(uv, "pip", "install", "--python", python, "--constraint", locked, wheel, cwd=tmp_path)
    probe = json.loads(run(python, "-I", "-c", PROBE, cwd=tmp_path))

    location = Path(probe["file"]).resolve()
    assert location.is_relative_to(venv.resolve())
    assert (location.parent / "py.typed").is_file()
    assert set(probe["names"]) == source_modules()
    assert abs(probe["output"] - 1.0) < 0.01
