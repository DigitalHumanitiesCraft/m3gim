"""Expected totals, counted on the raw shipped graph.

The browser checks compare the interface with these counts. Nothing here calls
the frontend, so a wrong total on screen cannot confirm itself, and a corrected
source table moves both sides together.
"""

import json
import re
from pathlib import Path
from typing import NamedTuple

GRAPH = Path(__file__).parent.parent.parent / "docs" / "data" / "m3gim.jsonld"
ONTOLOGY = "m3gim-ontology:"
VOCAB = "m3gim-vocab:"
AGENTS = ONTOLOGY + "hasAssociatedAgent"
SUBJECTS = "rico:hasOrHadSubject"
LOCATIONS = "rico:hasOrHadLocation"
LINKS = (AGENTS, SUBJECTS, LOCATIONS, *(
    ONTOLOGY + name for name in ("hasAnnotation", "hasPerformance", "hasDetail")
))


class Place(NamedTuple):
    """One source row naming a place."""

    record: str
    city: str
    role: str | None
    label: str | None
    own_date: bool
    located: bool


def _list(value) -> list:
    return value if isinstance(value, list) else [] if value is None else [value]


def _row(entry: dict) -> tuple:
    source = entry.get(ONTOLOGY + "xlsxSource") or {}
    return source.get(ONTOLOGY + "xlsxSheet"), source.get(ONTOLOGY + "xlsxRow")


_NODES = json.loads(GRAPH.read_text(encoding="utf-8"))["@graph"]
_BY_ID = {node["@id"]: node for node in _NODES if "@id" in node}

# The documents with at least one link row, the base of every view.
DOCUMENTS = {
    node["@id"]: node for node in _NODES
    if node.get("@type") == "rico:Record" and any(_list(node.get(key)) for key in LINKS)
}


def _places() -> list[Place]:
    """A place row stands as a location; a dated or role-bearing one again as an
    annotation, which then holds the resolved role and the own date."""
    found = []
    for record_id, record in DOCUMENTS.items():
        annotations = [_BY_ID.get(ref.get("@id"), ref)
                       for ref in _list(record.get(ONTOLOGY + "hasAnnotation"))]
        mirrored = {_row(entry): entry for entry in annotations if entry.get(ONTOLOGY + "atPlace")}
        for location in _list(record.get(LOCATIONS)):
            twin = mirrored.get(_row(location))
            role = (twin or location).get("role") or {}
            found.append(Place(
                record_id, location["name"].split(",")[0].strip(), role.get("@id"),
                role.get("skos:prefLabel"), bool(twin and twin.get(ONTOLOGY + "atDate")),
                "geo:lat" in location,
            ))
    return found


PLACES = _places()
CITIES = {place.city.lower() for place in PLACES}


def places_in(city: str, within: set[str] | None = None) -> list[Place]:
    """Place rows of a city, with addresses and case variants."""
    return [place for place in PLACES if place.city.lower() == city.lower()
            and (within is None or place.record in within)]


def documents_in(city: str) -> set[str]:
    return {place.record for place in places_in(city)}


def documents_naming(entity_type: str) -> set[str]:
    return {record_id for record_id, record in DOCUMENTS.items()
            if any(entry.get("@type") == entity_type
                   for key in (AGENTS, SUBJECTS) for entry in _list(record.get(key)))}


def documents_with_agent_role(name: str, role: str) -> set[str]:
    return {record_id for record_id, record in DOCUMENTS.items()
            if any(entry.get("name") == name and (entry.get("role") or {}).get("@id") == role
                   for key in (AGENTS, SUBJECTS) for entry in _list(record.get(key)))}


def documents_containing(text: str) -> set[str]:
    """Documents with the text in signature, title or a linked name."""
    return {record_id for record_id, record in DOCUMENTS.items() if any(
        text.lower() in str(value or "").lower() for value in (
            record.get("rico:identifier"), record.get("rico:title"),
            *(entry.get("name") for key in (AGENTS, SUBJECTS, LOCATIONS)
              for entry in _list(record.get(key))),
        ))}


def documents_of_type(concept: str) -> set[str]:
    return {record_id for record_id, record in DOCUMENTS.items()
            if (record.get("rico:hasDocumentaryFormType") or {}).get("@id") == concept}


def dating(record_id: str) -> str:
    """'exact' for one date, 'qualified' for an interval or a qualifier, or 'none'."""
    value = DOCUMENTS[record_id].get("rico:date")
    if not value:
        return "none"
    return "exact" if re.fullmatch(r"\d{4}(-\d\d){0,2}", value) else "qualified"


def documents_text(count: int) -> str:
    """The wording of a document count in the interface."""
    return "1 Dokument" if count == 1 else f"{count} Dokumente"
