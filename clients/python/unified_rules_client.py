"""Minimal client for vantage-net (stdlib only, no new dependency).

Drop-in replacement for the local rule calls:

    from unified_rules_client import UnifiedRules

    rules = UnifiedRules()  # UNIFIED_RULES_URL, default http://localhost:8090
    report = rules.capacity(total_mbps=1000, allocated_mbps=600,
                            maintenance_buffer_mbps=150)
    report["available_mbps"]   # 400 -- canonical, buffer not withheld
    rules.circuit_rollup(circuits, dialect="vantage")["active_count"]
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections.abc import Iterable
from typing import Any

DEFAULT_URL = os.environ.get("UNIFIED_RULES_URL", "http://localhost:8090")


class UnifiedRules:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: float = 5.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.load(response)

    def _get(self, path: str) -> dict[str, Any]:
        with urllib.request.urlopen(f"{self.base_url}{path}", timeout=self.timeout) as response:
            return json.load(response)

    def rules(self) -> dict[str, Any]:
        return self._get("/v1/rules")

    def capacity(
        self,
        total_mbps: int,
        allocated_mbps: int,
        maintenance_buffer_mbps: int = 0,
        requested_mbps: int | None = None,
    ) -> dict[str, Any]:
        return self._post(
            "/v1/capacity/available",
            {
                "total_mbps": total_mbps,
                "allocated_mbps": allocated_mbps,
                "maintenance_buffer_mbps": maintenance_buffer_mbps,
                "requested_mbps": requested_mbps,
            },
        )

    def sites(
        self,
        sites: Iterable[dict[str, Any]],
        dialect: str = "vantage",
        requested_mbps: int = 0,
    ) -> dict[str, Any]:
        return self._post(
            "/v1/capacity/sites",
            {"sites": list(sites), "dialect": dialect, "requested_mbps": requested_mbps},
        )

    def normalize_statuses(self, statuses: Iterable[Any], dialect: str = "vantage") -> list[dict[str, Any]]:
        return self._post(
            "/v1/lifecycle/normalize", {"statuses": list(statuses), "dialect": dialect}
        )["statuses"]

    def circuit_rollup(self, circuits: Iterable[dict[str, Any]], dialect: str = "vantage") -> dict[str, Any]:
        return self._post("/v1/circuits/rollup", {"circuits": list(circuits), "dialect": dialect})
