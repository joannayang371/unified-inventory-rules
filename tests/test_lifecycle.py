from __future__ import annotations

import pytest

from unified_rules import lifecycle


def test_meridian_codes_pass_through():
    assert lifecycle.normalize(1)["label"] == "ACTIVE"
    assert lifecycle.normalize(2)["label"] == "PLANNED"
    assert lifecycle.normalize(3)["label"] == "DECOMMISSIONED"


def test_planned_is_countable_active_is_countable_decommissioned_is_not():
    assert lifecycle.is_countable(lifecycle.ACTIVE)
    assert lifecycle.is_countable(lifecycle.PLANNED)
    assert not lifecycle.is_countable(lifecycle.DECOMMISSIONED)


@pytest.mark.parametrize(
    "state,code",
    [
        ("ACTIVE", 1),
        ("PLANNED", 2),
        ("RESERVED", 2),
        ("MAINTENANCE", 3),
        ("RETIRED", 3),
    ],
)
def test_vantage_states_map_onto_canonical_codes(state, code):
    assert lifecycle.normalize(state)["code"] == code


def test_lossy_mappings_are_flagged_and_keep_the_source_state():
    maintenance = lifecycle.normalize("MAINTENANCE")
    assert maintenance["lossy"] is True
    assert maintenance["source"] == "MAINTENANCE"
    assert "temporarily-down" in maintenance["note"]

    reserved = lifecycle.normalize("RESERVED")
    assert reserved["lossy"] is True

    assert lifecycle.normalize("RETIRED")["lossy"] is False
    assert lifecycle.normalize(3)["lossy"] is False


def test_numeric_strings_and_case_are_tolerated():
    assert lifecycle.normalize("1")["code"] == 1
    assert lifecycle.normalize("maintenance")["code"] == 3


def test_unknown_status_is_rejected_not_guessed():
    with pytest.raises(lifecycle.UnknownStatus):
        lifecycle.normalize("DECOMMISSIONING")
    with pytest.raises(lifecycle.UnknownStatus):
        lifecycle.normalize(9)


def test_countable_site_totals_for_both_seed_sets(meridian_sites, vantage_sites):
    """387 ACTIVE + 15 PLANNED meridian; 87 ACTIVE + 4 PLANNED + 1 RESERVED vantage."""
    assert lifecycle.countable_sites(s["STATUS_CD"] for s in meridian_sites) == 402
    assert lifecycle.countable_sites(s["lifecycle_state"] for s in vantage_sites) == 92


def test_vantage_maintenance_sites_are_flagged_for_triage(vantage_sites):
    lossy = [
        lifecycle.normalize(s["lifecycle_state"])
        for s in vantage_sites
        if lifecycle.normalize(s["lifecycle_state"])["lossy"]
    ]
    assert len(lossy) == 6  # 5 MAINTENANCE + 1 RESERVED
