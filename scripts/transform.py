#!/usr/bin/env python3
r"""
M³GIM transform — step 3 of the pipeline.

Produces JSON-LD in RiC-O 1.1 format with m3gim extensions.
Reads the Google Sheets exports, normalizes the data, builds the Konvolut
hierarchy, and matches Verknuepfungen against the indices.

Normalization steps:
    1. Column names: .lower().strip() (Excel has mixed casing)
    2. Header-shift correction: three indices (Org, Ort, Werk) ship shifted headers
    3. String values: .strip(), .lower() for vocabulary fields
    4. Date fields: remove Excel artefacts ("1958-04-18 00:00:00" → "1958-04-18")
    5. Document type: mapping German → m3gim-vocab SKOS concept
    6. Bearbeitungsstand: normalize variants (vollstaendig/Erledigt → abgeschlossen)
    7. Composite types: decompose "ort,datum" into separate relations
    8. Composite values: "Muenchen, 1952-12-17" → place + date split
    9. Roles: .lower() for consistent casing
   10. Wikidata ids: regex validation ^Q\d+$ (prevents malformed URIs)

Usage:
    python scripts/transform.py
"""

import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
from _common import (
    atomic_write_json,
    attach_xlsx_source,
    build_xlsx_source,
    extract_bearbeitungsnotiz,
    find_object_folio_column,
    has_record_content,
    is_approved_match,
    link_record_key,
    load_concept_meta,
    load_objekte,
    load_role_concepts,
    load_role_meta,
    normalize_bearbeitungsstand,
    parent_folio,
    resolve_record_key,
    strip_zero_date_padding,
)
from _common import load_index as _load_index

# Windows console defaults to cp1252; force UTF-8
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).parent.parent
SHEETS_DIR = Path(os.environ.get("M3GIM_SHEETS_DIR", BASE_DIR / "data" / "google-spreadsheet"))
OUTPUT_DIR = Path(os.environ.get("M3GIM_OUTPUT_DIR", BASE_DIR / "data" / "output"))

# Opt-out for the guard against a run without the Wikidata files. Missing
# reconciliation/enrichment silently produces a hollowed-out dataset, so the
# default is to abort (Review 2026-07-18, point 1).
ALLOW_NO_WIKIDATA = os.environ.get("M3GIM_ALLOW_NO_WIKIDATA") == "1"

# ---------------------------------------------------------------------------
# Drop bookkeeping
# ---------------------------------------------------------------------------
# Every path that discards a source row is counted and reported at the end of
# the run. Without it a source defect looks like clean data: the row simply is
# not in the output and nothing says so (Review 2026-07-18, point 3). The
# samples make a finding locatable without a second run.
DROPS: Counter = Counter()
DROP_SAMPLES: dict[str, list[str]] = {}
DROP_SAMPLE_LIMIT = 3


def record_drop(reason: str, detail: str | None = None) -> None:
    """Count one discarded source row, keeping the first few locations."""
    DROPS[reason] += 1
    if detail:
        samples = DROP_SAMPLES.setdefault(reason, [])
        if detail not in samples and len(samples) < DROP_SAMPLE_LIMIT:
            samples.append(detail)


def print_drop_summary() -> None:
    """Print the drop tally, or state explicitly that nothing was discarded."""
    print()
    print("Verworfene Quellzeilen")
    if not DROPS:
        print("  keine")
        return
    for reason in sorted(DROPS):
        samples = DROP_SAMPLES.get(reason, [])
        suffix = f"  (z.B. {', '.join(samples)})" if samples else ""
        print(f"  {reason}: {DROPS[reason]}{suffix}")

DATASET_ID = "m3gim-data:dataset"

CONTEXT = {
    "rico": "https://www.ica.org/standards/RiC/ontology#",
    "ric-rst": "https://www.ica.org/standards/RiC/vocabularies/recordSetTypes#",
    "m3gim-ontology": "https://dhcraft.org/m3gim/ontology#",
    "m3gim-data": "https://dhcraft.org/m3gim/data#",
    "m3gim-vocab": "https://dhcraft.org/m3gim/vocabulary#",
    "agrelon": "https://d-nb.info/standards/elementset/agrelon#",
    "schema": "https://schema.org/",
    "gndo": "https://d-nb.info/standards/elementset/gnd#",
    "wd": "http://www.wikidata.org/entity/",
    "owl": "http://www.w3.org/2002/07/owl#",
    "geo": "http://www.w3.org/2003/01/geo/wgs84_pos#",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    "dcterms": "http://purl.org/dc/terms/",
    # Inline property aliases: bare keys → qualified URIs
    "name": "rico:name",
    "role": "m3gim-ontology:role",
    "composer": "m3gim-ontology:composer",
    # The value names a property, so it expands to an IRI, bare aliases included.
    "m3gim-ontology:sourceProperty": {
        "@id": "m3gim-ontology:sourceProperty", "@type": "@vocab",
    },
}

# Role concepts of the formal vocabulary, German label → (CURIE, prefLabel).
# The vocabulary ranks above the pipeline in the spec hierarchy (E-133), so
# role values are read from there instead of being duplicated here.
VOCAB_PATH = Path(os.environ.get("M3GIM_VOCAB_PATH", BASE_DIR / "vocab" / "m3gim.ttl"))
ROLE_CONCEPTS = load_role_concepts(VOCAB_PATH)
CONCEPT_META = load_concept_meta(VOCAB_PATH)
ROLE_META = load_role_meta(VOCAB_PATH)

# Roles the cataloguing attaches to a dating. The former mapping to typed date
# properties is gone with the target model; every date value becomes an
# annotation node with m3gim-ontology:atDate and its role. The set remains
# because an "ort,datum" composite inherits its role to both halves and a date
# role on the place half says nothing (see the ort branch).
DATE_ONLY_ROLES = frozenset({
    "erstelldatum",
    "absendedatum",
    "empfangsdatum",
    "ausstellungsdatum",
    "erscheinungsdatum",
    "abreisedatum",
    "auftritt",
    "auftrittsdatum",
    "aufführung",
    "auffuehrungsdatum",
    "probe",
    "probendatum",
    "probenbeginn",
    "premiere",
    "premieredatum",
    "ausstrahlung",
    "ausstrahlungsdatum",
    "spielzeit",
    "überweisung",
    "ueberweisungsdatum",
    "gespräch",
    "gespraechsdatum",
})

# The one date role that produces no annotation node on the document: the
# creation dating lives on the RiC-O term rico:creationDate there.
CREATION_DATE_ROLE = "erstelldatum"

# Pipeline-internal scratch key on the record, never serialized. Holds a
# malformed creation dating until @id collision resolution has run.
PENDING_CREATION_DATE = "_malformed_creation_date"

# Mobility place roles (E-97): each produces a dateless m3gim-ontology:Annotation
# (first-class mobility event for the mobility atlas). Vocabulary completeness
# per data.md § The link mechanism and data-model.md § Mobility perspectives — the current export uses zielort/absendeort/abreiseort;
# empfangsort/vertragsort scaffold for a deeper export. wohnort is NOT a point
# event (a state with validity) and is deliberately absent from this set.
MOBILITY_PLACE_ROLES = {
    "zielort", "absendeort", "abreiseort", "empfangsort", "vertragsort",
}

# Contract status (data-model.md § Financial layer, E-99): the source marks an unfulfilled
# contract via the rolle column as "nicht eingehalten", propagated column-wide
# across the whole contract block (e.g. NIM_023). This is NOT an event/place
# role: a place or an ort,datum event cannot be "nicht eingehalten". We filter
# the status out as a role so no pseudo-role arises (routing fix). The
# contractStatus modelling (contractStatus/realized on the contract record) is
# not built out for lack of test/frontend demand and remains to be settled with
# the cataloguing team.
CONTRACT_STATUS_ROLES = {"nicht eingehalten"}

# Document type mapping (German → m3gim-vocab)
DOKUMENTTYP_TO_DFT = {
    "korrespondenz": "m3gim-vocab:correspondence",
    "brief": "m3gim-vocab:letter",
    "postkarte": "m3gim-vocab:postcard",
    "telegramm": "m3gim-vocab:telegram",
    "presse": "m3gim-vocab:press",
    "zeitungsausschnitt": "m3gim-vocab:newspaperClipping",
    "kritik": "m3gim-vocab:critique",
    "rezension": "m3gim-vocab:review",
    # Program hierarchy: one canonical concept, the finer genre names stay
    # accepted source values as synonyms (decision template § 3).
    "programm": "m3gim-vocab:program",
    "programmheft": "m3gim-vocab:program",
    "konzertprogramm": "m3gim-vocab:program",
    "biographisch": "m3gim-vocab:biographical",
    "biographie": "m3gim-vocab:biography",
    "autobiografie": "m3gim-vocab:autobiography",
    "lebenslauf": "m3gim-vocab:curriculumVitae",
    "identitaetsdokument": "m3gim-vocab:identityDocument",
    "ausweis": "m3gim-vocab:identityCard",
    "sammlung": "m3gim-vocab:collection",
    "konvolut": "m3gim-vocab:bundle",
    "vertrag": "m3gim-vocab:contract",
    "plakat": "m3gim-vocab:poster",
    "tontraeger": "m3gim-vocab:soundCarrier",
    "studienunterlagen": "m3gim-vocab:document",
    "repertoire": "m3gim-vocab:repertoireList",
    "repertoireliste": "m3gim-vocab:repertoireList",
    "tagebuch": "m3gim-vocab:diary",
    "notizbuch": "m3gim-vocab:note",
    "notiz": "m3gim-vocab:note",
    "urkunde": "m3gim-vocab:certificate",
    "zeugnis": "m3gim-vocab:certificate",
    "widmung": "m3gim-vocab:document",
    "fotografie": "m3gim-vocab:photograph",
    "photokopie": "m3gim-vocab:photocopy",
    "quittung": "m3gim-vocab:receipt",
    "typoskript": "m3gim-vocab:typescript",
    "visitenkarte": "m3gim-vocab:businessCard",
    "noten": "m3gim-vocab:sheetMusic",
    # E-101: new concepts (active with the deeper export; April data lacks them)
    "briefumschlag": "m3gim-vocab:envelope",
    "musikzeitschrift": "m3gim-vocab:musicPeriodical",
    "chronik": "m3gim-vocab:chronicle",
    "verzeichnis": "m3gim-vocab:inventory",
    "dokument": "m3gim-vocab:document",
    "sonstiges": "m3gim-vocab:other",
}

# SKOS hierarchy of document types (DFT scheme in vocab/m3gim.ttl). Key is a
# concept, value its direct broader concept (skos:broader). Concepts without
# an entry are top-level.
DFT_BROADER = {
    "letter": "correspondence",
    "postcard": "correspondence",
    "telegram": "correspondence",
    "envelope": "correspondence",  # E-101
    "newspaperClipping": "press",
    "critique": "press",
    "review": "press",
    "musicPeriodical": "press",  # E-101
    "biography": "biographical",
    "autobiography": "biographical",
    "curriculumVitae": "biographical",
    "chronicle": "biographical",  # E-101
    "identityCard": "identityDocument",
}
# E-101: 'sammlung' and 'verzeichnis' deliberately stay without broader (the
# is-a relation of sammlung to konvolut is not prejudged, data-model.md § Controlled vocabularies).

# Readable German labels for skos:prefLabel of the document type concepts
# (E-101). Replaces the frontend hand table DOKUMENTTYP_LABELS; values are
# identical to it so the frontend rebuild does not change the display.
DFT_LABELS = {
    "document": "Dokument",
    "bundle": "Konvolut",
    "collection": "Sammlung",
    "correspondence": "Korrespondenz",
    "letter": "Brief",
    "postcard": "Postkarte",
    "telegram": "Telegramm",
    "envelope": "Briefumschlag",
    "press": "Presse",
    "newspaperClipping": "Zeitungsausschnitt",
    "critique": "Kritik",
    "review": "Rezension",
    "musicPeriodical": "Musikzeitschrift",
    "program": "Programm",
    "contract": "Vertrag",
    "poster": "Plakat",
    "photograph": "Fotografie",
    "note": "Notiz",
    "typescript": "Typoskript",
    "photocopy": "Photokopie",
    "certificate": "Urkunde",
    "businessCard": "Visitenkarte",
    "receipt": "Quittung",
    "sheetMusic": "Noten",
    "repertoireList": "Repertoireliste",
    "biographical": "Biographisch",
    "biography": "Biographie",
    "autobiography": "Autobiografie",
    "curriculumVitae": "Lebenslauf",
    "chronicle": "Chronik",
    "identityDocument": "Identitätsdokument",
    "identityCard": "Ausweis",
    "inventory": "Verzeichnis",
    "diary": "Tagebuch",
    "soundCarrier": "Tonträger",
    "other": "Sonstiges",
}

# Header-shift corrections and Bearbeitungsstand normalization come from
# _common.py. See knowledge/data.md § Compensations in the pipeline.


def normalize_str(value) -> str | None:
    """Trimmed string or None for empty/NaN values."""
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value).strip()


def normalize_lower(value) -> str | None:
    """Trimmed lowercase string or None for empty/NaN values."""
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value).strip().lower()


def source_string(value) -> str | None:
    """Original cell string, with whitespace preserved; NA becomes absent."""
    if value is None or pd.isna(value):
        return None
    return str(value)


