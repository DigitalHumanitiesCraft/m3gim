"""Vokabular-Coverage-Tests: sind alle belegten Werte aus XLSX im Output abgedeckt?

Fuer Rollen, Dokumenttypen und Waehrungen. Bei jeder Modell-Erweiterung
gibt diese Suite schnelles Feedback, wenn etwas im Pipeline-Mapping fehlt.

Testbasis: data/google-spreadsheet/ vs. data/output/m3gim.jsonld.
"""

from collections import Counter

from _helpers import ensure_list
from test_13_finanzen import ALLOWED_CURRENCIES

# ---------------------------------------------------------------------------
# Rollen-Normalisierung: jeder XLSX-Rolle-Wert hat ein eindeutiges Ziel
# ---------------------------------------------------------------------------

def _normalize_role_for_test(s: str) -> str:
    """Spiegelt scripts.transform.normalize_role() 1:1."""
    if s is None:
        return None
    v = str(s).strip().lower()
    if not v:
        return None
    for suffix in (":innen", ":in"):
        if v.endswith(suffix):
            v = v[: -len(suffix)]
            break
    return v



def _werteliste_roles():
    """Rollenwerte der Erfassungs-Werteliste Typ-Rolle.csv, normalisiert.

    Kontrakt der Zwei-Schichten-Suite (testing.md § Two layers):
    ein erfasster Wert ausserhalb der Werteliste ist ein Datenspiegel-
    Befund (test_62_value_list_contract.py), kein Vokabular-Loch. Die
    Invarianten hier pruefen nur Werte, die die Erfassung laut Werteliste
    ueberhaupt vergeben darf.
    """
    import csv
    from pathlib import Path
    path = (Path(__file__).parent.parent
            / "data/google-spreadsheet/verknuepfungen/Typ-Rolle.csv")
    vals = set()
    with open(path, encoding="utf-8") as f:
        for i, row in enumerate(csv.reader(f)):
            if i == 0:
                continue
            for cell in row[1:]:
                norm = _normalize_role_for_test(cell)
                if norm:
                    vals.add(norm)
    return vals


def test_xlsx_roles_have_stable_normalization(xlsx_verknuepfungen):
    """Nach Normalisierung darf es keine Kollision geben, die Information
    loescht. Sprich: wenn zwei verschiedene Rohrollen zum gleichen
    normalisierten Wert fuehren, ist das ok — aber jede Rohrolle selbst
    muss einen nicht-leeren, eindeutigen normalisierten Wert haben.
    """
    df = xlsx_verknuepfungen
    assert "rolle" in df.columns, (
        "Verknuepfungs-XLSX hat keine rolle-Spalte — Struktur-Regress."
    )
    mapping = {}
    for raw in df["rolle"].dropna().astype(str):
        norm = _normalize_role_for_test(raw)
        assert norm, f"Rohrolle {raw!r} normalisiert zu leerem String"
        mapping.setdefault(norm, set()).add(raw)
    # Info-Output: wie viele Roh-Rollen fallen auf je 1 normalisierte Rolle
    multi = {k: sorted(v) for k, v in mapping.items() if len(v) > 1}
    if multi:
        print(f"INFO: {len(multi)} normalisierte Rollen aus mehreren Rohformen:")
        for k, v in sorted(multi.items())[:10]:
            print(f"  {k}: {v}")


def _vocab_roles():
    """Das Rollenvokabular aus vocab/m3gim.ttl, normalisiert wie die Pipeline.

    Das Vokabular steht seit E-133 ueber der Pipeline in der Spec-Hierarchie
    und ist damit die Wahrheitsquelle. Zuvor stand hier eine handgepflegte
    Liste, die bei jeder Rollen-Ergaenzung von Hand nachzuziehen war und deren
    Vergessen erst spaet auffiel (Review 2026-07-18, Punkt 7). prefLabel und
    jedes deutsche altLabel zaehlen, weil ein zusammengefuehrter Begriff im
    Bestand weiter in seiner Ursprungsform steht.
    """
    import sys
    from pathlib import Path
    SCRIPTS = Path(__file__).parent.parent / "scripts"
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from _common import load_role_concepts

    vocab_path = Path(__file__).parent.parent / "vocab" / "m3gim.ttl"
    roles = set()
    for label in load_role_concepts(vocab_path):
        norm = _normalize_role_for_test(label)
        if norm:
            roles.add(norm)
    assert len(roles) > 50, "Rollenvokabular unplausibel klein, Lesepfad pruefen"
    return roles


