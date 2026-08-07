"""Available-capacity math (canonical).

This is the single source of truth for how much of a link is sellable. It is
Vantage's rule: the maintenance buffer is capacity reserved for planned work
and failover headroom, so it is withheld before anything is quoted. A link
reserved for maintenance is not spare capacity.

    available = total - allocated - maintenance_buffer

``maintenance_buffer_mbps`` defaults to 0 so callers that do not track a buffer
(for example per-circuit or per-site rollups) get plain ``total - allocated``.
"""

from __future__ import annotations

import math


def available_capacity(
    total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0
) -> int:
    """Mbps that can still be sold, never negative."""
    return max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)


def utilization_pct(
    total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0
) -> float:
    """Percent of the link consumed by allocation plus the maintenance buffer."""
    if total_mbps <= 0:
        return 0.0
    pct = (allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps
    # Round half away from zero to two decimals, matching the C++ std::round
    # in src/capacity.cpp; Python's built-in round() is half-to-even and would
    # disagree with C++ on exact .5 ties.
    return math.floor(pct * 100 + 0.5) / 100
