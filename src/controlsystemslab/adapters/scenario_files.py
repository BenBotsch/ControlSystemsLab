"""Loads the cases of one partition from a file after a check of both manifests."""

import json
from hashlib import sha256
from pathlib import Path

from bb_contracts import DatasetManifest, SplitManifest

from controlsystemslab.domain.scenarios import Scenario, scenarios_from_json, select_partition

MAX_BYTES = 16 * 1024 * 1024


def load_scenarios(
    cases: Path, *, manifest: Path, split: Path, partition: str, use: str
) -> tuple[Scenario, ...]:
    """Return the cases of one partition for a permitted use.

    The paths come from the caller, and no path or address of a manifest is followed.
    Cases of other partitions are not returned.

    Args:
        cases: File with all cases of the dataset.
        manifest: Manifest of the dataset.
        split: Manifest of the split.
        partition: Name of the partition.
        use: Purpose of the run, which the dataset must permit.

    Raises:
        OSError: If a file cannot be read.
        ValueError: If a file is malformed or too large, the data differ from the
            manifest or the partition or the use is not permitted.
    """
    dataset = DatasetManifest.from_json(_parse(manifest, _read(manifest)))
    assignment = SplitManifest.from_json(_parse(split, _read(split)))
    blob = _read(cases)
    # The digest comes first, so changed data are never interpreted.
    if sha256(blob).hexdigest() != str(dataset.sha256):
        raise ValueError(f"the digest of the data in {cases.name} differs from the manifest")
    scenarios = scenarios_from_json(_parse(cases, blob))
    return select_partition(scenarios, dataset, assignment, partition=partition, use=use)


def _read(path: Path) -> bytes:
    with path.open("rb") as stream:
        blob = stream.read(MAX_BYTES + 1)
    if len(blob) > MAX_BYTES:
        raise ValueError(f"{path.name} is larger than {MAX_BYTES} bytes")
    return blob


def _parse(path: Path, blob: bytes) -> object:
    """Parse JSON and reject what the parser of Python accepts beyond the standard."""
    try:
        return json.loads(
            blob.decode("utf-8"), object_pairs_hook=_unique_keys, parse_constant=_no_constant
        )
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError) as error:
        raise ValueError(f"{path.name} is no valid JSON") from error


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("a field appears twice in an object")
    return result


def _no_constant(name: str) -> object:
    raise ValueError(f"{name} is no JSON number")
