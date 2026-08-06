"""Field-name translation for the two callers.

The service only owns business rules, not schemas, so each caller keeps its own
field names and this module maps them onto the canonical inputs.

    meridian  circuits.csv / sites.csv column names (STATUS_CD, CAP_MBPS, ...)
    vantage   seed document keys (lifecycle_state, capacity_mbps, ...)
    canonical the neutral names used by the rule modules
"""

from __future__ import annotations

from typing import Any

MERIDIAN = "meridian"
VANTAGE = "vantage"
CANONICAL = "canonical"
DIALECTS = (MERIDIAN, VANTAGE, CANONICAL)

MERIDIAN_ROLE_LABELS = {1: "PRIMARY", 2: "STANDBY", 3: "FAILOVER"}


class UnknownDialect(ValueError):
    pass


def detect(payload: dict[str, Any]) -> str:
    keys = set(payload)
    if keys & {"STATUS_CD", "CAP_MBPS", "TOTAL_CAP_MBPS", "ROLE_CD", "ALLOC_CAP_MBPS"}:
        return MERIDIAN
    if keys & {"lifecycle_state", "capacity_mbps", "total_capacity_mbps", "allocated_mbps"}:
        return VANTAGE
    return CANONICAL


def _resolve(payload: dict[str, Any], dialect: str | None) -> str:
    resolved = dialect or detect(payload)
    if resolved not in DIALECTS:
        raise UnknownDialect(f"unknown dialect: {dialect!r}")
    return resolved


def circuit(payload: dict[str, Any], dialect: str | None = None) -> dict[str, Any]:
    """Map a circuit record onto ``{id, status, role, capacity_mbps, allocated_mbps}``."""
    resolved = _resolve(payload, dialect)
    if resolved == MERIDIAN:
        role_cd = payload.get("ROLE_CD")
        return {
            "id": payload.get("CIRCUIT_ID"),
            "status": int(payload["STATUS_CD"]),
            "role": MERIDIAN_ROLE_LABELS.get(int(role_cd), "UNKNOWN") if role_cd is not None else "PRIMARY",
            "capacity_mbps": int(payload.get("CAP_MBPS", 0)),
            "allocated_mbps": int(payload.get("ALLOC_MBPS", 0)),
        }
    if resolved == VANTAGE:
        return {
            "id": payload.get("circuit_id"),
            "status": payload["lifecycle_state"],
            "role": str(payload.get("role", "PRIMARY")).upper(),
            "capacity_mbps": int(payload.get("capacity_mbps", 0)),
            "allocated_mbps": int(payload.get("allocated_mbps", 0)),
        }
    return {
        "id": payload.get("id"),
        "status": payload["status"],
        "role": str(payload.get("role", "PRIMARY")).upper(),
        "capacity_mbps": int(payload.get("capacity_mbps", 0)),
        "allocated_mbps": int(payload.get("allocated_mbps", 0)),
    }


def site(payload: dict[str, Any], dialect: str | None = None) -> dict[str, Any]:
    """Map a site/location record onto the canonical capacity inputs."""
    resolved = _resolve(payload, dialect)
    if resolved == MERIDIAN:
        return {
            "id": payload.get("SITE_CD") or payload.get("LOC_CD") or payload.get("ASSET_ID"),
            "status": int(payload["STATUS_CD"]) if payload.get("STATUS_CD") is not None else None,
            "total_mbps": int(payload.get("TOTAL_CAP_MBPS", 0)),
            "allocated_mbps": int(payload.get("ALLOC_CAP_MBPS", 0)),
            "maintenance_buffer_mbps": 0,
        }
    if resolved == VANTAGE:
        return {
            "id": payload.get("device_uuid") or payload.get("location_code"),
            "status": payload.get("lifecycle_state"),
            "total_mbps": int(payload.get("total_capacity_mbps", 0)),
            "allocated_mbps": int(payload.get("allocated_mbps", 0)),
            "maintenance_buffer_mbps": int(payload.get("maintenance_buffer_mbps", 0)),
        }
    return {
        "id": payload.get("id"),
        "status": payload.get("status"),
        "total_mbps": int(payload.get("total_mbps", 0)),
        "allocated_mbps": int(payload.get("allocated_mbps", 0)),
        "maintenance_buffer_mbps": int(payload.get("maintenance_buffer_mbps", 0)),
    }