def test_v2_roles_covered_by_data_md_vocab(xlsx_verknuepfungen):
    """Jede in v2 belegte Rolle (nach Normalisierung) steht in data.md § Role values.
    Wenn Unbekannte auftauchen: data.md erweitern oder XLSX korrigieren.
    """
    df = xlsx_verknuepfungen
    assert "rolle" in df.columns, (
        "Verknuepfungs-XLSX hat keine rolle-Spalte — Struktur-Regress."
    )
    present = Counter()
    for raw in df["rolle"].dropna().astype(str):
        norm = _normalize_role_for_test(raw)
        if norm:
            present[norm] += 1
    werteliste = _werteliste_roles()
    vocab = _vocab_roles()
    unknown = {r: n for r, n in present.items()
               if r not in vocab and r in werteliste}
    assert not unknown, (
        f"Rollen im Datenbestand ohne data.md-Eintrag (vocab/m3gim.ttl erweitern "
        f"oder XLSX korrigieren): {sorted(unknown.items(), key=lambda x: -x[1])[:10]}"
    )


# ---------------------------------------------------------------------------
# Dokumenttyp-Coverage: jeder belegte dokumenttyp ist im Mapping
# ---------------------------------------------------------------------------

def test_every_xlsx_dokumenttyp_is_mapped(xlsx_objekte):
    """Jede dokumenttyp-Instanz aus Objekte.xlsx muss im DOKUMENTTYP_TO_DFT-Mapping
    stehen (nach normalize_lower). Sonst verliert die Pipeline diesen Record-Typ.
    """
    import sys
    from pathlib import Path
    SCRIPTS = Path(__file__).parent.parent / "scripts"
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from transform import DOKUMENTTYP_TO_DFT

    df = xlsx_objekte
    assert "dokumenttyp" in df.columns, (
        "Objekte-XLSX hat keine dokumenttyp-Spalte — Struktur-Regress."
    )
    unknown = Counter()
    for raw in df["dokumenttyp"].dropna().astype(str):
        norm = raw.strip().lower()
        if norm and norm not in DOKUMENTTYP_TO_DFT:
            unknown[norm] += 1
    assert not unknown, (
        f"Dokumenttypen ohne Mapping (DOKUMENTTYP_TO_DFT erweitern): "
        f"{sorted(unknown.items(), key=lambda x: -x[1])}"
    )


# ---------------------------------------------------------------------------
# Rollen im Output entsprechen den belegten Rollen
# ---------------------------------------------------------------------------

def _recorded_role(entity):
    """Der erfasste Rollenwert eines Knotens.

    Die Rolle steht als Verweis auf ihr Concept und fuehrt dessen prefLabel
    mit. Wo das Vokabular den erfassten Wert auf ein anderes Concept gefuehrt
    hat, steht der Ursprungswert in m3gim-ontology:derivedFromRole. Der
    erfasste Wert ist damit der Ursprungswert, wo einer steht, sonst das
    mitgefuehrte prefLabel.
    """
    role = entity.get("role")
    if role is None:
        return None
    origin = entity.get("m3gim-ontology:derivedFromRole")
    if origin:
        return origin
    if isinstance(role, dict):
        return role.get("skos:prefLabel")
    return role


def test_performance_place_keeps_recorded_spelling(records):
    mentions = [
        entity
        for record in records
        for prop in ("rico:hasOrHadLocation", "m3gim-ontology:hasAssociatedAgent")
        for entity in ensure_list(record.get(prop))
        if isinstance(entity, dict) and _recorded_role(entity) == "auffuehrungsort"
    ]
    assert mentions
    for entity in mentions:
        assert entity["role"]["@id"] == "m3gim-vocab:performancePlace"
        assert entity["role"]["skos:prefLabel"] == "aufführungsort"
        assert entity["m3gim-ontology:derivedFromRole"] == "auffuehrungsort"


def _collect_output_roles(records):
    roles = Counter()
    for r in records:
        for prop in ("m3gim-ontology:hasAssociatedAgent", "rico:hasOrHadLocation",
                     "rico:hasOrHadSubject"):
            for ent in ensure_list(r.get(prop)):
                if not isinstance(ent, dict):
                    continue
                recorded = _recorded_role(ent)
                if recorded:
                    roles[recorded] += 1
    return roles


def test_output_roles_are_all_normalized(records):
    """Keine Rolle im JSON-LD-Output traegt noch :in/:innen oder Grossbuchstaben."""
    roles = _collect_output_roles(records)
    offenders = [
        (r, c) for r, c in roles.items()
        if r.endswith((":in", ":innen")) or r != r.lower()
    ]
    assert not offenders, f"Nicht-normalisierte Rollen im Output: {offenders[:10]}"


def test_output_roles_subset_of_data_md(records):
    """Alle Rollen im Output stehen im data.md-Vokabular.
    Sichert konsistentes Vokabular ueber die gesamte Pipeline hinweg.
    """
    roles = _collect_output_roles(records)
    werteliste = _werteliste_roles()
    vocab = _vocab_roles()
    unknown = {r: c for r, c in roles.items()
               if r not in vocab and r in werteliste}
    assert not unknown, (
        f"Rollen im Output ohne Concept in vocab/m3gim.ttl: "
        f"{sorted(unknown.items(), key=lambda x: -x[1])[:10]}"
    )


