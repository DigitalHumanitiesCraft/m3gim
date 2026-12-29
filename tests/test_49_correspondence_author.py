"""Der Verfasser eines Briefes behaelt seine Rolle und wird nicht umgedeutet.

Der Bestand fuehrt die Absenderseite der Korrespondenz unter der Rolle
`verfasser`. Eine Zeit lang leitete die Pipeline daraus eine Korrespondenz mit
der Nachlassbildnerin ab. Seit E-301 entsteht aus einer Quellrolle keine
Beziehung mehr; die erfasste Rolle bleibt am Dokument stehen.

Lauf: pytest tests/test_49_correspondence_author.py
"""

from _helpers import ensure_list

CORRESPONDENCE = {"@id": "m3gim-vocab:correspondence"}
AUTHOR = "m3gim-vocab:author"


def test_author_role_remains_without_inferred_correspondence(records):
    """Ausgegangen wird vom erfassten Wort, nicht von der gezeigten Rolle."""
    checked = 0
    for rec in records:
        if rec.get("rico:hasDocumentaryFormType") != CORRESPONDENCE:
            continue
        authors = [
            agent for agent in ensure_list(rec.get("m3gim-ontology:hasAssociatedAgent"))
            if agent.get("m3gim-ontology:recordedRole", "").lower().startswith("verfasser")
        ]
        checked += len(authors)
        for agent in authors:
            assert agent["role"]["@id"] == AUTHOR, (rec["rico:identifier"], agent["name"])
        assert not (authors and "m3gim-ontology:hasAgentRelation" in rec), (
            f"{rec['rico:identifier']}: aus der Quellrolle abgeleitete Korrespondenz"
        )
    assert checked, "Kein Verfasser auf einem Korrespondenzstueck im Datenstand"
