"""The whole Stage 27 run, its scenarios, its API, its snapshot and its documents."""

from __future__ import annotations

import http.client
import json
import shutil

import pytest
from helpers import copy_db, running

from meridian.core import exports
from meridian.stages import s27_bench, s27_docs, s27_pipeline
from meridian.stages.s23_cases import NotFound
from meridian.stages.s27_config import DISCLOSURE
from meridian.web import snapshot, stage27
from meridian.web.pages27 import ServingSite

API = "/api/v1/stage27"
CEILING = 950000000  # Stage 25: $10M less its reserve of 5%
PLAT, CFO, CTO, OPS, HOSP = "u-etec-platform", "u-etec-cfo", "u-etec-cto", "u-etec-ops", "u-hosp-2"


@pytest.fixture
def out(demo27_run, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo27_run[1]))
    return demo27_run


def test_the_story_from_a_choice_to_an_open_question(demo27_run):
    r = demo27_run[0]
    c, x = r["choice"], r["stress_test"]
    assert "Stage 29 refused" in c["cheaper_model"] and "it needs cfo" in c["own_approval"] and c["booked"] == 5
    assert (x["ledger_changes"], x["change_minor"], x["entry_id"]) == (1, 17010000, "FIN-270006")
    assert "exactly $6,000.00" in x["without_the_money"]
    assert r["after"]["works"] == [] and r["dispute"]["answer"]
    assert r["today"]["floor_source"].startswith("exports/stage-29") and not r["today"]["floor_simulated_only"]
    db = s27_pipeline.open_office(demo27_run[2])
    try:
        assert [k["state"] for k in db.cases()] == ["approved", "waiting"]
    finally:
        db.db.close()


def test_scenarios_19_20_21(demo27_run):
    s = demo27_run[0]["scenarios"]
    assert (s["passed"], s["total"]) == (3, 3), [r["differences"] for r in s["results"]]
    assert all(r["baseline_unchanged"] for r in s["results"])


def test_the_effect_on_stage_25(demo27_run):
    s = demo27_run[0]["seats"]
    seat, vendors = 19400000, 180000000
    assert s["seat_minor"] == seat and seat * 39 + vendors <= CEILING < seat * 40 + vendors
    assert seat * 39 + vendors + 17010000 > CEILING
    assert (s["today"], s["after_the_price_rise"], s["after_moving_to_local"]) == (39, 38, 39)


def test_every_result_labelled(out):
    for name in ("cost_ledger", "unit_costs", "feasibility_report", "cost_assumptions"):
        body = json.loads((out[1] / "exports/stage-27" / f"{name}.json").read_text(encoding="utf-8"))
        assert body["records"] and all(r["label"] == "synthetic · projected" and r["disclosure"] == DISCLOSURE
                                       and r["origin"] == "synthetic" for r in body["records"]), name
    rows = out[0]["runs"]
    assert len(rows) == 5 and [r["model"].split(",")[0] for r in rows] == ["none"] * 3 + ["simulated"] * 2


def test_no_gpu_claim(out):
    texts = {f.name: f.read_text(encoding="utf-8") for f in (out[1] / "reports/stage-27").glob("*.json")}
    texts |= snapshot.build_27(out[2]) | s27_docs.build()
    for name, text in texts.items():
        for line in text.splitlines():
            if "GPU" in line:
                assert "No GPU" in line or "no GPU" in line or '"gpu": "none used"' in line, f"{name}: {line[:160]}"
    assert "No GPU" in texts["benchmark.json"]


def test_a_second_run_on_the_same_database_is_refused(out, tmp_path):
    db = copy_db(out[2], tmp_path / "x.db")
    for again in (s27_pipeline.demo, s27_pipeline.fresh):
        with pytest.raises(RuntimeError, match="already run"):
            again(db)


