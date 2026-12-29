"""Ein neuer Lauf der Pipeline ergibt den ausgelieferten Datensatz.

Zwei Aussagen. Der ausgelieferte Datensatz entspricht den heutigen Quellen und
dem heutigen Code; ohne diesen Vergleich gingen eine Handänderung an der Datei
und eine Änderung an Pipeline oder Quellen ohne neuen Lauf unbemerkt online
(Prüfung 2026-12-29, Q1). Und zwei Läufe ergeben dasselbe.

Der Vergleich gehört zu den Invarianten und trägt deshalb keinen Marker. Nur
der zweite Lauf ist `slow`. `scripts/check-before-push.py` führt beide aus.

Der Unterprozess bekommt ein eigenes, leeres Ausgabeverzeichnis gesetzt, statt
die Umgebung des Testlaufs zu erben. Sonst schrieb `transform.py` bei gesetztem
`M3GIM_OUTPUT_DIR` ins Ausweichverzeichnis, während der Test die unberührte
Produktionsdatei zweimal mit sich selbst verglich und ohne echte Prüfung grün
meldete. Die Produktionsdatei wird gar nicht angefasst.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parent.parent
SHIPPED = REPO_ROOT / "docs" / "data" / "m3gim.jsonld"

# The isolated output directory must contain both authority artefacts because
# transform.py rejects an incomplete standard run before producing JSON-LD.
NORMDATA_FILES = ("wikidata-reconciliation.json", "wikidata-enrichment.json")

# The only value that belongs to the run and not to the data.
RUN_DATE = "m3gim-ontology:exportDate"

# A run on redirected sources says nothing about the published file.
REDIRECTED = sorted(
    name for name in ("M3GIM_SHEETS_DIR", "M3GIM_OUTPUT_DIR", "M3GIM_JSONLD_PATH",
                      "M3GIM_VOCAB_PATH")
    if os.environ.get(name)
)


def _drop_run_date(data: dict) -> str | None:
    return next((node.pop(RUN_DATE) for node in data["@graph"] if RUN_DATE in node), None)


def _source_output_dir() -> Path:
    return Path(os.environ.get("M3GIM_OUTPUT_DIR", REPO_ROOT / "data" / "output"))


def _run_transform(out_dir: Path) -> dict:
    """Ein Lauf in ein eigenes Verzeichnis, ohne das Datum des Laufs."""
    out_dir.mkdir()
    for name in NORMDATA_FILES:
        src = _source_output_dir() / name
        assert src.is_file(), f"Pflichtartefakt für den vollständigen Lauf fehlt: {src}"
        shutil.copy2(src, out_dir / name)
    proc = subprocess.run(
        [sys.executable, "-B", "scripts/transform.py"],
        cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "M3GIM_OUTPUT_DIR": str(out_dir), "PYTHONIOENCODING": "utf-8"},
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    target = out_dir / "m3gim.jsonld"
    assert target.exists(), f"transform.py hat nicht nach $M3GIM_OUTPUT_DIR ({out_dir}) geschrieben"
    data = json.loads(target.read_text(encoding="utf-8"))
    assert _drop_run_date(data), f"{RUN_DATE} fehlt im Lauf"
    return data


@pytest.fixture(scope="module")
def fresh_run(tmp_path_factory) -> dict:
    return _run_transform(tmp_path_factory.mktemp("transform") / "output")


@pytest.mark.skipif(bool(REDIRECTED), reason=f"Umgeleiteter Lauf: {REDIRECTED}")
def test_shipped_data_equals_a_fresh_run(fresh_run):
    shipped = json.loads(SHIPPED.read_text(encoding="utf-8"))
    _drop_run_date(shipped)
    differing = [
        (new.get("@id"), old.get("@id"))
        for new, old in zip(fresh_run["@graph"], shipped["@graph"], strict=False)
        if new != old
    ]
    # A plain truth value keeps pytest from printing a diff of the whole graph.
    same = fresh_run == shipped
    assert same, (
        f"docs/data/m3gim.jsonld entspricht nicht dem heutigen Lauf: "
        f"{len(shipped['@graph'])} Knoten ausgeliefert, {len(fresh_run['@graph'])} neu, "
        f"erste Abweichungen (neu, ausgeliefert) {differing[:5]}. "
        "scripts/transform.py und scripts/build-views.py ausführen oder die "
        "Handänderung zurücknehmen."
    )


@pytest.mark.slow
def test_transform_deterministic(fresh_run, tmp_path):
    same = _run_transform(tmp_path / "output") == fresh_run
    assert same, "transform.py nicht deterministisch"
