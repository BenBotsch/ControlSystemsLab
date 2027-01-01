"""Create the constructed recordings for the identification with their manifests.

Usage: uv run --locked python scripts/make_identification_recordings.py FOLDER

The folder gets `fixtures/` and `manifests/`. The plant is a first order lag with the gain
4 Cel/V, the time constant 4 s and the dead time 1.5 s at an ambient temperature of 20 Cel.
All numbers are invented.
"""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from bb_contracts import (
    DatasetId,
    DatasetManifest,
    Digest,
    Exclusion,
    GroupId,
    Sensitivity,
    SplitId,
)

from controlsystemslab.domain.identification.recordings import GROUP_KEY, SCHEMA, split_by_trial
from controlsystemslab.domain.plants.dead_time import with_dead_time
from controlsystemslab.domain.plants.pt1 import pt1

NAME = "controlsystemslab-identification"
SAMPLE_TIME = 0.5
AMBIENT = 20.0
NOISE = 0.05
LOW, HIGH = 0.0, 5.0
SAMPLES = 200
SPLIT_SEED = 0
TEST_TRIALS = 2
EXCLUDED = Exclusion(GroupId("constant"), "Constant input without excitation")

# Trial, mean and amplitude of the input in volts, samples for which a value is held.
TRIALS = (
    ("binary-low", 1.5, 1.0, 2),
    ("binary-middle", 2.5, 1.0, 4),
    ("binary-high", 3.5, 1.0, 2),
    ("binary-wide", 2.5, 2.0, 3),
    ("binary-slow", 2.0, 1.0, 8),
    ("saturated", 3.0, 3.0, 4),
    ("constant", 2.5, 0.0, 4),
)
RECORDINGS_PER_TRIAL = 2


def dataset() -> dict[str, object]:
    """Return the recordings in their JSON form."""
    recordings = []
    for number, (trial, mean, amplitude, hold) in enumerate(TRIALS):
        for part in range(1, RECORDINGS_PER_TRIAL + 1):
            rng = np.random.default_rng([number, part])
            signs = np.repeat(rng.choice([-1.0, 1.0], SAMPLES // hold + 1), hold)[:SAMPLES]
            action = np.clip(mean + amplitude * signs, LOW, HIGH)
            output = AMBIENT + _response(action) + rng.normal(0.0, NOISE, SAMPLES)
            values: list[float | None] = [round(float(value), 4) for value in output]
            errors = []
            if (trial, part) == ("binary-middle", 1):
                values[60:65] = [None] * 5
            if (trial, part) == ("binary-wide", 2):
                values[120:130] = [values[120]] * 10
                errors.append({"from_tick": 120, "to_tick": 130, "reason": "sensor stuck"})
            recordings.append(
                {
                    "recording_id": f"{trial}.{part}",
                    GROUP_KEY: trial,
                    "sample_period_s": SAMPLE_TIME,
                    "input": {"unit": "V", "low": LOW, "high": HIGH, "values": action.tolist()},
                    "output": {"unit": "Cel", "values": values},
                    "known_errors": errors,
                }
            )
    return {"schema": str(SCHEMA), "recordings": recordings}


def _response(action: np.ndarray) -> np.ndarray:
    """Return the temperature above the ambient one, which is zero at the start."""
    plant = with_dead_time(pt1(gain=4.0, tau=4.0), dead_time=1.5, sample_time=SAMPLE_TIME)
    state = np.zeros(plant.state_size)
    outputs = []
    for value in action:
        outputs.append(float((plant.c @ state)[0]))
        state = plant.a @ state + plant.b @ np.array([value])
    return np.array(outputs)


def write(folder: Path) -> None:
    """Write the data, the manifest of the dataset and the split."""
    data = folder / "fixtures" / f"{NAME}.json"
    content = dataset()
    # One recording per line keeps a later difference readable.
    lines = ",\n".join(json.dumps(item) for item in content["recordings"])
    blob = f'{{"schema": "{SCHEMA}", "recordings": [\n{lines}\n]}}\n'.encode()
    digest = Digest(sha256(blob).hexdigest())
    manifest = DatasetManifest(
        id=DatasetId(NAME),
        revision="1",
        sha256=digest,
        source_uri=(
            f"https://github.com/BenBotsch/ControlSystemsLab/blob/develop/data/fixtures/{NAME}.json"
        ),
        license_ref="MIT",
        allowed_uses=frozenset({"development", "regression"}),
        sensitivity=Sensitivity.PUBLIC,
        group_key=GROUP_KEY,
        schema_rev=SCHEMA,
    )
    split = split_by_trial(
        [GroupId(trial) for trial, *_ in TRIALS],
        dataset_digest=digest,
        seed=SPLIT_SEED,
        test_trials=TEST_TRIALS,
        exclusions=(EXCLUDED,),
    ).to_json() | {"id": str(SplitId(f"{NAME}-split"))}
    for name, value in (("dataset", manifest.to_json()), ("split", split)):
        path = folder / "manifests" / f"{NAME}.{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    data.parent.mkdir(parents=True, exist_ok=True)
    data.write_bytes(blob)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write(Path(sys.argv[1]))
