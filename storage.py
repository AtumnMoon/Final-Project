"""API for exporting the records to a JSON File."""

import json
import pathlib
from typing import Any


def save_json(records: list[dict[str, Any]], path: str) -> None:
    """Write records to a JSON file.

    Args:
        records: The list of dictionaries to serialize to JSON.
        path: The destination file path.

    Raises:
        OSError: If the file cannot be opened or written to.
    """
    with pathlib.Path(path).open("w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
