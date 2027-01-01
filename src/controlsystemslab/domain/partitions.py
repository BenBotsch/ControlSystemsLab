"""Selection of the groups of one partition, the same for every kind of dataset."""

from collections.abc import Set as AbstractSet

from bb_contracts import DatasetManifest, GroupId, Reference, SplitManifest


def select_groups(  # noqa: PLR0913, all options are keywords
    present: AbstractSet[GroupId],
    *,
    dataset: DatasetManifest,
    split: SplitManifest,
    partition: str,
    use: str,
    schema: Reference,
    group_key: str,
) -> frozenset[GroupId]:
    """Return the groups of one partition for a permitted use.

    `SplitManifest` already guarantees that no group is in two partitions.

    Args:
        present: Groups that appear in the data.
        dataset: Manifest of the dataset.
        split: Assignment of the groups.
        partition: Name of the partition.
        use: Purpose of the run.
        schema: Schema that the caller has read the data with.
        group_key: Field that the caller has read the groups from.

    Raises:
        ValueError: If the use is not permitted, a manifest does not fit the data, a
            group is not assigned or the partition does not exist.
    """
    if use not in dataset.allowed_uses:
        permitted = ", ".join(sorted(dataset.allowed_uses))
        raise ValueError(f"the dataset does not permit the use {use!r}, only {permitted}")
    if dataset.schema_rev != schema:
        raise ValueError(f"schema_rev is {dataset.schema_rev}, expected {schema}")
    if dataset.group_key != group_key:
        raise ValueError(f"group_key is {dataset.group_key}, expected {group_key}")
    if split.dataset_digest != dataset.sha256:
        raise ValueError("the split belongs to other data")
    partitions = {item.name: item.groups for item in split.partitions}
    assigned = {exclusion.group for exclusion in split.exclusions}.union(*partitions.values())
    for group in sorted(map(str, present - assigned)):
        raise ValueError(f"the split does not assign the group {group}")
    for group in sorted(map(str, assigned - present)):
        raise ValueError(f"the group {group} of the split has no cases")
    if partition not in partitions:
        raise ValueError(f"there is no partition {partition!r}, only {', '.join(partitions)}")
    return partitions[partition]
