"""Explain absent companion marks and retain usable matrix pages and headers."""
import csv
import json
from urllib.parse import quote

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.frontend


@pytest.mark.parametrize('width', [360, 1280])
def test_comparison_requires_reference_and_separates_values(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({'width': width, 'height': 800})
    page.goto(frontend_server + '#statistik?ort=Z%C3%BCrich', wait_until='networkidle')
    panel = page.locator('.dashboard-panel[data-panel-id="a"]')
    panel.get_by_label('Diagramm in Panel A').select_option('comparison')
    status = panel.locator('.dashboard-chart-status')
    expect(panel.locator('.dashboard-empty')).to_contain_text('fehlt Referenz A')
    expect(status).to_be_hidden()
    expect(panel.get_by_role('button', name='Aggregat CSV', include_hidden=True)).to_be_disabled()
    panel.get_by_label('Vergleichsdimension').select_option('place')
    panel.get_by_label('Vergleichsmaß').select_option('share')
    panel.get_by_role('button', name='Aktuellen Schnitt als A merken').click()
    expect(status).to_contain_text('Überschneidung: 42')
    page.goto(page.url.replace('ort=Z%C3%BCrich', 'ort=Wuppertal'), wait_until='networkidle')
    expect(status).to_have_text('Referenz A: 42 Dokumente. Auswahl B: 2 Dokumente. Überschneidung: 0.')
    values = panel.locator('.dashboard-compare__value')
    expect(values.first).to_be_visible()
    assert panel.locator('.dashboard-compare').evaluate(
        'svg => svg.clientWidth <= svg.parentElement.clientWidth'
    )
    assert values.evaluate_all("""labels => {
        const boxes = labels.map(label => label.getBoundingClientRect());
        return boxes.every((r, i) => boxes.slice(i + 1).every(q =>
            r.right <= q.left || r.left >= q.right || r.bottom <= q.top || r.top >= q.bottom));
    }""")
    panel.locator('.dashboard-values summary').click()
    panel.locator('.dashboard-values__select', has_text='Wuppertal').filter(has_text='Überschneidung').first.click()
    detail = page.locator('.selection-detail__panel')
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('0 Dokumente')
    expect(detail.locator('.dashboard-selection__witnesses')).to_have_count(0)
    detail.press('Escape')
    panel.get_by_role('button', name='Referenz A löschen').click()
    expect(status).to_be_hidden()
    page.close()


@pytest.mark.parametrize('width', [360, 1280])
def test_place_keeps_position_and_reopens_source(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({'width': width, 'height': 740})
    page.goto(frontend_server + '#statistik', wait_until='networkidle')
    page.locator('[data-preset="place-roles-map"]').click()
    label = page.locator('.dashboard-sankey__label', has_text='Wuppertal')
    label.evaluate("node => node.scrollIntoView({block: 'center'})")
    start = label.bounding_box()
    label.click()
    detail = page.locator('.selection-detail__panel')
    expect(detail).to_be_visible()
    if width == 1280:
        expect(label).to_be_in_viewport()
        for axis in ('x', 'y'):
            assert abs(label.bounding_box()[axis] - start[axis]) < 3
    detail.press('Escape')
    expect(detail).to_be_hidden()
    assert abs(label.bounding_box()['y'] - start['y']) < 3
    label.click()
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    witness = detail.locator('.dashboard-selection__witnesses li', has_text='Aufführungsort')
    expect(witness).to_contain_text('Box 2, Zeile 134')
    expect(witness).not_to_contain_text('1953')
    witness.get_by_role('button', name='NIM_023 5', exact=False).click()
    expect(page.locator('.archiv-row--detail .inline-detail__head-sig')).to_have_text('UAKUG/NIM_023 5')
    # Main keeps panel state on its tab and replaces the current hash.
    page.locator('#btn-statistik').click()
    expect(detail.locator('.selection-detail__title')).to_have_text('Wuppertal')
    detail.press('Escape')
    expect(label).to_be_visible()
    label.click()
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('2 Dokumente')
    detail.get_by_role('button', name='Auswahl als Filter anwenden').click()
    expect(page.locator('.dashboard-chart-status').first).to_contain_text('18 Ortsangaben')
    expect(page.locator('.dashboard-panel[data-panel-id="b"] .dashboard-chart-status')).to_contain_text('2 Dokumente')
    page.close()


@pytest.mark.parametrize('width', [360, 1280])
def test_place_label_opens_its_own_witnesses(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({'width': width, 'height': 740})
    page.goto(frontend_server + '#statistik')
    page.locator('[data-preset="place-roles-map"]').click()
    chart = page.locator('.dashboard-sankey')
    expect(page.locator('.dashboard-chart-status').first).to_contain_text('weder Reise noch Auftritt')
    assert chart.evaluate('svg => svg.clientWidth <= svg.parentElement.clientWidth')
    chart.locator('.dashboard-sankey__label', has_text='Zürich').click()
    detail = page.locator('.selection-detail__panel')
    expect(detail.locator('.selection-detail__title')).to_have_text('Zürich')
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('42 Dokumente')
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    roles = detail.locator('.dashboard-selection__witness-kind')
    expect(roles).to_have_count(63)
    expect(roles.filter(has_text='Erwähnt')).to_have_count(7)
    expect(roles.filter(has_text='Aufführungsort')).to_have_count(0)
    detail.press('Escape')
    chart.locator('.dashboard-sankey__label', has_text='Bayreuth').click()
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('49 Dokumente')
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    picker = detail.get_by_role('combobox', name='Belege nach Ortsrolle')
    rows = detail.locator('.dashboard-selection__witnesses li:visible')
    for role, count in [('Erwähnt', 11), ('Vertragsort', 8), ('Aufführungsort', 13),
                        ('Aufführung', 4), ('Ohne Zuordnung', 4)]:
        picker.select_option(value=role)
        expect(rows).to_have_count(count)
        if role == 'Aufführung':
            expect(detail).to_contain_text('Auch eine Anfrage')
        if role == 'Aufführungsort':
            expect(detail).to_contain_text('ohne eigenes Datum')
    expect(rows.filter(has_text='Box 5, Zeile 198')).to_contain_text('Wortlaut der Rolle „Aufführung“')
    picker.select_option(value='')
    expect(rows).to_have_count(64)
    detail.press('Escape')
    expect(detail).to_be_hidden()


@pytest.mark.parametrize('width', [390, 1440])
def test_receipt_explains_absent_work_without_changing_filter(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({'width': width, 'height': 844})
    page.goto(frontend_server + '#statistik?suche=Z%C3%BCrich', wait_until='networkidle')
    first = page.locator('.dashboard-panel[data-panel-id="a"]')
    second = page.locator('.dashboard-panel[data-panel-id="b"]')
    expect(first.locator('.dashboard-chart-status')).to_have_text('45 Dokumente')
    first.locator('.dashboard-values > summary').click()
    url = page.url
    first.locator('.dashboard-values__select').filter(has_text='Quittung').click()
    detail = page.locator('.selection-detail__panel')
    expect(detail.locator('.selection-detail__title')).to_have_text('Quittung')
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('1 Dokument')
    expect(second.locator('.dashboard-chart-selection')).to_contain_text('1 Dokument ohne Werkangabe')
    expect(second.locator('.dashboard-matrix__cell.dashboard-mark--highlighted')).to_have_count(0)
    expect(page).to_have_url(url)
    expect(detail.locator('.dashboard-selection__records button')).to_have_attribute(
        'data-record-id', 'm3gim-data:NIM_007_5_8'
    )
    expect(detail.locator('.dashboard-selection__witnesses').first).to_be_hidden()
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    expect(detail.locator('.detail-disclosure[open] .dashboard-selection__witnesses')).to_be_visible()
    expect(detail).not_to_contain_text('Originalstelle ist im Datenbeleg erhalten')
    detail.press('Escape')
    expect(second.locator('.dashboard-chart-selection')).to_be_hidden()
    page.close()


def test_matrix_clamps_saved_pages_and_keeps_headers_when_scrolling(frontend_server, browser_context):
    page = browser_context.new_page()
    page.set_viewport_size({'width': 1440, 'height': 900})
    config = quote(json.dumps({'chart': 'matrix', 'config': {'page': 99, 'columnPage': 99}}))
    page.goto(frontend_server + '#statistik?ort=Z%C3%BCrich&dash-panel-b=' + config, wait_until='networkidle')
    target = page.locator('.dashboard-panel[data-panel-id="b"]')
    assert target.locator('.dashboard-matrix__cell').count() > 0
    page.goto(frontend_server + '#statistik', wait_until='networkidle')
    wrap = target.locator('.dashboard-matrix-wrap')
    wrap.scroll_into_view_if_needed()
    wrap.evaluate('node => { node.scrollTop = 150; node.scrollLeft = 250; }')
    corner = target.locator('thead th').first.bounding_box()
    body_head = target.locator('tbody th').first
    box = wrap.bounding_box()
    assert abs(corner['y'] - box['y']) <= 2
    assert abs(corner['x'] - box['x']) <= 2
    assert body_head.evaluate('node => getComputedStyle(node).top') == 'auto'
    label = target.locator('.dashboard-matrix__axis').first
    assert label.evaluate('node => getComputedStyle(node).whiteSpace') == 'normal'
    page.close()


def test_every_map_and_diagram_union_preserves_source_rows(frontend_server, browser_context):
    page = browser_context.new_page()
    page.goto(frontend_server + '#statistik', wait_until='networkidle')
    page.locator('[data-preset="place-roles-map"]').click()
    for panel in page.locator('.dashboard-panel').all():
        panel.locator('.dashboard-values summary').click()
    # Exercise both native lists for every city without a scroll per mark.
    result = page.evaluate("""() => {
      const [chart, map] = document.querySelectorAll('.dashboard-panel');
      const labels = new Map(Array.from(chart.querySelectorAll('.dashboard-values__add'),
        button => [button.getAttribute('aria-label'), button]));
      const sources = () => Array.from(document.querySelectorAll(
        '.dashboard-selection__witnesses .dashboard-selection__source-state'
      ), el => el.textContent).sort();
      return Array.from(map.querySelectorAll('.dashboard-values__add'), button => {
        button.parentElement.querySelector('.dashboard-values__select').click();
        const original = sources();
        labels.get(button.getAttribute('aria-label')).click();
        return [original, sources()];
      });
    }""")
    assert len(result) == 91
    assert sum(len(original) for original, _ in result) == 628
    for original, combined in result:
        assert original == combined
    page.keyboard.press('Escape')
    first, second = page.locator('.dashboard-panel').all()
    second.locator('.dashboard-values__select', has_text='Bayreuth').first.click()
    detail = page.locator('.selection-detail__panel')
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    detail.get_by_role('combobox', name='Belege nach Ortsrolle').select_option(value='Aufführungsort')
    expect(detail).to_contain_text('nur die Liste')
    expect(detail.locator('.dashboard-selection__witnesses li:visible')).to_have_count(13)
    first.locator('.dashboard-values__add[aria-label^="Bayreuth zur"]').click()
    with page.expect_download() as request:
        detail.get_by_role('button', name='Quellen JSON').click()
    data = json.loads(request.value.path().read_text(encoding='utf-8-sig'))
    assert len(data['marks']) == 2 and len(data['recordIds']) == 49
    assert data['filterWitnesses'] == []
    ids = {w['key'] for w in data['selectionWitnesses']}
    assert len(ids) == len(data['selectionWitnesses']) == 64
    with page.expect_download() as request:
        detail.get_by_role('button', name='Auswahl CSV').click()
    with request.value.path().open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    for unit in ('statements', 'documents'):
        members = [r for r in rows if r['unit'] == unit]
        assert len(members) == 64 and {r['witnessId'] for r in members} == ids
    page.close()


@pytest.mark.parametrize('width', [360, 1280])
def test_dashboard_downloads_separate_filter_from_mark(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({'width': width, 'height': 740})
    page.goto(frontend_server + '#statistik?ort=Bayreuth', wait_until='networkidle')
    panel = page.locator('.dashboard-panel[data-panel-id="a"]')
    panel.locator('.dashboard-treemap__mark', has_text='Presse').first.click()
    detail = page.locator('.selection-detail__panel')
    expect(detail.locator('summary', has_text='Warum passen')).to_contain_text('(15)')

    def download(scope, label):
        with page.expect_download() as request:
            scope.get_by_role('button', name=label, exact=True).click()
        return request.value.path().read_text(encoding='utf-8-sig')

    data = json.loads(download(detail, 'Quellen JSON'))
    assert len(data['recordIds']) == len(data['selectionWitnesses']) == 13
    assert len(data['filterWitnesses']) == 15
    assert {w['recordId'] for w in data['filterWitnesses']} == set(data['recordIds'])
    assert {w['value'] for w in data['filterWitnesses']} == {'Bayreuth'}
    rows = list(csv.DictReader(download(detail, 'Auswahl CSV').splitlines()))
    assert len(rows) == 28
    assert {r['sourceKey'] for r in rows if r['evidenceScope'] == 'filter'} == {
        w['sourceRef']['key'] for w in data['filterWitnesses']
    }
    assert {r['sourceSheet'] for r in rows if r['evidenceScope'] == 'selection'} == {'Objekte'}
    detail.press('Escape')
    panel.locator('summary', has_text='Export').click()
    exported = list(csv.DictReader(download(panel, 'Aggregat CSV').splitlines()))
    key = data['marks'][0]['key']
    assert [r for r in exported if r['key'] == key] == rows
    page.close()


def test_overlap_retains_both_filters_and_one_set_of_place_rows(frontend_server, browser_context):
    page = browser_context.new_page()
    page.set_viewport_size({'width': 1760, 'height': 850})
    page.goto(frontend_server + '#statistik?ort=Bayreuth', wait_until='networkidle')
    page.locator('[data-preset="place-roles-map"]').click()
    panel, map_panel = page.locator('.dashboard-panel').all()
    panel.get_by_label('Diagramm in Panel A').select_option('comparison')
    panel.get_by_label('Vergleichsdimension').select_option('place')
    panel.get_by_role('button', name='Aktuellen Schnitt als A merken').click()
    page.goto(page.url.replace('ort=Bayreuth', 'ort=Z%C3%BCrich'), wait_until='networkidle')
    panel.locator('.dashboard-values summary').click()
    city = panel.locator('.dashboard-values__select', has_text='Bayreuth')
    city.filter(has_text='Überschneidung').first.click()
    detail = page.locator('.selection-detail__panel')
    expect(detail.locator('.selection-detail__subtitle')).to_have_text('8 Dokumente')
    with page.expect_download() as request:
        detail.get_by_role('button', name='Quellen JSON').click()
    data = json.loads(request.value.path().read_text(encoding='utf-8-sig'))
    by_side = {side: [row for row in data['filterWitnesses'] if row['filterSide'] == side]
               for side in ['A', 'B']}
    assert len(by_side['A']) == 12 and len(by_side['B']) == 13
    for rows in by_side.values():
        assert {row['recordId'] for row in rows} == set(data['recordIds'])
    with page.expect_download() as request:
        detail.get_by_role('button', name='Auswahl CSV').click()
    with request.value.path().open(encoding='utf-8-sig', newline='') as stream:
        exported = list(csv.DictReader(stream))
    assert {(row['filterSide'], row['sourceKey']) for row in exported if row['evidenceScope'] == 'filter'} == {
        (w['filterSide'], w['sourceRef']['key']) for w in data['filterWitnesses']
    }
    city.filter(has_text='Auswahl B').first.click()
    map_panel.locator('.dashboard-values summary').click()
    map_panel.locator('.dashboard-values__add[aria-label^="Bayreuth zur"]').click()
    expect(detail.locator('.dashboard-selection__evidence')).to_have_text('12 Belege')
    page.close()


def test_phone_can_extend_a_selection_without_losing_its_source(frontend_server, browser_context):
    page = browser_context.new_page()
    page.set_viewport_size({'width': 360, 'height': 740})
    page.goto(frontend_server + '#statistik', wait_until='networkidle')
    page.locator('[data-preset="place-roles-map"]').click()
    chart, map_panel = page.locator('.dashboard-panel').all()
    chart.locator('.dashboard-sankey__label', has_text='Wuppertal').click()
    detail = page.locator('.selection-detail__panel')
    extend = detail.get_by_role('button', name='Auswahl erweitern')
    expect(extend).to_be_visible(timeout=1500)
    extend.click()
    resume = page.get_by_role('button', name='Zur Auswahl zurück')
    resume.click()
    expect(detail.locator('.selection-detail__title')).to_have_text('Wuppertal')
    extend.click()
    map_panel.locator('.dashboard-values summary').click()
    map_panel.locator('.dashboard-values__add[aria-label^="Wuppertal zur"]').click()
    expect(resume).to_be_hidden()
    expect(detail.locator('.dashboard-selection__marks li')).to_have_text([
        'Wuppertal (Ortsrollen)×', 'Wuppertal (Ortskarte)×',
    ])
    expect(detail.locator('.dashboard-selection__evidence')).to_have_text('2 Belege')
    detail.locator('summary', has_text='Belege für diese Auswahl').click()
    detail.get_by_role('button', name='NIM_023 5').click()
    expect(page.locator('.archiv-row--detail .inline-detail__head-sig')).to_have_text('UAKUG/NIM_023 5')
    page.locator('#btn-statistik').click()
    expect(detail.locator('.dashboard-selection__evidence')).to_have_text('2 Belege')
    detail.press('Escape')
    expect(resume).to_be_hidden()
    page.close()
