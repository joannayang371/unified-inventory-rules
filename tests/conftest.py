from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def _csv(name: str) -> list[dict[str, str]]:
    with (FIXTURES / name).open() as handle:
        return list(csv.DictReader(handle))


def _json(name: str) -> list[dict[str, Any]]:
    with (FIXTURES / name).open() as handle:
        return json.load(handle)


@pytest.fixture(scope="session")
def meridian_circuits() -> list[dict[str, str]]:
    return _csv("meridian_circuits.csv")


@pytest.fixture(scope="session")
def meridian_locations() -> list[dict[str, str]]:
    return _csv("meridian_locations.csv")


@pytest.fixture(scope="session")
def meridian_sites() -> list[dict[str, str]]:
    return _csv("meridian_sites.csv")


@pytest.fixture(scope="session")
def vantage_circuits() -> list[dict[str, Any]]:
    return _json("vantage_circuits.json")


@pytest.fixture(scope="session")
def vantage_locations() -> list[dict[str, Any]]:
    return _json("vantage_locations.json")


@pytest.fixture(scope="session")
def vantage_sites() -> list[dict[str, Any]]:
    return _json("vantage_sites.json")
