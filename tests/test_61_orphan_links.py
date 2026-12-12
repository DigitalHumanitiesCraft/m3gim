"""Datenspiegel: Quellzeilen, die den Datensatz nicht erreichen.

Jede Verknuepfungszeile adressiert ueber (archivsignatur + " " + folio)
ein Objekt. Trifft sie keines, faellt ihr Inhalt still aus dem Datensatz —
so gingen die Tagesbesetzungen der Bayreuther Programmhefte verloren, weil
die Objekttabelle deren Folios nicht fuehrt.

Die Gegenseite steht im zweiten Test: eine Objektzeile ohne Signatur kann
kein Objekt-Identifier bilden und wird von der Pipeline verworfen, obwohl
sie Inhalt traegt.

Der dritte Test nimmt die Blickrichtung des Frontends: seit E-165 ist die
Verknuepfung die Dokumentbasis, ein Objekt ohne jede Verknuepfung erscheint
in keiner Ansicht. Ein als abgeschlossen oder begonnen gefuehrtes Objekt
ohne Verknuepfung faellt damit aus der Anwendung heraus, obwohl sein
Bearbeitungsstand das Gegenteil behauptet.

Dieser Test ist absichtlich ROT, solange die Quelle Waisen traegt
(Marker data_quality, siehe pytest.ini). Seine Fehlermeldung ist die
Waisenliste, gruppiert nach Signatur, direkt als Arbeitsauftrag ans
Erschliessungsteam lesbar. Er traegt keine hartkodierten Erwartungen und
wird mit einer vollstaendigen Objekttabelle von selbst gruen.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parent.parent
REPORT_SCRIPT = REPO_ROOT / "scripts" / "report-cataloguing.py"
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from _common import link_record_key, parent_folio, resolve_record_key


def _report_module():
    """Der Erschliessungsreport als Modul; sein Dateiname traegt Bindestriche."""
    if "report_cataloguing" in sys.modules:
        return sys.modules["report_cataloguing"]
    spec = importlib.util.spec_from_file_location(
        "report_cataloguing", REPORT_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["report_cataloguing"] = module
    spec.loader.exec_module(module)
    return module


def _norm(value) -> str:
    if value is None:
        return ""
    s = str(value).strip()
    return "" if s.lower() in ("", "nan", "none") else s


@pytest.mark.data_quality
def test_every_verknuepfung_hits_a_record(xlsx_verknuepfungen, graph):
    known = {
        node["rico:identifier"] for node in graph
        if node.get("@type") in ("rico:Record", "rico:RecordSet")
    }
    assert len(known) > 500
    missing = {}
    checked = 0
    for _, row in xlsx_verknuepfungen.iterrows():
        if not any(_norm(row.get(field)) for field in ("name", "rolle", "datum", "anmerkung")):
            continue
        checked += 1
        signature = _norm(row["archivsignatur"])
        folio = _norm(row.get("folio"))
        if resolve_record_key(link_record_key(signature, folio), known):
            continue
        group = row["_xlsx_sheet"], signature, folio
        missing.setdefault(group, []).append(int(row["_xlsx_row"]))

    assert checked > 1000
    if missing:
        total = sum(map(len, missing.values()))
        lines = [f"{total} Verknüpfungen ohne eindeutiges Objekt. Elternfolien dienen nur zur Orientierung."]
        for (sheet, signature, folio), rows in missing.items():
            parent = parent_folio(folio)
            context = f", Elternfolio {parent}" if parent and link_record_key(signature, parent) in known else ""
            consecutive = len(rows) > 1 and rows[-1] - rows[0] + 1 == len(rows)
            span = f"{rows[0]}–{rows[-1]}" if consecutive else ", ".join(map(str, rows))
            lines.append(f"{sheet}, Z. {span} ({len(rows)}): {signature} {folio}{context}")
        pytest.fail("\n".join(lines))


@pytest.mark.data_quality
def test_every_objektzeile_carries_a_signature(xlsx_objekte):
    """Objektzeilen mit Inhalt, aber ohne archivsignatur.

    Der Objekt-Identifier ist signatur + " " + folio. Fehlt die Signatur,
    überspringt die Pipeline die Zeile. Bekannter Fall Zeile 725,
    Folio 11_62. Die fehlende Signatur muss das Team bestimmen.
    """
    df = xlsx_objekte
    folio_col = next(
        (c for c in df.columns
         if isinstance(c, str) and c.strip().lower() in ("folio nr", "folio")),
        None,
    )
    assert folio_col is not None, "Folio-Spalte nicht gefunden"
    assert len(df) > 500, "Objekttabelle unplausibel klein, Lauf pruefen"

    offenders = []
    for idx, row in df.iterrows():
        if _norm(row.get("archivsignatur")):
            continue
        content = {
            str(col): _norm(value)
            for col, value in row.items()
            if not str(col).startswith("_") and _norm(value)
        }
        content.pop("archivsignatur", None)
        if content:
            offenders.append((idx + 2, content))

    if offenders:
        lines = ["Objektzeilen ohne archivsignatur (Zeile: getragener Inhalt):"]
        for line_no, content in offenders:
            felder = ", ".join(f"{k}={v}" for k, v in sorted(content.items()))
            lines.append(f"  Zeile {line_no}  ->  {felder}")
        lines.append(
            "Signatur anhand des Originals prüfen, siehe "
            "data/reports/source-errors-handover-*.md"
        )
        pytest.fail("\n".join(lines))


@pytest.mark.data_quality
def test_worked_on_records_carry_a_verknuepfung(graph):
    """Objekte mit Bearbeitungsstand abgeschlossen oder begonnen, aber ohne
    jede Verknuepfung.

    Sie liegen ausserhalb der Dokumentbasis (E-165) und sind deshalb in
    keiner Ansicht zu sehen, waehrend die Erfassung sie als bearbeitet
    fuehrt. Entweder fehlen die Verknuepfungen oder der Bearbeitungsstand
    ist zu korrigieren.

    Die Regel steht in ``scripts/report-cataloguing.py``, weil derselbe Befund
    dort als Abschnitt des Erschliessungsreports ausgegeben wird; eine zweite
    Kopie hier wuerde gegen ihn driften.
    """
    offenders = [
        f"{f['signatur']} ({f['stand']})"
        for f in _report_module().worked_on_without_link(graph)
    ]

    if offenders:
        lines = [
            "Objekte als bearbeitet gefuehrt, aber ohne jede Verknuepfung "
            f"({len(offenders)}); sie erscheinen in keiner Ansicht:"
        ]
        lines.extend(f"  {o}" for o in offenders)
        lines.append(
            "Fix: Verknuepfungen nachtragen oder den Bearbeitungsstand "
            "zurueckstellen. Dieselbe Liste steht im Erschliessungsreport "
            "unter 'Bearbeitet, aber ohne Verknuepfung'."
        )
        pytest.fail("\n".join(lines))
