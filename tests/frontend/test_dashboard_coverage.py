"""Explain absent companion marks and retain usable matrix pages and headers."""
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
