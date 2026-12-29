"""The four information pages open cleanly and their header works."""

import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.frontend


@pytest.mark.parametrize("width", [390, 1366])
@pytest.mark.parametrize("name", ["about", "projekt", "datenmodell", "impressum"])
def test_info_page_is_clean_and_navigable(frontend_server, browser_context, name, width):
    # browser_context fails the test on any page or console error.
    page = browser_context.new_page()
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(f"{frontend_server}{name}.html", wait_until="networkidle")
    expect(page.locator("main h1")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= width

    links = page.locator("header.topbar a")
    targets = links.evaluate_all("nodes => nodes.map(node => node.href)")
    assert len(targets) > 0
    for link in links.all():
        # A trial click scrolls to the link and checks that nothing covers it.
        link.click(trial=True, timeout=3000)
    for index, target in enumerate(targets):
        links.nth(index).click()
        expect(page).to_have_url(re.compile("^" + re.escape(target)))
        expect(page.locator("main#main-content")).to_be_visible()
        page.goto(f"{frontend_server}{name}.html", wait_until="load")
    page.close()
