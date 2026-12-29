#!/usr/bin/env python3
"""M3GIM coverage scout — quantifies the data coverage of a place focus.

Principle: scout first, implement later. Before a frontend view is built on a
place focus (e.g. Bayreuth), this script measures read-only which data actually
carry the focus. It mirrors the mappings of the JS loader
(docs/js/data/loader.js) so the numbers match what the frontend sees in the
store:

- Places from rico:hasOrHadLocation on the Records, city-consolidated via cityOf
  (utils/format.js), date strings filtered out as places.
- Mobility from the top-level annotations with a place
  (m3gim-ontology:atPlace / m3gim-ontology:atDate / role / geo coordinates).
- Network, roles, works from the focus Records. People are structurally split
  into actors (m3gim-ontology:hasAssociatedAgent) and mentioned subjects
  (rico:hasOrHadSubject @type rico:Person), because only the former are attested
  contributors and the latter are often composers or merely named.

Writes nothing; console report only. The coupling "person/role is in the same
Record as the place" is not identical to "attested at that place": the exact
spatiotemporal placement sits on the annotation nodes, the Record axes bundle
the wider document context.

Usage:
    python scripts/scout-coverage.py                  # default focus: Bayreuth
    python scripts/scout-coverage.py "Wien"           # other place (city level)
    python scripts/scout-coverage.py --data PATH      # other JSON-LD source
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

# Windows console: force UTF-8 (as in explore.py)
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = ROOT / "docs" / "data" / "m3gim.jsonld"
DEFAULT_FOCUS = "Bayreuth"


def ensure_list(value):
    """Value always as a list, like utils/format.js ensureArray."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def node_type(node):
    t = node.get("@type")
    return ",".join(t) if isinstance(t, list) else t


def role_label(node):
    """Display text of a node's role, from the carried prefLabel."""
    role = node.get("role")
    if isinstance(role, dict):
        return role.get("skos:prefLabel", "")
    return role or ""


def city_of(name):
    """City level like utils/format.js cityOf, the part before the first comma."""
    if not name:
        return name
    s = str(name)
    i = s.find(",")
    return (s if i == -1 else s[:i]).strip()


def is_date_like(name):
    """Loader skips places whose name starts with four digits (\\d{4}...)."""
    return len(str(name)) >= 4 and str(name)[:4].isdigit()