def build_dft_concepts(records: list) -> list:
    """SKOS concept nodes for all document type concepts actually in use.

    Adds skos:broader per the DFT scheme in vocab/m3gim.ttl. Only used
    concepts are emitted (sparse graph); transitive parents are pulled in
    ("brief" brings "korrespondenz").
    """
    used = set()
    for r in records:
        dft = r.get("rico:hasDocumentaryFormType")
        if isinstance(dft, dict):
            ident = dft.get("@id", "")
            if ident.startswith("m3gim-vocab:"):
                used.add(ident.split(":", 1)[1])

    to_process = list(used)
    while to_process:
        concept = to_process.pop()
        broader = DFT_BROADER.get(concept)
        if broader and broader not in used:
            used.add(broader)
            to_process.append(broader)

    concepts = []
    for concept in sorted(used):
        node = {
            "@id": f"m3gim-vocab:{concept}",
            "@type": "skos:Concept",
            # E-101: readable German label instead of the bare slug.
            "skos:prefLabel": DFT_LABELS.get(concept, concept),
        }
        if concept in DFT_BROADER:
            node["skos:broader"] = {"@id": f"m3gim-vocab:{DFT_BROADER[concept]}"}
        meta = CONCEPT_META.get(node["@id"], {})
        if meta.get("definition"):
            node["skos:definition"] = meta["definition"]
        if meta.get("scheme"):
            node["skos:inScheme"] = {"@id": meta["scheme"]}
        concepts.append(node)
    return concepts


def build_role_concepts(nodes: list) -> list:
    """SKOS concept nodes for every role used in the graph.

    At its usage site the role is an IRI with an embedded label (E-137). Its
    definition belongs once at the concept, not at each of the thousands of
    sites; the UI explains the term from there without a second explanatory
    text (E-143).
    """
    used: dict[str, str] = {}

    def walk(node):
        if isinstance(node, dict):
            role = node.get("role")
            if isinstance(role, dict):
                ident = role.get("@id", "")
                if ident.startswith("m3gim-vocab:"):
                    # Label comes from the usage site so node and display
                    # cannot drift apart.
                    used.setdefault(ident, role.get("skos:prefLabel") or "")
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(nodes)
    concepts = []
    for ident in sorted(used):
        meta = CONCEPT_META.get(ident, {})
        role_meta = ROLE_META.get(ident, {})
        # Every used role gets a node, definition or not (E-254): the reference
        # at the usage site is an IRI, so without the node the interface has
        # only the identifier. Definition, scope and rank are optional on it.
        node = {
            "@id": ident,
            "@type": "skos:Concept",
            "skos:prefLabel": used[ident] or ident.split(":", 1)[1],
        }
        if meta.get("definition"):
            node["skos:definition"] = meta["definition"]
        if meta.get("scheme"):
            node["skos:inScheme"] = {"@id": meta["scheme"]}
        # Scope and rank live on the concept so the UI does not have to keep
        # them as a second table (E-150).
        if role_meta.get("scope"):
            node["m3gim-ontology:datingScope"] = {"@id": role_meta["scope"]}
        if role_meta.get("rank") is not None:
            node["m3gim-ontology:datingRank"] = role_meta["rank"]
        concepts.append(node)
    return concepts


def normalize_role(value) -> str | None:
    """Normalizes role labels: lower + strip + remove gender suffix.

    Strips :innen and :in (saenger:in -> saenger). A final 'in' without colon
    is not removed generally because it is ambiguous (interpret, ...);
    extendable via a stem allowlist if needed. See data.md § Role values.
    """
    v = normalize_lower(value)
    if v is None:
        return None
    for suffix in (":innen", ":in"):
        if v.endswith(suffix):
            v = v[: -len(suffix)]
            break
    return v


def attach_role(target: dict, value) -> None:
    """Sets a node's role as a reference to its concept in the vocabulary.

    The reference carries the concept's skos:prefLabel. An incoming alias that
    differs from it stays in m3gim-ontology:derivedFromRole; earlier spelling
    normalization remains traceable through the source cell. Missing roles stay
    absent.

    An unmapped source value remains a literal so it stays available for review.
    """
    if not value:
        return
    key = str(value).strip().lower()
    if not key:
        return
    concept = ROLE_CONCEPTS.get(key)
    if concept is None:
        target["role"] = key
        return
    curie, pref_label = concept
    target["role"] = {"@id": curie, "skos:prefLabel": pref_label}
    if key != pref_label:
        target["m3gim-ontology:derivedFromRole"] = key


# "No date" placeholders: "ohne Datum" (attested) plus the established archival
# short form "o. D."/"o.d." (case-insensitive, arbitrary inner whitespace).
_NO_DATE_PLACEHOLDER = re.compile(
    r"^(?:ohne\s+datum|o\.?\s*d\.?)$", re.IGNORECASE
)


def clean_date(value) -> str | None:
    """Removes date artefacts (Excel 00:00:00) and normalizes spans.

    YYYY-YYYY (a season) becomes YYYY/YYYY (ISO-8601 time span, data.md § Date notation of the source).
    Free-text values like 'Wien, ab 1956' stay unchanged — the pipeline filters
    them out by pattern match before they reach typed date properties.
    """
    if pd.isna(value):
        return None
    s = str(value).strip()
    s = re.sub(r'\s+00:00:00$', '', s)
    if s == "":
        return None
    # "No date" placeholders (data.md § Date notation of the source): "ohne Datum"/"o. D." is NOT a date
    # and must not land in rico:date (breaks the JSON-LD schema). Map to None.
    if _NO_DATE_PLACEHOLDER.match(s):
        return None
    # YYYY-YYYY -> YYYY/YYYY (ISO convention for year-only spans)
    s = re.sub(r'^(\d{4})-(\d{4})$', r'\1/\2', s)
    return s


# Accepted typed date values: ISO-8601 + time span + qualifier
ISO_DATE_PATTERN = re.compile(
    r"^(circa:|vor:|nach:)?\d{4}(-\d{2}(-\d{2})?)?(/\d{4}(-\d{2}(-\d{2})?)?)?$"
)


def is_iso_date(value) -> bool:
    return isinstance(value, str) and bool(ISO_DATE_PATTERN.match(value))


# Date routing normalization (data.md § Date notation of the source, E-102). Maps text notations to ISO
# representations before the annotation gets its value. Lossless: unrecognized
# notations stay unchanged and carry the datierung-malformed flag instead.
_RANGE_BIS = re.compile(r"^(.+?)\s+bis\s+(.+)$", re.IGNORECASE)
_FREITEXT_BEGINN = re.compile(
    r"^(?:ab|seit)\s+(\d{4}(?:-\d{2}(?:-\d{2})?)?)$", re.IGNORECASE
)


def normalize_dating(value: str) -> str:
    """Normalizes date notations per the routing table (data.md § Date notation of the source).

    - "X bis Y" → ISO time span "X/Y" (only if both sides are ISO)
    - "ab/seit YYYY" remains verbatim
    otherwise unchanged.
    """
    if not isinstance(value, str):
        return value
    s = value.strip()
    m = _RANGE_BIS.match(s)
    if m and is_iso_date(m.group(1).strip()) and is_iso_date(m.group(2).strip()):
        return f"{m.group(1).strip()}/{m.group(2).strip()}"
    return s


# Data quality flags from anmerkung signals (data-model.md § Property families, E-102). The
# vocabulary is derived from the actual anmerkung entries, not extrapolated
# (guardrail 'verify foreign terms'): "Name nicht eindeutig auffindbar",
# "Vorname fehlt"/"ohne Vornamen", "Rolle Unsicher: ..."/"(??)",
# "Tippfehler uebernommen".
def create_record_id(signatur: str, folio: str | None = None) -> str:
    """URI from Signatur (+ Folio)."""
    # UAKUG/NIM_028 → m3gim-data:NIM_028
    # UAKUG/NIM_003 + 1_1 → m3gim-data:NIM_003_1_1
    # UAKUG/NIM/PL_07 → m3gim-data:NIM_PL_07
    clean = signatur.replace("UAKUG/", "").replace("/", "_")
    if folio:
        clean = f"{clean}_{folio.replace(' ', '_')}"
    return f"m3gim-data:{clean}"


def normalize_signatur(sig: str) -> str:
    """Zero-pads the NIM Konvolut number to three digits (NIM_11 -> NIM_011).

    The Verknuepfungen table records a Konvolut with two digits, the Objekte
    table with three; without alignment the Verknuepfungen miss their record
    and are lost. PL_xx and other forms stay untouched.
    """
    return re.sub(r'NIM_(\d{1,3})\b',
                  lambda m: f"NIM_{int(m.group(1)):03d}", sig)


def load_index(name: str) -> pd.DataFrame | None:
    """Index loader of the pipeline, see _common.load_index."""
    return _load_index(SHEETS_DIR, name)


# Fields carrying exactly one value per identity, plus the one multi-valued
# field. M1: pass curated index fields through so ALL maintained data reaches
# the frontend. Each index type only has its own applicable columns
# (org: ort + assoziierte_person; person: lebensdaten; werk: rolle_stimme).
_INDEX_SCALAR_FIELDS = (
    "wikidata_id", "gnd_id", "anmerkung", "komponist",
    "lebensdaten", "ort", "rolle_stimme",
)
_INDEX_MULTI_FIELDS = ("assoziierte_person",)


def _index_row_values(row: pd.Series, columns) -> dict:
    """Non-empty index fields of a row as trimmed strings."""
    values = {}
    for col in _INDEX_SCALAR_FIELDS + _INDEX_MULTI_FIELDS:
        if col not in columns:
            continue
        raw = row.get(col)
        if pd.isna(raw):
            continue
        val = str(raw).strip()
        if val:
            values[col] = val
    return values


def index_id_conflicts(df: pd.DataFrame | None) -> dict[str, list[tuple[int, str]]]:
    """Identifiers an index gives to different names: id → [(source row, name)].

    Such an identifier denotes no single entity and therefore cannot establish
    identity (E-301). A row without a name is no evidence of a second entity.
    """
    if df is None or 'm3gim_id' not in df.columns:
        return {}
    name_col = 'name' if 'name' in df.columns else 'titel'
    if name_col not in df.columns:
        return {}
    rows_by_id: dict[str, list[tuple[int, str]]] = {}
    for row_idx, row in df.iterrows():
        raw_id, name = normalize_str(row['m3gim_id']), normalize_str(row[name_col])
        if raw_id and name:
            rows_by_id.setdefault(raw_id, []).append((int(row_idx) + 2, name))
    return {raw_id: rows for raw_id, rows in rows_by_id.items()
            if len({name.lower() for _, name in rows}) > 1}


def build_index_lookup(df: pd.DataFrame) -> dict:
    """Builds the lookup dictionary: name → {wikidata_id, ...} (data.md § Identity and precedence in the index tables).

    The earlier version wrote one entry per name in source order; on equal
    names the last row won entirely. The 2026-08-31 delivery lists the fonds
    creator twice in the person index, the second row without id and without
    life dates; it thus cost the central person of the fonds her Wikidata id
    including enrichment.

    Three rules resolve this deterministically (E-152).

    Identity. An ``m3gim_id`` is the identity, unless the index gives it to
    different names (``index_id_conflicts``). Every row without a usable id
    remains an independent named mention; equal spelling alone does not attach
    it to an identified entity.

    Consolidation. Equal values of rows carrying the same explicit id are
    combined. ``assoziierte_person`` remains multi-valued and every value keeps
    its own source row.

    Collision. Different non-empty values in the same field set
    ``index_conflict``; no conflicting scalar is emitted. Two rows with the
    same name and different identities remain an unresolved name collision.
    """
    lookup: dict = {}
    if df is None:
        return lookup
    name_col = 'name' if 'name' in df.columns else 'titel'
    if name_col not in df.columns:
        return lookup
    columns = set(df.columns)
    has_id = 'm3gim_id' in columns
    is_work_index = 'komponist' in columns

    contested_ids = index_id_conflicts(df)
    groups: dict = {}
    order: list = []
    for row_idx, row in df.iterrows():
        name = normalize_str(row.get(name_col))
        if name is None:
            continue
        low = name.lower()
        ident = None
        if has_id and pd.notna(row.get('m3gim_id')):
            raw_id = str(row['m3gim_id']).strip()
            if raw_id and raw_id not in contested_ids:
                ident = ("id", raw_id)
        if ident is None:
            ident = ("row", int(row_idx), low)

        group = groups.get(ident)
        if group is None:
            group = {"name": name, "scalar": {}, "multi": {}, "conflicts": {},
                     "sources": {}}
            groups[ident] = group
            order.append(ident)

        for field, value in _index_row_values(row, columns).items():
            group["sources"].setdefault(field, []).append({
                "source": build_xlsx_source(
                    str(df.attrs.get("index_name", "Index")), int(row_idx) + 2),
                "value": source_string(row.get(field)),
            })
            if field in _INDEX_MULTI_FIELDS:
                bucket = group["multi"].setdefault(field, [])
                if value not in bucket:
                    bucket.append(value)
                continue
            previous = group["scalar"].get(field)
            if previous is None:
                group["scalar"][field] = value
            elif previous != value:
                clash = group["conflicts"].setdefault(field, [previous])
                if value not in clash:
                    clash.append(value)

    by_name: dict = {}
    for ident in order:
        group = groups[ident]
        entry = {"name": group["name"]}
        entry.update(group["scalar"])
        for field, values in group["multi"].items():
            entry[field] = "; ".join(values)
        if group["conflicts"]:
            entry["index_conflict"] = True
            entry["index_conflict_fields"] = {k: list(v) for k, v in group["conflicts"].items()}
            for field in group["conflicts"]:
                entry.pop(field, None)
        entry["_field_sources"] = group["sources"]
        entry["_index_source"] = str(df.attrs.get("index_source", ""))
        if ident[0] == "id":
            entry["m3gim_id"] = ident[1]
        by_name.setdefault(group["name"].lower(), []).append(entry)

    for low, entries in by_name.items():
        if len(entries) == 1:
            lookup[low] = entries[0]
            continue
        # Name collision: the name denotes more than one identity.
        if is_work_index:
            # The title alone is no identity. Without a composer in the
            # Verknuepfungen row the assignment stays open; a guessed composer
            # would be a fabricated statement.
            lookup[low] = {
                "name": entries[0]["name"],
                "ambiguous": True,
                "candidates": [
                    {k: v for k, v in e.items()
                     if k in ("name", "komponist", "wikidata_id", "m3gim_id")}
                    for e in entries
                ],
            }
            continue
        lookup[low] = {"name": entries[0]["name"], "ambiguous": True,
                       "candidates": entries}

    return lookup


