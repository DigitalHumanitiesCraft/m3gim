#!/usr/bin/env python3
"""
M³GIM Enrich — Wikidata-Properties für reconcilierte Entitäten.

Liest wikidata-reconciliation.json, holt ausgewählte Properties
aus der Wikidata API und schreibt wikidata-enrichment.json.

Die Enrichment-Daten werden von transform.py in die JSON-LD-Ausgabe
injiziert (owl:sameAs, gndo:professionOrOccupationAsLiteral, schema:birthDate etc.).

Verwendung:
    python scripts/enrich-wikidata.py [--force] [--type person|org|location|work]
"""

import sys
import json
import re
import time
import argparse
import urllib.request
import urllib.parse
import urllib.error
from http.client import IncompleteRead
from datetime import datetime
from pathlib import Path

# Pipeline-Shared-Utilities (scripts/_common.py)
sys.path.insert(0, str(Path(__file__).parent))
from _common import is_approved_match, strip_zero_date_padding  # noqa: E402

# Windows-Konsole: UTF-8 erzwingen
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Pfade
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).parent.parent
RECONCILIATION_FILE = BASE_DIR / "data" / "output" / "wikidata-reconciliation.json"
ENRICHMENT_FILE = BASE_DIR / "data" / "output" / "wikidata-enrichment.json"

# ---------------------------------------------------------------------------
# Wikidata API
# ---------------------------------------------------------------------------

WIKIDATA_API = "https://www.wikidata.org/w/api.php"
REQUEST_DELAY = 0.5
BATCH_SIZE = 50  # Max 50 IDs pro wbgetentities-Aufruf (nur Label-Aufloesung)
USER_AGENT = "M3GIM-Enrich/1.0 (DH research project; mailto:pollin@dhcraft.org)"

# ---------------------------------------------------------------------------
# Property-Konfiguration pro Entitaetstyp
# ---------------------------------------------------------------------------

PROPERTY_MAP = {
    "person": {
        "P106": "occupation",      # Beruf (Entity-Ref Liste)
        "P412": "voiceType",       # Stimmfach (Entity-Ref)
        "P19":  "birthPlace",      # Geburtsort (Entity-Ref)
        "P20":  "deathPlace",      # Sterbeort (Entity-Ref)
        "P569": "birthDate",       # Geburtsdatum (Time)
        "P570": "deathDate",       # Sterbedatum (Time)
    },
    "location": {
        "P625": "coordinates",     # Koordinaten (GlobeCoordinate)
        "P17":  "country",         # Staat (Entity-Ref)
    },
    "work": {
        "P86":   "composer",       # Komponist (Entity-Ref)
        "P136":  "genre",          # Genre (Entity-Ref)
        "P1191": "premiereDate",   # Urauffuehrungsdatum (Time)
        "P577":  "publicationDate",  # Veroeffentlichungsdatum (Fallback fuer Aufnahmen)
    },
    "org": {
        "P276": "location",        # Standort (Entity-Ref)
        "P571": "inception",       # Gruendungsdatum (Time)
    },
}

ALL_PROPERTIES = set()
for props in PROPERTY_MAP.values():
    ALL_PROPERTIES.update(props.keys())


# ---------------------------------------------------------------------------
# API-Funktionen
# ---------------------------------------------------------------------------

def _api_get(params: dict) -> dict:
    """One API request with the project user agent and one retry.

    The retry catches the transient truncation of a response; returning an empty
    result on the first failure would drop the enrichment of the entity without
    a second try.
    """
    url = f"{WIKIDATA_API}?{urllib.parse.urlencode(params)}"
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
                IncompleteRead, ValueError) as e:
            if attempt == 1:
                time.sleep(2)
                continue
            print(f"  [WARN] API-Fehler: {e}")
            return {}


