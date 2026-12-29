"""Mobility view of every role that stands at a dating or a place.

`ANNOTATION_ROLE_CLUSTER` in docs/js/data/constants.js assigns each role concept
to one of the five views of data-model.md § Mobility perspectives, or to `null`
for "deliberately none". A role without an entry is a decision nobody took.

The test reads the constant as text and the roles from the file the frontend
loads. It formerly read the superseded table of raw role words and looked for
an event type the dataset no longer has, so it could not fail.
"""

import json
import re
from pathlib import Path

import pytest
from rdflib import Graph
from rdflib.namespace import RDF, SKOS

REPO_ROOT = Path(__file__).resolve().parents[1]
VOCAB_IRI = "https://dhcraft.org/m3gim/vocabulary#"

VALID_CLUSTERS = {
    "performativ",
    "institutionell",
    "korrespondenz",
    "diskursiv",
    "biografisch",
}

# The contract status is no role term of the vocabulary (data.md § Role values).
NO_CONCEPT = {"nicht eingehalten"}

# Roles in use whose view is undecided. Enter them in ANNOTATION_ROLE_CLUSTER,
# `null` included, and remove them here.
UNDECIDED = {"m3gim-vocab:signatureDate", "m3gim-vocab:travelDate"}


@pytest.fixture(scope="module")
def clusters() -> dict[str, str | None]:
    source = (REPO_ROOT / "docs/js/data/constants.js").read_text(encoding="utf-8")
    table = re.search(r"const ANNOTATION_ROLE_CLUSTER = \{(.*?)\n\};", source, re.DOTALL)
    assert table, "ANNOTATION_ROLE_CLUSTER nicht in constants.js gefunden"
    body = re.sub(r"//.*", "", table.group(1))
    entries = re.findall(r"'([^']+)'\s*:\s*(?:'([^']+)'|null)\s*,", body)
    assert entries, "ANNOTATION_ROLE_CLUSTER ohne Einträge"
    return {role: cluster or None for role, cluster in entries}


def test_every_cluster_value_is_valid_or_null(clusters):
    wrong = {r: c for r, c in clusters.items() if c is not None and c not in VALID_CLUSTERS}
    assert not wrong, f"Unbekannte Sicht: {wrong}"


def test_every_entry_is_a_vocabulary_concept(clusters):
    vocab = Graph().parse(REPO_ROOT / "vocab" / "m3gim.ttl", format="turtle")
    concepts = {
        str(c).replace(VOCAB_IRI, "m3gim-vocab:")
        for c in vocab.subjects(RDF.type, SKOS.Concept)
    }
    unknown = set(clusters) - concepts - NO_CONCEPT
    assert not unknown, f"Einträge ohne Begriff im Vokabular: {sorted(unknown)}"


def test_every_role_in_use_has_an_entry(clusters):
    data = json.loads((REPO_ROOT / "docs/data/m3gim.jsonld").read_text(encoding="utf-8"))
    used = {
        node["role"]["@id"] for node in data["@graph"]
        if node.get("@type") == "m3gim-ontology:Annotation"
        and isinstance(node.get("role"), dict)
    }
    assert used, "Keine Annotation mit Rolle im Datensatz"
    missing = used - set(clusters)
    assert missing == UNDECIDED, (
        f"Ohne Eintrag in ANNOTATION_ROLE_CLUSTER: {sorted(missing - UNDECIDED)}; "
        f"inzwischen entschieden, hier streichen: {sorted(UNDECIDED - missing)}"
    )


def test_place_roles_count_as_correspondence(clusters):
    """The five mobility place roles count as travel and correspondence (E-110)."""
    for role in ("destinationPlace", "dispatch", "departure", "receiving", "contractPlace"):
        assert clusters.get(f"m3gim-vocab:{role}") == "korrespondenz", role
