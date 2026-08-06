"""Canonical available-capacity math.

This is the single source of truth for how much of a link is sellable, shared
by meridian-oss and vantage-net. The rule follows Vantage's standard: a link
reserved for maintenance is not spare capacity, so the maintenance buffer is
withheld on top of what is already allocated.

    available = total - allocated - maintenance_buffer

The C++ port in ``cpp/inventory_rules`` implements the same rule for meridian.
"""

from __future__ import annotations

AVAILABILITY_RULE = "available = total_capacity - allocated - maintenance_buffer"


def available_capacity(
    total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0
) -> int:
    """Sellable capacity: total minus what is allocated and held for maintenance."""
    return max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)


def utilization_pct(
    total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0
) -> float:
    """Percentage of the link that is unavailable (allocated plus buffer)."""
    if total_mbps <= 0:
        return 0.0
    return round((allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps, 2)