def test_without_stage_29_the_floor_is_a_labelled_stand_in(demo27_run, demo29_run, tmp_path, monkeypatch):
    shutil.copytree(demo29_run[1] / "exports" / "stage-23", tmp_path / "exports" / "stage-23")
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    with pytest.raises(RuntimeError, match="no quality floor from Stage 29"):
        s27_pipeline.demo(copy_db(demo29_run[2], tmp_path / "x.db"))
    s27_pipeline.fresh(copy_db(demo29_run[2], tmp_path / "y.db"))
    s = s27_pipeline.open_office(tmp_path / "y.db")
    try:
        o = s.options()
        assert o["floor_simulated_only"] and o["choice"] == "D"
        assert "SIMULATED ONLY" in ServingSite().home(s, o)
    finally:
        s.db.close()


def test_without_the_shared_workload_nothing_runs(demo29_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    with pytest.raises(RuntimeError, match="no shared workload"):
        s27_pipeline.demo(tmp_path / "x.db")


def test_snapshot_is_clean_and_read_only(out):
    files = snapshot.build_27(out[2])
    assert snapshot.scan(files) == [] and "<form" not in "".join(files.values())
    home = files["index.html"]
    assert "$454,200" in home and "$486,000" in home and "$6,000 more" in home and "$90,000 once" in home


def test_the_documents_match_the_results(out):
    for name, text in s27_docs.build().items():
        assert DISCLOSURE in text
        saved = (s27_docs.FOLDER / name).read_text(encoding="utf-8")
        if name == "CAPACITY_FORECAST.md":  # the speed test of one laptop is saved apart from the demo
            text, saved = (x.split("## What one laptop did")[0] for x in (text, saved))
        assert saved == text, f"run the docs command: {name}"


@pytest.fixture
def ask(demo27_run, demo29_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo27_run[1]))
    db = copy_db(demo29_run[2], tmp_path / "api.db")
    s27_pipeline.fresh(db)
    with running(db) as srv:
        def go(method, path, user, body=None):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
            headers = {"X-Meridian-User": user, **({"Content-Type": "application/json"} if body is not None else {})}
            c.request(method, API + path, json.dumps(body) if body is not None else None, headers)
            r = c.getresponse()
            found = (r.status, json.loads(r.read()))
            c.close()
            return found
        yield go


GOOD = {"action_key": "a:1", "scenario_id": "SCN-FY27-GROUP", "option": "D", "ask_minor": 0, "reason": "Good enough"}


def test_the_api_follows_the_rules(ask):
    assert ask("GET", "/options", CFO)[1]["choice"] == "D"
    status, made = ask("POST", "/recommendations", PLAT, GOOD)
    assert status == 201 and ask("POST", "/recommendations", PLAT, GOOD)[0] == 200
    yes = {"action_key": "a:2", "outcome": "approved", "reason": "Checked the table"}
    assert ask("POST", f"/decisions/{made['case_id']}", PLAT, yes)[0] == 403
    assert ask("POST", f"/decisions/{made['case_id']}", CFO, yes)[1]["booked"]
    assert len(ask("GET", "/ledger", CTO)[1]["entries"]) == 5
    refused = ask("POST", "/recommendations", PLAT, {**GOOD, "action_key": "a:3", "option": "F"})
    assert refused[0] == 409 and "Stage 29 refused" in refused[1]["error"]["message"]
    test = {"changes": {"vendor_price_change_bp": 7500, "serving_budget_minor": 48000000}}
    assert ask("POST", "/scenarios", OPS, test)[0] == 403
    sid = ask("POST", "/scenarios", CFO, test)[1]["scenario_id"]
    assert ask("GET", f"/options?scenario={sid}", OPS)[1]["short_by_minor"] == 600000
    waiting = ask("POST", "/recommendations", PLAT, {**GOOD, "action_key": "a:4"})[1]["case_id"]
    prices = {"action_key": "a:5", "change_bp": 7500, "reason": "The vendor wrote to us"}
    assert ask("POST", "/prices", CFO, prices)[0] == 403 and ask("POST", "/prices", PLAT, prices)[0] == 201
    old = ask("POST", f"/decisions/{waiting}", CFO, {**yes, "action_key": "a:6"})
    assert old[0] == 409 and "prices changed" in old[1]["error"]["message"]


