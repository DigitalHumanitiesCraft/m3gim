"""Coordinates of dated and mobility places (m3gim-ontology:atPlace).

A place whose name resolves to an approved identifier carries it as
m3gim-ontology:authorityReference together with geo:lat and geo:long; the map
draws from these values. A place without an approval stays a recorded name.
That the values are the right ones is checked for every node in
test_75_displayed_values; here stand the two sides of the rule.
"""

import pytest

# Places on the folio NIM_004_24 whose names carry no approved identifier.
UNAPPROVED_PLACES = ["Zürich", "Salzburg"]
ANCHOR_PREFIX = "m3gim-data:ev_NIM_004_24_"


def _places(graph, prefix="m3gim-data:ev_"):
    return [
        n["m3gim-ontology:atPlace"] for n in graph
        if n["@id"].startswith(prefix) and "m3gim-ontology:atPlace" in n
    ]


@pytest.mark.parametrize("name", UNAPPROVED_PLACES)
def test_unapproved_place_claims_no_position(graph, name):
    """Without an approval neither identifier nor coordinates appear."""
    places = [p for p in _places(graph, ANCHOR_PREFIX) if p["name"] == name]
    assert places, f"{name!r} fehlt auf {ANCHOR_PREFIX}*, Pipeline oder Anker prüfen"
    for place in places:
        assert set(place) == {"name"}, place


def test_approved_places_reach_the_statement(graph):
    """The enrichment reaches the place inside the statement, not only the
    document's own place list."""
    placed = [p for p in _places(graph) if "geo:lat" in p]
    assert placed, "Kein Ort einer Verortung trägt Koordinaten"
    unsourced = [p["name"] for p in placed if "m3gim-ontology:authorityReference" not in p]
    assert not unsourced, f"Koordinaten ohne Normdatenreferenz: {unsourced[:5]}"