def fetch_entity_claims(qid: str, properties) -> dict:
    """Claims of one entity, one request per configured property.

    ``wbgetentities`` answers with the complete claims document. For a country
    or a large city that is several megabytes, and on a slow link the response
    stalls or breaks off mid-chunk, which cost a whole run on 2026-09-05.
    ``wbgetclaims`` answers per property and keeps every response small, at the
    price of one request per property of the entity type.
    """
    claims = {}
    for pid in properties:
        data = _api_get({
            "action": "wbgetclaims",
            "entity": qid,
            "property": pid,
            "format": "json",
        })
        found = data.get("claims", {}).get(pid)
        if found:
            claims[pid] = found
        time.sleep(REQUEST_DELAY)
    return claims


def resolve_labels(qids: list) -> dict:
    """Batch-Aufloesung von QIDs zu Labels (de bevorzugt, en Fallback)."""
    if not qids:
        return {}

    labels = {}
    for i in range(0, len(qids), BATCH_SIZE):
        batch = qids[i:i + BATCH_SIZE]
        params = {
            "action": "wbgetentities",
            "ids": "|".join(batch),
            "props": "labels",
            "languages": "de|en",
            "format": "json",
        }
        url = f"{WIKIDATA_API}?{urllib.parse.urlencode(params)}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for qid, entity in data.get("entities", {}).items():
                    lbl = entity.get("labels", {})
                    labels[qid] = (lbl.get("de") or lbl.get("en") or {}).get("value", qid)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
            pass
        time.sleep(REQUEST_DELAY)

    return labels


def extract_claim_value(claim: dict) -> dict | str | None:
    """Extrahiert einen lesbaren Wert aus einem Wikidata-Claim."""
    mainsnak = claim.get("mainsnak", {})
    snaktype = mainsnak.get("snaktype", "")
    if snaktype != "value":
        return None

    datavalue = mainsnak.get("datavalue", {})
    vtype = datavalue.get("type", "")
    value = datavalue.get("value", {})

    if vtype == "wikibase-entityid":
        qid = value.get("id", "")
        return {"qid": qid} if qid else None

    elif vtype == "time":
        # Wikidata pads unattested month and day with zeros and carries the
        # real granularity in `precision` (9 year, 10 month, 11 day and finer,
        # Help:Dates). Truncating to that granularity keeps the value a valid
        # ISO 8601 / EDTF level 0 date instead of 1841-00-00.
        time_str = value.get("time", "")
        if not time_str:
            return None
        # Strip leading +/- and trailing T00:00:00Z
        clean = time_str.lstrip("+-").split("T")[0]
        precision = value.get("precision")
        if precision is not None:
            # Decade, century and millennium (8 and coarser) have no year form:
            # Wikidata writes the 20th century as +2000, which would read as
            # the year 2000 (Elektra P577). Drop such values instead.
            if precision < 9:
                return None
            if precision == 9:
                clean = clean[:4]
            elif precision == 10:
                clean = clean[:7]
        # Guard for a value without precision: no zero month or day survives.
        return strip_zero_date_padding(clean)

    elif vtype == "globecoordinate":
        return {
            "lat": value.get("latitude"),
            "lon": value.get("longitude"),
        }

    elif vtype == "string":
        return value

    return None


def _pick_current_claim(claims_list: list) -> dict | None:
    """Waehlt aus einer P-Claim-Liste den "aktuellen" Eintrag.

    Reihenfolge:
      1. Claims mit ``rank == "preferred"`` (Wikidatas kuratierter Default).
      2. Claims ohne ``P582`` (end time) Qualifier — noch gueltige Zuordnungen.
      3. Erstes Claim, das kein deprecated ist (Fallback).

    Loest das Berlin-Problem: P17 hat 11 historische Eintraege (Mark
    Brandenburg, Deutsches Reich, DDR, BRD, ...), aber nur einer mit
    rank=preferred auf Q183 Deutschland.
    """
    non_deprecated = [c for c in claims_list if c.get("rank") != "deprecated"]
    if not non_deprecated:
        return None
    preferred = [c for c in non_deprecated if c.get("rank") == "preferred"]
    if preferred:
        return preferred[0]
    still_valid = [c for c in non_deprecated if "P582" not in c.get("qualifiers", {})]
    if still_valid:
        return still_valid[0]
    return non_deprecated[0]


