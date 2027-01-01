"""Loads the recordings of one partition."""

from pathlib import Path

from controlsystemslab.adapters.dataset_files import read_dataset
from controlsystemslab.domain.identification.recordings import (
    GROUP_KEY,
    SCHEMA,
    RecordingSet,
    recordings_from_json,
)
from controlsystemslab.domain.partitions import select_groups


def load_recordings(
    data: Path, *, manifest: Path, split: Path, partition: str, use: str
) -> RecordingSet:
    """Return the recordings of one partition for a permitted use.

    Recordings of other partitions are not returned.

    Args:
        data: File with all recordings of the dataset.
        manifest: Manifest of the dataset.
        split: Manifest of the split.
        partition: Name of the partition.
        use: Purpose, which the dataset must permit.

    Raises:
        OSError: If a file cannot be read.
        ValueError: If a file is malformed or too large, the data differ from the
            manifest or the partition or the use is not permitted.
    """
    content, dataset, assignment = read_dataset(data, manifest=manifest, split=split)
    recordings = recordings_from_json(content)
    chosen = select_groups(
        {item.trial for item in recordings},
        dataset=dataset,
        split=assignment,
        partition=partition,
        use=use,
        schema=SCHEMA,
        group_key=GROUP_KEY,
    )
    return RecordingSet(partition, tuple(item for item in recordings if item.trial in chosen))
