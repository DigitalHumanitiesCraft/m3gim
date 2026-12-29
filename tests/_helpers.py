"""Helper functions for tests. Importable from test modules."""


def ensure_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        return v
    return [v]


def iter_strings(obj):
    """Yield all string values in a dict/list recursively."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from iter_strings(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from iter_strings(item)


def iter_entities_with_id(record):
    """Return all sub-entities from a record (Agents, Subjects, Locations)."""
    for prop in ("m3gim-ontology:hasAssociatedAgent", "rico:hasOrHadLocation", "rico:hasOrHadSubject"):
        for ent in ensure_list(record.get(prop)):
            if isinstance(ent, dict):
                yield ent


def is_source_notation(annotation, objects):
    """Does a dating stand word for word in the source cell of its node?

    Link rows keep their cell on the node, object rows are read from the
    object table. A dating that is not ISO is admitted only as such a quote.
    """
    recorded = annotation.get("m3gim-ontology:recordedValue")
    if recorded is None:
        source = annotation.get("m3gim-ontology:xlsxSource") or {}
        if source.get("m3gim-ontology:xlsxSheet") != "Objekte":
            return False
        recorded = objects["entstehungsdatum"][source["m3gim-ontology:xlsxRow"] - 2]
    return annotation["m3gim-ontology:atDate"] in str(recorded)