def extract_properties(entity: dict, prop_config: dict) -> dict:
    """Extrahiert konfigurierte Properties aus einer WD-Entitaet."""
    claims = entity.get("claims", {})
    result = {}

    # Entity-Ref-Properties werden ueber _pick_current_claim disambiguiert,
    # damit historische Zuordnungen nicht den Default stellen.
    SINGLE_ENTITY_REFS = ("P19", "P20", "P17", "P276", "P86")
    SINGLE_VALUES = ("P625", "P569", "P570", "P1191", "P571", "P577")

    for pid, field_name in prop_config.items():
        if pid not in claims:
            continue

        if pid in SINGLE_ENTITY_REFS:
            chosen = _pick_current_claim(claims[pid])
            val = extract_claim_value(chosen) if chosen else None
            if val is not None:
                result[field_name] = val
            continue

        values = []
        for claim in claims[pid]:
            if claim.get("rank") == "deprecated":
                continue
            val = extract_claim_value(claim)
            if val is not None:
                values.append(val)

        if not values:
            continue

        if pid in SINGLE_VALUES:
            result[field_name] = values[0]
        else:  # P106, P412, P136: koennen mehrere sein
            result[field_name] = values

    return result


# ---------------------------------------------------------------------------
# Hauptprogramm
# ---------------------------------------------------------------------------

def load_previous_enrichment() -> dict:
    """Laedt vorhandene Enrichment-Daten als Cache."""
    if not ENRICHMENT_FILE.exists():
        return {}
    with open(ENRICHMENT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("entities", {})


def run_enrichment(entity_types: list, force: bool = False):
    """Holt WD-Properties fuer alle reconcilierten Entitaeten."""

    # Reconciliation-Ergebnisse laden
    if not RECONCILIATION_FILE.exists():
        print(f"Fehler: {RECONCILIATION_FILE} nicht gefunden.")
        print("Zuerst reconcile.py ausfuehren.")
        return

    with open(RECONCILIATION_FILE, "r", encoding="utf-8") as f:
        recon = json.load(f)

    matched = recon.get("matched", [])
    print(f"Reconciliation: {len(matched)} Matches geladen")

    # Cache laden (bei --force nur die gewaehlten Typen loeschen, Rest behalten)
    cache = load_previous_enrichment()
    if force:
        cache = {k: v for k, v in cache.items()
                 if v.get("type") not in entity_types}
    cached_count = 0

    # Entitaeten nach Typ filtern und gruppieren.
    # Konservative Low-Confidence-Policy in _common.is_approved_match (E-74).
    to_fetch = {}  # qid → {type, name}
    low_conf_skipped = 0
    for m in matched:
        etype = m.get("type", "")
        if etype not in entity_types:
            continue
        if etype not in PROPERTY_MAP:
            continue

        qid = m.get("qid", "")
        if not qid:
            continue

        if not is_approved_match(m):
            low_conf_skipped += 1
            continue

        # Cache-Hit
        if qid in cache and not force:
            cached_count += 1
            continue

        to_fetch[qid] = {"type": etype, "name": m.get("name", "")}

    print(f"Zu fetchen: {len(to_fetch)} Entitaeten "
          f"(Cache: {cached_count} uebersprungen, "
          f"{low_conf_skipped} low-conf ungepruft)")

    # Batch-Fetch (auch wenn leer — dann nur Cache-Resolve-Pass)
    qid_list = list(to_fetch.keys())
    enriched = dict(cache)  # Start mit Cache
    pending_label_qids = set()

    if not to_fetch:
        print("Keine neuen Entitaeten — pruefe nur Label-Luecken im Cache.")

    for position, qid in enumerate(qid_list, start=1):
        info = to_fetch[qid]
        prop_config = PROPERTY_MAP.get(info["type"], {})
        print(f"  {position}/{len(qid_list)} {qid} ({info['name']})...",
              end=" ", flush=True)
        claims = fetch_entity_claims(qid, prop_config)
        props = extract_properties({"claims": claims}, prop_config)

        # Entity-Ref QIDs sammeln fuer Label-Aufloesung
        for field_name, val in props.items():
            if isinstance(val, dict) and "qid" in val:
                pending_label_qids.add(val["qid"])
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, dict) and "qid" in item:
                        pending_label_qids.add(item["qid"])

        enriched[qid] = {
            "type": info["type"],
            "name": info["name"],
            "properties": props,
        }
        print(f"OK ({len(props)} Properties)")

    # Cache-Hits einbeziehen: auch fuer bereits gecachte Entitaeten die
    # Entity-Ref-Label nachholen, falls sie in frueheren Laeufen unaufgeloest
    # blieben (Muster `label == qid`). Dadurch schliesst z. B. ein spaeterer
    # Approval-Batch Label-Luecken in zuvor gefetchten Orten.
    for qid_key, entry in enriched.items():
        for field_name, val in entry.get("properties", {}).items():
            if isinstance(val, dict) and "qid" in val:
                if val.get("label") == val.get("qid"):
                    pending_label_qids.add(val["qid"])
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, dict) and "qid" in item:
                        if item.get("label") == item.get("qid"):
                            pending_label_qids.add(item["qid"])

    # Labels fuer Entity-Referenzen aufloesen
    if pending_label_qids:
        print(f"\nLabels aufloesen: {len(pending_label_qids)} QIDs...")
        labels = resolve_labels(list(pending_label_qids))

        # Labels in Properties eintragen
        for qid_key, entry in enriched.items():
            props = entry.get("properties", {})
            for field_name, val in props.items():
                if isinstance(val, dict) and "qid" in val:
                    val["label"] = labels.get(val["qid"], val.get("label") or val["qid"])
                elif isinstance(val, list):
                    for item in val:
                        if isinstance(item, dict) and "qid" in item:
                            item["label"] = labels.get(item["qid"], item.get("label") or item["qid"])

    _write_output(enriched, entity_types, matched)


