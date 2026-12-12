"""Regression anchors for document frequencies and place statements on the shipped cut."""

from pathlib import Path
import runpy


def test_place_role_frequencies():
    plot = runpy.run_path(str(Path(__file__).parents[1] / "scripts" / "plot-place-roles.py"))
    docs, rows, sources = plot["project"]()
    counts = plot["counts"]
    assert counts(rows, documents=False) == [127, 229, 46, 8]
    assert counts(rows) == [36, 19, 41, 7]
    assert counts([r for r in rows if r[1] == "Bayreuth"]) == [11, 5, 13, 4]
    assert counts([r for r in rows if r[1] == "Zürich"]) == [7, 6, 0, 0]
    assert counts([r for r in rows if plot["period"](docs[r[0]]) == "1950–54"]) == [15, 9, 22, 6]
    assert not any(r[3] for r in rows if r[2] == "performancePlace")
    # Two dated statements in one review must not turn into two documents.
    review = [r for r in rows if r[4] == "Box 1" and r[5] in (515, 516)]
    assert counts(review)[3] == 1 and counts(review, documents=False)[3] == 2
    assert {docs[r[0]] for r in review} == {"Zeitraum"}
    assert sources["Box 1"][3569 - 2]["anmerkung"] == "Anfrage zu Konzertauftritt"
