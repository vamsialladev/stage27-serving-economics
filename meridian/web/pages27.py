"""Pages for the cost office. Same rules as the other pages: `static=True` leaves out every form."""

from __future__ import annotations

from typing import Any

from meridian.core.approvals import Identity
from meridian.core.money import fmt
from meridian.stages.s23_config import identities
from meridian.stages.s27_config import DISCLOSURE, NAMES, config
from meridian.stages.s27_office import CAN
from meridian.stages.s27_sourcing import WORDS
from meridian.web.pages import Site, esc, table, when

SHORT = {"api_calls": "Outside calls", "infrastructure": "Machines", "idle": "Waiting unused", "support": "Support",
         "review": "Checks", "egress": "Data out"}
STATES = {"waiting": "Waiting for the CFO", "approved": "Approved", "declined": "Declined"}
EVENTS = {"recommended": "Recommended", "decided": "Decision", "disputed": "Disputed", "answered": "Answered"}


def usd(minor: int | None) -> str:
    return fmt(minor, 0)


def name(user_id: str) -> str:
    who = identities().get(user_id)
    return who.name if who else "The system"


def pc(bp: int) -> str:
    return f"{bp / 100:g}%"


def busy(bp: int) -> str:
    return f"{(bp + 50) // 100}%"


def th(text: Any) -> str:
    return f'<th scope="row">{esc(text)}</th>'


def td(label: str, value: Any, num: bool = False, css: str = "") -> str:
    kind = " ".join(x for x in ("num" if num else "", css) if x)
    return f'<td{f" class={chr(34)}{kind}{chr(34)}" if kind else ""} data-label="{esc(label)}">{esc(value)}</td>'