# Rollen, die bewusst im Frontend als 'neutral' rendern sollen (z.B. reine
# Datumsmarker, die in der Repertoire-/Biogramm-Ansicht keine Farbfamilie
# brauchen). Erweitern nur nach Absprache mit design.md § Components.
FRONTEND_NEUTRAL_IGNORELIST = {
    "empfänger", "widmungsempfänger",
    # Bühnenrollen (nur in PerformanceRole-Chips)
    "lady macbeth", "dorabella", "brangäne", "amneris", "adelaide",
    # Datumsrollen, die bereits typisiert emittiert werden und nicht als
    # Chip-Prefix erscheinen
    "ausstrahlung", "gespräch", "probenbeginn", "spielzeit", "überweisung",
    "erstelldatum", "lohnbestätigung", "ratenzahlung",
    "unterschriftsdatum", "reisedatum", "aufnahmedatum",
    # Finanz-Sub-Rollen ohne eigenes Cluster
    "abendgage", "vertragspartner", "inhaber",
    "abspielhonorar", "gage", "summe",
    # Komposit-Markierungen ohne Chip
    "implizit", "rahmenveranstaltung", "fluggesellschaft", "abgebildet",
    "ausbildungsstätte",
    # Vertragsstatus in der Rollenspalte (§ Financial layer), keine Chip-Rolle
    "nicht eingehalten",
}


def _load_frontend_role_cluster_keys():
    """Extrahiert die Keys aus docs/js/data/constants.js::ROLE_CLUSTER.

    Regex-Parsing ist bewusst simpel — wenn das JS-Format veraendert wird,
    bricht dieser Test und muss angepasst werden. Das ist erwuenschte
    Kopplung (Test erzwingt Konsistenz).
    """
    import re
    from pathlib import Path
    js_path = (Path(__file__).parent.parent
               / "docs" / "js" / "data" / "constants.js")
    text = js_path.read_text(encoding="utf-8")
    match = re.search(r"ROLE_CLUSTER\s*=\s*\{(.*?)\};", text, re.DOTALL)
    assert match, "ROLE_CLUSTER-Block in constants.js nicht gefunden"
    body = match.group(1)
    keys = re.findall(r"'([^']+)'\s*:\s*'[^']+'", body)
    return {k.lower() for k in keys}


def test_xlsx_roles_all_in_frontend_cluster(xlsx_verknuepfungen):
    """Jede normalisierte Rolle aus der XLSX ist entweder im Frontend-
    ROLE_CLUSTER gemapped (Farbfamilie: ort/person/rolle/beziehung/finanz/
    datum) oder explizit in FRONTEND_NEUTRAL_IGNORELIST. Sonst landet sie
    im UI als 'neutral' — stille Datenqualitaets-Luecke.

    Source-Fix: Rolle zu docs/js/data/constants.js::ROLE_CLUSTER
    hinzufuegen (design.md § Components beachten).
    """
    df = xlsx_verknuepfungen
    assert "rolle" in df.columns
    present = set()
    for raw in df["rolle"].dropna().astype(str):
        norm = _normalize_role_for_test(raw)
        if norm:
            present.add(norm)

    frontend_keys = _load_frontend_role_cluster_keys()
    werteliste = _werteliste_roles()
    unmapped = sorted(
        r for r in present
        if r in werteliste
        and r not in frontend_keys and r not in FRONTEND_NEUTRAL_IGNORELIST
    )
    assert not unmapped, (
        f"{len(unmapped)} XLSX-Rollen ohne Frontend-Cluster (landen als "
        f"'neutral'): {unmapped}. ROLE_CLUSTER in "
        f"docs/js/data/constants.js erweitern oder in "
        f"FRONTEND_NEUTRAL_IGNORELIST aufnehmen."
    )


# ---------------------------------------------------------------------------
# Waehrungs-Coverage: jede belegte Waehrung im Datenbestand ist erlaubt
# ---------------------------------------------------------------------------

def test_xlsx_currencies_all_allowed(xlsx_verknuepfungen):
    """Jede belegte Waehrung aus XLSX-Finanzzeilen ist in ALLOWED_CURRENCIES.
    Bei neuer Waehrung: data-model.md § Financial layer und tests/test_13_finanzen.py aktualisieren.
    """
    import sys
    from pathlib import Path
    SCRIPTS = Path(__file__).parent.parent / "scripts"
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from transform import parse_monetary_value

    df = xlsx_verknuepfungen
    assert "typ" in df.columns and "name" in df.columns, (
        "Verknuepfungs-XLSX hat keine typ/name-Spalte — Struktur-Regress."
    )
    # Finanz-Rows erkennen ueber typ-Prefix
    fin_mask = df["typ"].fillna("").str.lower().str.contains(
        "ausgaben|einnahmen|summe", regex=True
    )
    currencies = Counter()
    for name in df.loc[fin_mask, "name"].dropna().astype(str):
        _, currency = parse_monetary_value(name)
        if currency:
            currencies[currency] += 1
    unknown = {c: n for c, n in currencies.items() if c not in ALLOWED_CURRENCIES}
    assert not unknown, (
        f"Waehrungen aus XLSX ohne Vokabular-Eintrag: {sorted(unknown.items())}"
    )
