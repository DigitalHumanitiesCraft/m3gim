"""Render the dashboard's place-role frequencies offline from the shipped graph."""

import csv
import json
import subprocess
from collections import Counter
from hashlib import sha256
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tests" / "outputs" / "place-roles"
ROLES = ("mentioned", "contractPlace", "performancePlace", "performance")
LABELS = ("Erwähnt", "Vertragsort", "Aufführungs-<br>ort", "„Aufführung“<br>mit Datum")
COLORS = ("#445f77", "#a94c0a", "#006e69", "#634992")

# Use exactly the dashboard's document cut, name grouping and deduplication.
PROJECT = """
import { storeFromShipped } from './tests/frontend/_shipped.mjs';
import { baseRecords, yearOf } from './docs/js/data/records-for.js';
import { buildOccurrences, groupPlaces } from './docs/js/data/place-evidence.js';
import { documentDateBounds } from './docs/js/data/loader.js';
const store = await storeFromShipped();
const docs = Object.fromEntries(baseRecords(store).map(r => [
  r['@id'], yearOf(store,r) ?? (documentDateBounds(r) ? 'Zeitraum' : 'Ohne Jahr')
]));
const groups = groupPlaces(buildOccurrences(store).filter(x => Object.hasOwn(docs,x.recordId)));
const rows = groups.flatMap(g => g.evidence.map(x => [
  x.recordId, g.city, x.roleId?.replace('m3gim-vocab:', '') ?? '',
  x.date, x.xlsxSource.sheet, x.xlsxSource.row
]));
console.log(JSON.stringify({docs,rows}));
"""


def project():
    shipped = (ROOT / "docs/data/m3gim.jsonld").read_bytes()
    assert shipped == (ROOT / "data/output/m3gim.jsonld").read_bytes()
    print("Graph SHA-256", sha256(shipped).hexdigest())
    result = subprocess.run(["node", "--input-type=module", "-e", PROJECT],
                            cwd=ROOT, check=True, stdout=subprocess.PIPE)
    data = json.loads(result.stdout)
    rows = data["rows"]
    assert len({(sheet, row) for *_, sheet, row in rows}) == len(rows)
    sources = {}
    for path in (ROOT / "data/google-spreadsheet/verknuepfungen").glob("Box_*.csv"):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            sources[path.stem.replace("_", " ")] = list(csv.DictReader(stream))
    raw = {"mentioned": {"erwähnt"}, "contractPlace": {"vertragsort"},
           "performancePlace": {"auffuehrungsort", "aufführungsort"},
           "performance": {"aufführung", "auftritt"}}
    for doc, city, role, date, sheet, row in rows:
        cell = sources[sheet][row - 2]
        if role in raw:
            assert cell["rolle"].strip().lower() in raw[role], (sheet, row)
        if role == "performance":
            assert date and date in cell["name"], (sheet, row)
    return data["docs"], rows, sources


def counts(rows, documents=True):
    return [len({r[0] if documents else tuple(r[-2:]) for r in rows if r[2] == role})
            for role in ROLES]


def period(year):
    if isinstance(year, str):
        return year
    start = year // 5 * 5
    return f"{start}–{(start + 4) % 100:02d}"


STYLE = """
* { box-sizing:border-box }
body { margin:0; color:#183247; background:white; font:23px Arial,sans-serif;
       font-variant-numeric:tabular-nums }
main { width:760px; padding:24px }
section+section { margin-top:32px }
h2 span { float:right; color:#445f77; font-weight:normal; font-size:22px }
h2 { font-size:25px; margin:0; padding-bottom:12px; border-bottom:2px solid #9aafbb }
.row { display:grid; grid-template-columns:154px repeat(4,1fr); align-items:center;
       border-bottom:1px solid #dae2e7; padding:12px 0; gap:9px }
.head { text-align:center; font-size:22px; font-weight:bold; min-height:74px }
.head :first-child { text-align:left }
.cell { display:flex; align-items:center; gap:6px; justify-content:space-between }
.track { flex:1; background:#edf2f5; height:15px }
.bar { height:100% }
strong { width:30px; text-align:right }
.zero { color:#445f77; font-weight:normal }
.pair { grid-template-columns:216px repeat(2,1fr); gap:18px; padding:15px 0 }
.pair strong { width:43px }
"""


