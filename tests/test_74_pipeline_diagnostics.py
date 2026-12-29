"""Guards for losses the pipeline used to pass over in silence.

Index identifiers given to several names, approved Wikidata matches without a
target, reasons behind a processing status, authority values without a label
and tools that reported success without having checked anything (review of
2026-12-29, findings C2 to C7 and C10).
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import pytest

REPO_ROOT = Path(__file__).parent.parent
SCRIPTS = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import transform  # noqa: E402
import validate  # noqa: E402
from _common import extract_bearbeitungsnotiz, strip_zero_date_padding  # noqa: E402


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def staging_run(tmp_path_factory) -> dict:
    """One transform run on the real sources into a temporary directory."""
    out = tmp_path_factory.mktemp("transform")
    for name in ("wikidata-reconciliation.json", "wikidata-enrichment.json"):
        shutil.copy(REPO_ROOT / "data" / "output" / name, out / name)
    proc = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "transform.py")],
        capture_output=True, text=True, encoding="utf-8", cwd=str(REPO_ROOT),
        env={**os.environ, "M3GIM_OUTPUT_DIR": str(out)},
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    return {
        "stdout": proc.stdout,
        "jsonld": json.loads((out / "m3gim.jsonld").read_text(encoding="utf-8")),
        "matches": json.loads(
            (out / "wikidata-reconciliation.json").read_text(encoding="utf-8"))["matched"],
    }


# --- C2: an identifier given to different names establishes no identity ------

def test_shared_identifier_keeps_differently_named_rows_apart():
    index = pd.DataFrame([
        {"m3gim_id": "P1", "name": "Krauss, Clemens", "anmerkung": "Dirigent"},
        {"m3gim_id": "P1", "name": "Zadek, Hilde", "anmerkung": "Sängerin"},
        {"m3gim_id": "P2", "name": "Adam, Theo", "anmerkung": "Sänger"},
        {"m3gim_id": "P2", "name": "Adam, Theo", "lebensdaten": "1926"},
    ])
    lookup = transform.build_index_lookup(index)

    assert lookup["krauss, clemens"]["anmerkung"] == "Dirigent"
    assert lookup["zadek, hilde"]["anmerkung"] == "Sängerin"
    # One name under one identifier stays one identity.
    assert lookup["adam, theo"]["anmerkung"] == "Sänger"
    assert lookup["adam, theo"]["lebensdaten"] == "1926"


def test_run_names_every_row_of_a_shared_identifier(staging_run):
    line = next((row for row in staging_run["stdout"].splitlines()
                 if "WARNUNG" in row and "P295" in row), "")
    for name, row in (("Cesare, curzi", 46), ("Mendelssohn Bartholdy, Felix", 229),
                      ("Schubert, Franz", 325)):
        assert f"'{name}' (Zeile {row})" in line


# --- C3: approved matches that reach no entity -------------------------------

def test_approvals_for_ambiguous_names_are_listed_and_not_counted(staging_run):
    stdout = staging_run["stdout"]
    approved = [m for m in staging_run["matches"] if m.get("manual_review") == "approved"]
    persons = transform.build_index_lookup(transform.load_index("Personenindex"))
    works = transform.build_index_lookup(transform.load_index("Werkindex"))
    blocked = [m for m in approved
               if {"person": persons, "work": works}.get(m["type"], {})
               .get(m["name"].strip().lower(), {}).get("ambiguous")]
    assert blocked, "Kein mehrdeutiger freigegebener Name mehr, Test anpassen"

    for match in blocked:
        assert f"'{match['name']}' ({match['qid']})" in stdout
    applied = next(
        node["m3gim-ontology:approvedManualMatches"] for node in staging_run["jsonld"]["@graph"]
        if node["@id"] == transform.DATASET_ID)
    assert applied <= len(approved) - len(blocked)
    assert f"{applied} von {len(approved)} freigegebenen" in stdout


# --- C4: the reason behind the processing status -----------------------------

@pytest.mark.parametrize(("cell", "note"), (
    ("Zurückgestellt, keine Erwähnung Malaniuks", "keine Erwähnung Malaniuks"),
    ("zurückgestellt, weil keine Erwähnung I.M.", "weil keine Erwähnung I.M."),
    ("Zurückgestellt, Duplikat", "Duplikat"),
    ("Zurückgestellt aus Zeitmangel", "aus Zeitmangel"),
    ("Zurückgestellt aus Zeitmangel (IM erwähnt)", "aus Zeitmangel (IM erwähnt)"),
    ("begonnen (nur Ira Malaniuk)", "nur Ira Malaniuk"),
    ("fast fertig (Rest offen)", "Rest offen"),
    ("Vollständig", None),
    ("fast fertig", None),
    (None, None),
))
def test_processing_reason_keeps_its_wording(cell, note):
    assert extract_bearbeitungsnotiz(cell) == note


# --- C5: authority values ----------------------------------------------------

def test_no_label_property_shows_a_bare_identifier():
    failed = {"composer": {"qid": "Q254", "label": "Q254"},
              "deathPlace": {"qid": "Q256364", "label": "Q256364"}}
    entry: dict = {}
    transform._inject_enrichment(entry, failed, "Q1", {"Q254": "Wolfgang Amadeus Mozart"})

    assert entry["m3gim-ontology:wdComposer"] == "Wolfgang Amadeus Mozart"
    assert "schema:deathPlace" not in entry, "Ohne Etikett bleibt der Wert weg"
    (source,) = entry["m3gim-ontology:propertySource"]
    assert source["m3gim-ontology:sourceValue"] == "Q254", "Der Cache-Wert bleibt belegt"


def test_dataset_carries_no_bare_identifier_as_composer(staging_run):
    values = Counter()

    def walk(node):
        if isinstance(node, dict):
            if composer := node.get("m3gim-ontology:wdComposer"):
                values[composer] += 1
            for child in node.values():
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(staging_run["jsonld"]["@graph"])
    assert values
    assert not [value for value in values if value[1:].isdigit()]


def test_a_year_before_christ_keeps_its_sign_and_loses_the_padding():
    assert strip_zero_date_padding("-0496-00-00") == "-0496"
    assert strip_zero_date_padding("1841-00-00") == "1841"


# --- C6: validation accepts what the pipeline processes ----------------------

@pytest.mark.parametrize("typ", (
    "Datum, Werk", "datum_werk", "Rolle, Person", "rolle, Vorname Nachname Sänger*in",
    "einnahmen_währung", "ort_datum", "dokument", "Aktivität",
))
def test_processed_link_types_are_no_errors(typ):
    issues = validate.validate_verknuepfungen(
        pd.DataFrame([{"archivsignatur": None, "typ": typ, "name": "x"}]), set(), {})
    assert not [issue for issue in issues if issue.code == "E004"]


@pytest.mark.parametrize("typ", ("spatiotemporal", "performance", "person, ort", "währung", "xyz"))
def test_unprocessed_link_types_remain_errors(typ):
    issues = validate.validate_verknuepfungen(
        pd.DataFrame([{"archivsignatur": None, "typ": typ, "name": "x"}]), set(), {})
    assert [issue for issue in issues if issue.code == "E004"]


def test_every_mapped_document_type_validates():
    rejected = [typ for typ in transform.DOKUMENTTYP_TO_DFT
                if not validate.validate_vocab(typ, "dokumenttyp")]
    assert not rejected


def test_a_written_range_the_pipeline_converts_is_no_date_error():
    frame = pd.DataFrame([{"typ": "datum", "name": "1944-05 bis 1944-09"},
                          {"typ": "datum", "name": "1944-05 bis 1944-19"}])
    issues = [i for i in validate.validate_verknuepfungen_source(frame) if i.code == "E010"]
    assert [issue.value for issue in issues] == ["1944-05 bis 1944-19"]


def test_report_lists_each_error_once():
    issue = validate.ValidationIssue("ERROR", "E001", "Objekte", 7, "archivsignatur", "x", "doppelt")
    assert validate.generate_report([issue], {}).count("Zeile 7:") == 1


# --- C7: tools that reported success without a check -------------------------

def test_audit_checks_the_dates_of_the_name_cell(capsys):
    audit = _load_script("audit-data")
    frame = pd.DataFrame([{"typ": "datum", "name": "1959-31-08", "_xlsx_sheet": "Box 1",
                           "_xlsx_row": 1928}])
    assert audit.audit_handreichung_compliance(frame) == 1
    assert "1959-31-08" in capsys.readouterr().out


def test_link_proposals_read_the_csv_sources(tmp_path, monkeypatch):
    (tmp_path / "verknuepfungen").mkdir()
    (tmp_path / "M3GIM-Objekte.csv").write_text(
        "box_nr,archivsignatur,folio nr,titel\n1,UAKUG/NIM_001,1_1,Brief\n"
        "1,UAKUG/NIM_002,,Programm\n1,,,\n", encoding="utf-8")
    (tmp_path / "verknuepfungen" / "Box_1.csv").write_text(
        " ,Folio,typ,name\nUAKUG/NIM_001,1_1,ort,Wien\n", encoding="utf-8")
    tool = _load_script("propose-links")
    monkeypatch.setattr(tool, "SHEETS", tmp_path)

    records = tool.load_records().to_dict("records")
    assert [(r["archivsignatur"], r["folio"]) for r in records] == [
        ("UAKUG/NIM_001", "1_1"), ("UAKUG/NIM_002", "")]
    assert tool.linked_objects() == {"UAKUG/NIM_001 1_1"}


def test_an_overridden_input_file_is_not_published(tmp_path):
    """Runs on a copy, because a regression would overwrite docs/data."""
    for folder in ("scripts", "data/output", "docs/data"):
        (tmp_path / folder).mkdir(parents=True)
    for name in ("build-views.py", "_common.py"):
        shutil.copy(SCRIPTS / name, tmp_path / "scripts" / name)
    published = tmp_path / "docs" / "data" / "m3gim.jsonld"
    published.write_text("published", encoding="utf-8")
    (tmp_path / "data" / "output" / "m3gim.jsonld").write_text("pipeline", encoding="utf-8")
    other = tmp_path / "other.jsonld"
    other.write_text("other", encoding="utf-8")

    def run(**override: str) -> None:
        env = {k: v for k, v in os.environ.items() if not k.startswith("M3GIM_")}
        subprocess.run([sys.executable, "-B", str(tmp_path / "scripts" / "build-views.py")],
                       check=True, capture_output=True,
                       env={**env, "PYTHONIOENCODING": "utf-8", **override})

    run(M3GIM_JSONLD_PATH=str(other))
    assert published.read_text(encoding="utf-8") == "published"
    run()
    assert published.read_text(encoding="utf-8") == "pipeline"


def test_scout_shows_the_authority_reference_of_a_place():
    place = {"name": "Wien", "m3gim-ontology:authorityReference": {"@id": "wd:Q1741"}}
    graph = [{"@id": "a", "@type": "rico:Record", "rico:hasOrHadLocation": {"name": "Wien"}},
             {"@id": "b", "@type": "rico:Record", "rico:hasOrHadLocation": place}]
    locations = _load_script("scout-coverage").build_locations(graph)
    assert locations["Wien"]["wikidata"] == "wd:Q1741"


# --- C10 ---------------------------------------------------------------------

def test_orphan_links_are_counted_as_source_rows(staging_run, xlsx_objekte, xlsx_verknuepfungen):
    keys = validate.published_record_keys(xlsx_objekte)
    orphans = [i for i in validate.validate_verknuepfungen(xlsx_verknuepfungen, keys, {})
               if i.code == "E005"]
    type_only = xlsx_verknuepfungen[["name", "rolle", "anmerkung"]].isna().all(axis=1)
    skipped = {(r["_xlsx_sheet"], r["_xlsx_row"])
               for _, r in xlsx_verknuepfungen[type_only].iterrows()}
    expected = len({(i.sheet, i.row) for i in orphans} - skipped)
    assert f"Verknuepfung ohne Objekt: {expected} " in staging_run["stdout"]


@pytest.mark.parametrize("script", ("explore.py", "validate.py"))
def test_script_text_is_not_double_encoded(script):
    text = (SCRIPTS / script).read_text(encoding="utf-8")
    assert not [mark for mark in ("Ã", "Â", "â€", "â†") if mark in text]
