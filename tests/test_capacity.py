from inventory_rules import AVAILABILITY_RULE, available_capacity, utilization_pct


def test_available_subtracts_maintenance_buffer():
    # RIV-01: the canonical example. 1000 - 600 - 150 = 250.
    assert available_capacity(1000, 600, 150) == 250


def test_available_defaults_to_total_minus_allocated():
    assert available_capacity(1000, 600) == 400


def test_available_never_negative():
    assert available_capacity(100, 90, 50) == 0


def test_utilization_includes_buffer():
    assert utilization_pct(1000, 600, 150) == 75.0


def test_utilization_zero_total():
    assert utilization_pct(0, 0, 0) == 0.0


def test_utilization_rounds_half_away_from_zero():
    # 101/800 = 12.625; must round to 12.63 (half away from zero), matching
    # the C++ implementation rather than Python's half-to-even round().
    assert utilization_pct(800, 101) == 12.63


def test_rule_string():
    assert AVAILABILITY_RULE == "available = total_capacity - allocated - maintenance_buffer"
