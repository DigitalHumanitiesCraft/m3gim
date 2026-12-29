"""The values the site displays agree with the source tables (review Q2).

test_70_source_fidelity compares the recorded cells kept on every statement
node. A reader sees other fields: the name, the role concept, the composer and
the map position. A wrong mapping of one of these stayed unnoticed while the
recorded cell beside it was right.

Expected values are read here with csv, openpyxl and rdflib from the link
tables, the index workbooks, the authority files and the vocabulary. No
function of transform.py is used, so an error there cannot also shape the
expectation.
"""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from openpyxl import load_workbook
from rdflib import Graph
from rdflib.namespace import RDF, SKOS

REPO_ROOT = Path(__file__).parent.parent
M3 = "m3gim-ontology:"
VOCAB_IRI = "https://dhcraft.org/m3gim/vocabulary#"

# Parts of a statement that carry a displayed name but no source of their own.
NESTED_PARTS = (f"{M3}atPlace", f"{M3}hasPerformer", f"{M3}performanceOf")

# Single link types that display their recorded role. Stage parts and neutral
# statements keep it as a recorded cell only.
SINGLE_ROLE_TYPES = {"person", "institution", "ensemble", "werk", "ort", "datum"}

# Index workbook per node type and the reconciliation type of its approvals.
INDEX_OF_TYPE = {
    "rico:Person": ("Personenindex", "person"),
    "rico:CorporateBody": ("Organisationsindex", "org"),
    "rico:Place": ("Ortsindex", "location"),
    f"{M3}MusicalWork": ("Werkindex", "work"),
}


def _walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _cell(row: tuple, position: int) -> str:
    """Trimmed cell; openpyxl shortens a row whose last cells are empty."""
    value = row[position] if position < len(row) else None
    return "" if value is None else str(value).strip()


def _source_key(node: dict) -> tuple | None:
    source = node.get(f"{M3}xlsxSource")
    if not isinstance(source, dict):
        return None
    return source.get(f"{M3}xlsxSheet"), source.get(f"{M3}xlsxRow")


def _link_types(cell: str) -> tuple[str, ...]:
    """The parts of a link type; comma and underscore both separate them."""
    return tuple(part.strip().lower() for part in re.split(r"[,_]", cell))


@pytest.fixture(scope="module")
def link_cells(sheets_dir) -> dict:
    """(sheet, row) -> trimmed type, name and role cell of the link tables."""
    cells = {}
    for path in sheets_dir.glob("verknuepfungen/Box_*.csv"):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            table = list(csv.reader(handle))
        header = [column.strip().lower() for column in table[0]]
        for line, raw in enumerate(table[1:], start=2):
            row = dict(zip(header, raw, strict=False))
            cells[path.stem.replace("_", " "), line] = {
                field: row[field].strip() for field in ("typ", "name", "rolle")
            }
    assert cells, f"Keine Verknüpfungstabelle unter {sheets_dir}"
    return cells


@pytest.fixture(scope="module")
def statements(graph, link_cells) -> list[tuple[tuple, dict, dict]]:
    """(source key, source cells, node) of every statement from a link table."""
    found = [
        (key, link_cells[key], node)
        for node in _walk(graph)
        if f"{M3}recordedValue" in node and (key := _source_key(node)) in link_cells
    ]
    assert found, "Keine Aussage mit Herkunft aus den Verknüpfungstabellen"
    return found


@pytest.fixture(scope="module")
def role_forms() -> dict[str, tuple[str, str]]:
    """Every admitted spelling of a role -> (concept, displayed label).

    The forms are the German labels of the vocabulary and the same labels with
    the gender suffix the cataloguing uses (data.md § Role values).
    """
    vocab = Graph().parse(REPO_ROOT / "vocab" / "m3gim.ttl", format="turtle")
    forms = {}
    for concept in vocab.subjects(RDF.type, SKOS.Concept):
        if any(str(s).endswith("documentaryFormTypes")
               for s in vocab.objects(concept, SKOS.inScheme)):
            continue
        preferred = [str(label) for label in vocab.objects(concept, SKOS.prefLabel)
                     if label.language == "de"]
        alternative = [str(label) for label in vocab.objects(concept, SKOS.altLabel)
                       if label.language == "de"]
        target = (str(concept).replace(VOCAB_IRI, "m3gim-vocab:"), preferred[0])
        for label in preferred + alternative:
            for suffix in ("", ":in", ":innen"):
                assert forms.setdefault(label.lower() + suffix, target) == target, (
                    f"Rollenbezeichnung {label!r} steht für zwei Begriffe"
                )
    return forms


