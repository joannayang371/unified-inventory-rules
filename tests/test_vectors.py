import pytest

from oss_capacity import available_capacity, site_capacity, utilization_pct
from oss_capacity.vectors import load_vectors

VECTORS = load_vectors()
IDS = [v["name"] for v in VECTORS]


@pytest.mark.parametrize("vector", VECTORS, ids=IDS)
def test_available_capacity_matches_golden_vector(vector):
    assert available_capacity(vector["total"], vector["allocated"], vector["buffer"]) == vector["available_mbps"]


@pytest.mark.parametrize("vector", VECTORS, ids=IDS)
def test_utilization_pct_matches_golden_vector(vector):
    assert utilization_pct(vector["total"], vector["allocated"], vector["buffer"]) == vector["utilization_pct"]


@pytest.mark.parametrize("vector", VECTORS, ids=IDS)
def test_integer_utilization_is_the_truncated_float(vector):
    """The C++ runner asserts against utilization_pct_int; keep the two fields consistent."""
    exact = (vector["allocated"] + vector["buffer"]) * 100 / vector["total"] if vector["total"] > 0 else 0
    assert vector["utilization_pct_int"] == int(exact)


def test_buffer_defaults_to_zero():
    assert available_capacity(1000, 600) == available_capacity(1000, 600, 0)
    assert utilization_pct(1000, 600) == utilization_pct(1000, 600, 0)


def test_site_capacity_shape():
    capacity = site_capacity(
        {"total_capacity_mbps": 1000, "allocated_mbps": 600, "maintenance_buffer_mbps": 150}
    )
    assert capacity == {
        "total_mbps": 1000,
        "allocated_mbps": 600,
        "maintenance_buffer_mbps": 150,
        "available_mbps": 250,
        "utilization_pct": 75.0,
    }


def test_site_capacity_defaults_missing_fields_to_zero():
    assert site_capacity({}) == {
        "total_mbps": 0,
        "allocated_mbps": 0,
        "maintenance_buffer_mbps": 0,
        "available_mbps": 0,
        "utilization_pct": 0.0,
    }
