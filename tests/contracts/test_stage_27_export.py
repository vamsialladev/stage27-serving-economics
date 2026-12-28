"""What Stages 21, 25 and 30 may rely on. Each consumer reads only the fields it needs."""

from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator

from meridian import paths
from meridian.core import exports
from meridian.stages import s27_export
from meridian.stages.s22_config import check_claims


def load(run, name):
    return json.loads((run[1] / "exports" / "stage-27" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", (*s27_export.RECORDS, "manifest"))
def test_stage27_export_schema(demo27_run, name):
    file = paths.CONTRACTS / f"stage-27-{name.replace('_', '-')}.schema.json"
    schema = json.loads(file.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [f"{list(e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(load(demo27_run, name))]
    assert not errors, errors[:3]
    check_claims(json.dumps(load(demo27_run, name)))


def test_the_export_reads_back_with_every_checksum(demo27_run):
    got = exports.read(27, folder=demo27_run[1] / "exports" / "stage-27")
    assert got["problems"] == [] and set(got["records"]) == set(s27_export.RECORDS)
    m = load(demo27_run, "manifest")
    assert [i["stage"] for i in m["inputs"]] == [23, 29] and m["fixture_inputs"] == []
    assert all(i["status"] == "real local export" for i in m["inputs"])


def test_stage21_can_add_up_the_ledger(demo27_run):
    rows = load(demo27_run, "cost_ledger")["records"]
    plan = [r for r in rows if r["scenario_id"] == "SCN-FY27-GROUP"]
    assert sum(r["amount_minor"] for r in plan) == 45420000 and len(rows) == len(plan) + 1
    for r in rows:
        assert sum(p["amount_minor"] for p in r["by_product"]) == r["amount_minor"], r["entry_id"]
        assert sum(p["share_bp"] for p in r["by_product"]) == 10000 and r["kind"] == "forecast"


def test_stage25_finds_one_vendor_line_with_its_part(demo27_run):
    rows = load(demo27_run, "cost_assumptions")["records"]
    mine = [r for r in rows if r["line"] == "cloud and vendors" and r["division"] == "Enterprise Technology"]
    assert [(r["vendor_minor"], r["serving_calls_minor"]) for r in mine] == [(180000000, 22680000)]
    other = next(r for r in rows if r is not mine[0])
    assert other["vendor_minor"] - 180000000 == other["serving_calls_minor"] - 22680000 == 17010000
    entries = {e["entry_id"]: e["amount_minor"] for e in load(demo27_run, "cost_ledger")["records"]}
    assert all(sum(entries[i] for i in r["entry_ids"]) == r["serving_calls_minor"] for r in rows)


def test_stage30_sees_what_does_not_fit_and_what_it_would_take(demo27_run):
    today, after = load(demo27_run, "feasibility_report")["records"]
    assert (today["choice"], today["works"], today["one_time_minor"]) == ("D", ["D", "E"], 0)
    assert (after["choice"], after["works"], after["short_by_minor"]) == (None, [], 600000)
    assert after["one_time_minor"] == 9000000 and after["least_budget_minor"] == 48600000
    ds = load(demo27_run, "decisions")["records"]
    have = {e["evidence_id"] for e in load(demo27_run, "evidence")["records"]}
    assert len(ds) == 4 and all(set(d["evidence_ids"]) <= have and d["dissent"] and d["disclosure"] for d in ds)
    assert all("Approved by Vamsi on 2026-12-27" in d["approval_status"] for d in ds)


def test_the_unit_cost_of_every_option_is_there_or_explained(demo27_run):
    rows = load(demo27_run, "unit_costs")["records"]
    assert len(rows) == 12
    assert all((r["cost_per_success_minor_x100"] is None) == bool(r["why_undefined"]) for r in rows)
