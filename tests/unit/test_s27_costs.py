"""Stage 27's arithmetic: options, shares, the queue, the outage, the offers and the benchmark."""

from __future__ import annotations

import pytest

from meridian import paths
from meridian.stages import s27_capacity as capacity
from meridian.stages import s27_config, s27_costs, s27_sourcing, s27_workload
from meridian.stages.s23_cases import InvalidRequest
from meridian.stages.s27_config import config
from meridian.stages.s27_costs import allocate, compare, lines, payback, per_success

FLOOR = config()["floor_stand_in"]
SHOCK = config()["stress"]


def by(o):
    return {r["option"]: r for r in o["options"]}


def test_price_shock_and_budget_cut():
    """The table of the plan, worked out by hand."""
    today = compare(config()["budget_minor"], FLOOR)
    after = compare(SHOCK["serving_budget_minor"], FLOOR, [SHOCK["vendor_price_change_bp"]])
    assert {k: r["total_minor"] // 100 for k, r in by(today).items()} == {
        "A": 180000, "B": 358800, "C": 684000, "D": 454200, "E": 486000, "F": 363480}
    assert {k: r["total_minor"] // 100 for k, r in by(after).items()} == {
        "A": 180000, "B": 472200, "C": 1062000, "D": 624300, "E": 486000, "F": 465540}
    assert today["choice"] == "D" and today["works"] == ["D", "E"] and today["short_by_minor"] == 0
    assert after["choice"] is None and after["works"] == [] and after["nearest"] == "E"
    assert (after["least_budget_minor"], after["short_by_minor"]) == (48600000, 600000)
    assert by(after)["D"]["over_minor"] == 14430000 and by(after)["C"]["over_minor"] == 58200000


def test_cheaper_option_failing_quality_rejected():
    o = by(compare(config()["budget_minor"], FLOOR))
    assert [k for k, r in o.items() if not r["good_enough"]] == ["A", "B", "F"]
    assert all(o[k]["fits"] for k in "ABF")
    assert o["A"]["misses"] == ["All tasks 88%, and 95% is needed", "Critical tasks 90%, and 95% is needed"]
    assert o["F"]["misses"] == ["Critical tasks 80%, and 95% is needed", "Stage 29 refused version 1.2.0"]
    assert o["F"]["overall_bp"] == max(r["overall_bp"] for r in o.values())


def test_floor_and_budget_at_the_figure():
    o = dict(config()["options"]["D"], overall_bp=9500, critical_bp=9500)
    assert s27_costs.misses(o, FLOOR) == [] and len(s27_costs.misses({**o, "overall_bp": 9490}, FLOOR)) == 1
    assert compare(45420000, FLOOR)["choice"] == "D"
    short = compare(45419999, FLOOR)
    assert short["choice"] is None and short["short_by_minor"] == 1


def test_no_option_is_good_enough():
    o = compare(10**9, {**FLOOR, "floors_bp": {"overall": 9900, "critical": 9900}})
    assert o["choice"] is o["nearest"] is o["least_budget_minor"] is o["short_by_minor"] is None


def test_allocation_totals_100_percent_and_ledger():
    r = allocate(lines("D"), config()["products"])
    assert [x["share_bp"] for x in r["rows"]] == [4167, 3333, 2500] and r["share_bp_total"] == 10000
    assert [x["total_minor"] for x in r["rows"]] == [18925000, 15140000, 11355000]
    shock = allocate({"api_calls": 17010000}, config()["products"])
    assert [x["total_minor"] for x in shock["rows"]] == [7087500, 5670000, 4252500]
    for n in (1, 3, 7):
        rows = [{"id": f"P-{i}", "name": "x", "tenant": "t", "tasks": 10 + i * i} for i in range(n)]
        a = allocate({"x": 10_000_001, "y": 7}, rows)
        assert sum(x["total_minor"] for x in a["rows"]) == 10_000_008 and a["share_bp_total"] == 10000, n
        assert all(sum(x["lines"][k] for x in a["rows"]) == v for k, v in (("x", 10_000_001), ("y", 7)))


