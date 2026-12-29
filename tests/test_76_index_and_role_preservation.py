"""Guards for statements the pipeline used to drop or reinterpret.

Index information of works and performers in composite rows, the wording of
place rows without a typed role, amounts that are no single number, object rows holding
only a status, cells whose text pandas would read as missing, and three
serialisation traps that change the meaning of the triples (data audit of
2026-12-29).
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from rdflib import RDFS, Graph, Namespace, URIRef

REPO_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import transform
from _common import OUTPUT_DIR, has_record_content

LINKS = REPO_ROOT / "data" / "google-spreadsheet" / "verknuepfungen"


@pytest.fixture(scope="module")
def jsonld_data() -> dict:
    return json.loads((OUTPUT_DIR / "m3gim.jsonld").read_text(encoding="utf-8"))


def _index_entry(**values) -> dict:
    return {"_field_sources": {}, "_index_source": "urn:index", **values}


def _graph_nodes(typ: str, name: str, rolle: str = "", indices: dict | None = None):
    df = pd.DataFrame([{
        "archivsignatur": "UAKUG/NIM_999", "folio": "1", "typ": typ,
        "name": name, "rolle": rolle, "anmerkung": None,
    }])
    relations = transform.process_verknuepfungen(df, indices or {})
    return next(iter(relations.values()))


def test_every_date_work_row_with_an_index_match_names_its_composer(jsonld_data):
    """The expected number comes from the raw tables, not from the pipeline."""
    index = pd.read_excel(LINKS.parent / "M3GIM-Werkindex.xlsx", header=None, dtype=str)
    named = index[index[1].notna()]
    titles = Counter(named[1].str.strip().str.lower())
    composers = {
        title.strip().lower(): composer.strip()
        for title, composer in zip(named[1], named[3], strict=True) if pd.notna(composer)
    }
    checked = 0
    for node in jsonld_data["@graph"]:
        work = node.get("m3gim-ontology:performanceOf")
        if not work:
            continue
        title = work["name"].strip().lower()
        if titles[title] == 1 and title in composers:
            assert work.get("composer") == composers[title], node["@id"]
            checked += 1
    assert checked, "no indexed work in a date and work row"


def test_ambiguous_index_name_gives_a_composite_row_nothing():
    indices = {"werk": {"requiem": {"ambiguous": True, "komponist": "Verdi, Giuseppe"}}}
    relation = _graph_nodes("datum, werk", "1955-01-01, Requiem", indices=indices)[0]
    assert "_work_index" not in relation
    assert "work_wikidata_id" not in relation


def test_index_match_without_reference_reaches_the_composite_row():
    entry = _index_entry(anmerkung="Sänger")
    relation = _graph_nodes(
        "rolle, person", "Siegfried, Test Person",
        indices={"person": {"test person": entry}})[0]
    assert relation["_performer_index"] is entry


def test_plain_place_rows_keep_the_wording_of_the_performance_role(jsonld_data):
    expected = set()
    for path in LINKS.glob("Box_*.csv"):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for number, row in enumerate(csv.reader(handle), 1):
                if (len(row) > 5 and row[3].strip().lower() == "ort"
                        and row[5].strip().lower() == "aufführung"):
                    expected.add((path.stem.replace("_", " "), number))
    assert expected
    found = set()
    for node in jsonld_data["@graph"]:
        places = node.get("rico:hasOrHadLocation") or []
        for place in places if isinstance(places, list) else [places]:
            source = place.get("m3gim-ontology:xlsxSource") or {}
            key = (source.get("m3gim-ontology:xlsxSheet"), source.get("m3gim-ontology:xlsxRow"))
            if key in expected:
                assert place["m3gim-ontology:recordedRole"] == "Aufführung", key
                found.add(key)
    # Rows without an object never reach the graph; the handover list names them.
    assert found


@pytest.mark.parametrize(("raw", "amount"), [
    ("12.345,67, DM", "12345.67"),
    ("1.234.567, Lire", "1234567"),
    ("631,50, Fr.", "631.5"),
    ("50000 Lire", "50000"),
    ("12.50 DM", None),
    ("500-600 DM", None),
])
def test_amounts_are_exact_or_absent(raw, amount):
    assert transform.parse_monetary_value(raw)[0] == amount


def test_place_name_may_start_with_a_postcode():
    context = SimpleNamespace(locations=[])
    for name in ("1010 Wien", "1953-08-12"):
        transform._rel_ort(context, {}, {"name": name}, name)
    assert [place["name"] for place in context.locations] == ["1010 Wien"]


def test_status_only_object_row_is_content_under_either_header_case():
    assert has_record_content(pd.Series({"Bearbeitungsstand": "begonnen"}))
    assert has_record_content(pd.Series({"bearbeitungsstand": "begonnen"}))


def test_cells_reading_none_or_na_stay_text(tmp_path):
    boxes = tmp_path / transform.VERKNUEPFUNGEN_CSV_DIR
    boxes.mkdir()
    (boxes / "Box_1.csv").write_text(
        "archivsignatur,Folio,datenpunkt_id,typ,name,rolle,anmerkung\n"
        "UAKUG/NIM_001,1,,person,None,erwähnt,NA\n", encoding="utf-8")
    frame = transform.load_verknuepfungen(boxes)
    assert frame.iloc[0]["name"] == "None"
    assert frame.iloc[0]["anmerkung"] == "NA"


def test_nothing_beside_the_graph_makes_it_a_named_graph(jsonld_data):
    assert set(jsonld_data) == {"@context", "@graph"}
    datasets = [n for n in jsonld_data["@graph"] if n.get("@type") == "schema:Dataset"]
    assert [node["@id"] for node in datasets] == [transform.DATASET_ID]


def test_properties_on_mentions_do_not_declare_them_annotations(jsonld_data):
    vocabulary = Graph().parse(transform.VOCAB_PATH, format="turtle")
    m3gim = Namespace(jsonld_data["@context"]["m3gim-ontology"])
    for name in ("recordedType", "recordedValue", "recordedRole"):
        assert (m3gim[name], RDFS.domain, None) not in vocabulary, name


def test_sourced_properties_expand_to_the_properties_they_name(jsonld_data):
    sample = [node for node in jsonld_data["@graph"] if "m3gim-ontology:propertySource"
              in json.dumps(node.get("m3gim-ontology:performanceOf", {}))][:5]
    assert sample
    triples = Graph().parse(data=json.dumps(
        {"@context": jsonld_data["@context"], "@graph": sample}), format="json-ld")
    m3gim = Namespace(jsonld_data["@context"]["m3gim-ontology"])
    named = set(triples.objects(None, m3gim.sourceProperty))
    assert m3gim.composer in named
    assert all(isinstance(value, URIRef) and value.startswith("http") for value in named)
