"""Phones show every view tab without sideways scrolling.

Below 700 px the band takes two rows and the seven tabs share the full width
of the lower one (base.css, tabs.css). The earlier scrolling bar left Korb and
Verteilung past the right edge, where the acceptance reader of 2026-12-09 did
not find them, so every tab must lie inside the viewport as rendered, without
any scrolling of the bar or the page.
"""

import pytest

pytest.importorskip("playwright")


@pytest.mark.frontend
@pytest.mark.parametrize("width", [320, 360, 390, 699])
def test_every_tab_is_visible_without_scrolling(frontend_server, browser_context, width):
    page = browser_context.new_page()
    page.set_viewport_size({"width": width, "height": 740})
    page.goto(frontend_server + "#bestand", wait_until="networkidle")

    bar = page.locator(".topbar")
    assert bar.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    tabs = page.locator('[role="tab"]').all()
    assert len(tabs) == 7
    for tab in tabs:
        box = tab.bounding_box()
        assert box is not None and box["width"] >= 24 and box["height"] >= 24
        assert box["x"] >= 0 and box["x"] + box["width"] <= width
        label = tab.locator(".tab-bar__label")
        label_box = label.bounding_box()
        assert label_box["x"] >= box["x"] - 0.5
        assert label_box["x"] + label_box["width"] <= box["x"] + box["width"] + 0.5
    assert page.evaluate("document.documentElement.scrollWidth") <= width


@pytest.mark.frontend
def test_wide_band_keeps_one_row(frontend_server, browser_context):
    page = browser_context.new_page()
    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(frontend_server + "#bestand", wait_until="networkidle")
    tops = {round(tab.bounding_box()["y"]) for tab in page.locator('[role="tab"]').all()}
    assert len(tops) == 1