@pytest.fixture(scope="module")
def index_rows(sheets_dir) -> dict[str, dict[str, list[tuple]]]:
    """Index -> lowercased name -> its rows.

    Name, identifier and composer are read by position, because the header
    cells of the index workbooks are damaged (data.md § Compensations).
    """
    indices = {}
    for index_name, _ in INDEX_OF_TYPE.values():
        workbook = load_workbook(sheets_dir / f"M3GIM-{index_name}.xlsx",
                                 read_only=True, data_only=True)
        by_name = defaultdict(list)
        for row in workbook.worksheets[0].iter_rows(min_row=2, values_only=True):
            if name := _cell(row, 1):
                by_name[name.lower()].append(row)
        workbook.close()
        assert by_name, f"{index_name} ohne Einträge"
        indices[index_name] = by_name
    return indices


# --- Role -------------------------------------------------------------------

def test_role_concept_agrees_with_the_recorded_role(statements, role_forms):
    """A displayed role is the vocabulary concept of the recorded word.

    A word the vocabulary does not know stays visible as the recorded word.
    """
    checked = 0
    wrong = []
    for key, cells, node in statements:
        role = node.get("role")
        if role is None:
            continue
        checked += 1
        recorded = cells["rolle"].lower()
        concept = role_forms.get(recorded)
        expected = (
            {"@id": concept[0], "skos:prefLabel": concept[1]} if concept else recorded
        )
        if role != expected:
            wrong.append((key, cells["rolle"], role))
    assert checked, "Keine Aussage mit Rolle"
    assert not wrong, f"{len(wrong)} Rollen weichen von der Quelle ab: {wrong[:5]}"


def _place_words(sheets_dir: Path) -> set[str]:
    """The role words the value list offers for a place."""
    path = sheets_dir / "verknuepfungen" / "Typ-Rolle.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return next(
            {word.strip().lower() for word in row[1:] if word.strip()}
            for row in csv.reader(handle) if row[0].strip().lower() == "ort"
        )


def test_recorded_role_is_displayed(statements, role_forms, sheets_dir):
    """A recorded role reaches at least one node of its source row.

    A place row whose word names an event ("Aufführung") is outside the value
    list. It shows no role and keeps the word as its recorded cell. Works dated
    by a performance and undivided cells show no role either.
    """
    place_words = _place_words(sheets_dir)
    displayed = defaultdict(set)
    expected = {}
    for key, cells, node in statements:
        role = node.get("role")
        displayed[key].add(role.get("@id") if isinstance(role, dict) else role)
        concept = role_forms.get(cells["rolle"].lower())
        types = _link_types(cells["typ"])
        if concept is None or f"{M3}detailField" in node:
            continue
        if types == ("ort",) and cells["rolle"].lower() not in place_words:
            continue
        if set(types) == {"ort", "datum"} or (
                len(types) == 1 and types[0] in SINGLE_ROLE_TYPES):
            expected[key] = concept[0]
    assert expected, "Keine Quellzeile mit bekannter Rolle"
    lost = [(key, concept) for key, concept in expected.items()
            if concept not in displayed[key]]
    assert not lost, f"{len(lost)} erfasste Rollen werden nicht gezeigt: {lost[:5]}"


def test_role_of_an_object_date_is_the_creation(graph, role_forms):
    """The object table has no role column; its dates date the document."""
    creation = role_forms["erstelldatum"][0]
    roles = [
        node["role"] for node in graph
        if (_source_key(node) or ("",))[0] == "Objekte" and "role" in node
    ]
    assert all(role["@id"] == creation for role in roles), roles


# --- Name -------------------------------------------------------------------

def _expected_name(cells: dict, field: str) -> str | None:
    """The displayed name a source cell supports, or None if it is no name.

    A composite cell is divided at a comma: "Ort, Datum", "Datum, Werk" and
    "Partie, Person" (data.md § Composite link types).
    """
    cell = cells["name"]
    types = _link_types(cells["typ"])
    if len(types) == 1:
        return cell
    first, comma, rest = cell.partition(",")
    if not comma:
        return None
    if field in ("place", "stage role"):
        return first.strip()
    return rest.strip()


