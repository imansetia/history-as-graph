"""Tests for hag.registry.polities."""
from copy import deepcopy

import pytest

from hag.registry.common import DEFAULT_DIR, load
from hag.registry.polities import validate_polities


@pytest.fixture(scope="module")
def doc():
    return load(DEFAULT_DIR / "polities.json")


def test_committed_polities_are_valid(doc):
    items, errors = validate_polities(doc)
    assert errors == []
    assert len(items) == len(doc["polities"]) > 0


@pytest.mark.parametrize("change, message", [
    ({"level": 2}, "invalid 'level'"),
    ({"other_regions": ["eropa"]}, "invalid 'other_regions'"),
    ({"sources": []}, "invalid 'sources'"),
    ({"start": None, "gaps": []}, "'start' is null but not in gaps"),
    ({"names": [{"text": "X", "lang": "id", "source": "src:tidak-ada"}]}, "cites unknown source"),
])
def test_broken_polity_is_reported(doc, change, message):
    polity = {**deepcopy(doc["polities"][0]), **change}
    assert any(message in e for e in validate_polities({"polities": [polity]})[1])
