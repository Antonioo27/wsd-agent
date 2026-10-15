"""Load the `.gold.key.txt` files of the WSD Unified Evaluation Framework.

File format (see docs/DATA_NOTES.md, section 4): one line per instance,
fields separated by a single space:

    d000.s000.t000 refer%2:32:01::
    d000.s007.t000 suffer%2:29:01:: suffer%2:29:03::

The first field is the instance id, the following ones are the correct
WordNet 3.0 sense keys (one or more).
"""

from pathlib import Path

# Instance id -> correct sense keys, in file order.
GoldKeys = dict[str, tuple[str, ...]]


def load_gold(path: str | Path) -> GoldKeys:
    """Read a gold key file into a dict {instance_id: (sense_key, ...)}."""
    gold: GoldKeys = {}
    with open(path, encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.rstrip("\r\n")
            if not line:
                continue
            # Split on a single space, like the official Scorer.java: a file
            # separated by tabs or multiple spaces is rejected here instead of
            # being silently misread later.
            fields = line.split(" ")
            if len(fields) < 2 or "" in fields or any("\t" in x for x in fields):
                raise ValueError(f"{path}:{line_number}: malformed line {line!r}")
            instance_id, *keys = fields
            if instance_id in gold:
                raise ValueError(
                    f"{path}:{line_number}: duplicate instance id {instance_id!r}"
                )
            gold[instance_id] = tuple(keys)
    return gold