def test_shared_cost_without_any_task_stays_with_the_platform():
    a = allocate({"x": 500}, [{**p, "tasks": 0} for p in config()["products"]])
    assert a["unallocated_minor"] == 500 and "platform" in a["why_unallocated"]


def test_zero_successes_undefined_unit_cost():
    for tasks, right in ((0, 9600), (100, 0)):
        r = per_success(500, tasks, right)
        assert r["cost_per_success_minor_x100"] is None and r["why"] == "undefined: no successes"
    assert per_success(45420000, 1_200_000, 9600)["cost_per_success_minor_x100"] == 3943  # $0.3943


@pytest.mark.parametrize("bad", [-9001, 50001, 7500.0, "7500", None, True])
def test_a_price_change_has_limits(bad):
    with pytest.raises(InvalidRequest):
        lines("D", [bad])


def test_payback_and_the_share_where_the_answer_turns():
    p = payback(62430000, 48600000, 9000000)
    assert p == {"saves_a_year_minor": 13830000, "once_minor": 9000000, "months_x10": 78,
                 "first_year_minor": 57600000, "first_year_saving_minor": 4830000}
    assert payback(1, 1, 5)["months_x10"] is None
    # $486,000 less D's fixed lines of $222,000 is $264,000, of $516,000 for calls and data if every task goes out
    assert s27_costs.break_even_share() == 5116
    # with $24,000 of reserve only $240,000 is left
    assert s27_costs.break_even_share(extra_minor=2400000) == 4651


def test_outage_recovery_against_declared_objectives():
    goal = config()["outage"]["goal"]
    with_, without = (capacity.drill(goal, r) for r in (True, False))
    assert (with_["minutes_away"], with_["met"]) == (35, True)
    assert (without["minutes_away"], without["met"]) == (105, False)
    for d, accepted in ((with_, 233), (without, 700)):
        assert d["goal"] == goal and d["restarted_in_the_middle"]
        assert (d["accepted"], d["finished"], d["lost"]) == (accepted, accepted, 0)
        assert (d["label"], d["lost_label"]) == ("synthetic · projected", "synthetic · measured")


def test_manual_alternative_for_critical_work():
    h = capacity.people_by_hand()
    assert (h["critical_an_hour"], h["minutes_each"], h["people"]) == (20, 6, 3)  # 132 minutes an hour with the checks
    assert "simulated" in h["role"] and len(h["steps"]) == 5


def test_capacity_run_reports_errors():
    f = capacity.forecast()
    assert [r["tasks_an_hour"] for r in f["rows"]] == config()["capacity"]["loads_an_hour"]
    for r in f["rows"]:
        assert r["answered"] + r["refused"] == r["sent"] and r["p50_s"] <= r["p95_s"] <= r["p99_s"]
        assert {"deepest_queue", "busy_bp", "limit_an_hour"} <= set(r)
    assert f["rows"][-1]["refused"] > 0 and f["highest_load_without_refusals"] == 500
    assert f["rows"][4]["runs_with_refusals"] > 0, "at 600 the workers are full, and only luck avoids a refusal"
    from meridian.stages.s27_bench import summarize
    s = summarize([(0.01, 200), (0.5, 599), (0.02, 500)], 2, 1.0)
    assert (s["requests"], s["errors"], s["p99_ms"]) == (3, 2, 500.0)


@pytest.mark.parametrize("bad", [0, 10_001, 2.5, "400"])
def test_the_queue_refuses_nonsense(bad):
    with pytest.raises(InvalidRequest):
        capacity.queue(bad)


def test_region_rule_excludes_vendor():
    offers = config()["sourcing"]["offers"]
    s = s27_sourcing.scorecard()
    assert s["order"] == ["private", "alder"]
    birch = next(r for r in s["rows"] if r["id"] == "birch")
    assert birch["points"] is None and "United States" in birch["why_out"]
    free = [{**o, "attempt_minor": 0, "scores": dict.fromkeys(o["scores"], 5)} if o["id"] == "birch" else o
            for o in offers]
    assert "birch" not in s27_sourcing.scorecard(free)["order"]
    assert s27_sourcing.to_csv(s).splitlines()[2].split(",")[2] == "no"