def cell(n, limit, color):
    assert 0 <= n <= limit
    bar = f'<div class="bar" style="width:{100*n/limit}%;background:{color}"></div>'
    return (f'<div class="cell"><div class="track">{bar}</div>'
            f'<strong class="{"" if n else "zero"}">{n}</strong></div>')


def panel(unit, dimension, labels, values, limit, colors, layout=""):
    header = "".join(f'<div style="color:{color}">{label}</div>'
                     for label, color in zip(labels, colors, strict=True))
    body = [f'<section><h2>{unit}<span>Skala 0–{limit}</span></h2><div class="row head {layout}"><div>{dimension}</div>{header}</div>']
    for label, numbers in values:
        bars = "".join(cell(n, limit, color) for n, color in zip(numbers, colors, strict=True))
        body.append(f'<div class="row {layout}"><div>{escape(label)}</div>{bars}</div>')
    return "".join(body) + "</section>"


def figures(docs, rows):
    # groupPlaces orders the full cut by distinct documents before role filtering.
    cities = list(dict.fromkeys(r[1] for r in rows))[:5]
    periods = Counter(map(period, docs.values()))
    by_city = [(city, counts([r for r in rows if r[1] == city])) for city in cities]
    by_period = [(p, counts([r for r in rows if period(docs[r[0]]) == p]))
                 for p in sorted(periods, key=lambda p: (not p[0].isdigit(), p == "Ohne Jahr", p))]
    assert all(sum(group[i] for _, group in by_period) == n
               for i, n in enumerate(counts(rows)))
    print("Document basis", len(docs), periods, "Place statements", len(rows))
    print("Records with a place", len({r[0] for r in rows}))
    print("Missing mapped role", sum(not r[2] for r in rows))
    print(by_city, by_period)
    unit = "Dokumente je Rolle"
    yield "roles", (panel(unit, "Ort", LABELS, by_city, 25, COLORS)
                    + panel(unit, "Dokumentjahr", LABELS, by_period, 25, COLORS))
    rest = [r for r in rows if not r[0].startswith("m3gim-data:NIM_005_")]
    labels = ("Alle Dokumente", "Ohne NIM_005")
    names = ("Erwähnt", "Vertragsort", "Aufführungsort", "„Aufführung“ mit Datum")
    blocks = []
    for documents, label, limit in [(False, "Ortsangaben", 250), (True, "Dokumente", 50)]:
        numbers = zip(counts(rows, documents), counts(rest, documents), strict=True)
        values = list(zip(names, numbers, strict=True))
        print(label, values)
        blocks.append(panel(label, "Rolle", labels, values, limit, ("#076961", "#ae530b"), "pair"))
    yield "density", "".join(blocks)


def main():
    from playwright.sync_api import sync_playwright

    docs, rows, sources = project()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "witnesses.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["record", "period", "place_group", "role", "statement_date",
                         "sheet", "row", "recorded_role"])
        for doc, city, role, date, sheet, row in rows:
            writer.writerow([doc, period(docs[doc]), city, role, date, sheet, row,
                             sources[sheet][row - 2]["rolle"]])
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 760, "height": 900}, device_scale_factor=2)
        for name, body in figures(docs, rows):
            page.set_content(f'<style>{STYLE}</style><main>{body}</main>')
            assert page.evaluate("""Array.from(document.querySelectorAll('main *'))
                .every(e => e.scrollWidth <= e.clientWidth + 1)""")
            page.locator("main").screenshot(path=OUT / f"{name}.png")
        browser.close()


if __name__ == "__main__":
    main()
