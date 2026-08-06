from __future__ import annotations

from unified_rules import circuits, dialects


def test_standby_and_failover_count_as_active():
    rows = [
        {"status": 1, "role": "PRIMARY", "capacity_mbps": 1000},
        {"status": 1, "role": "STANDBY", "capacity_mbps": 100},
        {"status": 1, "role": "FAILOVER", "capacity_mbps": 500},
    ]
    report = circuits.rollup(rows)
    assert report["active_count"] == 3
    assert report["active_capacity_mbps"] == 1600
    assert report["redundant_count"] == 2
    assert report["redundant_capacity_mbps"] == 600


def test_non_active_status_is_excluded_whatever_the_role():
    rows = [
        {"status": 2, "role": "PRIMARY", "capacity_mbps": 1000},
        {"status": 3, "role": "PRIMARY", "capacity_mbps": 1000},
        {"status": "MAINTENANCE", "role": "PRIMARY", "capacity_mbps": 1000},
    ]
    report = circuits.rollup(rows)
    assert report["active_count"] == 0
    assert report["active_capacity_mbps"] == 0


def test_meridian_seed_rollup_matches_circuit_counter_cpp(meridian_circuits):
    report = circuits.rollup(dialects.circuit(c) for c in meridian_circuits)
    assert report["active_count"] == 226
    assert report["active_capacity_mbps"] == 686000
    assert report["active_by_role"] == {"PRIMARY": 149, "STANDBY": 36, "FAILOVER": 41}


def test_vantage_seed_rollup_gains_the_redundant_circuits(vantage_circuits):
    """vantage counted 35 PRIMARY-only; the canonical rule counts all 57 ACTIVE."""
    report = circuits.rollup(dialects.circuit(c) for c in vantage_circuits)
    assert report["active_count"] == 57
    assert report["active_by_role"] == {"PRIMARY": 35, "STANDBY": 10, "FAILOVER": 12}
    assert report["redundant_count"] == 22


def test_the_same_circuit_rolls_up_identically_from_both_dialects(
    meridian_circuits, vantage_circuits
):
    """"Downtown Fiber Ring" is one physical circuit recorded in both systems."""
    mer = dialects.circuit(
        next(c for c in meridian_circuits if c["CIRCUIT_ID"] == "CKT-NE04-000118")
    )
    van = dialects.circuit(
        next(c for c in vantage_circuits if c["circuit_id"] == "VC-BOS-0118")
    )
    assert circuits.rollup([mer]) == circuits.rollup([van])
