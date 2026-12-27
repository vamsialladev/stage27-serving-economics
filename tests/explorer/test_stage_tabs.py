"""What is particular to this explorer: the pickers, and what it says about simulated models."""

from __future__ import annotations

from test_app import page, text  # noqa: F401


def test_the_other_prices_can_be_chosen(page):  # noqa: F811
    assert any("Option D wins" in s.value for s in page.success)
    page.radio(key="case").set_value("after_the_shock").run()
    assert not page.exception and not any("wins" in s.value for s in page.success)
    assert any(r"Not possible with \$480,000." in w.value for w in page.warning)


def test_the_lines_of_one_way_can_be_chosen(page):  # noqa: F811
    page.selectbox(key="option").set_value("E").run()
    assert not page.exception and any(r"\$86,400" in str(t.value.to_dict()) for t in page.table)


def test_it_says_what_is_simulated_and_what_was_spent(page):  # noqa: F811
    said = page.info[0].value
    assert "This page calls no AI model" in said and "quality is an input" in said
    assert "Two of the five rows are simulated." in text(page)
    marked = [r for t in page.table for r in t.value.to_dict("records") if "SIMULATED" in str(r.get("Basis"))]
    assert [r["Way"] for r in marked] == ["Outside model for all", "Rules, then the outside model"]