def convert_objekt(row: pd.Series, folio_col: str | None = None,
                   xlsx_row: int | None = None) -> dict:
    """Converts an Objekt row to a JSON-LD record.

    xlsx_row: 1-based XLSX row number incl. header (= pandas idx + 2),
              attached as m3gim-ontology:xlsxSource.
    """
    sig = str(row['archivsignatur']).strip()
    folio_raw = row.get(folio_col) if folio_col else None
    folio = str(folio_raw).strip() if pd.notna(folio_raw) and str(folio_raw).strip() else None

    record = {
        "@id": create_record_id(sig, folio),
        "@type": "rico:Record",
        "rico:identifier": f"{sig} {folio}" if folio else sig
    }

    if xlsx_row is not None:
        record["m3gim-ontology:xlsxSource"] = build_xlsx_source("Objekte", xlsx_row)

    titel = normalize_str(row.get('titel'))
    if titel:
        record["rico:title"] = titel

    # rico:date is ISO-typed in the JSON schema; a malformed source value
    # (e.g. "06-09" without year) must not land there. ISO values go to
    # rico:date, non-ISO is kept losslessly as an annotation node with role
    # entstehungsdatum and marked as a source data error. The node is built
    # only after @id collision resolution in build_konvolut_hierarchy, because
    # its id carries the document's.
    date_val = clean_date(row.get('entstehungsdatum'))
    if date_val:
        if is_iso_date(date_val):
            record["rico:date"] = date_val
        else:
            record[PENDING_CREATION_DATE] = date_val

    dating_evidence = normalize_str(row.get('datierungsevidenz'))
    if dating_evidence:
        record["m3gim-ontology:datingEvidence"] = dating_evidence

    dokumenttyp = normalize_lower(row.get('dokumenttyp'))
    if dokumenttyp:
        dft = DOKUMENTTYP_TO_DFT.get(dokumenttyp)
        if dft:
            record["rico:hasDocumentaryFormType"] = {"@id": dft}
        else:
            # Without this the record silently loses its type and drops out of
            # every type-based view; name value and source cell instead.
            where = record["rico:identifier"]
            if xlsx_row is not None:
                where += f", Objekte.xlsx Zeile {xlsx_row}"
            print(f"  WARNUNG: Dokumenttyp '{dokumenttyp}' ohne Eintrag in "
                  f"DOKUMENTTYP_TO_DFT — {where}")

    sprache = normalize_str(row.get('sprache'))
    if sprache:
        record["rico:hasOrHadLanguage"] = sprache

    umfang = normalize_str(row.get('umfang'))
    if umfang:
        record["rico:hasExtent"] = umfang

    beschreibung = normalize_str(row.get('beschreibung'))
    if beschreibung:
        record["rico:scopeAndContent"] = beschreibung

    # Bearbeitungsstand (m3gim extension) — mapping in _common.py.
    # E-102: split the free-text suffix into a separate processing note,
    # the canonical status stays in m3gim-ontology:processingStatus.
    bearbeitungsstand = normalize_bearbeitungsstand(row.get('bearbeitungsstand'))
    if bearbeitungsstand:
        record["m3gim-ontology:processingStatus"] = bearbeitungsstand
    bearbeitungsnotiz = extract_bearbeitungsnotiz(row.get('bearbeitungsstand'))
    if bearbeitungsnotiz:
        record["m3gim-ontology:processingNote"] = bearbeitungsnotiz

    zugaenglichkeit = normalize_lower(row.get('zugaenglichkeit'))
    if zugaenglichkeit:
        record["m3gim-ontology:accessStatus"] = zugaenglichkeit

    scan_status = normalize_lower(row.get('scan_status'))
    if scan_status:
        record["m3gim-ontology:digitizationStatus"] = scan_status

    return record


def _record_folio(record: dict) -> str | None:
    """Folio half of a record identifier (Signatur + ' ' + Folio)."""
    parts = str(record.get("rico:identifier") or "").split(" ", 1)
    return parts[1] if len(parts) == 2 else None


def _folio_sort_key(folio: str) -> tuple:
    return tuple(int(part) for part in folio.split("_"))


def _build_folio_page_hierarchy(records: list, konvolut_members: dict) -> None:
    """Hangs the pages of a folio under one record of that folio.

    The source records a page as its own object row with the folio 13_1, 13_2
    and so on, so without the folio level the pages stand side by side and lose
    the context of the whole document. The folio record is the level RiC-O
    provides (data.md § Target model, decided and not built) and carries its pages in page order.

    Where the source holds no object row for the folio itself, the record is
    derived here and marked as derived. It stays without title and without date,
    because taking either from a page would state about the folio what the
    source states about one of its pages.
    """
    by_ident = {r["rico:identifier"]: r for r in records}
    pages_of = {}

    queue = [r for r in records if parent_folio(_record_folio(r)) is not None]
    while queue:
        record = queue.pop(0)
        signatur, folio = record["rico:identifier"].split(" ", 1)
        parent = parent_folio(folio)
        parent_ident = f"{signatur} {parent}"
        pages_of.setdefault(parent_ident, []).append(record)

        if parent_ident in by_ident:
            continue
        parent_record = {
            "@id": create_record_id(signatur, parent),
            "@type": "rico:Record",
            "rico:identifier": parent_ident,
            "m3gim-ontology:derivedFolioRecord": True,
        }
        records.append(parent_record)
        by_ident[parent_ident] = parent_record
        konvolut_members.setdefault(signatur, []).append(parent_record["@id"])
        # A derived folio can itself be a page (33_1 under 33) and then needs
        # its own parent.
        if parent_folio(parent) is not None:
            queue.append(parent_record)

    for parent_ident, pages in pages_of.items():
        pages.sort(key=lambda r: _folio_sort_key(_record_folio(r)))
        by_ident[parent_ident]["rico:hasOrHadPart"] = [
            {"@id": r["@id"]} for r in pages
        ]


def build_konvolut_hierarchy(df: pd.DataFrame, folio_col: str | None = None,
                             annotation_seen: dict | None = None
                             ) -> tuple[list, list, list]:
    """Detects Konvolute and builds the hierarchy.

    Args:
        annotation_seen: shared registry of assigned annotation @ids, so the
            nodes built here and those built in add_relations_to_records never
            settle on the same id.

    Returns:
        records: all records (single objects + folios)
        konvolute: Konvolut record sets
        annotations: annotation nodes from malformed creation datings
    """
    if annotation_seen is None:
        annotation_seen = {}
    records = []
    konvolut_members = {}  # {signatur: [record_ids]}

    for idx, row in df.iterrows():
        if pd.isna(row.get('archivsignatur')) or str(row['archivsignatur']).strip() == "":
            # A row without a Signatur cannot form an object identifier. Only
            # count it when it actually carries content, otherwise every blank
            # spreadsheet row would show up as a finding.
            if any(pd.notna(v) and str(v).strip() and str(v).strip().lower() != "nan"
                   for k, v in row.items()
                   if not str(k).startswith("_") and str(k) != "archivsignatur"):
                record_drop("Objektzeile ohne Signatur", f"Zeile {int(idx) + 2}")
            continue
        # Skip template rows
        if str(row['archivsignatur']).strip().lower() == "beispiel":
            record_drop("Objektzeile Vorlage 'beispiel'", f"Zeile {int(idx) + 2}")
            continue

        sig = str(row['archivsignatur']).strip()
        folio_raw = row.get(folio_col) if folio_col else None
        folio = str(folio_raw).strip() if pd.notna(folio_raw) and str(folio_raw).strip() else None

        # Skip empty placeholder rows (only Signatur/box_nr, no Folio, no
        # content): they are no object and, lacking a Folio, would all land on
        # the same collection @id (source artefact, e.g. NIM_137). A row with
        # Folio or with title/type/date/status stays.
        if not folio and not has_record_content(row):
            record_drop("Objektzeile ohne Folio und ohne Inhalt",
                        f"{sig} Zeile {int(idx) + 2}")
            continue

        # XLSX row number: pandas idx is 0-based, XLSX header is row 1
        record = convert_objekt(row, folio_col, xlsx_row=int(idx) + 2)
        records.append(record)

        if folio:
            if sig not in konvolut_members:
                konvolut_members[sig] = []
            konvolut_members[sig].append(record["@id"])

    _build_folio_page_hierarchy(records, konvolut_members)

    konvolute = []
    for sig, member_ids in konvolut_members.items():
        konvolut = {
            "@id": create_record_id(sig),
            "@type": "rico:RecordSet",
            "rico:hasRecordSetType": {"@id": "ric-rst:File"},
            "rico:identifier": sig,
            "rico:hasOrHadPart": [{"@id": mid} for mid in member_ids]
        }
        konvolute.append(konvolut)

    # Collision resolution (see knowledge/data.md § Compensations in the pipeline): if a Signatur has
    # both a collection row (no Folio) and Folio rows, the collection record
    # shares its @id with the record set. The collection row gets a
    # _collection suffix and is attached to the Konvolut as meta member.
    konvolut_ids = {k["@id"] for k in konvolute}
    for rec in records:
        if rec["@id"] in konvolut_ids and rec.get("@type") == "rico:Record":
            old_id = rec["@id"]
            new_id = f"{old_id}_collection"
            rec["@id"] = new_id
            konv = next(k for k in konvolute if k["@id"] == old_id)
            konv["rico:hasOrHadPart"].append({"@id": new_id})

    # Materialize malformed creation datings as annotation nodes. Only here,
    # because the node's @id carries the document's, which may have changed
    # above.
    annotations = []
    for rec in records:
        date_val = rec.pop(PENDING_CREATION_DATE, None)
        if not date_val:
            continue
        node = build_annotation(rec, annotation_seen, date=date_val,
                                role="entstehungsdatum")
        # The source cell is the date column of the same Objekte row.
        source = rec.get("m3gim-ontology:xlsxSource")
        if source:
            node["m3gim-ontology:xlsxSource"] = source
        annotations.append(node)

    _mark_unresolved_aggregates(records, konvolute)

    return records, konvolute, annotations


# Signature forms of the two Bestandsgruppen that hold single items. Everything
# else in the Hauptbestand is a Konvolut signature.
SINGLE_ITEM_SIGNATURE_MARKS = ("/PL_", "_TT_")


def _mark_unresolved_aggregates(records: list, konvolute: list) -> None:
    """Set m3gim-ontology:unresolvedAggregate on the Sammeleinheiten.

    A Hauptbestand record standing at top level without a Folio is no single
    document but a collective unit whose Folio cataloguing is still pending
    (data.md § Convolutes, folios and record identity). The frontend decided this from
    signature character patterns until 2026-09-03; the Bestandsgruppe is a
    statement of the material and belongs in the dataset.
    """
    member_ids = set()
    for konvolut in konvolute:
        for part in konvolut.get("rico:hasOrHadPart", []):
            member_ids.add(part.get("@id"))
    for record in records:
        if record.get("@id") in member_ids:
            continue
        identifier = record.get("rico:identifier") or ""
        if any(mark in identifier for mark in SINGLE_ITEM_SIGNATURE_MARKS):
            continue
        record["m3gim-ontology:unresolvedAggregate"] = True


# Numeric head of a raw finance value: leading digits with '.' (thousands)
# and ',' (decimal). Matches "1.200", "631,50", "200,00", "50000".
_AMOUNT_HEAD = re.compile(r"^\s*([\d.,]+)")


def _parse_amount_token(token: str) -> str | None:
    """Converts a raw numeric token to an xsd:decimal string.

    Convention (data-model.md § Financial layer, European): '.' is the thousands separator,
    ',' the decimal separator. A trailing comma before the currency is already
    stripped here; a remaining ',NN' is a genuine decimal fraction.
    """
    token = token.strip().rstrip(",").strip()
    if not token:
        return None
    # A dot that does not separate groups of three contradicts the convention.
    # The raw cell stays in detailValue, so no number is guessed.
    if "." in token and not re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", token):
        return None
    try:
        amount = Decimal(token.replace(".", "").replace(",", "."))
    except InvalidOperation:
        return None
    text = f"{amount:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _parse_single_monetary(segment: str) -> tuple[str | None, str | None]:
    """Splits ONE amount segment (no double amount) into (amount, currency)."""
    s = segment.strip()
    if not s:
        return None, None
    head = _AMOUNT_HEAD.match(s)
    if not head:
        # No numeric head -> not parseable as amount.
        return None, None
    num_token = head.group(1)
    rest = s[head.end():].strip()
    # An amount range is no single amount; the raw cell keeps it.
    if re.match(r"[-–]\s*\d", rest):
        return None, None
    # 'rest' may start with the currency separator (comma) -> strip it.
    rest = rest.lstrip(",").strip()
    currency = rest.rstrip(".").strip() or None
    return _parse_amount_token(num_token), currency


def parse_monetary_values(name: str) -> list[tuple[str | None, str | None]]:
    """Splits a raw finance value into a list of (amount, currency).

    Robust against the mixed notations in the source (data-model.md § Financial layer):
      - 'AMOUNT, CURRENCY'     : '4000, Esc', '1.200, DM'  (comma+space separator)
      - 'AMOUNT,DEC, CURRENCY' : '631,50, Fr.'             (decimal comma THEN separator comma)
      - 'AMOUNT,DEC CURRENCY'  : '1500,00 DM', '200,00 Belgische Francs'
                                                           (decimal comma, space, currency)
      - 'AMOUNT,CURRENCY'      : '153,DM'                  (comma without space as separator)
      - 'AMOUNT CURRENCY'      : '50000 Lire'              (space separator without comma)
      - 'AMOUNT'               : '36000', '18.000'         (no currency)
      - double amount '25, DM/45, DM' -> two independent entries.

    Per-segment strategy: detach the numeric head (digits + '.'/',') from the
    rest, read the rest as currency. A ',NN' suffix in the head is a genuine
    decimal fraction and stays part of the amount; '.' groups are thousands.
    """
    if not name:
        return [(None, None)]
    s = str(name).strip()
    if not s:
        return [(None, None)]
    # Split double amounts at '/' (data-model.md § Financial layer): each part becomes its
    # own entry with the same detailField. Only segments with a numeric head count.
    segments = [seg for seg in s.split("/") if seg.strip()]
    parsed = [_parse_single_monetary(seg) for seg in segments]
    parsed = [p for p in parsed if p[0] is not None]
    return parsed or [_parse_single_monetary(s)]


