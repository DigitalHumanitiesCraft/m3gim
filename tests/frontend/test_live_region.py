"""One polite live region announces the current cut, also after several views.

Each view used to append its own `role=status` region; the regions of hidden
views kept "kein Filter aktiv" while a person filter cut the documents
(acceptance reader, 2026-12-09).
"""

import pytest

pytest.importorskip("playwright")


@pytest.mark.frontend
def test_single_live_region_follows_the_cut_across_views(frontend_server, frontend_browser):
    context = frontend_browser.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    for route in ("#bestand", "#chronik", "#indizes/personen", "#karte"):
        page.goto(frontend_server + route, wait_until="networkidle")
    page.goto(frontend_server + "#bestand?person=Nilsson%2C%20Birgit", wait_until="networkidle")
    regions = page.locator('[role="status"][aria-live="polite"]')
    page.wait_for_function(
        "() => /von 188 Dokumenten im Schnitt/.test("
        "document.querySelector('#cut-status')?.textContent || '')"
    )
    texts = [t for t in regions.all_text_contents() if "Dokument" in t]
    assert len(texts) == 1, texts
    count = page.locator("#tab-bestand .vs-status__count .fs-option__count").text_content().strip()
    assert texts[0].startswith(count.replace(" von ", " von ")), (texts[0], count)
    assert "kein Filter aktiv" not in texts[0]
    context.close()
