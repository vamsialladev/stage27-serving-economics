"""The rules of the cost office: who may do what, one ledger change for one
price change, and old results that stop counting."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from meridian.core import evidence, scenario
from meridian.core.approvals import AccessError, RoleViolation, SeparationViolation, TenantViolation
from meridian.core.db import Database
from meridian.core.events import ActionKeyConflict
from meridian.stages.s23_cases import InvalidRequest, InvalidState, NotFound
from meridian.stages.s23_config import identify
from meridian.stages.s23_pipeline import open_store
from meridian.stages.s27_config import config
from meridian.stages.s27_office import NotFeasible, Serving
from meridian.stages.s27_pipeline import people
from meridian.stages.s27_scenarios import FLOOR, sandbox

BASE = scenario.GROUP_ID
P = people()


@pytest.fixture
def s():
    with sandbox() as office:
        yield office


def approve(s, option="D", key="k"):
    i = s.recommend(P["platform"], f"{key}:1", BASE, option, 0, "Good enough and in the budget")["case_id"]
    return s.decide(P["cfo"], f"{key}:2", i, "approved", "Checked the table")


def total(s, sid=BASE):
    return sum(e["amount_minor"] for e in s.entries(sid))


def test_an_approval_books_every_line_once(s):
    assert approve(s)["booked"] and total(s) == 45420000 and len(s.entries()) == 5
    assert s.decide(P["cfo"], "k:2", "CASE-270001", "approved", "Checked the table")["replayed"]
    assert len(s.entries()) == 5 and all(e["kind"] == "forecast" for e in s.entries())


@pytest.fixture
def tested(s, monkeypatch):
    """As if Stage 29 had judged a version for local serving."""
    monkeypatch.setitem(config()["options"]["E"], "version", "local-1")
    s.floor = lambda: {**FLOOR, "allowed_versions": ["1.1.0", "local-1"]}


def test_local_serving_waits_for_its_test(s):
    s.record_prices(P["platform"], "l:1", 7500, "The vendor wrote to us")
    i = s.recommend(P["platform"], "l:2", BASE, "E", 0, "It costs least and fits")["case_id"]
    with pytest.raises(InvalidState, match="Nobody has tested the quality of option E"):
        s.decide(P["cfo"], "l:3", i, "approved", "It is the cheapest")
    assert s.entries() == [] and s.decide(P["cfo"], "l:4", i, "declined", "Test it first")["state"] == "declined"


def test_nothing_is_approved_on_a_stand_in_floor(s):
    i = s.recommend(P["platform"], "z:1", BASE, "D", 0, "Good enough and in the budget")["case_id"]
    s.floor = lambda: {**FLOOR, "simulated_only": True}
    with pytest.raises(InvalidState, match="stand-in"):
        s.decide(P["cfo"], "z:2", i, "approved", "Checked the table")
    assert s.entries() == []


def test_we_move_once_and_pay_for_it_once(s, tested):
    approve(s)
    approve(s, "E", "m")
    s.record_prices(P["platform"], "w:1", 1000, "The vendor wrote to us")
    approve(s, "E", "n")
    assert [e["amount_minor"] for e in s.entries() if e["what"] == "one-time move"] == [9000000]
    assert total(s) == 57600000


def test_a_price_rise_shows_that_the_plan_is_over_the_budget(s):
    approve(s)
    assert s.over_budget() == 0
    s.record_prices(P["platform"], "u:1", 7500, "The vendor wrote to us")
    assert s.over_budget() == 2430000
    assert [e["evidence_id"] for e in s.entries()] == ["EV-270001"] * 5 + ["EV-270003"]


def test_price_changes_together_have_a_limit_and_a_repeat_gives_its_own_answer(s):
    for n in range(2):
        s.record_prices(P["platform"], f"y:{n}", 20000, "The vendor wrote to us")
    assert s.record_prices(P["platform"], "y:0", 20000, "The vendor wrote to us") == {"tariff": 2, "replayed": True}
    with pytest.raises(InvalidRequest, match="20 times"):
        s.record_prices(P["platform"], "y:9", 20000, "The vendor wrote to us")
    assert s.tariff() == 3


def test_every_stress_test_can_be_recommended_on(s):
    r = s.what_if(P["cfo"], 0, 40000000)
    assert s.entries() == [] and [t["scenario_id"] for t in s.tests()] == [r["scenario_id"]]
    with pytest.raises(InvalidRequest, match="GROUP"):
        s.recommend(P["platform"], "t:1", scenario.BASELINE_ID, "D", 0, "The wrong name for today")


def test_another_plan_books_only_the_differences(s, tested):
    approve(s)
    approve(s, "E", "m")
    moved = [e for e in s.entries() if e["what"] == "one-time move"]
    assert [e["amount_minor"] for e in moved] == [9000000]
    assert total(s) - 9000000 == 48600000 and s.plan() == "E"


def test_price_change_recorded_once(s):
    approve(s)
    for n in range(2):
        r = s.record_prices(P["platform"], "p:1", 7500, "The vendor wrote to us")
        assert r["tariff"] == 2 and r["replayed"] == bool(n)
    moved = [e for e in s.entries() if e["what"] == "price change"]
    assert [e["amount_minor"] for e in moved] == [17010000] and total(s) == 62430000 and len(s.tariffs()) == 2
    with pytest.raises(ActionKeyConflict):
        s.record_prices(P["platform"], "p:1", 5000, "The vendor wrote to us")


def test_a_stress_test_changes_no_price_list(s):
    approve(s)
    for _ in range(2):
        r = s.what_if(P["cfo"], 7500, 48000000)
    assert len(s.entries(r["scenario_id"])) == 1 and total(s) == 45420000 and s.tariff() == 1
    i = s.recommend(P["platform"], "x:1", r["scenario_id"], "E", 600000, "Nothing else keeps the quality")["case_id"]
    assert not s.decide(P["cfo"], "x:2", i, "approved", "If it happens")["booked"] and s.plan() == "D"


def test_new_tariff_invalidates_old_results(s):
    evidence.store(s.db, {
        "evidence_id": "EV-270099", "stage": 27, "source": "test", "method": "test", "numerator": 1, "denominator": 1,
        "unit": "x", "limitations": "test", "date": "2027-01-05", "permission": "public-safe", "artifact": "none",
        "origin": "synthetic", "status": "projected", "data_version": s.data_version(), "policy_version": "p",
        "code_version": "c", "model_version": None, "expires_at": "2027-07-05T00:00:00Z"})
    i = s.recommend(P["platform"], "o:1", BASE, "D", 0, "Good enough and in the budget")["case_id"]
    other = Serving(Database(s.db.path), floor=lambda: FLOOR)  # a second worker with its own connection
    try:
        assert other.case(i)["why_not_current"] is None
        s.record_prices(P["platform"], "o:2", 7500, "The vendor wrote to us")
        for office in (s, other):
            with pytest.raises(InvalidState, match="prices changed"):
                office.decide(P["cfo"], "o:3", i, "approved", "It was fine")
        kept = evidence.all_records(other.db, "EV-270099")
        assert len(kept) == 1 and not evidence.is_current(kept[0], s.now())
        assert other.decide(P["cfo"], "o:4", i, "declined", "The prices moved")["state"] == "declined"
    finally:
        other.db.close()


def test_a_lower_quality_floor_verdict_stops_an_open_case(s):
    i = s.recommend(P["platform"], "f:1", BASE, "D", 0, "Good enough and in the budget")["case_id"]
    s.floor = lambda: {**FLOOR, "refused_versions": ["1.1.0", "1.2.0"]}
    with pytest.raises(InvalidState, match="no longer good enough"):
        s.decide(P["cfo"], "f:2", i, "approved", "It was fine")


@pytest.mark.parametrize("option, ask, says", [("F", 0, "Stage 29 refused"), ("A", 0, "88%"), ("C", 0, r"\$84,000"),
                                               ("C", 8399999, "exactly"), ("D", 1, "exactly")])
def test_only_a_good_option_with_the_right_sum_can_be_recommended(s, option, ask, says):
    with pytest.raises(NotFeasible, match=says):
        s.recommend(P["platform"], "r:1", BASE, option, ask, "It looks fine to me")
    assert s.cases() == []


def test_the_two_steps_need_two_roles(s):
    with pytest.raises(RoleViolation):
        s.recommend(P["cfo"], "a:1", BASE, "D", 0, "I decide myself")
    i = s.recommend(P["platform"], "a:2", BASE, "D", 0, "Good enough and in the budget")["case_id"]
    with pytest.raises(RoleViolation):
        s.decide(P["platform"], "a:3", i, "approved", "I know it best")
    two_hats = type(P["cfo"])(P["platform"].user_id, "Both", "cfo", "t-etec")
    with pytest.raises(SeparationViolation):
        s.decide(two_hats, "a:4", i, "approved", "I am also the CFO today")
    for who, wrong in ((identify("u-hosp-2"), TenantViolation), (identify("u-group-risk"), TenantViolation),
                       (identify("u-etec-hr"), RoleViolation)):
        with pytest.raises(wrong):
            s.come_in(who)


def test_two_clicks_at_the_same_time_book_once(s):
    i = s.recommend(P["platform"], "c:1", BASE, "D", 0, "Good enough and in the budget")["case_id"]

    def click(n):
        try:
            return s.decide(P["cfo"], f"c:click:{n}", i, "approved", "Checked the table")["state"]
        except InvalidState:
            return "late"
    with ThreadPoolExecutor(4) as pool:
        assert sorted(pool.map(click, range(4))) == ["approved", "late", "late", "late"]
    assert len(s.entries()) == 5


def test_a_division_sees_and_disputes_only_its_own_share(s):
    approve(s)
    mine = s.my_share(P["hospitality"])
    assert mine["product"] == "P-05" and mine["total_minor"] == 11355000 and "rows" not in mine
    s.dispute(P["hospitality"], "d:1", "We send few long requests")
    assert s.dispute(P["hospitality"], "d:1", "We send few long requests")["replayed"]
    assert len(s.disputes()) == 1 and s.my_share(identify("u-reviewer-1"))["disputes"] == []
    about = s.disputes()[0]["event_id"]
    with pytest.raises(RoleViolation):
        s.answer(P["platform"], "d:2", about, "No, that is fair")
    s.answer(P["cto"], "d:3", about, "We count tasks today")
    with pytest.raises(InvalidState):
        s.answer(P["cto"], "d:4", about, "A second answer")
    with pytest.raises(AccessError):
        s.my_share(P["cfo"])


def test_bad_input_is_refused_and_leaves_nothing(s):
    before = s.db.count("serving_events")
    for fn, wrong in ((lambda: s.record_prices(P["platform"], "b:1", 0, "Nothing changed"), InvalidRequest),
                      (lambda: s.record_prices(P["platform"], "b:1", -9500, "Almost free"), InvalidRequest),
                      (lambda: s.record_prices(P["platform"], "app:1", 100, "A reserved key"), InvalidRequest),
                      (lambda: s.what_if(P["cfo"], 0, -1), InvalidRequest),
                      (lambda: s.recommend(P["platform"], "b:2", "SCN-FY27-V00000000", "D", 0, "No case"), NotFound),
                      (lambda: s.recommend(P["platform"], "b:2", BASE, "Z", 0, "No such option"), InvalidRequest),
                      (lambda: s.recommend(P["platform"], "b:2", BASE, "D", 0, " "), InvalidRequest),
                      (lambda: s.case("CASE-279999"), NotFound)):
        with pytest.raises(wrong):
            fn()
    assert s.db.count("serving_events") == before and s.tariff() == 1


def test_the_records_cannot_be_edited(s):
    approve(s)
    for table in ("s27_tariffs", "s27_cases", "s27_entries", "serving_events"):
        with pytest.raises(Exception, match="append-only"):
            s.db.conn.execute(f"DELETE FROM {table}")


def test_a_restart_goes_on_where_it_stopped(tmp_path):
    one = Serving(open_store(tmp_path / "x.db"), floor=lambda: FLOOR)
    one.set_up()
    approve(one)
    last = one.now()
    one.db.close()
    two = Serving(open_store(tmp_path / "x.db"), floor=lambda: FLOOR)
    try:
        two.set_up()
        assert two.now() >= last and two.plan() == "D" and two.tariff() == 1 and two.cases()[0]["state"] == "approved"
    finally:
        two.db.close()
