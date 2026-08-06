"""Canonical inventory business rules shared by meridian-oss and vantage-net."""

from __future__ import annotations

from .capacity import available_capacity, utilization_pct

__all__ = ["available_capacity", "utilization_pct"]
__version__ = "1.0.0"