def test_displayed_name_is_the_recorded_name(statements):
    """Persons, institutions, places, works and stage parts keep their name."""
    fields = {
        f"{M3}atPlace": "place", "rico:Place": "place",
        f"{M3}hasPerformer": "person", f"{M3}performanceOf": "work",
    }
    checked = Counter()
    wrong = []
    for key, cells, node in statements:
        shown = [(fields.get(node.get("@type"), "entity"), node["name"])] if "name" in node else []
        shown += [(fields[part], node[part]["name"]) for part in NESTED_PARTS if part in node]
        if node.get("@type") == f"{M3}StageRole":
            shown.append(("stage role", node["rico:name"]))
        for field, name in shown:
            checked[field] += 1
            if name != _expected_name(cells, field):
                wrong.append((key, cells["name"], name))
    assert set(checked) == {"entity", "place", "person", "work", "stage role"}, checked
    assert not wrong, f"{len(wrong)} Namen weichen von der Quelle ab: {wrong[:5]}"


# --- Composer ---------------------------------------------------------------

def test_composer_agrees_with_the_work_index(graph, index_rows):
    """A work shows the composer of its index row, and only that one.

    Where several index rows share the title, a composer may stand only if all
    of them name the same one; otherwise the work stays open (E-152).
    """
    shown = 0
    wrong = []
    for node in _walk(graph):
        if node.get("@type") != f"{M3}MusicalWork":
            continue
        rows = index_rows["Werkindex"].get(node["name"].lower(), [])
        composers = {composer for row in rows if (composer := _cell(row, 3))}
        actual = node.get("composer")
        shown += actual is not None
        # Works inside a performance statement carry their title only.
        must_show = len(rows) == 1 and composers and f"{M3}recordedValue" in node
        if (actual is not None and composers != {actual}) or (must_show and actual is None):
            wrong.append((node["name"], actual, sorted(composers)))
    assert shown, "Kein Werk mit Komponist"
    assert not wrong, f"{len(wrong)} Komponisten weichen vom Werkindex ab: {wrong[:5]}"


# --- Authority reference and coordinates ------------------------------------

def test_authority_reference_belongs_to_the_displayed_name(
        graph, index_rows, reconciliation_path):
    """The Wikidata identifier is the one recorded or approved for the name."""
    approved = defaultdict(set)
    for match in json.loads(reconciliation_path.read_text(encoding="utf-8"))["matched"]:
        if match.get("manual_review") == "approved":
            approved[match["type"], match["name"].strip().lower()].add(match["qid"])

    checked = 0
    wrong = []
    for node in _walk(graph):
        reference = node.get(f"{M3}authorityReference")
        if not reference:
            continue
        checked += 1
        # The place inside a dated or mobility statement carries no type.
        index_name, match_type = INDEX_OF_TYPE[node.get("@type", "rico:Place")]
        name = node["name"].lower()
        admitted = approved[match_type, name] | {
            _cell(row, 2) for row in index_rows[index_name].get(name, [])}
        if reference["@id"].removeprefix("wd:") not in admitted:
            wrong.append((node["name"], reference["@id"], sorted(admitted)))
    assert checked, "Keine Normdatenreferenz im Datensatz"
    assert not wrong, f"{len(wrong)} fremde Normdatenreferenzen: {wrong[:5]}"


def test_coordinates_agree_with_the_authority_file(graph, enrichment):
    """Every map position is the cached position of the place's own identifier."""
    assert enrichment, "Wikidata-Cache fehlt"
    entities = enrichment["entities"]
    checked = 0
    wrong = []
    for node in _walk(graph):
        qid = node.get(f"{M3}authorityReference", {}).get("@id", "").removeprefix("wd:")
        cached = entities.get(qid, {}).get("properties", {}).get("coordinates")
        expected = (cached["lat"], cached["lon"]) if cached else (None, None)
        actual = (node.get("geo:lat"), node.get("geo:long"))
        checked += actual != (None, None)
        if actual != expected:
            wrong.append((node.get("name"), qid, actual, expected))
    assert checked, "Kein Ort mit Koordinaten"
    assert not wrong, f"{len(wrong)} Orte mit abweichender Lage: {wrong[:5]}"