def parse_monetary_value(name: str) -> tuple[str | None, str | None]:
    """First (amount, currency) entry of a raw finance value.

    Thin wrapper around parse_monetary_values for callers/tests expecting a
    single amount (double amounts yield the first part).
    """
    return parse_monetary_values(name)[0]


def decompose_komposit_typ(typ: str) -> list[str]:
    """Decomposes a composite type: 'ort, datum' → ['ort', 'datum'].

    E-95 normalization: the typ "rolle, Vorname Nachname Saenger*in" (mostly
    Box 5) is a leaked cataloguing instruction, not a real type value. Its
    name values are real role,person pairs (e.g. "Siegfried, Bernd Aldenoff").
    We map it to the canonical composite "rolle, person" so those rows take
    the same decompose path as genuine rolle,person composites (groundwork for
    E-96 Performance/StageRole). Structural absorption, no content change.

    Underscore is an equivalent composite separator: Google Sheets dropdowns
    cannot carry a comma in the value, so the cataloguing team's dropdown
    rebuild exports "Datum, Ort" as "Datum_Ort".
    """
    parts = [t.strip().lower() for t in re.split(r"[,_]", typ)]
    # Leaked cataloguing instruction -> canonical "rolle, person".
    if (len(parts) == 2 and parts[0] == "rolle"
            and "nger" in parts[1] and parts[1].split()[:2] == ["vorname", "nachname"]):
        return ["rolle", "person"]
    # "waehrung"/"währung" is no type of its own, it belongs to the previous one
    return [p for p in parts if p not in ["waehrung", "währung"]]


def decompose_komposit_value(name: str, typen: list[str]) -> dict[str, str]:
    """Decomposes a composite value into per-type values.

    For 'ort,datum' composites like 'München, 1952-12-17':
    → {'ort': 'München', 'datum': '1952-12-17'}

    Fallback: same value for all types.
    """
    result = {t: name for t in typen}
    if not name or len(typen) < 2:
        return result

    # Pattern: "place name, YYYY..." (place + date)
    if 'ort' in typen and 'datum' in typen:
        m = re.match(r'^(.+?),\s*(\d{4}.*)$', name)
        if m:
            result['ort'] = m.group(1).strip()
            result['datum'] = clean_date(m.group(2).strip())
        else:
            # Free-text start after the comma ("Wien, ab 1956"): split at the
            # first comma while keeping the recorded qualifier verbatim.
            m2 = re.match(r'^(.+?),\s*(.+)$', name)
            if m2:
                cand = m2.group(2).strip()
                if is_iso_date(cand) or _FREITEXT_BEGINN.match(cand):
                    result['ort'] = m2.group(1).strip()
                    result['datum'] = cand

    # Pattern: "stage role, person name" (E-96, rolle,person -> Performance).
    # The first comma separates the stage role from the performer name.
    if 'rolle' in typen and 'person' in typen:
        m = re.match(r'^(.+?),\s*(.+)$', name)
        if m:
            result['rolle'] = m.group(1).strip()
            result['person'] = m.group(2).strip()

    # Pattern: "YYYY..., work title" (E-98, datum,werk -> Performance). Date
    # with leading year before the comma; without a leading year (composer-
    # instead-of-work row) 'datum' stays the raw value and fails the
    # is_iso_date gate.
    if 'datum' in typen and 'werk' in typen:
        m = re.match(r'^(\d{4}[^,]*),\s*(.+)$', name)
        if m:
            result['datum'] = clean_date(m.group(1).strip())
            result['werk'] = m.group(2).strip()

    return result


def _stage_role_slug(name: str) -> str:
    """Deterministic ASCII slug for the StageRole @id (E-96).

    ASCII because the JSON-LD @id pattern only allows [\\w/_.-] and
    JSON-Schema \\w does not match umlauts. ä/ö/ü/ß are transliterated.
    """
    s = name.strip().lower()
    for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "rolle"


def _make_stage_role(stage_roles: dict, role_name: str, rel: dict | None = None) -> str:
    """Deduplicates an m3gim-ontology:StageRole entity, returns its @id (E-96).

    The slug and source address distinguish separate witnesses of the same role.
    """
    slug = _stage_role_slug(role_name)
    source = (rel or {}).get("_source", {})
    # Freeze the legacy integer component only in the RDF identifier digest.
    # Sheet and row distinguish witnesses. The actual source keeps the full ID.
    token = str(source.get("m3gim-ontology:dataPointId", ""))
    if re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", token):
        token = str(int(token.partition(".")[0]))
    source_key = "|".join((str(source.get("m3gim-ontology:xlsxSheet", "")),
                           str(source.get("m3gim-ontology:xlsxRow", "")), token))
    suffix = hashlib.sha1(source_key.encode("utf-8")).hexdigest()[:10] if source_key else "unscoped"
    sid = f"m3gim-data:stagerole_{slug}_{suffix}"
    if sid not in stage_roles:
        node = {
            "@id": sid,
            "@type": "m3gim-ontology:StageRole",
            "rico:name": role_name.strip(),
        }
        if rel:
            node["m3gim-ontology:recordedType"] = rel.get("recordedType", rel.get("typ"))
            node["m3gim-ontology:recordedValue"] = rel.get("recordedValue", rel.get("name"))
            recorded_role = rel.get("recordedRole", rel.get("rolle"))
            if recorded_role:
                node["m3gim-ontology:recordedRole"] = recorded_role
            attach_xlsx_source(node, rel)
        stage_roles[sid] = node
    return sid


VERKNUEPFUNGEN_CSV_DIR = "verknuepfungen"


def resolve_verknuepfungen_source(base: Path) -> Path:
    """Determines the Verknuepfungen source under a source directory.

    Since E-152 the source format is the per-sheet CSV export, because the
    XLSX export converts date, Folio and bundling columns into cell types and
    fabricates precision in the process (data.md § Source format). A source
    directory without the CSV export raises. A directly passed workbook path
    is passed through unchanged, so an archived XLSX state remains readable.
    """
    base = Path(base)
    if base.is_file():
        return base
    if not base.exists():
        raise FileNotFoundError(
            f"Keine Verknuepfungsquelle unter {base}. Erwartet wird "
            f"{VERKNUEPFUNGEN_CSV_DIR}/Box_*.csv."
        )
    csv_dir = base if base.name == VERKNUEPFUNGEN_CSV_DIR else base / VERKNUEPFUNGEN_CSV_DIR
    if csv_dir.is_dir() and any(csv_dir.glob("Box_*.csv")):
        return csv_dir
    raise FileNotFoundError(
        f"Keine Verknuepfungsquelle unter {base}. Erwartet wird "
        f"{VERKNUEPFUNGEN_CSV_DIR}/Box_*.csv."
    )


def _box_order(path: Path) -> tuple:
    """Sorts Box_2 before Box_10 instead of lexicographically."""
    digits = re.findall(r"\d+", path.stem)
    return (int(digits[0]) if digits else 0, path.stem)


