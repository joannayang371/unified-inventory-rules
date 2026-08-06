"""Canonical inventory business rules shared by meridian-oss and vantage-net."""

from __future__ import annotations

from inventory_rules.capacity import (
    AVAILABILITY_RULE,
    available_capacity,
    utilization_pct,
)

__all__ = ["AVAILABILITY_RULE", "available_capacity", "utilization_pct"]

__version__ = "1.0.0"
