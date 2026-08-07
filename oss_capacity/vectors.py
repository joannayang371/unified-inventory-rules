"""Access to the shared golden vectors, which ship inside the package."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

VECTORS_PATH = Path(__file__).resolve().parent / "capacity_vectors.json"


def load_vectors() -> List[Dict[str, Any]]:
    with VECTORS_PATH.open() as handle:
        return json.load(handle)["vectors"]
