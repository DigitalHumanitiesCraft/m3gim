"""Finanzschicht-Invarianten (data-model.md § Financial layer).

DetailAnnotation-Instanzen mit m3gim-ontology:detailField in {ausgaben, einnahmen, summe}
haben monetaryAmount (xsd:decimal) wenn parsbar, und einen Waehrungscode aus
dem belegten Set. Fehlende Werte sind ok (erwaehnt-Rolle, Freitext).
"""

from _helpers import ensure_list

FINANCE_FIELDS = {"ausgaben", "einnahmen", "summe"}

# Im aktuellen Datenbestand belegt (data-model.md § Financial layer).
# RM=Reichsmark, DM=Deutsche Mark, ATS/S=Oesterr. Schilling, CHF, FRF (Fr),
# ESC (portugiesischer Escudo, 'Esc'), USD, Lire (italienische Lira),
# Belgische Francs. Historische/uneindeutige Codes behalten ihren Originalcode
# (keine spekulative ISO-4217-Normalisierung, data-model.md § Financial layer).
ALLOWED_CURRENCIES = {
    "RM", "DM", "ATS", "S", "CHF", "FRF", "Fr", "ESC", "Esc", "USD",
    "Lire", "Belgische Francs",
}


def iter_finance_details(records):
    for r in records:
        for det in ensure_list(r.get("m3gim-ontology:hasDetail")):
            if not isinstance(det, dict):
                continue
            if det.get("m3gim-ontology:detailField") in FINANCE_FIELDS:
                yield r["@id"], det


def test_finance_detail_has_structure(records):
    """Jede Angabe mit erfasstem Finanztyp steht als Finanz-Detail im Datensatz.

    Ausgegangen wird vom erfassten Typ ("einnahmen_währung") und nicht vom
    Feld, das der Test prueft.
    """
    checked = 0
    for r in records:
        for det in ensure_list(r.get("m3gim-ontology:hasDetail")):
            recorded = det.get("m3gim-ontology:recordedType", "").lower()
            field = recorded.replace("_", ",").split(",")[0].strip()
            if field not in FINANCE_FIELDS or not det.get("m3gim-ontology:recordedValue"):
                continue
            checked += 1
            assert det.get("@type") == "m3gim-ontology:Annotation", (
                f"{r['@id']}: Finanz-Detail ohne korrekten @type"
            )
            assert det.get("m3gim-ontology:detailField") == field, (
                f"{r['@id']}: {recorded!r} steht unter {det.get('m3gim-ontology:detailField')!r}"
            )
    assert checked, "Keine Angabe mit Finanztyp im Datensatz"


def test_finance_amount_is_decimal_when_present(records):
    """monetaryAmount, wenn vorhanden, ist als xsd:decimal typisiert und
    numerisch parsbar."""
    for rid, det in iter_finance_details(records):
        amount = det.get("m3gim-ontology:monetaryAmount")
        if amount is None:
            continue
        assert isinstance(amount, dict), f"{rid}: monetaryAmount ist kein Typed-Literal"
        assert amount.get("@type") == "xsd:decimal", (
            f"{rid}: monetaryAmount hat falschen xsd-Typ: {amount}"
        )
        try:
            float(amount.get("@value"))
        except (TypeError, ValueError):
            assert False, f"{rid}: monetaryAmount nicht numerisch: {amount}"


def test_finance_currency_in_known_set(records):
    """Waehrungscode, wenn vorhanden, gehoert zum belegten Vokabular.
    Unbekannte Codes flaggen als Warnung (neue Waehrung im Datenbestand)."""
    unknown = []
    for rid, det in iter_finance_details(records):
        currency = det.get("m3gim-ontology:currency")
        if currency and currency not in ALLOWED_CURRENCIES:
            unknown.append((rid, currency))
    assert not unknown, (
        f"Unbekannte Waehrungscodes (data-model.md § Financial layer erweitern oder Eintrag korrigieren): "
        f"{unknown[:5]}"
    )
