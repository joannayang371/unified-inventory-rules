"""Canonical inventory business rules shared by meridian-oss and vantage-net.

The available-capacity rule is Vantage's: a link is only spare capacity once
the maintenance buffer has also been set aside, so

    available = total - allocated - maintenance_buffer
"""

from __future__ import annotations

from inventory_rules.capacity import available_capacity, utilization_pct

__all__ = ["available_capacity", "utilization_pct", "AVAILABILITY_RULE"]

AVAILABILITY_RULE = "available = total_capacity - allocated - maintenance_buffer"
