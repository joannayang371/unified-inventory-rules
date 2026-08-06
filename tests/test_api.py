from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from unified_rules.api import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_rule_manifest_names_meridian_as_the_standard(client):
    body = client.get("/v1/rules").json()
    assert body["source_of_truth"] == "meridian-oss"
    assert body["rules"]["capacity"]["buffer_withheld"] is False
    assert body["rules"]["circuits"]["role_counts_toward_active"] is False
    assert body["rules"]["lifecycle"]["countable_codes"] == [1, 2]


def test_capacity_endpoint_ignores_the_buffer(client):
    body = client.post(
        "/v1/capacity/available",
        json={
            "total_mbps": 1000,
            "allocated_mbps": 600,
            "maintenance_buffer_mbps": 150,
            "requested_mbps": 350,
        },
    ).json()
    assert body["available_mbps"] == 400
    assert body["can_support"] is True
    assert body["available_mbps_if_buffer_withheld"] == 250


def test_capacity_sites_endpoint_over_vantage_seed(client, vantage_locations):
    body = client.post(
        "/v1/capacity/sites",
        json={"sites": vantage_locations, "dialect": "vantage", "requested_mbps": 350},
    ).json()
    assert body["count"] == 22
    assert body["serviceable_count"] == 15
    assert body["available_mbps"] == 18190


def test_lifecycle_endpoint_flags_lossy_states(client):
    body = client.post(
        "/v1/lifecycle/normalize",
        json={"statuses": ["ACTIVE", "MAINTENANCE", "RESERVED", 3]},
    ).json()
    assert [s["code"] for s in body["statuses"]] == [1, 3, 2, 3]
    assert body["countable_count"] == 2
    assert body["lossy_count"] == 2


def test_lifecycle_endpoint_rejects_unknown_status(client):
    response = client.post("/v1/lifecycle/normalize", json={"statuses": ["ZOMBIE"]})
    assert response.status_code == 400


def test_circuits_endpoint_over_meridian_seed(client, meridian_circuits):
    body = client.post(
        "/v1/circuits/rollup", json={"circuits": meridian_circuits, "dialect": "meridian"}
    ).json()
    assert body["active_count"] == 226
    assert body["active_capacity_mbps"] == 686000


def test_circuits_endpoint_over_vantage_seed(client, vantage_circuits):
    body = client.post(
        "/v1/circuits/rollup", json={"circuits": vantage_circuits, "dialect": "vantage"}
    ).json()
    assert body["active_count"] == 57
    assert body["redundant_count"] == 22
