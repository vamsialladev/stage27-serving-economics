"""AI Serving Costs Results Explorer: the saved results of Stage 27, read-only.

It reads committed files in `reports/stage-27/` and `exports/stage-27/`, the same ones the read-only snapshot is built
from. It calls no AI model, needs no key, runs no test and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Fictional company, made-up prices. The outside and the local model are simulated.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import decision, evidence_tab, footer, headline, md, rows, table  # noqa: E402
from explorer.real import pointer, real_tab  # noqa: E402

CASES = {"today": "Today", "after_the_shock": "Prices up 75%, budget down 20%"}
LINES = {
    "api_calls": "Calls to the model",
    "infrastructure": "Machines",
    "idle": "Waiting capacity",
    "support": "Support",
    "review": "Checks by people",
    "egress": "Data out",
}


def good_enough(o: dict[str, Any]) -> str:
    if o["good_enough"]:
        return "yes, if a test confirms it" if o["needs_a_test"] else "yes"
    return f"no. {'. '.join(o['misses'])}"


def answer_tab(figures: list[fx.Figure]) -> None:
    say = (
        "Today, option D is the cheapest way that is good enough. Serving it ourselves comes closest afterwards, "
        "and nobody has tested its quality."
    )
    st.warning(md(f"**After both changes, nothing fits at the planned price.** {say}"))
    headline(figures, "answer")
    pointer()
    st.subheader("The four recommendations")
    for d in fx.records("decisions"):
        with st.expander(md(f"{d['question']} {d['recommendation']}")):
            decision(d)
    st.caption(
        "Drafted by an AI assistant and approved by Vamsi on 2026-12-27. The people who disagree and decide here are "
        "simulated. Dates follow a simulated calendar, in 2027."
    )


def options_tab(figures: list[fx.Figure]) -> None:
    chosen = st.radio("Prices and budget", list(CASES), format_func=CASES.get, horizontal=True, key="case")
    r = fx.report("options")[chosen]
    if r["choice"]:
        st.success(md(f"**Option {r['choice']} wins** inside a budget of {fx.money(r['budget_minor'])}."))
    else:
        least = fx.money(r["least_budget_minor"])
        st.warning(md(f"**Not possible with {fx.money(r['budget_minor'])}.** The least that would work is {least}."))
    table(
        [
            {
                "Way of serving": f"{o['option']}. {o['name']}",
                "All tasks right": fx.render(o["overall_bp"], "bp"),
                "Critical right": fx.render(o["critical_bp"], "bp"),
                "Cost a year": fx.money(o["total_minor"]),
                "In the budget": "yes" if o["fits"] else f"{fx.money(o['over_minor'])} over",
                "Good enough": good_enough(o),
            }
            for o in r["options"]
        ]
    )
    st.caption("**The shares of right answers are inputs, not test results.** Every dollar is synthetic · projected.")
    names = {o["option"]: o["name"] for o in r["options"]}
    pick = st.selectbox(
        "What one way costs", list(names), index=3, format_func=lambda k: f"{k}. {names[k]}", key="option"
    )
    lines = next(o for o in r["options"] if o["option"] == pick)["lines"]
    st.table([{"Line": LINES[k], "A year": md(fx.money(lines[k]))} for k in LINES])
    rows(figures, "options")


def benchmark_tab(figures: list[fx.Figure]) -> None:
    b = fx.report("benchmark")
    st.warning(f"**Two of the five rows are simulated.** {b['simulated_note']}")
    rows(figures, "benchmark")
    st.table(
        [
            {
                "Way": a["name"],
                "Right": f"{a['overall']['right']} of {a['overall']['of']}",
                "Critical right": f"{a['critical']['right']} of {a['critical']['of']}",
                "Matched wrongly": a["wrong_match"],
                "Basis": "measured" if a["measured"] else "SIMULATED, quality is an input",
            }
            for a in b["arms"]
        ]
    )
    st.caption(
        f"The same {b['workload']['held_out']} held-out payments for every way. All are synthetic, and the author "
        "chose the mix. Plain Python on a CPU, with no GPU and no hosted model."
    )


def costs_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "costs")
    st.subheader("Three products share option D")
    table(
        [
            {
                "Product": x["name"],
                "Tasks a year": f"{x['tasks']:,}",
                "Share": fx.render(x["share_bp"], "bp"),
                "Pays a year": fx.money(x["total_minor"]),
            }
            for x in fx.report("allocation")["approved_plan"]["rows"]
        ]
    )
    d = fx.report("story")["dispute"]
    st.markdown(md(f"**A division disputed its share (simulated).** {d['text']}  \n**Answer:** {d['answer']}"))


def outage_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "outage")
    st.table(
        [
            {
                "Drill": "With reserved capacity" if d["reserved_capacity"] else "Without it",
                "Tasks accepted meanwhile": d["accepted"],
                "Lost": d["lost"],
                "Done by hand": d["by_hand"],
                "Caught up after": f"{d['caught_up_after_minutes']} minutes",
            }
            for d in fx.report("outage")["drills"]
        ]
    )
    st.caption(
        "The count of lost tasks comes from a real file that was closed and opened again. The clock and the step "
        "times are made up."
    )
    st.subheader("How much it can take")
    table(
        [
            {
                "Tasks an hour": x["tasks_an_hour"],
                "Half within": f"{x['p50_s']} s",
                "95% within": f"{x['p95_s']} s",
                "Longest line": x["deepest_queue"],
                "Refused": f"{x['refused']:,} of {x['sent']:,}",
                "40 runs, with a refusal": f"{x['runs_with_refusals']} of {x['runs']}",
            }
            for x in fx.report("capacity_forecast")["rows"]
        ]
    )
    st.caption(
        "The first columns show one run. The last one repeats it 40 times with other random arrivals. Synthetic · "
        "projected. The speed of a local language model: not measured yet."
    )


def sourcing_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "sourcing")
    table(
        [
            {
                "Offer": x["name"],
                "Works in": x["region"],
                "Points": str(x["points"]) if x["allowed"] else "out",
                "Why it is out": x["why_out"] or "",
                "Notice": f"{x['notice_days']} days",
                "Cost to leave": fx.money(x["exit_cost_minor"]),
                "Time to replace": f"{x['replace_days']} days",
            }
            for x in fx.report("sourcing")["rows"]
        ]
    )
    st.caption("No vendor was asked. The terms and the marks are made up.")


def stress_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "stress")
    for r in fx.report("scenarios_observed")["results"]:
        st.markdown(md(f"**Scenario {r['scenario']}, {r['name']}.** For customers: {r['customer_impact']}"))
    st.caption("Not measured yet: a local language model, and an outside one on invoices and on what guests ask for.")


def main() -> None:
    st.set_page_config(page_title="AI Serving Costs Results Explorer", page_icon="💵", layout="wide")
    st.title("AI Serving Costs Results Explorer")
    st.markdown(
        "Prices rise 75% and the budget falls 20%. Which way of running the AI still works? These are the **saved "
        "results**. Nothing runs here, and every headline figure has a **Source** button."
    )
    st.info(
        md(
            "**Fictional company, synthetic data. This page calls no AI model.** In the plan, the outside and the "
            "local model are simulated. Their quality is an input, and every price is made up. "
        "Real models have their own tab. The cost office app itself "
            "runs on one computer and is not hosted."
        )
    )
    figures = fx.load()
    tabs = st.tabs([*fx.GROUPS.values(), "Evidence"])
    shows = (
        answer_tab,
real_tab,
        options_tab,
        benchmark_tab,
        costs_tab,
        outage_tab,
        sourcing_tab,
        stress_tab,
        evidence_tab,
    )
    for tab, show in zip(tabs, shows, strict=True):
        with tab:
            show(figures)
    footer()


main()
