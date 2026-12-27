from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser
AXE = Path(os.environ.get("AXE_PATH", Path(__file__).parents[2] / "node_modules/axe-core/axe.min.js"))
PLAT, CFO, CTO, OPS, HOSP = "u-etec-platform", "u-etec-cfo", "u-etec-cto", "u-etec-ops", "u-hosp-2"
WAITS = "/serving/case/CASE-270002"
PAGES = [("/serving", CFO), ("/serving/costs", PLAT), ("/serving/capacity", OPS), ("/serving/outage", OPS),
         ("/serving/sourcing", CTO), ("/serving/decisions", PLAT), (WAITS, CFO), ("/serving/my-share", HOSP)]


def press(page, form, nth=0):
    at = page.locator(f"form[data-api$='{form}']").nth(nth)
    at.locator("[role=status]").evaluate("e => { e.textContent = '' }")  # or a second press reads the first answer
    at.locator("button[type=submit]").click()
    expect(at.locator("[role=status]")).not_to_be_empty()
    return at.locator("[role=status]").inner_text()


def tab_to(page, selector):
    for _ in range(60):
        page.keyboard.press("Tab")
        if page.evaluate("s => document.activeElement.matches(s)", selector):
            assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none"
            return
    raise AssertionError(f"Tab never reached {selector}")


def test_other_numbers_with_the_keyboard_only(serving_site, open_page):
    """The stress test: from an answer to "not possible", and back."""
    page = open_page("/serving", CFO)
    assert "D. Hybrid routing, $454,200 a year." in page.inner_text("main")
    for selector, value in (("#price", "75"), ("#budget", "480000")):
        tab_to(page, selector)
        page.keyboard.press("Control+a")
        page.keyboard.type(value)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    page.wait_for_url("**/serving?scenario=*")
    text = page.inner_text("main")
    assert "Not possible with $480,000." in text and "$6,000 more" in text and "$90,000 once" in text
    page.get_by_role("link", name="Back to today's prices").click()
    assert "D. Hybrid routing, $454,200 a year." in page.inner_text("main")


def test_from_a_recommendation_to_the_ledger(serving_day, open_page):
    """The path of the walkthrough, on a day when nobody has recommended anything."""
    page = open_page("/serving/decisions", PLAT, expect_errors=True)
    assert "Nothing has been recommended yet." in page.inner_text("main")
    page.select_option("#option", "F")
    page.fill("#reason", "It costs less and is right more often")
    assert "Stage 29 refused version 1.2.0" in press(page, "/recommendations")
    page.select_option("#option", "D")
    assert press(page, "/recommendations") == "Saved."
    page = open_page("/serving/case/CASE-270001", PLAT)
    assert page.locator("form[data-api]").count() == 0
    page = open_page("/serving/case/CASE-270001", CFO)
    page.fill("#yes", "Checked the table")
    assert press(page, "/decisions/CASE-270001") == "Saved."
    page = open_page("/serving/costs", PLAT)
    assert page.locator("text=FIN-270005").count() == 1
    page.fill("#why", "The vendor wrote to us")
    assert press(page, "/prices") == "Saved."
    text = open_page("/serving/costs", PLAT).inner_text("main")
    assert "$170,100" in text and "Version 2" in text


def test_an_open_page_with_old_prices_cannot_be_approved(serving_day, open_page):
    from meridian.stages.s27_pipeline import people
    s, p = serving_day[1].serving, people()
    i = s.recommend(p["platform"], "b:1", "SCN-FY27-GROUP", "D", 0, "Good enough and in the budget")["case_id"]
    page = open_page(f"/serving/case/{i}", CFO, expect_errors=True)
    page.fill("#yes", "Checked the table")
    s.record_prices(p["platform"], "b:2", 7500, "The vendor wrote to us")
    assert "The prices changed." in press(page, f"/decisions/{i}")
    assert "It no longer counts." in open_page(f"/serving/case/{i}", CFO).inner_text("main")
    assert s.entries() == []


def test_a_plan_over_the_budget_and_an_untested_option_are_visible(serving_day, open_page):
    from meridian.stages.s27_pipeline import people
    s, p = serving_day[1].serving, people()
    i = s.recommend(p["platform"], "g:1", "SCN-FY27-GROUP", "D", 0, "Good enough and in the budget")["case_id"]
    s.decide(p["cfo"], "g:2", i, "approved", "Checked the table")
    s.record_prices(p["platform"], "g:3", 7500, "The vendor wrote to us")
    assert "The plan costs $24,300 more than the budget." in open_page("/serving/costs", CFO).inner_text("main")
    s.what_if(p["cfo"], 0, 40000000)
    page = open_page("/serving/decisions", PLAT)
    assert "Stress test: +0%, budget $400,000" in page.inner_text("#scenario")
    page.select_option("#option", "E")
    page.fill("#reason", "It costs least and fits")
    assert press(page, "/recommendations") == "Saved."
    page = open_page("/serving/case/CASE-270002", CFO, expect_errors=True)
    assert "It cannot be approved yet." in page.inner_text("main")
    page.fill("#yes", "It is the cheapest")
    assert "Nobody has tested the quality of option E" in press(page, "/decisions/CASE-270002")


def test_a_division_disputes_its_share_and_gets_an_answer(serving_day, open_page):
    page = open_page("/serving/my-share", HOSP)
    assert "$113,550" in page.inner_text("main") and page.locator("nav[aria-label=Main] a").count() == 1
    page.fill("#text", "We send few long requests")
    assert press(page, "/disputes") == "Saved."
    page = open_page("/serving/costs", CTO)
    page.fill("#message", "We count tasks today")
    assert press(page, "/disputes/answer") == "Saved."
    assert "We count tasks today" in open_page("/serving/my-share", HOSP).inner_text("main")
    assert "You cannot open this" in open_page("/serving", HOSP, expect_errors=True).inner_text("main")


def test_the_chart_has_its_figures_in_a_table(serving_site, open_page):
    page = open_page("/serving/capacity", OPS)
    assert page.locator("svg[role=img][aria-label]").count() == 1
    assert page.locator("svg circle.d1").count() == page.locator("table").first.locator("tbody tr").count() == 6
    text = page.inner_text("main")
    assert "Simulated: the share of right answers is an input" in text and "not a language model" in text


@pytest.mark.parametrize("width", [375, 1280])
def test_serving_pages_at_two_widths_without_errors(serving_site, open_page, width):
    for path, user in PAGES:
        page = open_page(path, user, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, f"{path} scrolls sideways at {width}"
        assert page.locator("h1").count() == 1, path
        wide = page.evaluate("[...document.querySelectorAll('main table')].filter(t => t.scrollWidth > "
                             "t.parentElement.clientWidth + 1).length")
        assert wide == 0, f"{path}: a table is cut off at {width}"


@pytest.mark.parametrize("dark", [False, True])
def test_serving_pages_pass_axe(serving_site, open_page, dark):
    if not AXE.exists():
        pytest.skip("axe-core is not installed; set AXE_PATH")
    for path, user in PAGES:
        page = open_page(path, user, dark=dark)
        page.evaluate(AXE.read_text(encoding="utf-8"))
        found = page.evaluate("axe.run().then(r => r.violations.map(v => v.id + ': ' + v.nodes[0].html))")
        assert found == [], f"{path}: {found}"
