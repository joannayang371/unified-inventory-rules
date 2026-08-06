"""HTTP surface. One rule, one implementation, two callers."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from unified_rules import RULESET_VERSION, SOURCE_OF_TRUTH, capacity, circuits, dialects, lifecycle

app = FastAPI(
    title="unified-inventory-rules",
    version=RULESET_VERSION,
    description=(
        "Canonical implementation of the inventory business rules shared by "
        "meridian-oss and vantage-net. Meridian's behaviour is the standard."
    ),
)


class CapacityRequest(BaseModel):
    total_mbps: int = Field(ge=0)
    allocated_mbps: int = Field(ge=0)
    maintenance_buffer_mbps: int = Field(default=0, ge=0)
    requested_mbps: int | None = Field(default=None, ge=0)


class SitesRequest(BaseModel):
    sites: list[dict[str, Any]]
    dialect: str | None = None
    requested_mbps: int = Field(default=0, ge=0)


class StatusRequest(BaseModel):
    statuses: list[Any]
    dialect: str | None = None


class CircuitsRequest(BaseModel):
    circuits: list[dict[str, Any]]
    dialect: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "ruleset_version": RULESET_VERSION}


@app.get("/v1/rules")
def rules() -> dict[str, Any]:
    """The rule manifest: what is canonical, and what each caller must stop doing."""
    return {
        "ruleset_version": RULESET_VERSION,
        "source_of_truth": SOURCE_OF_TRUTH,
        "rules": {
            "capacity": {
                "definition": capacity.AVAILABILITY_RULE,
                "buffer_withheld": capacity.WITHHOLDS_MAINTENANCE_BUFFER,
                "utilization": "integer division, buffer excluded",
                "meridian_source": "mediation/capacity.cpp",
                "vantage_divergence": "subtracted maintenance_buffer_mbps from available",
            },
            "lifecycle": {
                "codes": lifecycle.LABELS,
                "countable_codes": list(lifecycle.COUNTABLE_CODES),
                "vantage_mapping": lifecycle.VANTAGE_TO_CANONICAL,
                "lossy_states": sorted(lifecycle.LOSSY_VANTAGE_STATES),
                "meridian_source": "mediation/status.cpp",
                "vantage_divergence": "five states; MAINTENANCE and RESERVED have no canonical code",
            },
            "circuits": {
                "definition": "a circuit is active when status is ACTIVE; role is not part of the test",
                "role_counts_toward_active": circuits.ROLE_COUNTS_TOWARD_ACTIVE,
                "meridian_source": "mediation/circuit_counter.cpp",
                "vantage_divergence": "counted PRIMARY only, dropping STANDBY and FAILOVER",
            },
        },
    }


@app.post("/v1/capacity/available")
def capacity_available(request: CapacityRequest) -> dict[str, Any]:
    report = capacity.capacity_report(
        request.total_mbps, request.allocated_mbps, request.maintenance_buffer_mbps
    )
    if request.requested_mbps is not None:
        report["requested_mbps"] = request.requested_mbps
        report["can_support"] = capacity.can_support(
            request.total_mbps, request.allocated_mbps, request.requested_mbps
        )
    return report


@app.post("/v1/capacity/sites")
def capacity_sites(request: SitesRequest) -> dict[str, Any]:
    rows = []
    for payload in request.sites:
        try:
            mapped = dialects.site(payload, request.dialect)
        except (dialects.UnknownDialect, KeyError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        report = capacity.capacity_report(
            mapped["total_mbps"], mapped["allocated_mbps"], mapped["maintenance_buffer_mbps"]
        )
        report["id"] = mapped["id"]
        report["requested_mbps"] = request.requested_mbps
        report["can_support"] = report["available_mbps"] >= request.requested_mbps
        rows.append(report)
    return {
        "rule": capacity.AVAILABILITY_RULE,
        "requested_mbps": request.requested_mbps,
        "count": len(rows),
        "serviceable_count": sum(1 for r in rows if r["can_support"]),
        "available_mbps": sum(r["available_mbps"] for r in rows),
        "sites": rows,
    }


@app.post("/v1/lifecycle/normalize")
def lifecycle_normalize(request: StatusRequest) -> dict[str, Any]:
    normalized = []
    for value in request.statuses:
        try:
            normalized.append(lifecycle.normalize(value, request.dialect))
        except lifecycle.UnknownStatus as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "count": len(normalized),
        "countable_count": sum(1 for n in normalized if n["countable"]),
        "lossy_count": sum(1 for n in normalized if n["lossy"]),
        "statuses": normalized,
    }


@app.post("/v1/circuits/rollup")
def circuits_rollup(request: CircuitsRequest) -> dict[str, Any]:
    mapped = []
    for payload in request.circuits:
        try:
            mapped.append(dialects.circuit(payload, request.dialect))
        except (dialects.UnknownDialect, KeyError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    try:
        return circuits.rollup(mapped)
    except lifecycle.UnknownStatus as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
