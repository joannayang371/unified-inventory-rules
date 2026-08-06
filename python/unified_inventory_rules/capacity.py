"""Canonical available-capacity rule.

available = total - allocated - maintenance_buffer, floored at zero. Capacity held
back for maintenance windows is not sellable, so it is withheld before quoting and
counted as consumed for utilization. See ``spec/capacity.md``.
"""

from __future__ import annotations

import math

AVAILABILITY_RULE = "available = total_capacity - allocated - maintenance_buffer"


def available_capacity(total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0) -> int:
    """Mbps still sellable at a location."""
    return max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)


def utilization_pct(total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0) -> float:
    """Share of total capacity that is spoken for, buffer included."""
    if total_mbps <= 0:
        return 0.0
    pct = (allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps
    return math.floor(pct * 100 + 0.5) / 100


def can_support(
    total_mbps: int,
    allocated_mbps: int,
    maintenance_buffer_mbps: int,
    requested_mbps: int,
) -> bool:
    """Whether the requested bandwidth can be sold at this location today."""
    return available_capacity(total_mbps, allocated_mbps, maintenance_buffer_mbps) >= requested_mbps