def load_graph(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data.get("@graph", []), data


def authority_id(node):
    """Wikidata reference of a local mention (E-301), or None."""
    qid = (node.get("m3gim-ontology:authorityReference") or {}).get("@id")
    return qid if str(qid or "").startswith("wd:") else None


def build_mobility_events(graph):
    """Mirrors loader.js indexMobilityEvent (top-level annotations)."""
    events = {}
    for node in graph:
        if node_type(node) != "m3gim-ontology:Annotation":
            continue
        place = node.get("m3gim-ontology:atPlace") or {}
        events[node["@id"]] = {
            "place": place.get("name") or place.get("skos:prefLabel"),
            "wikidata": authority_id(place),
            "lat": place.get("geo:lat"),
            "lon": place.get("geo:long"),
            "date": node.get("m3gim-ontology:atDate"),
            "role": role_label(node) or None,
            "record": (node.get("agrelon:metadataProvenance") or {}).get("@id"),
        }
    return events


def build_locations(graph):
    """Mirrors loader.js indexLocations (rico:hasOrHadLocation on Records)."""
    locations = {}
    for node in graph:
        if node_type(node) != "rico:Record":
            continue
        for loc in ensure_list(node.get("rico:hasOrHadLocation")):
            name = loc.get("name") or loc.get("skos:prefLabel")
            if not name or is_date_like(name):
                continue
            entry = locations.setdefault(
                name, {"records": set(), "roles": set(), "wikidata": None}
            )
            entry["wikidata"] = entry["wikidata"] or authority_id(loc)
            entry["records"].add(node["@id"])
            if role_label(loc):
                entry["roles"].add(role_label(loc))
    return locations


def collect_focus_records(records, focus):
    """Record IDs with a place whose city level matches the focus."""
    focus_lower = focus.lower()
    ids = set()
    for rid, rec in records.items():
        for loc in ensure_list(rec.get("rico:hasOrHadLocation")):
            name = loc.get("name") or loc.get("skos:prefLabel")
            if name and not is_date_like(name) and city_of(name).lower() == focus_lower:
                ids.add(rid)
                break
    return ids


def measure_axes(focus_ids, records, source_annotations, stage_roles):
    """Network, source-role, and work axes over the focus Records."""
    actors, subjects, orgs = Counter(), Counter(), Counter()
    works, roles = Counter(), Counter()
    for rid in focus_ids:
        rec = records[rid]
        for agent in ensure_list(rec.get("m3gim-ontology:hasAssociatedAgent")):
            name = agent.get("name") or agent.get("skos:prefLabel")
            if not name:
                continue
            if agent.get("@type") in ("rico:CorporateBody", "rico:Group"):
                orgs[name] += 1
            else:
                actors[name] += 1
        for subj in ensure_list(rec.get("rico:hasOrHadSubject")):
            name = subj.get("name") or subj.get("skos:prefLabel")
            if not name:
                continue
            if subj.get("@type") == "rico:Person":
                subjects[name] += 1
            elif subj.get("@type") == "m3gim-ontology:MusicalWork":
                works[name] += 1
        for perf_ref in ensure_list(rec.get("m3gim-ontology:hasPerformance")):
            annotation = source_annotations.get(perf_ref.get("@id"))
            if not annotation:
                continue
            srid = (annotation.get("m3gim-ontology:hasStageRole") or {}).get("@id")
            if srid:
                roles[stage_roles.get(srid, srid)] += 1
    return {
        "actors": actors, "subjects": subjects, "orgs": orgs,
        "works": works, "roles": roles,
    }


def fmt_counter(counter, top=None):
    items = counter.most_common(top)
    return "\n".join(f"   {c:3d}  {name}" for name, c in items) or "   (keine)"


def main():
    args = sys.argv[1:]
    data_path = DEFAULT_DATA
    if "--data" in args:
        i = args.index("--data")
        data_path = Path(args[i + 1])
        del args[i:i + 2]
    focus = args[0] if args else DEFAULT_FOCUS

    graph, meta = load_graph(data_path)
    records = {n["@id"]: n for n in graph if node_type(n) == "rico:Record"}
    source_annotations = {
        n["@id"]: n for n in graph
        if node_type(n) == "m3gim-ontology:Annotation" and n.get("m3gim-ontology:hasStageRole")
    }
    stage_roles = {
        n["@id"]: (n.get("rico:name") or n["@id"])
        for n in graph if node_type(n) == "m3gim-ontology:StageRole"
    }
    events = build_mobility_events(graph)
    locations = build_locations(graph)

    focus_lower = focus.lower()
    focus_ids = collect_focus_records(records, focus)
    focus_events = {
        eid: ev for eid, ev in events.items()
        if ev["place"] and city_of(ev["place"]).lower() == focus_lower
    }
    focus_locs = {n: v for n, v in locations.items() if city_of(n).lower() == focus_lower}
    axes = measure_axes(focus_ids, records, source_annotations, stage_roles)

    print(f"# M3GIM Coverage-Scout — Fokus '{focus}'")
    print(f"# Quelle: {data_path}")
    print(f"# Graph: {len(graph)} Top-Level-Knoten, {len(records)} Records, "
          f"{len(events)} Annotationen, {len(locations)} Orte\n")

    print(f"## Ort '{focus}' im Ortsindex ({len(focus_locs)} Namensvariante(n))")
    for name, v in sorted(focus_locs.items()):
        print(f"   '{name}' | records={len(v['records'])} | "
              f"rollen={sorted(v['roles'])} | wikidata={v['wikidata']}")
    print(f"   -> Records mit {focus}-Ort (Stadt-konsolidiert): {len(focus_ids)}\n")

    print(f"## Mobilitaet: {len(focus_events)} Annotation(en) mit Ort '{focus}'")
    geo = sum(1 for ev in focus_events.values() if ev["lat"] is not None)
    dated = sum(1 for ev in focus_events.values() if ev["date"])
    print(f"   verortet (Koordinaten): {geo}/{len(focus_events)} | "
          f"datiert: {dated}/{len(focus_events)}")
    for eid, ev in focus_events.items():
        print(f"   {eid} | date={ev['date']} | role={ev['role']} | "
              f"geo=({ev['lat']},{ev['lon']}) | wd={ev['wikidata']}")
    print()

    print(f"## Netzwerk-Achse (ueber {len(focus_ids)} Fokus-Records)")
    print(f"   Akteure (hasAssociatedAgent), {len(axes['actors'])} distinct:")
    print(fmt_counter(axes["actors"]))
    print(f"   Erwaehnte Subjekt-Personen (hasOrHadSubject), {len(axes['subjects'])} distinct:")
    print(fmt_counter(axes["subjects"]))
    print(f"   Organisationen, {len(axes['orgs'])} distinct:")
    print(fmt_counter(axes["orgs"]))
    print()

    print(f"## Rollen-Achse: {len(axes['roles'])} Rollen aus Quellenzeilen")
    print(fmt_counter(axes["roles"]))
    print(f"\n## Werk-Achse: {len(axes['works'])} Werke")
    print(fmt_counter(axes["works"]))


if __name__ == "__main__":
    main()