class ServingSite(Site):
    brand = "Serving costs"
    nav = (("home", "Answer"), ("costs", "Costs"), ("capacity", "Capacity"), ("outage", "Outage"),
           ("sourcing", "Sourcing"), ("decisions", "Decisions"))
    home_path = "/serving"
    base = "/api/v1/stage27/"

    def url(self, page: str) -> str:
        if self.static:
            return "index.html" if page == "home" else f"{page.replace('/', '-').replace('?scenario=', '-')}.html"
        return "/serving" if page == "home" else f"/serving/{page}"

    def notice(self) -> str:
        return ("Fictional company, made-up prices, synthetic data. No AI model is called and nothing is bought. "
                + ("This is a recorded example: it is read-only." if self.static else "Runs on this computer only."))

    def form(self, api: str, title: str, text: str, button: str, here: str, inner: str = "", plain: bool = False,
             quiet: bool = False) -> str:
        if self.static:
            return ""
        return (f'<form class="panel" data-api="{self.base}{api}"{" data-kind=plain" if plain else ""} data-done="Saved.">'
                f'<h2>{esc(title)}</h2><p>{text}</p>{inner}<button type="submit"{" class=quiet" if quiet else ""}>{esc(button)}</button>'
                f'<p role="status" aria-live="polite"></p><p><a data-reload hidden href="{self.url(here)}">Show the updated page</a></p></form>')

    @staticmethod
    def text(ident: str, field: str, label: str) -> str:
        return (f'<label for="{ident}">{esc(label)}</label><textarea id="{ident}" name="{field}" rows="2" minlength="5" '
                f'maxlength="500" required></textarea>')

    @staticmethod
    def number(ident: str, field: str, label: str, value: Any, scale: int, least: str = "0") -> str:
        return (f'<div><label for="{ident}">{esc(label)}</label><input id="{ident}" name="{field}" type="number" step="any" '
                f'min="{least}" data-scale="{scale}" value="{value}" required></div>')

    @staticmethod
    def hidden(**kw: Any) -> str:
        return "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in kw.items())

    # Answer -------------------------------------------------------------------------------------------------------

    @staticmethod
    def options_table(o: dict[str, Any], caption: str) -> str:
        rows = "".join(
            f"<tr>{th(r['option'] + '. ' + r['name'])}{td('All tasks', pc(r['overall_bp']), True)}{td('Critical', pc(r['critical_bp']), True)}"
            f"{td('A year', usd(r['total_minor']), True)}"
            f"{td('Good enough', ('Yes, if a test confirms it' if r['needs_a_test'] else 'Yes') if r['good_enough'] else 'No. ' + '. '.join(r['misses']), css='good' if r['good_enough'] else 'bad')}"
            f"{td('In the budget', 'Yes' if r['fits'] else usd(r['over_minor']) + ' over', css='good' if r['fits'] else 'bad')}</tr>" for r in o["options"])
        return table(caption, [("Way of serving", False), ("All tasks right", True), ("Critical right", True), ("Cost a year", True),
                               ("Good enough?", False), ("In the budget?", False)], rows, caption)

    def answer(self, o: dict[str, Any]) -> str:
        by = {r["option"]: r for r in o["options"]}
        if o["choice"]:
            r = by[o["choice"]]
            return (f'<div class="verdict"><strong>{r["option"]}. {esc(r["name"])}, {usd(r["total_minor"])} a year.</strong>'
                    f'<p>It is the cheapest way that is good enough, and it fits the budget of {usd(o["budget_minor"])}.</p></div>')
        if o["nearest"] is None:
            return '<div class="verdict"><strong>Not possible.</strong><p>No way of serving reaches the quality floor.</p></div>'
        r, once = by[o["nearest"]], config()["one_time_move_minor"].get(o["nearest"], 0)
        extra = f" It also needs {usd(once)} once." if once else ""
        return (f'<div class="verdict"><strong>Not possible with {usd(o["budget_minor"])}.</strong><p>The least that keeps the quality is '
                f'{usd(o["least_budget_minor"])} a year, with option {r["option"]}. That is {usd(o["short_by_minor"])} more.{extra}</p></div>')

    def home(self, s: Any, o: dict[str, Any], stress: dict[str, Any] | None = None, who: Identity | None = None) -> str:
        base = o["scenario_id"].endswith("GROUP")
        f, x = o["floors_bp"], s.levers(o["scenario_id"])
        lead = (f'An option has to be right on {pc(f["overall"])} of all tasks and {pc(f["critical"])} of the critical ones. '
                "That floor comes from Stage 29 and never moves to fit a budget.")
        head = "Which way of running the AI is good enough and costs least?" if base else (
            f'Prices {"rise" if x["vendor_price_change_bp"] >= 0 else "fall"} {pc(abs(x["vendor_price_change_bp"]))} and the budget is {usd(x["serving_budget_minor"])}. What still works?')
        parts = f"<h1>{head}</h1><p class=\"lead\">{lead}</p>{self.answer(o)}{self.options_table(o, 'Six ways to do the same work. Planning values (synthetic · projected)')}"
        if o["floor_simulated_only"]:
            parts += "<p><strong>Stage 29's file is missing or damaged, so this floor is a stand-in (SIMULATED ONLY).</strong></p>"
        if stress:
            t = config()["stress"]
            parts += (f'<h2>Prices rise {pc(t["vendor_price_change_bp"])} and the budget falls 20%</h2>{self.answer(stress)}'
                      + self.options_table(stress, "The same six ways after both changes (synthetic · projected)"))
        if not self.static and who and who.role in CAN["what_if"]:
            parts += ('<form class="panel" data-api="/api/v1/stage27/scenarios" data-kind="scenario" data-goto="/serving"><h2>Try other numbers</h2>'
                      '<p>This is a stress test. It changes no price list and no decision.</p><div class="fields">'
                      + self.number("price", "vendor_price_change_bp", "Price change, %", 75, 100, "-90")
                      + self.number("budget", "serving_budget_minor", "Budget a year, $", 480000, 100)
                      + '</div><button type="submit">Compare again</button><p role="status" aria-live="polite"></p></form>')
        if not base:
            parts += '<p><a href="/serving">Back to today\'s prices</a></p>'
        parts += f'<p class="muted">{esc(DISCLOSURE)} The quality figures are inputs too. What we measured ourselves is on the <a href="{self.url("capacity")}">capacity page</a>.</p>'
        return self.page("Answer", parts, current="home", who=who)

    # Costs --------------------------------------------------------------------------------------------------------

    def costs(self, s: Any, who: Identity | None = None) -> str:
        o, entries = s.options(), s.entries()
        heads = [("Way of serving", False), *((SHORT[k], True) for k in NAMES), ("Per right answer", True)]
        rows = "".join(
            f"<tr>{th(r['option'] + '. ' + r['name'])}" + "".join(td(SHORT[k], usd(r["lines"][k]), True) for k in NAMES)
            + td("Per right answer", f"${r['cost_per_success_minor_x100'] / 10000:.4f}" if r["cost_per_success_minor_x100"] is not None else r["why"], True) + "</tr>" for r in o["options"])
        body = f'<h1>What it costs</h1><p class="lead">Every line of a year, also the people and the machines that wait.</p>{table("Cost lines", heads, rows, "A year at today&#x27;s prices (synthetic · projected)")}'
        body += "<h2>Who pays</h2><p>All products share one way of serving. Each pays by its number of tasks, and the parts add up to the cent.</p>"
        if s.plan() or o["choice"]:
            a = s.shares()
            rows = "".join(f"<tr>{th(r['name'])}{td('Tasks a year', format(r['tasks'], ','), True)}{td('Share', format(r['share_bp'] / 100, '.2f') + '%', True)}{td('Pays', usd(r['total_minor']), True)}</tr>" for r in a["rows"])
            total = sum(r["total_minor"] for r in a["rows"])
            rows += f'<tr class="total">{th("All")}{td("Tasks a year", format(sum(r["tasks"] for r in a["rows"]), ","), True)}{td("Share", "100.00%", True)}{td("Pays", usd(total), True)}</tr>'
            body += table("Shares", [("Product", False), ("Tasks a year", True), ("Share", True), ("Pays", True)], rows, f"Option {a['option']} (synthetic · projected)")
        if over := s.over_budget():
            body += f'<div class="verdict"><strong>The plan costs {usd(over)} more than the budget.</strong><p>A price change did that. The CFO has not decided about it. The head of platform has to recommend again.</p></div>'
        rows = "".join(f"<tr>{th(e['entry_id'])}{td('What', e['what'].capitalize())}{td('Line', NAMES.get(e['cost_category'], 'One-time move'))}{td('Case', 'Plan' if e['scenario_id'].endswith('GROUP') else 'Stress test')}{td('Amount', usd(e['amount_minor']), True)}</tr>" for e in entries)
        body += "<h2>The ledger</h2>" + (table("Ledger", [("Entry", False), ("What", False), ("Line", False), ("Case", False), ("Amount", True)], rows, "Forecasts only. A price change adds one entry and edits none")
                                        if rows else "<p>No plan is approved, so the ledger is empty.</p>")
        rows = "".join(f"<tr>{th('Version ' + str(t['version']))}{td('Change', pc(t['change_bp']), True)}{td('Why', t['reason'])}{td('Recorded by', name(t['actor']))}</tr>" for t in s.tariffs())
        body += f'<h2>Price lists</h2>{table("Price lists", [("Price list", False), ("Change", True), ("Why", False), ("Recorded by", False)], rows)}'
        if who and who.role in CAN["record_prices"]:
            body += self.form("prices", "The vendor changed its prices", "This makes a new price list. Recommendations on the old one can no longer be approved.", "Record the change", "costs",
                              '<div class="fields">' + self.number("change", "change_bp", "Change, %", 75, 100, "-90") + "</div>" + self.text("why", "reason", "Where does it say so?"))
        found = s.disputes()
        body += "<h2>Disputed shares</h2>" + ("" if found else "<p>Nobody has disputed a share.</p>")
        for d in found:
            body += f'<div class="panel"><h3>{esc(next(p["name"] for p in config()["products"] if p["id"] == d["product"]))}, from {esc(name(d["by"]))}</h3><p>{esc(d["text"])}</p><p><strong>Answer:</strong> {esc(d["answer"] or "Waiting for the CTO")}</p></div>'
            if not d["answer"] and who and who.role in CAN["answer"]:
                body += self.form("disputes/answer", "Answer the division", "Your answer changes no share by itself.", "Answer", "costs", self.hidden(about=d["event_id"]) + self.text("message", "message", "Your answer"))
        return self.page("Costs", body, current="costs", who=who)

    def share(self, v: dict[str, Any], who: Identity | None = None) -> str:
        rows = "".join(f"<tr>{th(NAMES[k])}{td('A year', usd(x), True)}</tr>" for k, x in v["lines"].items() if x)
        rows += f'<tr class="total">{th("Your share")}{td("A year", usd(v["total_minor"]), True)}</tr>'
        past = "".join(f'<div class="panel"><p>{esc(d["text"])}</p><p><strong>Answer:</strong> {esc(d["answer"] or "Waiting for the CTO")}</p></div>' for d in v["disputes"])
        body = (f'<h1>What {esc(v["name"])} {"pays" if v["approved"] else "would pay"}</h1><p class="lead">{v["tasks"]:,} tasks a year, {v["share_bp"] / 100:.2f}% of all tasks. You see only your own share.{"" if v["approved"] else " No plan is approved yet."}</p>'
                f'{table("Your share", [("Line", False), ("A year", True)], rows, "Synthetic · projected")}'
                + self.form("disputes", "Ask for another look", "The CTO reads it and answers here. Your share stays the same until then.", "Send", "my-share", self.text("text", "text", "What is wrong with your share?"))
                + (f"<h2>Earlier questions</h2>{past}" if past else ""))
        return self.page("Your share", body, current="home", who=who)

    # Capacity -----------------------------------------------------------------------------------------------------

    @staticmethod
    def chart(rows: list[dict[str, Any]]) -> str:
        """Slowest 5% of answers against the load. The table below holds the same figures."""
        wide, high, left, foot = 640, 260, 56, 40
        most, top = max(r["tasks_an_hour"] for r in rows), max(r["p95_s"] for r in rows)

        def at(load: float, s: float) -> tuple[float, float]:
            return left + load / most * (wide - left - 16), high - foot - s / top * (high - foot - 20)
        lines = "".join(f'<polyline class="{css}" points="{" ".join("{:.0f},{:.0f}".format(*at(r["tasks_an_hour"], r[k])) for r in rows)}"/>' for k, css in (("p95_s", "l1"), ("p50_s", "l2")))
        dots = "".join('<circle class="{}" cx="{:.0f}" cy="{:.0f}" r="4"/>'.format(css, *at(r["tasks_an_hour"], r[k])) for r in rows for k, css in (("p95_s", "d1"), ("p50_s", "d2")))
        grid = "".join(f'<line class="grid" x1="{left}" x2="{wide - 16}" y1="{at(0, v)[1]:.0f}" y2="{at(0, v)[1]:.0f}"/><text x="{left - 8}" y="{at(0, v)[1] + 4:.0f}" text-anchor="end">{v}</text>' for v in (0, 100, 200) if v <= top)
        ticks = "".join(f'<text x="{at(r["tasks_an_hour"], 0)[0]:.0f}" y="{high - foot + 18}" text-anchor="middle">{r["tasks_an_hour"]}</text>' for r in rows)
        return (f'<figure><svg viewBox="0 0 {wide} {high}" role="img" aria-label="Seconds to an answer by tasks an hour. The table below has every figure.">{grid}{ticks}{lines}{dots}'
                f'<text class="name" x="{left}" y="13">Seconds. Upper line: slowest 5%. Lower line: half of the answers</text><text x="{wide - 16}" y="{high - 4}" text-anchor="end">Tasks an hour</text></svg>'
                '<figcaption>Simulated clock and made-up service times (synthetic · projected). The table has the same figures.</figcaption></figure>')

    def capacity(self, f: dict[str, Any], b: dict[str, Any], speed: dict[str, Any] | None, who: Identity | None = None) -> str:
        i, seconds = f["inputs"], "{} s".format
        rows = "".join(f"<tr>{th(format(r['tasks_an_hour'], ','))}{td('Busy', busy(r['busy_bp']), True)}{td('Half within', seconds(r['p50_s']), True)}{td('95% within', seconds(r['p95_s']), True)}"
                       f"{td('99% within', seconds(r['p99_s']), True)}{td('Longest line', r['deepest_queue'], True)}{td('Refused', str(r['refused']) + ' of ' + format(r['sent'], ','), True)}{td('Runs with a refusal', str(r['runs_with_refusals']) + ' of ' + str(r['runs']), True)}</tr>" for r in f["rows"])
        body = (f'<h1>How much can our own machines take?</h1><p class="lead">Up to {f["highest_load_without_refusals"]} tasks an hour nobody was refused in {f["rows"][0]["runs"]} runs. The planned peak is {i["planned_peak"]}.</p>'
                f'<p>{i["workers"]} workers, {i["service_seconds"]} seconds a task, a line of {i["queue_limit"]}, and {i["cold_start_seconds"]} seconds to start. All made up. A refused task counts as an error.</p>{self.chart(f["rows"])}'
                + table("Load", [("Tasks an hour", False), ("Busy", True), ("Half within", True), ("95% within", True), ("99% within", True), ("Longest line", True), ("Refused", True), ("Runs with a refusal", True)], rows, "One run in detail. The last column repeats it with other random arrivals"))
        arms = "".join(f"<tr>{th(a['name'])}{td('All', '{right} of {of}'.format(**a['overall']), True)}{td('Critical', '{right} of {of}'.format(**a['critical']), True)}{td('Wrong match', a['wrong_match'], True)}"
                       f"{td('Calls', a['calls'], True)}{td('Kind of result', 'Measured' if a['measured'] else 'Simulated: the share of right answers is an input')}</tr>" for a in b["arms"])
        body += (f'<h2>The same payments for every way</h2><p>{b["workload"]["held_out"]} payments that nobody learned from, {b["workload"]["critical_held_out"]} of them $2,000 or more. Most were made by the author of the rules. '
                 "The small classifier is a few lines of Python, not a language model. It misses the 95% floor on all tasks.</p>"
                 + table("Benchmark", [("Way", False), ("All right", True), ("Critical right", True), ("Wrong matches", True), ("Outside calls", True), ("Kind of result", False)], arms))
        if speed:
            rows = "".join(f"<tr>{th(str(r['clients']))}{td('Requests a second', r['requests_per_second'], True)}{td('Half within', str(r['p50_ms']) + ' ms', True)}{td('95% within', str(r['p95_ms']) + ' ms', True)}"
                           f"{td('99% within', str(r['p99_ms']) + ' ms', True)}{td('Errors', str(r['errors']) + ' of ' + str(r['requests']), True)}</tr>" for r in speed["loads"])
            m = speed["machine"]
            body += (f'<h2>What this laptop did</h2><p>The classifier behind this app, asked by 1 to 16 clients at once. {m["cpus"]} CPU threads, {esc(m["system"])}, Python {esc(m["python"])}, no GPU. Measured once, so another run gives other figures.</p>'
                     + table("This laptop", [("Clients", False), ("Requests a second", True), ("Half within", True), ("95% within", True), ("99% within", True), ("Errors", True)], rows, "Synthetic · measured"))
        return self.page("Capacity", body, current="capacity", who=who)

    def outage(self, o: dict[str, Any], who: Identity | None = None) -> str:
        g, hand = o["goal"], o["by_hand"]
        rows = "".join(f"<tr>{th('Reserved elsewhere' if d['reserved_capacity'] else 'Nothing reserved')}{td('Away', str(d['minutes_away']) + ' minutes', True)}{td('Goal', 'Met' if d['met'] else 'Missed', css='good' if d['met'] else 'bad')}"
                       f"{td('Accepted', d['accepted'], True)}{td('Lost', d['lost'], True)}{td('By hand', d['by_hand'], True)}{td('Caught up after', str(d['caught_up_after_minutes']) + ' minutes', True)}</tr>" for d in o["drills"])
        steps = "".join(f"<li>{esc(x)}</li>" for x in hand["steps"])
        body = (f'<h1>The outside model stops answering</h1><p class="lead">Our goal: back within {g["back_within_minutes"]} minutes, and no accepted task lost.</p>'
                + table("Two drills", [("Capacity", False), ("Away", True), ("Goal", False), ("Accepted meanwhile", True), ("Lost", True), ("By hand", True), ("Caught up after", True)], rows,
                        "The clock and the step times are made up. The file and the restart in the middle are real")
                + f'<h2>Critical tasks by hand</h2><p>{hand["critical_an_hour"]} an hour, {hand["minutes_each"]} minutes each, and a second person checks one in ten. That takes {hand["people"]} people, led by the {esc(hand["role"])}.</p><ol>{steps}</ol>')
        return self.page("Outage", body, current="outage", who=who)

    def sourcing(self, c: dict[str, Any], who: Identity | None = None) -> str:
        def cap(r: dict[str, Any]) -> str:
            return "None" if r["price_cap_bp"] is None else "Our own cost" if not r["price_cap_bp"] else f"{pc(r['price_cap_bp'])} a year"
        rows = "".join(f"<tr>{th(r['name'])}{td('Works in', r['region'])}{td('Points', r['points'] if r['allowed'] else 'Out', True)}{td('Price rise capped at', cap(r))}{td('Notice', str(r['notice_days']) + ' days', True)}"
                       f"{td('Cost to leave', usd(r['exit_cost_minor']), True)}{td('Time to replace', str(r['replace_days']) + ' days', True)}</tr>" for r in c["rows"])
        marks = "".join(f"<tr>{th(WORDS[k] + ', weight ' + str(w))}" + "".join(td(r["name"], str(r["scores"][k]) + " of 5", True) for r in c["rows"]) + "</tr>" for k, w in c["criteria"].items())
        out = "".join(f"<li>{esc(r['name'])}: {esc(r['why_out'])}.</li>" for r in c["rows"] if not r["allowed"])
        body = (f'<h1>Who should run it?</h1><p class="lead">The region is a yes or no, not a score. An offer that works in the wrong place is out, also if it is the cheapest.</p>'
                f'{table("Offers", [("Offer", False), ("Works in", False), ("Points of 500", True), ("Price rise capped at", False), ("Notice", True), ("Cost to leave", True), ("Time to replace", True)], rows, "Fictional vendors, made-up terms. Nobody was asked")}'
                f'<h2>Out before the scoring</h2><ul>{out}</ul><h2>The marks</h2>{table("Marks", [("What counts", False), *((r["name"], True) for r in c["rows"])], marks)}'
                "<p>The author gave the marks. They order the offers and prove nothing about a real vendor.</p>")
        return self.page("Sourcing", body, current="sourcing", who=who)

    # Decisions ----------------------------------------------------------------------------------------------------

    @staticmethod
    def about(c: dict[str, Any]) -> str:
        return f"Option {c['option']}: {config()['options'][c['option']]['name']}"

    def decisions(self, s: Any, who: Identity | None = None) -> str:
        cases = s.cases()
        rows = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + c["case_id"])}">{c["case_id"]}</a></th>{td("What", self.about(c))}{td("Case", "Today" if c["scenario_id"].endswith("GROUP") else "Stress test")}'
                       f"{td('More money', usd(c['body']['ask_minor']) if c['body']['ask_minor'] else 'None', True)}{td('State', STATES[c['state']] + (', no longer current' if c['why_not_current'] else ''))}</tr>" for c in cases)
        body = '<h1>Decisions</h1><p class="lead">The head of platform recommends and the CFO decides. A price change stops an old recommendation.</p>' + (
            table("Cases", [("Case", False), ("What", False), ("When", False), ("More money", True), ("State", False)], rows) if rows else "<p>Nothing has been recommended yet.</p>")
        if who and who.role in CAN["recommend"]:
            sids = [("SCN-FY27-GROUP", "Today's prices"), *((t["scenario_id"], f'Stress test: {t["vendor_price_change_bp"] / 100:+g}%, budget {usd(t["serving_budget_minor"])}') for t in s.tests())]
            pick = '<div><label for="scenario">Prices and budget</label><select id="scenario" name="scenario_id">' + "".join(f'<option value="{i}">{esc(t)}</option>' for i, t in sids) + "</select></div>"
            pick += '<div><label for="option">Way of serving</label><select id="option" name="option">' + "".join(f'<option value="{k}">{k}. {esc(o["name"])}</option>' for k, o in config()["options"].items()) + "</select></div>"
            body += self.form("recommendations", "Recommend", "It must reach the floor. If it costs more than the budget, ask for exactly the missing money.", "Recommend", "decisions",
                              f'<div class="fields">{pick}{self.number("ask", "ask_minor", "More money a year, $", 0, 100)}</div>' + self.text("reason", "reason", "Why?"))
        return self.page("Decisions", body, current="decisions", who=who)

    def case(self, c: dict[str, Any], who: Identity | None = None) -> str:
        b, here, forms = c["body"], f"case/{c['case_id']}", ""
        stop = c["why_not_bookable"] if c["state"] == "waiting" and not c["why_not_current"] else None
        if c["state"] == "waiting" and who and who.role in CAN["decide"]:
            for word, ident, say in (("approved", "yes", "Approve"), ("declined", "no", "Decline")):
                forms += self.form(f"decisions/{c['case_id']}", say, "You did not recommend it, so you may decide." if word == "approved" else "The platform team gets your reason.", say, here,
                                   self.hidden(outcome=word) + self.text(ident, "reason", "What did you check?" if word == "approved" else "Why?"), quiet=word == "declined")
        stale = f'<p class="verdict"><strong>It no longer counts.</strong> {esc(c["why_not_current"])}</p>' if c["why_not_current"] else ""
        if stop:
            stale += f'<p class="verdict"><strong>It cannot be approved yet.</strong> {esc(stop)}</p>'
        log = "".join(f"<tr>{th(EVENTS[e['type']])}{td('Who', name(e['actor']))}{td('Note', (e['payload'].get('outcome', '').capitalize() + '. ' if e['payload'].get('outcome') else '') + e['payload']['reason'])}{td('When', when(e['ts']))}</tr>" for e in c["events"])
        once = f"<li>Once: {usd(b['once_minor'])}</li>" if b["once_minor"] else ""
        test = "" if c["scenario_id"].endswith("GROUP") else "<p>This is a plan for a stress test. Approving it books nothing and moves nothing.</p>"
        warn = "<p><strong>Its quality is an input, not a test result.</strong> Local serving needs its own verdict from Stage 29 before anybody moves.</p>" if c["option"] == "E" else ""
        body = (f'<p><a href="{self.url("decisions")}">All decisions</a></p><h1>{esc(self.about(c))}</h1><p class="lead"><span data-state-text>{STATES[c["state"]]}</span></p>{stale}{test}{warn}'
                f'<ul><li>A year: {usd(b["total_minor"])}</li><li>More money a year: {usd(b["ask_minor"]) if b["ask_minor"] else "none"}</li>{once}<li>Price list: version {c["tariff"]}</li></ul>{forms}'
                f'<h2>History</h2>{table("History", [("Step", False), ("Who", False), ("Note", False), ("When", False)], log)}')
        return self.page(c["case_id"], body, current="decisions", who=who)

    def error(self, code: int, message: str, who: Identity | None = None, path: str = "") -> str:
        title = {403: "You cannot open this", 404: "We could not find that"}.get(code, "That did not work")
        return self.page(title, f'<h1>{title}</h1><p>{esc(message)}</p><p>Switch who you are viewing as at the top.</p>', who=who)


class ShareSite(ServingSite):
    """What a division sees: its own share, and no way to the rest."""
    nav = (("home", "Your share"),)
    home_path = "/serving/my-share"

    def url(self, page: str) -> str:
        return "/serving/my-share" if page in ("home", "my-share") else super().url(page)
