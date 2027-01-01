"""Loads the cases of one partition."""

from pathlib import Path

from controlsystemslab.adapters.dataset_files import read_dataset
from controlsystemslab.domain.scenarios import Scenario, scenarios_from_json, select_partition


def load_scenarios(
    cases: Path, *, manifest: Path, split: Path, partition: str, use: str
) -> tuple[Scenario, ...]:
    """Return the cases of one partition for a permitted use.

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
    data, dataset, assignment = read_dataset(cases, manifest=manifest, split=split)
    return select_partition(
        scenarios_from_json(data), dataset, assignment, partition=partition, use=use
    )
