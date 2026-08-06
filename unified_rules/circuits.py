"""Canonical circuit roll-ups.

Source of truth: meridian-oss ``mediation/circuit_counter.cpp`` — a circuit is
active when its status is ACTIVE. Role is not part of the test: "a standby
circuit is still a circuit we own". vantage-net counts only PRIMARY circuits,
which drops standby and failover capacity from the roll-up.

The canonical roll-up therefore includes redundant circuits, and reports the
redundant slice separately so a consumer that needs the vantage figure can
subtract it instead of re-implementing a second rule.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from unified_rules.lifecycle import ACTIVE, normalize

PRIMARY = "PRIMARY"
REDUNDANT_ROLES = ("STANDBY", "FAILOVER")
ROLE_COUNTS_TOWARD_ACTIVE = False


def is_active(circuit: dict[str, Any]) -> bool:
    return normalize(circuit["status"])["code"] == ACTIVE


def active_circuits(circuits: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return [c for c in circuits if is_active(c)]


def rollup(circuits: Iterable[dict[str, Any]]) -> dict[str, Any]:
    active = active_circuits(circuits)
    redundant = [c for c in active if c.get("role", PRIMARY).upper() in REDUNDANT_ROLES]
    by_role: dict[str, int] = {}
    for circuit in active:
        role = circuit.get("role", PRIMARY).upper()
        by_role[role] = by_role.get(role, 0) + 1
    return {
        "active_count": len(active),
        "active_capacity_mbps": sum(int(c.get("capacity_mbps", 0)) for c in active),
        "active_by_role": by_role,
        "redundant_count": len(redundant),
        "redundant_capacity_mbps": sum(int(c.get("capacity_mbps", 0)) for c in redundant),
        "role_counts_toward_active": ROLE_COUNTS_TOWARD_ACTIVE,
    }
