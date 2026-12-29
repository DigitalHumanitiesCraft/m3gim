"""The place-role figure counts what the link tables record.

Totals are derived from the source tables, so a correction by the cataloguing
team changes both sides. Literal values remain only for one named document.
"""

import re
import runpy
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from _common import link_record_key, resolve_record_key

# Recorded word per column of the figure, in its order. A performance counts
# only where the row also records a date.
ROLE_WORDS = (
    {"erwähnt"}, {"vertragsort"}, {"auffuehrungsort", "aufführungsort"},
    {"aufführung", "auftritt"},
)
PERFORMANCE = 3


def _recorded_places(links, records) -> list[tuple]:
    """(record id, place, column, sheet, row) per place row with such a word."""
    by_identifier = {r["rico:identifier"]: r["@id"] for r in records}
    found = []
    for _, row in links.fillna("").iterrows():
        types = {part.strip().lower() for part in re.split("[,_]", row["typ"])}
        word = row["rolle"].strip().lower()
        column = next((i for i, words in enumerate(ROLE_WORDS) if word in words), None)
        dated = types == {"ort", "datum"}
        if column is None or not (dated or types == {"ort"}):
            continue
        if column == PERFORMANCE and not dated:
            continue
        key = resolve_record_key(
            link_record_key(row["archivsignatur"], row["folio"]), by_identifier.keys())
        if key:
            place = row["name"].partition(",")[0].strip().lower()
            found.append((by_identifier[key], place, column,
                          row["_xlsx_sheet"], row["_xlsx_row"]))
    return found


def _count(places: list[tuple], documents: bool = True) -> list[int]:
    return [len({p[0] if documents else p[3:] for p in places if p[2] == column})
            for column in range(len(ROLE_WORDS))]


def test_place_role_frequencies(xlsx_verknuepfungen, xlsx_objekte, records):
    plot = runpy.run_path(str(REPO_ROOT / "scripts" / "plot-place-roles.py"))
    docs, rows, sources = plot["project"]()
    counts = plot["counts"]
    recorded = _recorded_places(xlsx_verknuepfungen, records)
    assert all(_count(recorded)), "Eine Spalte der Abbildung hat keine Quellzeile"

    assert counts(rows, documents=False) == _count(recorded, documents=False)
    assert counts(rows) == _count(recorded)
    for city in ("Bayreuth", "Zürich"):
        assert counts([r for r in rows if r[1] == city]) == _count(
            [p for p in recorded if p[1] == city.lower()]), city

    # The object table dates the documents; its row is kept on the record.
    dates = xlsx_objekte["entstehungsdatum"].fillna("")
    early_fifties = {
        record["@id"] for record in records
        if (source := record.get("m3gim-ontology:xlsxSource"))
        and re.match("195[0-4](?!.*/)", dates[source["m3gim-ontology:xlsxRow"] - 2].strip())
    }
    assert counts([r for r in rows if plot["period"](docs[r[0]]) == "1950–54"]) == _count(
        [p for p in recorded if p[0] in early_fifties])

    assert not any(r[3] for r in rows if r[2] == "performancePlace")
    # Two dated statements in one review must not turn into two documents.
    review = [r for r in rows if r[4] == "Box 1" and r[5] in (515, 516)]
    assert counts(review)[3] == 1 and counts(review, documents=False)[3] == 2
    assert {docs[r[0]] for r in review} == {"Zeitraum"}
    assert sources["Box 1"][3569 - 2]["anmerkung"] == "Anfrage zu Konzertauftritt"
