import csv
from pathlib import Path

import pytest

from unified_inventory_rules import available_capacity, can_support, utilization_pct

CASES_CSV = Path(__file__).resolve().parents[2] / "spec" / "capacity_cases.csv"


def load_cases():
    with CASES_CSV.open() as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize("case", load_cases(), ids=lambda c: c["case_id"])
def test_conformance_case(case):
    total = int(case["total_mbps"])
    allocated = int(case["allocated_mbps"])
    buffer_mbps = int(case["maintenance_buffer_mbps"])
    requested = int(case["requested_mbps"])

    assert available_capacity(total, allocated, buffer_mbps) == int(case["expect_available_mbps"])
    assert utilization_pct(total, allocated, buffer_mbps) == pytest.approx(
        float(case["expect_utilization_pct"])
    )
    assert can_support(total, allocated, buffer_mbps, requested) is (case["expect_can_support"] == "1")


def test_buffer_defaults_to_zero():
    assert available_capacity(1000, 600) == 400
    assert utilization_pct(1000, 600) == 60.0