def test_a_division_reaches_its_own_share_only(ask):
    assert ask("GET", "/my-share", HOSP)[1]["product"] == "P-05"
    for path in ("/options", "/ledger", "/cases", "/export"):
        assert ask("GET", path, HOSP)[0] == 403, path
    assert ask("POST", "/disputes", HOSP, {"action_key": "s:1", "text": "We send few long requests"})[0] == 201
    assert ask("POST", "/disputes", "u-group-risk", {"action_key": "s:2", "text": "Not my division"})[0] == 403


def test_invalid_input_and_failed_dependency(ask, tmp_path, monkeypatch):
    for bad in ({k: v for k, v in GOOD.items() if k != "option"}, {**GOOD, "extra": 1}, {**GOOD, "ask_minor": "0"},
                {**GOOD, "option": 4}, {**GOOD, "ask_minor": 0.5}, {**GOOD, "ask_minor": True},
                {**GOOD, "ask_minor": float("inf")}, {**GOOD, "ask_minor": float("nan")}):
        assert ask("POST", "/recommendations", PLAT, bad)[0] == 400, bad
    for body in ({"changes": {"vendor_price_change_bp": -20000, "serving_budget_minor": 1}}, {"changes": 3}, {}):
        assert ask("POST", "/scenarios", CFO, body)[0] == 400, body
    assert ask("GET", "/options?scenario=SCN-FY27-V00000000", CFO)[0] == 404
    assert ask("GET", "/cases/CASE-279999", CFO)[0] == 404 and ask("GET", "/nothing", CFO)[0] == 404
    assert ask("GET", "/options", "nobody")[0] == 401 and ask("GET", "/tasks/TSK-999999/route", OPS)[0] == 404
    assert ask("GET", "/export", OPS)[0] == 200
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path / "empty"))
    assert ask("GET", "/export", OPS)[0] == 404
    assert ask("GET", "/options", CFO)[1]["floor_simulated_only"]


def test_a_damaged_report_says_so(out, tmp_path, monkeypatch):
    shutil.copytree(out[1], tmp_path / "o")
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path / "o"))
    for name in ("bench", "outage"):
        (tmp_path / "o/reports/stage-27" / f"{name}.json").write_text('{"a', encoding="utf-8")
    assert stage27.speed() is None
    with pytest.raises(NotFound, match="outage.json is damaged"):
        stage27.report("outage")


def test_the_reserve_is_counted_against_the_lead(out):
    s = out[0]["share"]
    assert (s["with_reserve_minor"], s["lead_minor"], s["lead_with_reserve_minor"]) == (47820000, 3180000, 780000)
    assert (s["break_even_bp"], s["break_even_with_reserve_bp"]) == (5116, 4651)
    assert out[0]["move"]["months_x10_with_exit_cost"] == 104
    memo = s27_docs.build()["CFO_MEMO.md"]
    assert memo.count("$7,800") == 2 and "46.5%" in memo


def test_the_speed_test_counts_real_requests(out, tmp_path):
    rows = s27_bench.run(tmp_path, total=12, clients=(1, 3))
    assert [(r["clients"], r["requests"], r["errors"]) for r in rows] == [(1, 12, 0), (3, 12, 0)]
    assert all(0 < r["p50_ms"] <= r["p95_ms"] <= r["p99_ms"] for r in rows)


def test_a_changed_export_is_noticed(out, tmp_path):
    shutil.copytree(out[1] / "exports/stage-27", tmp_path / "x")
    f = tmp_path / "x" / "cost_assumptions.json"
    f.write_text(f.read_text(encoding="utf-8").replace("180000000", "100000000"), encoding="utf-8")
    assert exports.read(27, folder=tmp_path / "x")["problems"]
