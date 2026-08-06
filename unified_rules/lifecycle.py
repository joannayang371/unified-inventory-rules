"""Canonical lifecycle status.

Source of truth: meridian-oss ``mediation/status.cpp`` — three codes, and
``status_is_countable()`` counts ACTIVE and PLANNED as inventory.

    1 ACTIVE   2 PLANNED   3 DECOMMISSIONED

vantage-net carries five states. Two of them have no canonical equivalent, so
normalising them loses information:

    ACTIVE      -> 1 ACTIVE
    PLANNED     -> 2 PLANNED
    RESERVED    -> 2 PLANNED          (lossy: not yet in service)
    MAINTENANCE -> 3 DECOMMISSIONED   (lossy: meridian overloads 3 for
                                       temporarily-down assets)
    RETIRED     -> 3 DECOMMISSIONED

Every normalisation keeps ``source_state`` and flags ``lossy`` so a caller can
round-trip back to the richer vocabulary and so the merge team can triage the
overloaded code 3 records instead of silently retiring live assets.
"""

from __future__ import annotations

from typing import Any

ACTIVE = 1
PLANNED = 2
DECOMMISSIONED = 3

LABELS = {ACTIVE: "ACTIVE", PLANNED: "PLANNED", DECOMMISSIONED: "DECOMMISSIONED"}
COUNTABLE_CODES = (ACTIVE, PLANNED)

VANTAGE_TO_CANONICAL = {
    "ACTIVE": ACTIVE,
    "PLANNED": PLANNED,
    "RESERVED": PLANNED,
    "MAINTENANCE": DECOMMISSIONED,
    "RETIRED": DECOMMISSIONED,
}
LOSSY_VANTAGE_STATES = {"RESERVED", "MAINTENANCE"}

LOSS_NOTES = {
    "MAINTENANCE": (
        "canonical has no MAINTENANCE code; meridian field practice overloads 3 "
        "for temporarily-down assets, so this record is countable=false while the "
        "asset is still live"
    ),
    "RESERVED": "canonical has no RESERVED code; folded into PLANNED",
}


class UnknownStatus(ValueError):
    """Raised when a status value maps to no canonical code."""


def status_label(code: int) -> str:
    return LABELS.get(int(code), "UNKNOWN")


def is_countable(code: int) -> bool:
    return int(code) in COUNTABLE_CODES


def normalize(value: Any, dialect: str | None = None) -> dict[str, Any]:
    """Normalise a meridian code or a vantage state name to the canonical code."""
    source = value
    code: int | None = None
    source_state: str | None = None

    if isinstance(value, bool):
        raise UnknownStatus(f"unsupported status value: {value!r}")
    if isinstance(value, int):
        code = value
    else:
        text = str(value).strip()
        if text.isdigit():
            code = int(text)
        else:
            source_state = text.upper()
            code = VANTAGE_TO_CANONICAL.get(source_state)

    if code is None or code not in LABELS:
        raise UnknownStatus(f"unsupported status value: {source!r}")

    lossy = source_state in LOSSY_VANTAGE_STATES if source_state else False
    return {
        "source": source,
        "source_dialect": dialect or ("vantage" if source_state else "meridian"),
        "code": code,
        "label": status_label(code),
        "countable": is_countable(code),
        "lossy": lossy,
        "note": LOSS_NOTES.get(source_state or "") if lossy else None,
    }


def countable_sites(statuses: Any, dialect: str | None = None) -> int:
    return sum(1 for s in statuses if normalize(s, dialect)["countable"])