def _normalize_verknuepfungen_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Brings the column headers of a sheet onto the canon.

    Column 0 is always the Archivsignatur, recognized positionally because its
    header in the source is empty or a single space. The other headers are
    trimmed and lowercased; non-textual headers stay unchanged and fall
    through the column check below.

    ``data_id`` and ``datenpunkt_id`` denote the same datum and are merged.
    Four sheets of the 2026-08-31 delivery carry the second spelling; without
    the merge ``process_verknuepfungen`` never reads them and the id is lost
    silently (E-152).
    """
    rename: dict = {}
    for pos, col in enumerate(df.columns):
        if pos == 0:
            rename[col] = "archivsignatur"
        elif isinstance(col, str):
            rename[col] = col.strip().lower()
    df = df.rename(columns=rename)
    if "data_id" in df.columns:
        if "datenpunkt_id" in df.columns:
            df["datenpunkt_id"] = df["datenpunkt_id"].fillna(df["data_id"])
            df = df.drop(columns=["data_id"])
        else:
            df = df.rename(columns={"data_id": "datenpunkt_id"})
    return df


def _finish_verknuepfungen_sheet(df: pd.DataFrame, sheet: str) -> pd.DataFrame:
    """Forward-fills the Signatur and adds per-sheet provenance."""
    if "archivsignatur" in df.columns:
        df["archivsignatur"] = df["archivsignatur"].ffill()
        df["archivsignatur"] = df["archivsignatur"].map(
            lambda s: normalize_signatur(s) if isinstance(s, str) else s)
    df["_xlsx_sheet"] = sheet
    df["_xlsx_row"] = [int(i) + 2 for i in range(len(df))]
    return df


def _load_verknuepfungen_csv(directory: Path) -> list[pd.DataFrame]:
    """Reads one CSV file per sheet as text, without type inference.

    ``dtype=str`` is the load-bearing promise of this path: a Folio ``15-1``,
    an id ``1.1`` and a month value ``1956-11`` stay the text the cataloguing
    wrote.
    """
    frames = []
    for path in sorted(directory.glob("Box_*.csv"), key=_box_order):
        df = pd.read_csv(path, dtype=str, encoding="utf-8-sig",
                         keep_default_na=False, na_values=[""])
        if df.empty:
            continue
        df = _normalize_verknuepfungen_columns(df)
        # Leere Anhangspalten der Ausfuhr verwerfen.
        drop = [c for c in df.columns
                if isinstance(c, str) and c.startswith("unnamed:") and df[c].isna().all()]
        if drop:
            df = df.drop(columns=drop)
        if not {"typ", "name"}.issubset(df.columns):
            print(f"  Datei '{path.name}' uebersprungen (keine Verknuepfungs-Spalten)")
            continue
        frames.append(_finish_verknuepfungen_sheet(df, path.stem.replace("_", " ")))
    return frames


def _load_verknuepfungen_xlsx(path: Path) -> list[pd.DataFrame]:
    """Liest die Mehrblatt-Arbeitsmappe (Altpfad vor E-152)."""
    frames = []
    xl = pd.ExcelFile(path)
    for sheet in xl.sheet_names:
        df = pd.read_excel(path, sheet_name=sheet, dtype=str)
        if df.empty:
            continue
        df = _normalize_verknuepfungen_columns(df)
        # Sheets ohne Verknuepfungs-Signatur ueberspringen: der Dropdown-Umbau
        # des Erschliessungsteams fuegt dem Workbook versteckte Hilfsblaetter
        # und das Wertlistenblatt hinzu. Eine Verknuepfungszeile braucht
        # mindestens typ + name (Spalte 0 ist positionell die Signatur).
        if not {"typ", "name"}.issubset(df.columns):
            print(f"  Sheet '{sheet}' uebersprungen (keine Verknuepfungs-Spalten)")
            continue
        frames.append(_finish_verknuepfungen_sheet(df, sheet))
    return frames


def load_verknuepfungen(path: Path) -> pd.DataFrame:
    """Laedt die Verknuepfungstabelle als EINE DataFrame ueber alle Blaetter.

    Die Funktion absorbiert zwei Quellformen. Ein Quellverzeichnis mit
    ``verknuepfungen/Box_*.csv`` wird als CSV gelesen (E-152, der Regelfall
    seit 2026-08-31), und ein direkt uebergebener Dateipfad als Arbeitsmappe.
    Ein Quellverzeichnis ohne dieses Unterverzeichnis bricht ab. Der Box-Export verteilt die Verknuepfungen auf mehrere,
    inkonsistent benannte Blaetter (E-95); alle werden geladen und
    zusammengefuehrt.

    Die Provenienz ist in allen Faellen dieselbe. ``_xlsx_sheet`` traegt den
    Blattnamen der Quelle, ``_xlsx_row`` die 1-basierte Zeile inklusive
    Kopfzeile, damit ``process_verknuepfungen`` die Herkunftszeile blattgenau
    aufzeichnet.
    """
    source = resolve_verknuepfungen_source(path)
    frames = (_load_verknuepfungen_csv(source) if source.is_dir()
              else _load_verknuepfungen_xlsx(source))

    if not frames:
        return pd.DataFrame(columns=["archivsignatur", "_xlsx_sheet", "_xlsx_row"])

    # Union der Spalten ueber alle Blaetter.
    return pd.concat(frames, ignore_index=True, sort=False)


def _verk_location(df: pd.DataFrame, row, idx) -> str:
    """Sheet and row of a Verknuepfungszeile, for the drop summary."""
    sheet = "Verknuepfungen"
    if "_xlsx_sheet" in df.columns and pd.notna(row.get("_xlsx_sheet")):
        sheet = str(row.get("_xlsx_sheet"))
    if "_xlsx_row" in df.columns and pd.notna(row.get("_xlsx_row")):
        line = int(row.get("_xlsx_row"))
    else:
        line = int(idx) + 2
    return f"{sheet} Zeile {line}"


def process_verknuepfungen(df: pd.DataFrame, indices: dict) -> dict:
    """Verarbeitet Verknuepfungen und gruppiert nach Signatur.

    Returns:
        dict: {signatur_or_objekt_id: [relation_dicts]}
    """
    relations = {}

    for idx, row in df.iterrows():
        sig = row.get('archivsignatur')
        if pd.isna(sig) or str(sig).strip() == "":
            if normalize_str(row.get('name')) or normalize_lower(row.get('typ')):
                record_drop("Verknuepfungszeile ohne Signatur",
                            _verk_location(df, row, idx))
            continue
        sig_str = str(sig).strip()
        if sig_str.lower() == "beispiel":
            record_drop("Verknuepfungszeile Vorlage 'beispiel'",
                        _verk_location(df, row, idx))
            continue

        # Folio-Feld pruefen (Spalte heisst oft "Folio" in Verknuepfungen).
        # load_verknuepfungen lowercased die Header -> "folio".
        folio = None
        for col in ['folio', 'Folio', 'Unnamed: 1']:
            if col in df.columns:
                folio = row.get(col)
                break

        # Objekt-ID: signatur + folio
        objekt_id = link_record_key(sig_str, folio)

        typ = normalize_lower(row.get('typ'))
        name = normalize_str(row.get('name'))
        rolle = normalize_role(row.get('rolle'))
        recorded_type = source_string(row.get('typ')) or ""
        recorded_value = source_string(row.get('name')) or ""
        recorded_role = source_string(row.get('rolle'))
        recorded_date = source_string(row.get('datum')) if 'datum' in df.columns else None
        datum = clean_date(recorded_date)
        anmerkung = source_string(row.get('anmerkung'))

        # Join-only rows carry no statement. A type without value, role, date
        # or note is incomplete metadata and is reported below. Every other
        # source-bearing row proceeds to neutral preservation when its type is
        # absent or unsupported.
        if not any((recorded_type, recorded_value, recorded_role,
                    recorded_date, anmerkung)):
            continue
        if recorded_type and not any((recorded_value, recorded_role,
                                      recorded_date, anmerkung)):
            record_drop("Verknuepfungszeile nur mit Typ",
                        _verk_location(df, row, idx))
            continue

        if typ is None:
            # Preserve the row without assigning it a domain meaning.
            typ = "untyped"

        # Provenance: Sheet-Name + originale XLSX-Zeile + datenpunkt_id.
        # load_verknuepfungen liefert die Herkunft sheet-genau in den
        # Hilfsspalten _xlsx_sheet/_xlsx_row (Box-Export verteilt Zeilen auf
        # mehrere Sheets). Fallback auf "Verknuepfungen"/idx+2, falls die
        # Hilfsspalten fehlen (DataFrame nicht ueber load_verknuepfungen geladen).
        sheet_name = "Verknuepfungen"
        if "_xlsx_sheet" in df.columns and pd.notna(row.get("_xlsx_sheet")):
            sheet_name = str(row.get("_xlsx_sheet"))
        if "_xlsx_row" in df.columns and pd.notna(row.get("_xlsx_row")):
            xlsx_row = int(row.get("_xlsx_row"))
        else:
            xlsx_row = int(idx) + 2  # pandas idx 0-basiert, XLSX-Header in Zeile 1
        datenpunkt_id = normalize_str(row.get("datenpunkt_id"))
        source_info = build_xlsx_source(sheet_name, xlsx_row, datenpunkt_id)

        # Komposit-Typen decomponieren (Komma- und Unterstrich-Trenner).
        # Bedingungslos: decompose_komposit_typ behandelt Einzeltypen korrekt
        # ("person" -> ["person"]) und filtert einen nackten Waehrungs-Typ zur
        # leeren Liste, statt ihn als unverarbeitbare Generic-Relation zu emittieren.
        typen = decompose_komposit_typ(typ)
        # Komposit-Werte decomponieren (z.B. "München, 1952-12-17" → Ort + Datum)
        decomposed = decompose_komposit_value(name, typen) if len(typen) > 1 else {}

        # A composite heading alone does not prove that one undivided cell
        # contains both dimensions. Preserve such rows without assigning the
        # same literal to a place and a date.
        if 'ort' in typen and 'datum' in typen:
            ort_val = decomposed.get('ort')
            datum_val = decomposed.get('datum')
            explicitly_decomposed = bool(
                ort_val and datum_val
                and (ort_val != name or datum_val != name)
            )
            if not explicitly_decomposed:
                relations.setdefault(objekt_id, []).append({
                    "typ": "unmodelled_composite",
                    "name": name,
                    "rolle": rolle,
                    "anmerkung": anmerkung,
                    "_source": source_info,
                    "recordedType": recorded_type,
                    "recordedValue": recorded_value,
                    "recordedRole": recorded_role,
                })
                continue

        # Komposit ort,datum: zusaetzlich eine Annotations-Relation emittieren
        # (data.md § The link mechanism, data-model.md § Mobility perspectives). Der Annotationsknoten wird in add_relations
        # als Top-Level-Entity gebaut.
        ortdatum_ste_emitted = False
        if 'ort' in typen and 'datum' in typen and ort_val and datum_val:
            ortdatum_ste_emitted = True
            ste_rel = {
                "typ": "spatiotemporal",
                "name": ort_val,  # name wird als Event-Ort verwendet
                "ort": ort_val,
                "datum": datum_val,
                "rolle": rolle,
                "anmerkung": anmerkung,
                "_source": source_info,
                "recordedType": recorded_type,
                "recordedValue": recorded_value,
                "recordedRole": recorded_role,
            }
            # Ortsindex-Lookup, damit der Annotations-Zweig in add_relations_to_records
            # Wikidata-Enrichment (Koordinaten, Land) auf das atPlace-Subobjekt
            # anwenden kann (Mobilitaets-Atlas-Vorarbeit).
            ort_lookup = indices.get("ort", {}).get(ort_val.strip().lower())
            if ort_lookup and 'wikidata_id' in ort_lookup:
                ste_rel["wikidata_id"] = ort_lookup["wikidata_id"]
                ste_rel["_index"] = ort_lookup
            relations.setdefault(objekt_id, []).append(ste_rel)

        # Reine ort-Zeile mit Mobilitaets-Rolle -> datumslose Annotation
        # (E-97). Additiv zur flachen rico:hasOrHadLocation (kein Index-Regress):
        # der ort-Zweig in add_relations_to_records emittiert den Ort weiterhin
        # als Location, dieser Block ergaenzt das Mobilitaetsereignis. Greift nur
        # ohne Datum — mit Datum traegt bereits die Komposit-ort,datum-Annotation oben.
        if typen == ['ort'] and (rolle or '').strip().lower() in MOBILITY_PLACE_ROLES:
            mob_ort = name.strip() if name else ''
            if mob_ort:
                mob_rel = {
                    "typ": "spatiotemporal",
                    "name": mob_ort,
                    "ort": mob_ort,
                    "rolle": rolle,
                    "anmerkung": anmerkung,
                    "_source": source_info,
                    "recordedType": recorded_type,
                    "recordedValue": recorded_value,
                    "recordedRole": recorded_role,
                }
                mob_lookup = indices.get("ort", {}).get(mob_ort.lower())
                if mob_lookup and 'wikidata_id' in mob_lookup:
                    mob_rel["wikidata_id"] = mob_lookup["wikidata_id"]
                    mob_rel["_index"] = mob_lookup
                relations.setdefault(objekt_id, []).append(mob_rel)

        # Komposit rolle,person -> m3gim-ontology:Performance (Bühnenrolle + Interpret:in),
        # E-96. Die Performance wird in add_relations als Top-Level-Entity gebaut.
        is_roleperson = 'rolle' in typen and 'person' in typen
        roleperson_emitted = False
        if is_roleperson:
            rolle_val = decomposed.get('rolle')
            person_val = decomposed.get('person')
            if rolle_val and person_val:
                perf_rel = {
                    "typ": "performance",
                    "name": person_val,
                    "stageRole": rolle_val,
                    "performer": person_val,
                    "anmerkung": anmerkung,
                    "_source": source_info,
                    "recordedType": recorded_type,
                    "recordedValue": recorded_value,
                    "recordedRole": recorded_role,
                }
                p_lookup = indices.get("person", {}).get(person_val.strip().lower())
                if p_lookup and not p_lookup.get("ambiguous"):
                    perf_rel["_performer_index"] = p_lookup
                    if 'wikidata_id' in p_lookup:
                        perf_rel["performer_wikidata_id"] = p_lookup["wikidata_id"]
                relations.setdefault(objekt_id, []).append(perf_rel)
                roleperson_emitted = True

        # Komposit datum,werk -> m3gim-ontology:Performance (Aufführung eines Werks), E-98.
        # Werk nur über den Index, nie literale Q-ID/Rohstring. Komponist-statt-
        # Werk-Zeilen (kein führendes Jahr) fallen am is_iso_date-Gate raus.
        is_datumwerk = 'datum' in typen and 'werk' in typen
        datumwerk_emitted = False
        if is_datumwerk:
            datum_val = decomposed.get('datum')
            werk_val = decomposed.get('werk')
            if datum_val and werk_val and is_iso_date(datum_val):
                perf_rel = {
                    "typ": "performance",
                    "name": werk_val,
                    "performanceOf": werk_val,
                    "auffuehrungsdatum": datum_val,
                    "anmerkung": anmerkung,
                    "_source": source_info,
                    "recordedType": recorded_type,
                    "recordedValue": recorded_value,
                    "recordedRole": recorded_role,
                }
                w_lookup = indices.get("werk", {}).get(werk_val.strip().lower())
                if w_lookup and not w_lookup.get("ambiguous"):
                    perf_rel["_work_index"] = w_lookup
                    if 'wikidata_id' in w_lookup:
                        perf_rel["work_wikidata_id"] = w_lookup["wikidata_id"]
                relations.setdefault(objekt_id, []).append(perf_rel)
                datumwerk_emitted = True

        if ((is_roleperson and not roleperson_emitted)
                or (is_datumwerk and not datumwerk_emitted)):
            relations.setdefault(objekt_id, []).append({
                "typ": "unmodelled_composite", "name": name,
                "rolle": rolle, "anmerkung": anmerkung,
                "recordedType": recorded_type, "recordedValue": recorded_value,
                "recordedRole": recorded_role, "_source": source_info,
            })

        for t in typen:
            # Einzelteile der Performance-Komposite nicht zusätzlich emittieren —
            # die n-äre Performance trägt sie (E-96/E-98).
            if is_roleperson and t in ('rolle', 'person'):
                continue
            if is_datumwerk and t in ('datum', 'werk'):
                continue
            # ort,datum: der Datums-Teil ist bereits im Annotationsknoten
            # (atDate) repraesentiert — nicht zusaetzlich als eigene
            # Datumsannotation emittieren (data.md § The link mechanism: eine Repraesentation).
            # Der Orts-Teil bleibt als rico:hasOrHadLocation erhalten.
            if ortdatum_ste_emitted and t == 'datum':
                continue
            rel_name = decomposed.get(t, name) if decomposed else name
            rel = {
                "typ": t,
                "name": rel_name,
                "rolle": rolle,
                "datum": decomposed.get('datum', datum) if t == 'datum' else datum,
                "anmerkung": anmerkung,
                "_source": source_info,
                "recordedType": recorded_type,
                "recordedValue": recorded_value,
                "recordedRole": recorded_role,
            }

            # Wikidata-URI aus Index anreichern
            index_map = {
                'person': 'person',
                'institution': 'organisation',
                'ort': 'ort',
                'werk': 'werk'
            }
            if t in index_map and rel_name:
                # The decomposed value is the key, not the raw cell: an
                # "ort, datum" composite carries "Wien, 1957-09-07" there, which
                # matches no index row, so the place half of every such row lost
                # its identifier and with it its coordinates, while the
                # annotation node of the same row carried them.
                lookup = indices.get(index_map[t], {})
                match = lookup.get(rel_name.strip().lower())
                if match and match.get("ambiguous"):
                    # Der Titel trifft mehrere Indexeintraege. Weder Q-ID noch
                    # Komponist duerfen gesetzt werden, weil beide dann von
                    # einem beliebigen der Kandidaten kaemen (E-152).
                    rel["name_ambiguous"] = True
                    match = None
                if match and 'wikidata_id' in match:
                    rel["wikidata_id"] = match["wikidata_id"]
                if match and 'komponist' in match:
                    rel["komponist"] = match["komponist"]
                if match:
                    # Kuratierte Indexfelder fuer add_relations_to_records,
                    # getrennt vom Verknuepfungs-anmerkung in rel["anmerkung"]
                    # (M1: ALLE Index-Daten ins JSON-LD).
                    rel["_index"] = match

            if objekt_id not in relations:
                relations[objekt_id] = []
            relations[objekt_id].append(rel)

    return relations


def _annotation_id(rec_local_id: str, ort: str, rolle: str, datum: str,
                   seen: dict) -> str:
    """Stabile, inhaltsbasierte Annotations-@id: Hash ueber (Ort, Rolle, Datum)
    je Record statt eines globalen Zaehlers. Das Einfuegen oder Aendern einer
    Annotation verschiebt damit keine anderen @ids mehr (frueher globaler
    Zaehler, wiederkehrender test_22-Bruch). Echte Inhaltsdubletten auf
    demselben Record bekommen ein stabiles Ordinal-Suffix in
    Auftrittsreihenfolge.

    Gehasht wird der erfasste Rollenwert und nicht das Concept, auf das er im
    Vokabular fuehrt. Sonst verschoebe jede Zusammenfuehrung im Vokabular die
    Kennungen der Knoten, die sie gar nicht betrifft.
    """
    raw = "\x1f".join((ort or "", rolle or "", datum or ""))
    h = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:8]
    base = f"m3gim-data:ev_{rec_local_id}_{h}"
    n = seen.get(base, 0) + 1
    seen[base] = n
    return base if n == 1 else f"{base}-{n}"


def build_annotation(record: dict, seen: dict, place: dict | None = None,
                     date: str | None = None, role=None) -> dict:
    """Baut einen Annotationsknoten und haengt ihn an das Dokument.

    Der Knoten traegt seinen Wert in m3gim-ontology:atPlace, in
    m3gim-ontology:atDate oder in beiden und seine erfasste Rolle in
    m3gim-ontology:role. Fehlt der Ort, ist es eine reine Datierung; fehlt das
    Datum, eine reine Verortung. Der Rueckverweis auf das Dokument ist
    Provenienz: das Dokument bezeugt die Annotation.

    Der Aufrufer haengt den Knoten in die Graph-Liste; hier entsteht nur die
    Kante am Dokument, damit @id-Vergabe und Kante nicht auseinanderlaufen.
    """
    rec_local_id = record["@id"].split(":", 1)[-1]
    place_name = place.get("name") if place else None
    node = {
        "@id": _annotation_id(rec_local_id, place_name, role, date, seen),
        "@type": "m3gim-ontology:Annotation",
        "agrelon:metadataProvenance": {"@id": record["@id"]},
    }
    if place:
        node["m3gim-ontology:atPlace"] = place
    if date:
        node["m3gim-ontology:atDate"] = date
    attach_role(node, role)
    record.setdefault("m3gim-ontology:hasAnnotation", []).append({"@id": node["@id"]})
    return node


def _attach_index_fields(entry: dict, rel: dict, typ: str):
    """Haengt kuratierte Indexfelder (rel['_index']) als m3gim-ontology:-Properties an
    die Entitaet. Eigener Namespace, additiv zum Loader; getrennt vom
    Verknuepfungs-anmerkung. data-model.md § Property families.

    person: anmerkung -> indexNote (Beruf), lebensdaten -> lifespan.
    institution: ort -> headquarters, assoziierte_person -> keyContact, anmerkung -> indexNote.
    werk: rolle_stimme -> sungPart (von Malaniuk gesungene Partie), anmerkung -> indexNote.
    """
    idx = rel.get("_index")
    if not idx:
        return
    note = idx.get("anmerkung")
    emitted = {}
    if typ == "person":
        if note:
            entry["m3gim-ontology:indexNote"] = note
            emitted["m3gim-ontology:indexNote"] = "anmerkung"
        if idx.get("lebensdaten"):
            entry["m3gim-ontology:lifespan"] = idx["lebensdaten"]
            emitted["m3gim-ontology:lifespan"] = "lebensdaten"
    elif typ == "institution":
        if idx.get("ort"):
            entry["m3gim-ontology:headquarters"] = idx["ort"]
            emitted["m3gim-ontology:headquarters"] = "ort"
        if idx.get("assoziierte_person"):
            entry["m3gim-ontology:keyContact"] = idx["assoziierte_person"]
            emitted["m3gim-ontology:keyContact"] = "assoziierte_person"
        if note:
            entry["m3gim-ontology:indexNote"] = note
            emitted["m3gim-ontology:indexNote"] = "anmerkung"
    elif typ == "werk":
        if idx.get("komponist") and entry.get("composer"):
            emitted["composer"] = "komponist"
        if idx.get("rolle_stimme"):
            entry["m3gim-ontology:sungPart"] = idx["rolle_stimme"]
            emitted["m3gim-ontology:sungPart"] = "rolle_stimme"
        if note:
            entry["m3gim-ontology:indexNote"] = note
            emitted["m3gim-ontology:indexNote"] = "anmerkung"
    for prop, field in emitted.items():
        for witness in idx.get("_field_sources", {}).get(field, []):
            entry.setdefault("m3gim-ontology:propertySource", []).append({
                "m3gim-ontology:sourceProperty": prop,
                "m3gim-ontology:sourceKind": "index",
                "m3gim-ontology:sourceValue": witness["value"],
                "dcterms:source": {"@id": idx.get("_index_source", "")},
                "m3gim-ontology:xlsxSource": witness["source"],
            })
    _attach_authority_source(entry, idx)


def _attach_authority_source(entry: dict, idx: dict | None) -> None:
    if (not idx or "m3gim-ontology:authorityReference" not in entry
            or not idx.get("wikidata_id")):
        return
    sources = idx.get("_field_sources", {}).get("wikidata_id", [])
    if sources:
        for witness in sources:
            entry.setdefault("m3gim-ontology:propertySource", []).append({
                "m3gim-ontology:sourceProperty": "m3gim-ontology:authorityReference",
                "m3gim-ontology:sourceKind": "index",
                "m3gim-ontology:sourceValue": witness["value"],
                "dcterms:source": {"@id": idx.get("_index_source", "")},
                "m3gim-ontology:xlsxSource": witness["source"],
            })
    elif idx.get("_manual_authority"):
        qid = idx["_manual_authority"]
        entry.setdefault("m3gim-ontology:propertySource", []).append({
            "m3gim-ontology:sourceProperty": "m3gim-ontology:authorityReference",
            "m3gim-ontology:sourceKind": "wikidata",
            "m3gim-ontology:sourceValue": qid,
            "dcterms:source": {"@id": f"http://www.wikidata.org/entity/{qid}"},
        })


def _attach_recorded_fields(node: dict, rel: dict) -> None:
    node["m3gim-ontology:recordedType"] = rel.get("recordedType") or ""
    node["m3gim-ontology:recordedValue"] = rel.get("recordedValue") or ""
    role = rel.get("recordedRole", rel.get("rolle"))
    if role:
        node["m3gim-ontology:recordedRole"] = role


def _rel_location(rel: dict) -> str | None:
    """Sheet and row a relation came from, for the drop summary."""
    source = rel.get("_source") or {}
    sheet = source.get("m3gim-ontology:xlsxSheet")
    line = source.get("m3gim-ontology:xlsxRow")
    return f"{sheet} Zeile {line}" if sheet and line else None


class _RelationContext:
    """Zustand eines add_relations_to_records-Laufs, geteilt mit den Handlern.

    Traegt die ueber alle Records geteilten Register (Annotationen,
    Performances, StageRoles, Enrichment) und die je Record gesammelten
    Kanten. Der Zaehler der Performance-@ids laeuft bewusst ueber den ganzen
    Lauf und nicht je Record.
    """

    def __init__(self, enrichment_data: dict, stage_roles: dict,
                 annotation_seen: dict, authority_labels: dict):
        self.enrichment_data = enrichment_data
        self.authority_labels = authority_labels
        self.stage_roles = stage_roles
        self.annotation_seen = annotation_seen
        self.annotations = []
        self.performances = []
        self.perf_counter = 0
        self.record = None
        self.agents = []
        self.locations = []
        self.subjects = []
        self.creation_dates = []  # Entstehungsdatierung -> rico:creationDate
        self.mentions = []
        self.record_performances = []

    def start_record(self, record: dict) -> None:
        self.record = record
        self.agents = []
        self.locations = []
        self.subjects = []
        self.creation_dates = []
        self.mentions = []
        self.record_performances = []

    def next_performance_id(self) -> str:
        self.perf_counter += 1
        rec_local_id = self.record["@id"].split(":", 1)[-1]
        return f"m3gim-data:perf_{rec_local_id}_{self.perf_counter}"

    def add_detail(self, detail_entry: dict) -> None:
        self.record.setdefault("m3gim-ontology:hasDetail", []).append(detail_entry)

    def add_performance(self, perf: dict) -> None:
        self.performances.append(perf)
        self.record_performances.append(perf)
        self.record.setdefault("m3gim-ontology:hasPerformance", []).append(
            {"@id": perf["@id"]}
        )


def _rel_person(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    rolle_lower = (rel.get("rolle") or "").lower()
    _attach_index_fields(entry, rel, "person")
    if rolle_lower in ["erwähnt", "erwaehnt", "erwähnt"]:
        ctx.mentions.append(entry)
    else:
        entry["@type"] = "rico:Person"
        ctx.agents.append(entry)


def _rel_institution(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    entry["@type"] = "rico:CorporateBody"
    _attach_index_fields(entry, rel, "institution")
    ctx.agents.append(entry)


def _rel_ensemble(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    entry["@type"] = "rico:Group"
    ctx.agents.append(entry)


def _rel_ort(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # Skip date-like strings that leaked into locations
    if name and re.match(r'^\d{4}([-/].*)?$', name):
        record_drop("Ortszeile mit Datumswert", _rel_location(rel))
        return
    entry["@type"] = "rico:Place"
    _attach_authority_source(entry, rel.get("_index"))
    # Komposit "ort,datum" vererbt die Rolle an beide Haelften.
    # Eine Datumsrolle (erscheinungsdatum, auffuehrung, ...) gehoert
    # semantisch nur zum Datum-Teil — am Ort produziert sie im UI
    # Etiketten wie "Muenchen (erscheinungsdatum)". Hier strippen,
    # damit die Rolle nur dort erscheint, wo sie aussagekraeftig ist.
    # Eine reine Ortszeile mit "Aufführung" bleibt ebenso ohne typisierte Rolle,
    # weil das Dashboard nur datierte Aufführungen zaehlt; recordedRole bleibt.
    if (rel.get("rolle") or "").strip().lower() in DATE_ONLY_ROLES:
        entry.pop("role", None)
        entry.pop("m3gim-ontology:derivedFromRole", None)
    ctx.locations.append(entry)


def _rel_werk(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    entry["@type"] = "m3gim-ontology:MusicalWork"
    if rel.get("komponist"):
        entry["composer"] = rel["komponist"]
    _attach_index_fields(entry, rel, "werk")
    ctx.subjects.append(entry)


def _rel_ereignis(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    _rel_neutral(ctx, rel, entry, name)


def _rel_rolle(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # Standalone-Bühnenrolle (ohne Interpret:in) -> m3gim-ontology:Performance
    # mit nur hasStageRole; löst das alte Attribut hasPerformanceRole ab (E-96).
    perf_id = ctx.next_performance_id()
    perf = {
        "@id": perf_id,
        "@type": "m3gim-ontology:Annotation",
        "m3gim-ontology:hasStageRole": {"@id": _make_stage_role(ctx.stage_roles, name, rel)},
    }
    if rel.get("anmerkung"):
        perf["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(perf, rel)
    _attach_recorded_fields(perf, rel)
    ctx.add_performance(perf)


def _rel_datum(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    date_val = clean_date(rel.get("datum") or name)
    if not date_val:
        record_drop("Datumszeile ohne verwertbaren Wert", _rel_location(rel))
        return
    # Datums-Routing (data.md § Date notation of the source, E-102): Textnotationen erst auf
    # ISO normalisieren ("X bis Y" → TimeSpan); textual qualifiers stay verbatim.
    date_val = normalize_dating(date_val)
    rolle_key = (rel.get("rolle") or "").strip().lower()
    if rolle_key == CREATION_DATE_ROLE and is_iso_date(date_val):
        # Die reine Entstehungsdatierung des Dokuments steht am
        # Dokument selbst, auf dem RiC-O-Term rico:creationDate.
        ctx.creation_dates.append(date_val)
    # Jeder andere Datumswert wird ein Annotationsknoten mit
    # m3gim-ontology:atDate und seiner erfassten Rolle. Kein
    # Property-Name traegt mehr eine Rolle.
    annotation = build_annotation(ctx.record, ctx.annotation_seen,
                                  date=date_val, role=rolle_key or None)
    if rel.get("anmerkung"):
        annotation["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(annotation, rel)
    _attach_recorded_fields(annotation, rel)
    ctx.annotations.append(annotation)


def _rel_detail(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # Schicht-3-Detail als strukturiertes Objekt
    detail_entry = {
        "@type": "m3gim-ontology:Annotation",
        "m3gim-ontology:detailField": name
    }
    if rel.get("rolle"):
        detail_entry["m3gim-ontology:detailValue"] = rel["rolle"]
    if rel.get("anmerkung"):
        detail_entry["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(detail_entry, rel)
    _attach_recorded_fields(detail_entry, rel)
    ctx.add_detail(detail_entry)


def _rel_neutral(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    detail = {
        "@type": "m3gim-ontology:Annotation",
        "m3gim-ontology:detailField": rel.get("recordedType") or "",
        "m3gim-ontology:detailValue": rel.get("recordedValue") or "",
    }
    _attach_recorded_fields(detail, rel)
    if rel.get("anmerkung"):
        detail["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(detail, rel)
    ctx.add_detail(detail)


def _rel_spatiotemporal(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # Komposit ort,datum bzw. datumslose Mobilitaets-Ortsrolle
    # (E-97) als Annotationsknoten mit Rueckverweis.
    # Vertragsstatus ("nicht eingehalten") ist keine Rolle,
    # sondern eine spaltenweit durchgereichte Vertragsmarkierung
    # (data-model.md § Financial layer). Vor @id-Hash UND Rolle herausfiltern, damit
    # beide konsistent bleiben (test_35 leitet die @id aus dem Output ab).
    ste_role = rel.get("rolle")
    if ste_role and ste_role.strip().lower() in CONTRACT_STATUS_ROLES:
        ste_role = None
    # atPlace: wie reguläre rico:Place-Entries mit Q-ID + Enrichment
    # anreichern, sobald Reconciliation einen Treffer liefert.
    place_entry = {"name": rel["ort"]}
    wid = rel.get("wikidata_id", "")
    if wid and re.match(r'^Q\d+$', wid):
        place_entry["m3gim-ontology:authorityReference"] = {"@id": f"wd:{wid}"}
        enrich = ctx.enrichment_data.get(wid, {}).get("properties", {})
        if enrich:
            _inject_enrichment(place_entry, enrich, wid, ctx.authority_labels)
        _attach_authority_source(place_entry, rel.get("_index"))
    # Der Rueckverweis auf den Record ist Provenienz (der Record
    # dokumentiert die Annotation); rico:isAssociatedWithRecord
    # existiert in RiC-O 1.1 nicht (E-103). data-model.md § Mobility perspectives.
    ev = build_annotation(ctx.record, ctx.annotation_seen, place=place_entry,
                          date=rel.get("datum"), role=ste_role)
    if rel.get("anmerkung"):
        ev["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(ev, rel)
    _attach_recorded_fields(ev, rel)
    ctx.annotations.append(ev)


def _rel_performance(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # n-äre m3gim-ontology:Performance aus rolle,person (E-96) bzw. datum,werk
    # (E-98) als Top-Level-Entity mit Rückverweis am Record.
    perf_id = ctx.next_performance_id()
    perf = {"@id": perf_id, "@type": "m3gim-ontology:Annotation"}
    if rel.get("stageRole"):
        perf["m3gim-ontology:hasStageRole"] = {
            "@id": _make_stage_role(ctx.stage_roles, rel["stageRole"], rel)
        }
    if rel.get("performer"):
        performer = {"name": rel["performer"], "@type": "rico:Person"}
        pwid = rel.get("performer_wikidata_id", "")
        if pwid and re.match(r'^Q\d+$', pwid):
            performer["m3gim-ontology:authorityReference"] = {"@id": f"wd:{pwid}"}
            pen = ctx.enrichment_data.get(pwid, {}).get("properties", {})
            if pen:
                _inject_enrichment(performer, pen, pwid, ctx.authority_labels)
        _attach_index_fields(
            performer, {"_index": rel.get("_performer_index")}, "person")
        perf["m3gim-ontology:hasPerformer"] = performer
    if rel.get("performanceOf"):
        work = {"name": rel["performanceOf"], "@type": "m3gim-ontology:MusicalWork"}
        wwid = rel.get("work_wikidata_id", "")
        if wwid and re.match(r'^Q\d+$', wwid):
            work["m3gim-ontology:authorityReference"] = {"@id": f"wd:{wwid}"}
            wen = ctx.enrichment_data.get(wwid, {}).get("properties", {})
            if wen:
                _inject_enrichment(work, wen, wwid, ctx.authority_labels)
        work_index = rel.get("_work_index")
        if work_index and work_index.get("komponist"):
            work["composer"] = work_index["komponist"]
        _attach_index_fields(work, {"_index": work_index}, "werk")
        perf["m3gim-ontology:performanceOf"] = work
    if rel.get("auffuehrungsdatum"):
        perf["m3gim-ontology:atDate"] = rel["auffuehrungsdatum"]
    if rel.get("anmerkung"):
        perf["rico:generalDescription"] = rel["anmerkung"]
    attach_xlsx_source(perf, rel)
    _attach_recorded_fields(perf, rel)
    ctx.add_performance(perf)


def _rel_finanz(ctx: _RelationContext, rel: dict, entry: dict, name: str) -> None:
    # Finanz-Informationen als Detailangabe (data-model.md § Financial layer).
    # Doppelbetrag ('25, DM/45, DM') -> zwei Detailangaben mit
    # gleichem detailField (parse_monetary_values).
    feld = rel["typ"]
    for amount, currency in parse_monetary_values(name):
        detail_entry = {
            "@type": "m3gim-ontology:Annotation",
            "m3gim-ontology:detailField": feld,
            "m3gim-ontology:detailValue": name,
        }
        attach_role(detail_entry, rel.get("rolle"))
        if rel.get("anmerkung"):
            detail_entry["rico:generalDescription"] = rel["anmerkung"]
        if amount is not None:
            detail_entry["m3gim-ontology:monetaryAmount"] = {
                "@value": amount,
                "@type": "xsd:decimal",
            }
        if currency:
            detail_entry["m3gim-ontology:currency"] = currency
        attach_xlsx_source(detail_entry, rel)
        _attach_recorded_fields(detail_entry, rel)
        ctx.add_detail(detail_entry)


# Dispatch ueber den Relationstyp. Loest die elif-Kaskade ab, die mit jedem
# neuen Typ laenger wurde (Review 2026-07-18, Punkt 4). Ein Typ ohne Eintrag
# erzeugt nichts und wird als Verwurf gezaehlt.
RELATION_HANDLERS = {
    "person": _rel_person,
    "institution": _rel_institution,
    "ensemble": _rel_ensemble,
    "ort": _rel_ort,
    "werk": _rel_werk,
    "ereignis": _rel_ereignis,
    "aktivitaet": _rel_neutral,
    "aktivität": _rel_neutral,
    "dokument": _rel_neutral,
    "rolle": _rel_rolle,
    "datum": _rel_datum,
    "detail": _rel_detail,
    "spatiotemporal": _rel_spatiotemporal,
    "performance": _rel_performance,
    "ausgaben": _rel_finanz,
    "einnahmen": _rel_finanz,
    "summe": _rel_finanz,
}


# Handler keys the pipeline assigns itself; the source cannot record them.
_INTERNAL_RELATION_TYPES = frozenset({"spatiotemporal", "performance"})
# Composite headings with a decomposition rule (data.md § Composite link types).
COMPOSITE_LINK_TYPES = frozenset({
    frozenset({"ort", "datum"}),
    frozenset({"datum", "werk"}),
    frozenset({"rolle", "person"}),
    frozenset({"ereignis", "ort", "datum"}),
})


def is_supported_link_type(typ: str) -> bool:
    """Does the pipeline process this recorded link type by a rule of its own?

    validate.py reads the answer from here, so both steps accept the same
    values. Any other type is still preserved as a neutral statement, but it is
    a finding for the cataloguing team.
    """
    parts = decompose_komposit_typ(typ)
    if len(parts) > 1:
        return frozenset(parts) in COMPOSITE_LINK_TYPES
    return bool(parts) and parts[0] in RELATION_HANDLERS.keys() - _INTERNAL_RELATION_TYPES


def add_relations_to_records(records: list, relations: dict,
                             enrichment_data: dict | None = None,
                             stage_roles: dict | None = None,
                             annotation_seen: dict | None = None,
                             authority_labels: dict | None = None) -> tuple[list, list]:
    """Fuegt Verknuepfungen als RiC-O/m3gim Properties zu Records hinzu.

    Returns:
        (annotations, performances): Top-Level-Entities, die dem Graph
        hinzugefuegt werden. StageRole-Entitäten werden in das geteilte
        ``stage_roles``-Registry dedupliziert (E-96/E-98), Annotations-@ids in
        das geteilte ``annotation_seen``-Registry.
    """
    ctx = _RelationContext(
        enrichment_data if enrichment_data is not None else {},
        stage_roles if stage_roles is not None else {},
        annotation_seen if annotation_seen is not None else {},
        authority_labels if authority_labels is not None else {},
    )
    for record in records:
        identifier = record.get("rico:identifier")
        if not identifier or identifier not in relations:
            continue

        ctx.start_record(record)

        for rel in relations[identifier]:
            t = rel["typ"]
            name = rel.get("name")
            if not name:
                _rel_neutral(ctx, rel, {}, "")
                continue

            # Basis-Entry mit Name
            entry = {"name": name}
            wid = rel.get("wikidata_id", "")
            if wid and re.match(r'^Q\d+$', wid):
                entry["m3gim-ontology:authorityReference"] = {"@id": f"wd:{wid}"}
                # Enrichment-Properties injizieren
                enrich = ctx.enrichment_data.get(wid, {}).get("properties", {})
                if enrich:
                    _inject_enrichment(entry, enrich, wid, ctx.authority_labels)
            attach_role(entry, rel.get("rolle"))
            attach_xlsx_source(entry, rel)
            _attach_recorded_fields(entry, rel)
            if rel.get("anmerkung"):
                entry["rico:generalDescription"] = rel["anmerkung"]
            # E-102: Datenqualitaets-Flag aus anmerkung-Signal an die Entitaet,
            # auf die sich die Unsicherheit bezieht (person/institution/ort/werk).
            # E-152: Ein im Index mehrdeutiger Name ist eine Unsicherheit ueber
            # die Entitaet und steht an derselben Property wie die aus der
            # Anmerkung abgeleiteten Signale. Der Feldkonflikt der
            # Indexverdichtung steht nicht hier, sondern im Validierungsreport;
            # er betrifft im Bestand ausschliesslich die Anmerkungsspalte und
            # sagt nichts ueber die Entitaet im Dokument aus.

            # Preserve unmodelled types as source statements (E-301).
            handler = RELATION_HANDLERS.get(t, _rel_neutral)
            handler(ctx, rel, entry, name)

        # Erwähnte Personen → rico:hasOrHadSubject (statt einer eigenen Kante)
        # Sie werden als rico:Person mit role "erwähnt" modelliert
        for m in ctx.mentions:
            m["@type"] = "rico:Person"
            ctx.subjects.append(m)

        # Properties setzen (nur wenn nicht leer)
        if ctx.agents:
            record["m3gim-ontology:hasAssociatedAgent"] = (
                ctx.agents if len(ctx.agents) > 1 else ctx.agents[0]
            )
        if ctx.locations:
            record["rico:hasOrHadLocation"] = (
                ctx.locations if len(ctx.locations) > 1 else ctx.locations[0]
            )
        if ctx.subjects:
            record["rico:hasOrHadSubject"] = (
                ctx.subjects if len(ctx.subjects) > 1 else ctx.subjects[0]
            )
        if ctx.creation_dates:
            record["rico:creationDate"] = (
                ctx.creation_dates if len(ctx.creation_dates) > 1
                else ctx.creation_dates[0]
            )

    return ctx.annotations, ctx.performances


def normalize_containers(records: list) -> None:
    """Einelementige Sammelkanten auf ihren einzigen Wert zurueckfuehren.

    Laeuft ueber alle Records und Konvolute in einem Durchgang, weil die
    Annotationen eines Dokuments aus zwei Quellen kommen, den Objektzeilen und
    den Verknuepfungszeilen.
    """
    for record in records:
        for prop in ("m3gim-ontology:hasDetail", "m3gim-ontology:hasAnnotation",
                     "m3gim-ontology:hasPerformance"):
            values = record.get(prop)
            if isinstance(values, list) and len(values) == 1:
                record[prop] = values[0]


# ---------------------------------------------------------------------------
# Enrichment-Injection
# ---------------------------------------------------------------------------

_BARE_QID = re.compile(r"Q\d+")


def _authority_label(item: dict, labels: dict) -> str | None:
    """Readable label of a cached Wikidata value, never its bare identifier.

    A failed label request leaves the Q-id in the label field of the cache.
    ``labels`` holds the Wikidata labels of approved matches and fills that gap;
    without one the value has no readable form and is left out.
    """
    label = item.get("label") or item.get("qid") or ""
    if _BARE_QID.fullmatch(label):
        return labels.get(label)
    return label or None


def _inject_enrichment(entry: dict, props: dict, qid: str | None = None,
                       labels: dict | None = None):
    """Injiziert Wikidata-Enrichment-Properties in eine Entitaet.

    ``sourceValue`` behaelt den Cache-Wert, auch wo das Etikett aus ``labels``
    kommt.

    Die Datumswerte laufen durch ``strip_zero_date_padding``, weil der
    Enrichment-Cache aus einem Lauf vor der Praezisions-Normalisierung stammen
    kann und die Wikidata-Nullform sonst in den Datensatz durchschlaegt (E-132).
    """
    labels = labels or {}

    def set_label(target: str, source_key: str) -> None:
        item = props.get(source_key)
        if isinstance(item, dict) and (label := _authority_label(item, labels)):
            entry[target] = label

    # Personen
    if "occupation" in props:
        occupations = [label for o in props["occupation"]
                       if isinstance(o, dict) and (label := _authority_label(o, labels))]
        if occupations:
            entry["gndo:professionOrOccupationAsLiteral"] = occupations
    if "voiceType" in props:
        items = props["voiceType"]
        voice = items[0] if isinstance(items, list) and items else items
        if isinstance(voice, dict):
            if label := _authority_label(voice, labels):
                entry["m3gim-ontology:voiceType"] = label
        elif voice:
            entry["m3gim-ontology:voiceType"] = str(voice)
    if "birthDate" in props:
        entry["schema:birthDate"] = strip_zero_date_padding(props["birthDate"])
    if "deathDate" in props:
        entry["schema:deathDate"] = strip_zero_date_padding(props["deathDate"])
    set_label("schema:birthPlace", "birthPlace")
    set_label("schema:deathPlace", "deathPlace")

    # Orte
    if "coordinates" in props:
        coords = props["coordinates"]
        if isinstance(coords, dict) and "lat" in coords:
            entry["geo:lat"] = coords["lat"]
            entry["geo:long"] = coords["lon"]
    set_label("m3gim-ontology:country", "country")

    # Werke
    set_label("m3gim-ontology:wdComposer", "composer")
    if isinstance(props.get("genre"), list):
        genres = [label for g in props["genre"]
                  if isinstance(g, dict) and (label := _authority_label(g, labels))]
        if genres:
            entry["m3gim-ontology:wdGenre"] = genres
    else:
        set_label("m3gim-ontology:wdGenre", "genre")
    if "premiereDate" in props:
        entry["m3gim-ontology:wdPremiereDate"] = strip_zero_date_padding(props["premiereDate"])
    if "publicationDate" in props:
        entry["m3gim-ontology:wdPublicationDate"] = strip_zero_date_padding(props["publicationDate"])

    # Organisationen
    set_label("m3gim-ontology:wdLocation", "location")
    if "inception" in props:
        entry["m3gim-ontology:wdInception"] = strip_zero_date_padding(props["inception"])

    if qid:
        source_map = {
            "occupation": "gndo:professionOrOccupationAsLiteral",
            "voiceType": "m3gim-ontology:voiceType",
            "birthDate": "schema:birthDate", "deathDate": "schema:deathDate",
            "birthPlace": "schema:birthPlace", "deathPlace": "schema:deathPlace",
            "coordinates": ("geo:lat", "geo:long"),
            "country": "m3gim-ontology:country",
            "composer": "m3gim-ontology:wdComposer",
            "genre": "m3gim-ontology:wdGenre",
            "premiereDate": "m3gim-ontology:wdPremiereDate",
            "publicationDate": "m3gim-ontology:wdPublicationDate",
            "location": "m3gim-ontology:wdLocation",
            "inception": "m3gim-ontology:wdInception",
        }
        for source_key, target in source_map.items():
            if source_key not in props:
                continue
            for prop in target if isinstance(target, tuple) else (target,):
                if prop in entry:
                    raw = props[source_key]
                    if prop == "geo:lat":
                        source_value = raw["lat"]
                    elif prop == "geo:long":
                        source_value = raw["lon"]
                    elif source_key in {"occupation", "genre"}:
                        source_value = [
                            item.get("label", item.get("qid", ""))
                            for item in (raw if isinstance(raw, list) else [raw])
                            if isinstance(item, dict)
                        ]
                    elif source_key == "voiceType":
                        item = raw[0] if isinstance(raw, list) else raw
                        source_value = (item.get("label", "")
                                        if isinstance(item, dict) else str(item))
                    elif isinstance(raw, dict):
                        source_value = raw.get("label", raw.get("qid", ""))
                    else:
                        source_value = raw
                    entry.setdefault("m3gim-ontology:propertySource", []).append({
                        "m3gim-ontology:sourceProperty": prop,
                        "m3gim-ontology:sourceKind": "wikidata",
                        "m3gim-ontology:sourceValue": source_value,
                        "dcterms:source": {"@id": f"http://www.wikidata.org/entity/{qid}"},
                    })


# ---------------------------------------------------------------------------
# Hauptfunktion
# ---------------------------------------------------------------------------

_MATCH_TYPE_TO_INDEX = {"person": "person", "org": "organisation",
                        "location": "ort", "work": "werk"}


def apply_approved_matches(matches: list, indices: dict) -> dict:
    """Attach approved Wikidata identifiers to the index lookups.

    Returns the counts ``approved``, ``applied``, ``unapproved`` and
    ``beyond_index`` and the list ``unapplied`` of (reason, match), so an
    approval that reaches no entity stays visible in the run output.
    """
    result = {"approved": 0, "applied": 0, "unapproved": 0, "beyond_index": 0,
              "unapplied": []}
    for match in matches:
        etype = _MATCH_TYPE_TO_INDEX.get(match.get("type"))
        if not etype or etype not in indices:
            if is_approved_match(match):
                result["approved"] += 1
                result["unapplied"].append(("Typ ohne Index", match))
            continue
        if not is_approved_match(match):
            result["unapproved"] += 1
            continue
        result["approved"] += 1
        name_key = match["name"].strip().lower()
        entry = indices[etype].get(name_key)
        if entry is None:
            # Since E-255 the place branch of the reconciliation reads the
            # place names of the Verknuepfungstabelle beside the place index,
            # so a place match may have no index row to attach to. The lookup
            # gains the entry instead of dropping the identifier, which cost
            # exactly those places their coordinates and kept them off the
            # Karte (AF-07). The other branches read the index alone; a match
            # of theirs without an index row comes from an earlier index state
            # and needs curation, not an automatic revival.
            if etype != "ort":
                result["unapplied"].append(("Name steht nicht im Index", match))
                continue
            entry = indices[etype][name_key] = {}
            result["beyond_index"] += 1
        if entry.get("ambiguous"):
            # The name denotes several index entries and the approval does not
            # say which one (E-152, E-301).
            result["unapplied"].append(("Name im Index mehrdeutig", match))
            continue
        if "wikidata_id" in entry:
            result["unapplied"].append(
                (f"Eintrag führt bereits {entry['wikidata_id']}", match))
            continue
        entry["wikidata_id"] = match["qid"]
        entry["_manual_authority"] = match["qid"]
        result["applied"] += 1
    return result


def print_unapplied_matches(unapplied: list) -> None:
    """List the approved matches that reached no entity, grouped by reason."""
    if not unapplied:
        return
    print(f"  WARNUNG: {len(unapplied)} Freigabe(n) nicht angewandt:")
    for reason, match in sorted(
            unapplied, key=lambda u: (u[0], str(u[1].get("type")), u[1]["name"])):
        print(f"    {reason}: {match.get('type')} '{match['name']}' ({match['qid']})")


def print_index_id_conflicts(index_name: str, df: pd.DataFrame) -> None:
    """Warn about identifiers an index gives to different names."""
    for raw_id, rows in sorted(index_id_conflicts(df).items()):
        listing = ", ".join(f"'{name}' (Zeile {line})" for line, name in rows)
        print(f"  WARNUNG: {index_name}: Kennung {raw_id} steht für verschiedene "
              f"Namen, die Zeilen bleiben getrennt: {listing}")


def main():
    """Hauptfunktion"""
    print("=" * 60)
    print("M³GIM Transform (RiC-O JSON-LD)")
    print("=" * 60)

    # Validate the complete source boundary before constructing any output.
    missing_indices = []
    loaded_indices = {}
    for name, key in [("Personenindex", "person"), ("Organisationsindex", "organisation"),
                      ("Ortsindex", "ort"), ("Werkindex", "werk")]:
        df = load_index(name)
        if df is None or df.empty:
            missing_indices.append(name)
        else:
            loaded_indices[key] = df
    if missing_indices:
        print("\nFEHLER: Pflichtindizes fehlen oder sind leer: "
              + ", ".join(missing_indices))
        return 1
    try:
        from _common import resolve_objekte_source
        objekte_path = resolve_objekte_source(SHEETS_DIR)
        verk_path = resolve_verknuepfungen_source(SHEETS_DIR)
    except FileNotFoundError as exc:
        print(f"\nFEHLER: {exc}")
        return 1

    # Indizes laden
    print("\nLade Indizes...")
    indices = {}
    for name, key in [("Personenindex", "person"), ("Organisationsindex", "organisation"),
                       ("Ortsindex", "ort"), ("Werkindex", "werk")]:
        df = loaded_indices[key]
        indices[key] = build_index_lookup(df)
        print(f"  {name}: {len(indices[key])} Eintraege")
        print_index_id_conflicts(name, df)

    # Reconciliation-Ergebnisse als Fallback laden.
    # Konservative Policy: fuzzy_low nur uebernehmen, wenn manuell approved.
    recon_path = OUTPUT_DIR / "wikidata-reconciliation.json"
    enrichment_path = OUTPUT_DIR / "wikidata-enrichment.json"
    missing_wikidata = [p for p in (recon_path, enrichment_path) if not p.exists()]
    if missing_wikidata and not ALLOW_NO_WIKIDATA:
        print("\nFEHLER: Normdatendateien fehlen im Ausgabeverzeichnis:")
        for p in missing_wikidata:
            print(f"  {p}")
        print("Ohne sie entstehen Records ohne Wikidata-Properties, also ohne "
              "Koordinaten, Lebensdaten und Berufe. Beide Dateien sind "
              "git-getrackt und liegen im normalen Klon bereit; bei einem "
              "alternativen M3GIM_OUTPUT_DIR sind sie vorher dorthin zu "
              "kopieren. Ein bewusster Lauf ohne Normdaten braucht "
              "M3GIM_ALLOW_NO_WIKIDATA=1.")
        return 1

    recon_count = 0
    recon_low_skipped = 0
    authority_labels = {}
    if recon_path.exists():
        with open(recon_path, "r", encoding="utf-8") as f:
            recon_data = json.load(f)
        matches = recon_data.get("matched", [])
        outcome = apply_approved_matches(matches, indices)
        recon_count = outcome["applied"]
        recon_low_skipped = outcome["unapproved"]
        authority_labels = {m["qid"]: m["label"] for m in matches
                            if is_approved_match(m) and m.get("label")}
        print(f"\n  Reconciliation: {recon_count} von {outcome['approved']} freigegebenen "
              f"Q-IDs angewandt aus {recon_path.name}"
              f" ({recon_low_skipped} automatische Kandidaten ohne Freigabe, "
              f"{outcome['beyond_index']} ohne Indexzeile)")
        print_unapplied_matches(outcome["unapplied"])
    else:
        print(f"\n  Reconciliation: {recon_path.name} nicht vorhanden (uebersprungen)")

    # Enrichment-Daten laden (wikidata-enrichment.json)
    enrichment_data = {}
    if enrichment_path.exists():
        with open(enrichment_path, "r", encoding="utf-8") as f:
            enrich_raw = json.load(f)
        enrichment_data = enrich_raw.get("entities", {})
        print(f"  Enrichment: {len(enrichment_data)} Entitaeten aus {enrichment_path.name}")
    else:
        print(f"  Enrichment: {enrichment_path.name} nicht vorhanden (uebersprungen)")

    # Objekte laden, CSV bevorzugt (data.md § Tables and columns, § Source format)
    print(f"\nLade {objekte_path.name}...")
    df_objekte = load_objekte(SHEETS_DIR)

    folio_col = find_object_folio_column(df_objekte)
    if folio_col:
        print(f"  Folio-Spalte erkannt: '{folio_col}'")

    # Konvolut-Hierarchie bauen. annotation_seen ist ueber alle Erzeugungs-
    # stellen geteilt, damit zwei Annotationen desselben Dokuments nie
    # dieselbe @id bekommen.
    annotation_seen = {}
    records, konvolute, annotations = build_konvolut_hierarchy(
        df_objekte, folio_col, annotation_seen)
    print(f"  {len(records)} Records, {len(konvolute)} Konvolute")

    # Verknuepfungen laden (CSV-Verzeichnis bevorzugt, E-152)
    print(f"\nLade {verk_path.name}...")
    df_verk = load_verknuepfungen(verk_path)
    sheet_names = sorted(df_verk["_xlsx_sheet"].dropna().unique().tolist()) \
        if "_xlsx_sheet" in df_verk.columns else []
    print(f"  {len(df_verk)} Zeilen aus {len(sheet_names)} Sheet(s): {sheet_names}")
    relations = process_verknuepfungen(df_verk, indices)
    total_rels = sum(len(v) for v in relations.values())
    print(f"  {total_rels} Verknuepfungen fuer {len(relations)} Objekte")

    # Folio-Join-Reparatur: Bindestrich- gegen Unterstrich-Notation.
    # Deterministisch ohne Ermessen — repariert wird nur, wenn die
    # Unterstrichform ein existierendes Objekt trifft UND die Bindestrich-
    # form keines. Spannenwerte wie "1-29" fallen nicht darunter, weil
    # "1_29" kein Objekt trifft; sie bleiben Befund fuer das Team. Die
    # Reparatur wird je Paar gemeldet und erlischt von selbst, sobald die
    # Quelle einheitlich schreibt.
    record_keys = {r["rico:identifier"] for r in records}
    known_ids = record_keys | {k["rico:identifier"] for k in konvolute}
    repaired = {}
    for objekt_id in list(relations.keys()):
        candidate = resolve_record_key(objekt_id, known_ids)
        if candidate is not None and candidate != objekt_id:
            relations.setdefault(candidate, []).extend(relations.pop(objekt_id))
            repaired[objekt_id] = candidate
    for old, new in sorted(repaired.items()):
        print(f"  Folio-Join repariert: {old} -> {new}")

    # Verknuepfungen whose object identifier hits nothing never reach a record.
    # add_relations_to_records simply skips them, so they are counted here.
    for objekt_id, rels in sorted(relations.items()):
        if objekt_id not in known_ids:
            # A composite row yields several relations but is one source row.
            for _ in {_rel_location(rel) for rel in rels}:
                record_drop("Verknuepfung ohne Objekt", objekt_id)

    # A generated RecordSet receives a link only when no catalogued Record
    # owns that signature. NIM_137 has both a collective row and a wrapper.
    targets = records + [k for k in konvolute if k["rico:identifier"] not in record_keys]
    stage_roles = {}
    record_annotations, performances = add_relations_to_records(
        targets, relations, enrichment_data, stage_roles, annotation_seen,
        authority_labels)
    annotations.extend(record_annotations)
    stage_role_nodes = list(stage_roles.values())
    normalize_containers(records + konvolute)

    # Gesamtbestand als Fonds
    fonds = {
        "@id": "m3gim-data:UAKUG_NIM",
        "@type": "rico:RecordSet",
        "rico:hasRecordSetType": {"@id": "ric-rst:Fonds"},
        "rico:identifier": "UAKUG/NIM",
        "rico:title": "Teilnachlass Ira Malaniuk",
        "rico:hasOrHadPart": []
    }

    # Konvolute gehoeren zum Fonds
    for k in konvolute:
        fonds["rico:hasOrHadPart"].append({"@id": k["@id"]})

    # Einzelobjekte (nicht in Konvoluten) gehoeren direkt zum Fonds
    konvolut_member_ids = set()
    for k in konvolute:
        for part in k.get("rico:hasOrHadPart", []):
            konvolut_member_ids.add(part["@id"])

    for r in records:
        if r["@id"] not in konvolut_member_ids:
            fonds["rico:hasOrHadPart"].append({"@id": r["@id"]})

    # SKOS-Konzepte fuer verwendete Dokumenttypen (data-model.md § Controlled vocabularies)
    dft_concepts = build_dft_concepts(records)
    role_concepts = build_role_concepts(
        [fonds] + konvolute + records + annotations + performances)

    # JSON-LD Dokument
    graph = ([fonds] + konvolute + records + dft_concepts + role_concepts
             + annotations + performances + stage_role_nodes)

    # A node of its own: any key beside @graph would turn the whole dataset
    # into a named graph (JSON-LD 1.1, named graphs).
    dataset = {
        "@id": DATASET_ID,
        "@type": "schema:Dataset",
        "m3gim-ontology:exportDate": datetime.now().isoformat(),
        "m3gim-ontology:recordCount": len(records),
        "m3gim-ontology:recordSetCount": len(konvolute),
        "m3gim-ontology:approvedManualMatches": recon_count,
        "m3gim-ontology:lowConfidenceSkipped": recon_low_skipped,
    }
    jsonld = {
        "@context": CONTEXT,
        "@graph": [dataset, *graph],
    }

    # Speichern
    output_path = OUTPUT_DIR / "m3gim.jsonld"
    atomic_write_json(output_path, jsonld)

    print()
    print("=" * 60)
    print("Export abgeschlossen")
    print(f"  Records:    {len(records)}")
    print(f"  Konvolute:  {len(konvolute)}")
    print("  Fonds:      1")
    print(f"  Graph:      {len(graph)} Entitaeten")
    print(f"  Ausgabe:    {output_path}")
    size_kb = output_path.stat().st_size / 1024
    print(f"  Groesse:    {size_kb:.1f} KB")
    print_drop_summary()
    print("=" * 60)


if __name__ == "__main__":
    sys.exit(main() or 0)
