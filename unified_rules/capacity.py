"""Canonical capacity math.

Source of truth: meridian-oss ``mediation/capacity.cpp``.

    available   = max(total - allocated, 0)
    utilization = (allocated * 100) / total, integer division

A maintenance buffer is *not* withheld. vantage-net subtracts
``maintenance_buffer_mbps`` before reporting availability; under the canonical
rule that capacity is sellable. Callers may still pass the buffer: it is
echoed back untouched so operators can see what the divergent rule would have
withheld, but it never changes ``available_mbps``.
"""

from __future__ import annotations

from typing import Any

WITHHOLDS_MAINTENANCE_BUFFER = False
AVAILABILITY_RULE = "available = total_capacity - allocated"


def available_capacity(total_mbps: int, allocated_mbps: int) -> int:
    return max(int(total_mbps) - int(allocated_mbps), 0)


def utilization_pct(total_mbps: int, allocated_mbps: int) -> int:
    total = int(total_mbps)
    if total <= 0:
        return 0
    return (int(allocated_mbps) * 100) // total


def capacity_report(
    total_mbps: int,
    allocated_mbps: int,
    maintenance_buffer_mbps: int = 0,
) -> dict[str, Any]:
    total = int(total_mbps)
    allocated = int(allocated_mbps)
    buffer_mbps = int(maintenance_buffer_mbps)
    return {
        "total_mbps": total,
        "allocated_mbps": allocated,
        "available_mbps": available_capacity(total, allocated),
        "utilization_pct": utilization_pct(total, allocated),
        "maintenance_buffer_mbps": buffer_mbps,
        "buffer_withheld": WITHHOLDS_MAINTENANCE_BUFFER,
        "available_mbps_if_buffer_withheld": max(total - allocated - buffer_mbps, 0),
    }


def can_support(total_mbps: int, allocated_mbps: int, requested_mbps: int) -> bool:
    return available_capacity(total_mbps, allocated_mbps) >= int(requested_mbps)
