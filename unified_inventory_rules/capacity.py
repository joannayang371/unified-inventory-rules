"""Available-capacity math — the single source of truth for both apps.

A link is only spare capacity if it is free *and* not needed during a
maintenance window, so the maintenance buffer is always withheld:

    available = total - allocated - maintenance_buffer   (never negative)

Utilization counts everything that is not sellable, i.e. allocated plus the
maintenance buffer, as a percentage of the total link.
"""

from __future__ import annotations


def available_capacity(
    total_mbps: int,
    allocated_mbps: int,
    maintenance_buffer_mbps: int = 0,
) -> int:
    """Sellable capacity in Mbps, clamped at zero."""
    return max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)


def utilization_pct(
    total_mbps: int,
    allocated_mbps: int,
    maintenance_buffer_mbps: int = 0,
) -> float:
    """Percentage of the link that is not sellable (allocated + buffer)."""
    if total_mbps <= 0:
        return 0.0
    return round((allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps, 2)
