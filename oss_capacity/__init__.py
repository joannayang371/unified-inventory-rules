"""Canonical, language-independent capacity rules for Meridian and Vantage."""

from oss_capacity.capacity import (
    AVAILABILITY_RULE,
    available_capacity,
    site_capacity,
    utilization_pct,
)

__all__ = [
    "AVAILABILITY_RULE",
    "available_capacity",
    "site_capacity",
    "utilization_pct",
]