@pytest.fixture(scope="module")
def bench(demo_run):
    import json
    rows = json.loads((demo_run[1] / "exports/stage-23/representative_tasks.json").read_text(encoding="utf-8"))
    w = s27_workload.workload(rows["records"])
    return w, s27_workload.benchmark(w)


def test_same_workload_for_every_arm(bench, monkeypatch):
    w, b = bench
    seen, count = [], s27_workload.count
    monkeypatch.setattr(s27_workload, "count",
                        lambda tasks, fn: seen.append([t["task_id"] for t in tasks]) or count(tasks, fn))
    s27_workload.benchmark(w)
    assert len(seen) == 5 and all(x == seen[0] for x in seen)
    assert set(seen[0]) == {t["task_id"] for t in w["tasks"] if t["split"] == "held_out"}
    assert {a["workload_hash"] for a in b["arms"]} == {w["hash"]} and len(b["arms"]) == 5
    assert {a["overall"]["of"] for a in b["arms"]} == {w["counts"]["held_out"]}
    assert w["counts"]["critical_held_out"] >= config()["benchmark"]["least_critical_held_out"]
    assert w["counts"]["from_stage_23"] == 59


def test_what_the_rules_decide_and_what_they_leave_open(bench):
    b = bench[1]
    d, rules = b["decided_by_rules"], b["arms"][0]
    assert (d["of"], d["right"], b["undecided_by_rules"]) == (48, 45, 84) and rules["wrong_match"] == 3
    assert rules["overall"]["right"] == 92, "47 more are right because an open payment counts as no match"


def test_a_version_that_stage_29_does_not_allow_is_out():
    o = by(compare(config()["budget_minor"], {**FLOOR, "allowed_versions": []}))
    assert o["D"]["misses"] == ["Stage 29 has not allowed version 1.1.0"]
    assert [k for k, r in o.items() if r["needs_a_test"]] == ["E"]


def test_the_classifier_never_sees_a_held_out_task(bench):
    held = [t for t in bench[0]["tasks"] if t["split"] == "held_out"]
    with pytest.raises(ValueError, match="development"):
        s27_workload.Classifier(held)


def test_a_simulated_arm_says_so(bench):
    arms = {a["arm"]: a for a in bench[1]["arms"]}
    assert [k for k, a in arms.items() if a["measured"]] == ["rules", "local", "rules_local"]
    assert all("measured" not in arms[k]["label"] for k in ("hosted", "hybrid"))
    assert arms["hybrid"]["calls"] == bench[1]["undecided_by_rules"] < arms["hosted"]["calls"]


def test_energy_estimate_labelled():
    e = s27_costs.energy()
    # 2 machines, 8,760 hours, 350 W for 30% of the time and 90 W for the rest
    assert e["kwh_a_year"] == round(2 * 8.76 * (350 * .3 + 90 * .7)) == 2943
    assert (e["status"], e["note"], e["unit"], e["utilization_bp"]) == ("unverified", "assumption", "kWh a year", 3000)
    assert "not a meter" in e["source"]


def test_external_calls_off_by_default():
    """Nothing in Stage 27 can call an outside model: no key is read, and only the speed test opens a connection."""
    for f in [*(paths.ROOT / "meridian/stages").glob("s27_*.py"), paths.ROOT / "meridian/web/stage27.py"]:
        text = f.read_text(encoding="utf-8")
        for word in ("anthropic", "openai", "API_KEY", "https://", "urllib", "import requests"):
            assert word not in text, f"{f.name}: {word}"
        assert ("http.client" in text) == (f.name == "s27_bench.py"), f.name
    assert '"127.0.0.1"' in (paths.ROOT / "meridian/stages/s27_bench.py").read_text(encoding="utf-8")


def test_a_missing_floor_gives_a_labelled_stand_in(monkeypatch, tmp_path):
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    f = s27_config.quality_floor()
    assert f["simulated_only"] and f["problems"] and "stand_in" in f["source"]
    assert f["floors_bp"] == {"overall": 9500, "critical": 9500}