def _write_output(enriched: dict, entity_types: list, matched: list):
    """Schreibt Enrichment-JSON."""
    # Alle Properties auflisten
    all_props = set()
    for etype in entity_types:
        if etype in PROPERTY_MAP:
            all_props.update(PROPERTY_MAP[etype].keys())

    output = {
        "meta": {
            "date": datetime.now().isoformat(),
            "source": "wikidata-reconciliation.json",
            "entity_count": len(enriched),
            "properties_fetched": sorted(all_props),
        },
        "entities": enriched,
    }

    ENRICHMENT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(ENRICHMENT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Zusammenfassung
    type_counts = {}
    for entry in enriched.values():
        t = entry.get("type", "unknown")
        type_counts[t] = type_counts.get(t, 0) + 1

    print(f"\n{'='*60}")
    print(f"Enrichment abgeschlossen:")
    for t, c in sorted(type_counts.items()):
        print(f"  {t}: {c} Entitaeten")
    print(f"  Gesamt: {len(enriched)}")
    print(f"\nGespeichert: {ENRICHMENT_FILE}")
    print(f"\nNaechster Schritt:")
    print(f"  python scripts/transform.py")


def main():
    parser = argparse.ArgumentParser(
        description="M³GIM Wikidata-Enrichment"
    )
    parser.add_argument(
        "--type", choices=["person", "org", "location", "work"],
        help="Nur einen bestimmten Typ anreichern"
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Cache ignorieren, alle Entitaeten neu fetchen"
    )
    args = parser.parse_args()

    entity_types = [args.type] if args.type else [
        "person", "org", "location", "work"
    ]

    print("M³GIM Wikidata-Enrichment")
    print(f"Typen: {', '.join(entity_types)}")
    if args.force:
        print("[FORCE — Cache wird ignoriert]")

    run_enrichment(entity_types, force=args.force)


if __name__ == "__main__":
    main()
