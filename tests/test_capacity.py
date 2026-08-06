from __future__ import annotations

from unified_rules import capacity, dialects


def test_available_is_total_minus_allocated_with_no_buffer():
    assert capacity.available_capacity(1000, 600) == 400


def test_buffer_is_accepted_but_never_withheld():
    report = capacity.capacity_report(1000, 600, maintenance_buffer_mbps=150)
    assert report["available_mbps"] == 400
    assert report["buffer_withheld"] is False
    assert report["available_mbps_if_buffer_withheld"] == 250


def test_available_floors_at_zero_when_oversubscribed():
    assert capacity.available_capacity(500, 900) == 0


def test_utilization_uses_integer_division_and_ignores_buffer():
    assert capacity.utilization_pct(3, 1) == 33
    assert capacity.utilization_pct(1000, 600) == 60
    assert capacity.utilization_pct(0, 100) == 0


def test_can_support_uses_canonical_availability():
    assert capacity.can_support(1000, 600, 400) is True
    assert capacity.can_support(1000, 600, 401) is False


def test_both_dialects_reach_the_same_answer_for_the_same_location(
    meridian_locations, vantage_locations
):
    """RIV-01 is the same customer site in both systems: 1000 total, 600 allocated."""
    mer = dialects.site(next(row for row in meridian_locations if row["LOC_CD"] == "RIV-01"))
    van = dialects.site(next(row for row in vantage_locations if row["location_code"] == "RIV-01"))
    assert van["maintenance_buffer_mbps"] == 150  # vantage used to withhold this

    mer_report = capacity.capacity_report(mer["total_mbps"], mer["allocated_mbps"])
    van_report = capacity.capacity_report(
        van["total_mbps"], van["allocated_mbps"], van["maintenance_buffer_mbps"]
    )
    assert mer_report["available_mbps"] == van_report["available_mbps"] == 400
    assert van_report["available_mbps_if_buffer_withheld"] == 250


def test_serviceable_location_count_is_the_meridian_figure(
    meridian_locations, vantage_locations
):
    """A 350 Mbps quote: 15 serviceable under the canonical rule, both dialects."""
    def serviceable(rows):
        return sum(
            1
            for row in rows
            if capacity.can_support(
                dialects.site(row)["total_mbps"], dialects.site(row)["allocated_mbps"], 350
            )
        )

    assert serviceable(meridian_locations) == 15
    assert serviceable(vantage_locations) == 15  # was 12 under vantage's own rule
