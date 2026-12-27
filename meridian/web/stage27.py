"""Routes for the cost office: `/api/v1/stage27/...` and the pages under `/serving`. The rules live in the
stage files."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import TYPE_CHECKING, Any

from meridian import paths
from meridian.core import exports
from meridian.core.approvals import Identity
from meridian.core.scenario import GROUP_ID
from meridian.stages.s23_cases import InvalidRequest, NotFound
from meridian.stages.s27_office import Serving
from meridian.stages.s27_workload import Classifier, rule, workload
from meridian.web.pages27 import ServingSite, ShareSite

if TYPE_CHECKING:
    from meridian.web.server import App

PREFIX = "/serving"
SITE, SHARE = ServingSite(), ShareSite()
CASE = r"(CASE-\d{6})"
NUMBERS = ("vendor_price_change_bp", "serving_budget_minor", "change_bp", "ask_minor")


def attach(app: App) -> None:
    app.serving = Serving(app.db)


def site(app: App) -> ServingSite:
    return SITE


def lands(who: Identity) -> bool:
    return who.role == "platform_lead"


def fields(body: dict[str, Any], *need: str) -> dict[str, Any]:
    missing, unknown = [k for k in need if k not in body], sorted(set(body) - set(need))
    if missing or unknown:
        raise InvalidRequest("; ".join([f"missing {k}" for k in missing] + [f"unknown field {k}" for k in unknown]))
    for k, v in body.items():
        if k in NUMBERS:
            if type(v) is float and v.is_integer():  # a form sends 7500.0
                body[k] = v = int(v)
            if type(v) is not int:
                raise InvalidRequest(f"{k} must be a whole number")
        elif not isinstance(v, str) or len(v) > 600:
            raise InvalidRequest(f"{k} has the wrong type or is too long")
    return body


def write(s: Serving, who: Identity, path: str, body: dict[str, Any]) -> dict[str, Any]:
    if path == "/scenarios":
        if set(body) != {"changes"} or not isinstance(body["changes"], dict):
            raise InvalidRequest("send the two numbers as changes")
        return s.what_if(who, **fields(body["changes"], "vendor_price_change_bp", "serving_budget_minor"))
    if path == "/prices":
        return s.record_prices(who, **fields(body, "action_key", "change_bp", "reason"))
    if path == "/recommendations":
        return s.recommend(who, **fields(body, "action_key", "scenario_id", "option", "ask_minor", "reason"))
    if m := re.fullmatch(f"/decisions/{CASE}", path):
        return s.decide(who, case_id=m[1], **fields(body, "action_key", "outcome", "reason"))
    if path == "/disputes":
        return s.dispute(who, **fields(body, "action_key", "text"))
    if path == "/disputes/answer":
        return s.answer(who, **fields(body, "action_key", "about", "message"))
    raise NotFound("no such address")


@lru_cache(maxsize=1)
def _model() -> tuple[dict[str, dict[str, Any]], Classifier]:
    got = exports.read(23, ("representative_tasks",))
    if got["problems"]:
        raise NotFound("The shared workload is missing. Run `python -m meridian demo` first.")
    tasks = workload(got["records"]["representative_tasks"])["tasks"]
    return {t["task_id"]: t for t in tasks}, Classifier([t for t in tasks if t["split"] == "development"])


def route(task_id: str) -> dict[str, Any]:
    """Which way one synthetic task takes. Used to measure the speed of this app."""
    tasks, classify = _model()
    if task_id not in tasks:
        raise NotFound(f"There is no task {task_id}.")
    t = tasks[task_id]
    found = rule(t)
    return {
        "task_id": task_id,
        "decided_by": "rule" if found is not None else "local classifier",
        "answer": found if found is not None else classify(t),
        "origin": "synthetic",
    }


def report(name: str) -> dict[str, Any]:
    try:
        return json.loads((paths.reports(27) / f"{name}.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise NotFound("This page needs the results of a full run. Run `python -m meridian demo` first.") from None
    except ValueError:
        raise NotFound(f"The file {name}.json is damaged. Run `python -m meridian demo` again.") from None


def api(
    app: App, method: str, path: str, query: dict[str, str], body: dict[str, Any], who: Identity
) -> tuple[int, dict[str, Any]]:
    s = app.serving
    if method == "POST":
        with app.write_lock:
            out = write(s, who, path, body)
            return 200 if out.get("replayed") else 201, {"state": "saved", **out}
    if path == "/my-share":
        return 200, s.my_share(who)
    s.come_in(who)
    if path == "/options":
        return 200, s.options(query.get("scenario", GROUP_ID))
    if path == "/ledger":
        return 200, {"entries": s.entries(), "price_lists": s.tariffs(), "shares": s.shares()}
    if path == "/cases":
        return 200, {"cases": s.cases()}
    if m := re.fullmatch(f"/cases/{CASE}", path):
        return 200, s.case(m[1])
    if m := re.fullmatch(r"/tasks/(TSK-\d{6})/route", path):
        return 200, route(m[1])
    if path == "/export":
        got = exports.read(27, allow_stand_ins=True)
        if got["problems"]:
            raise NotFound("The Stage 27 export is missing. Run `python -m meridian demo` first.")
        return 200, got["records"]
    raise NotFound("no such address")


def page(app: App, path: str, query: dict[str, str], who: Identity) -> str:
    s = app.serving
    if path == "/serving/my-share":
        return SHARE.share(s.my_share(who), who)
    s.come_in(who)
    if not s.tariff():
        raise NotFound("There is no price list yet. Run `python -m meridian demo` first.")
    if path == "/serving":
        return SITE.home(s, s.options(query.get("scenario", GROUP_ID)), who=who)
    if m := re.fullmatch(f"/serving/case/{CASE}", path):
        return SITE.case(s.case(m[1]), who)
    if path in ("/serving/costs", "/serving/decisions"):
        return getattr(SITE, path.rsplit("/", 1)[1])(s, who)
    if path == "/serving/capacity":
        return SITE.capacity(report("capacity_forecast"), report("benchmark"), speed(), who)
    if path in ("/serving/outage", "/serving/sourcing"):
        name = path.rsplit("/", 1)[1]
        return getattr(SITE, name)(report(name), who)
    raise NotFound("There is no page at this address.")


def speed() -> dict[str, Any] | None:
    """The saved speed test of one laptop. It is not part of the demo, so it may be missing."""
    try:
        return report("bench")
    except NotFound:
        return None


def static_pages(s: Serving) -> dict[str, str]:
    x, cases = ServingSite(static=True), s.cases()
    tested = next(c["scenario_id"] for c in cases if c["scenario_id"] != GROUP_ID)
    out = {
        "index.html": x.home(s, s.options(), s.options(tested)),
        "costs.html": x.costs(s),
        "capacity.html": x.capacity(report("capacity_forecast"), report("benchmark"), speed()),
        "outage.html": x.outage(report("outage")),
        "sourcing.html": x.sourcing(report("sourcing")),
        "decisions.html": x.decisions(s),
    }
    return out | {f"case-{c['case_id']}.html": x.case(c) for c in cases}
