"""Canonical capacity math.

A maintenance buffer is bandwidth held back for maintenance windows: it is not
sellable, so it is subtracted from availability and counted as used when
reporting utilization. The buffer defaults to 0, which reproduces the plain
``total - allocated`` behaviour of callers that do not track one.
"""

from __future__ import annotations

from typing import Any, Dict

AVAILABILITY_RULE = "available = total_capacity - allocated - maintenance_buffer"


def available_capacity(total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0) -> int:
    return max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)


def utilization_pct(total_mbps: int, allocated_mbps: int, maintenance_buffer_mbps: int = 0) -> float:
    if total_mbps <= 0:
        return 0.0
    return round((allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps, 2)


def site_capacity(site: Dict[str, Any]) -> Dict[str, Any]:
    total = int(site.get("total_capacity_mbps", 0))
    allocated = int(site.get("allocated_mbps", 0))
    buffer_mbps = int(site.get("maintenance_buffer_mbps", 0))
    return {
        "total_mbps": total,
        "allocated_mbps": allocated,
        "maintenance_buffer_mbps": buffer_mbps,
        "available_mbps": available_capacity(total, allocated, buffer_mbps),
        "utilization_pct": utilization_pct(total, allocated, buffer_mbps),
    }
