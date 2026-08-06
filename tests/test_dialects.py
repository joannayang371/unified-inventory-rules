from __future__ import annotations

import pytest

from unified_rules import dialects


def test_dialect_is_detected_from_field_names():
    assert dialects.detect({"STATUS_CD": "1", "CAP_MBPS": "100"}) == dialects.MERIDIAN
    assert dialects.detect({"lifecycle_state": "ACTIVE"}) == dialects.VANTAGE
    assert dialects.detect({"status": 1}) == dialects.CANONICAL


def test_meridian_role_codes_become_labels():
    mapped = dialects.circuit(
        {"CIRCUIT_ID": "CKT-1", "STATUS_CD": "1", "ROLE_CD": "2", "CAP_MBPS": "100", "ALLOC_MBPS": "70"}
    )
    assert mapped == {
        "id": "CKT-1",
        "status": 1,
        "role": "STANDBY",
        "capacity_mbps": 100,
        "allocated_mbps": 70,
    }


def test_vantage_circuit_maps_onto_the_same_shape():
    mapped = dialects.circuit(
        {
            "circuit_id": "VC-1",
            "lifecycle_state": "ACTIVE",
            "role": "standby",
            "capacity_mbps": 100,
            "allocated_mbps": 70,
            "maintenance_buffer_mbps": 30,
        }
    )
    assert mapped["role"] == "STANDBY"
    assert mapped["status"] == "ACTIVE"


def test_meridian_sites_report_no_maintenance_buffer():
    mapped = dialects.site({"LOC_CD": "RIV-01", "TOTAL_CAP_MBPS": "1000", "ALLOC_CAP_MBPS": "600"})
    assert mapped["maintenance_buffer_mbps"] == 0


def test_explicit_dialect_overrides_detection():
    with pytest.raises(KeyError):
        dialects.circuit({"lifecycle_state": "ACTIVE"}, dialect=dialects.MERIDIAN)


def test_unknown_dialect_is_rejected():
    with pytest.raises(dialects.UnknownDialect):
        dialects.circuit({"status": 1}, dialect="legacy")
