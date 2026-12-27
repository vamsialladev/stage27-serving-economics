"""The decision evidence of Stage 27, written from the saved results: `python -m meridian.stages.s27_docs`.

A test compares the files with the results, so a figure in them cannot go out of date unnoticed."""

from __future__ import annotations

import json
from typing import Any

from meridian import paths
from meridian.core.money import fmt
from meridian.stages.s22_config import check_claims
from meridian.stages.s27_config import DISCLOSURE, config
from meridian.stages.s27_sourcing import WORDS
from meridian.stages.s28_docs import LATER, head, row

FOLDER = paths.ROOT / "docs" / "stages" / "27"
NOTE = f"> Independent case study on a fictional company. All data is synthetic. {DISCLOSURE}\n"


def usd(minor: int) -> str:
    return fmt(minor, 0)


def pc(bp: int) -> str:
    return f"{bp / 100:g}%"


def memo(ds: list[dict[str, Any]], o: dict[str, Any]) -> str:
    out = f"# Memo to the CFO\n\n{NOTE}\n{LATER}\n**Status: {ds[0]['approval_status']}**\n\n## Six ways, one floor\n\n"
    out += head("Way of serving", "All tasks", "Critical", "Today", "Prices +75%", "Good enough?")
    for a, b in zip(o["today"]["options"], o["after_the_shock"]["options"], strict=True):
        out += row(f"{a['option']}. {a['name']}", pc(a["overall_bp"]), pc(a["critical_bp"]), usd(a["total_minor"]),
                   usd(b["total_minor"]), ("Yes, if a test confirms it" if a["needs_a_test"] else "Yes") if a["good_enough"] else f"No. {'. '.join(a['misses'])}")
    out += (f"\nThese are planning values, not test results. The floor is 95% of all tasks and 95% of the critical "
            f"ones. The budget is {usd(o['today']['budget_minor'])} today and "
            f"{usd(o['after_the_shock']['budget_minor'])} in the stress test.\n")
    for d in ds:
        out += f"\n## {d['decision_id']}: {d['question']}\n\n**{d['recommendation']}** {d['rationale']}\n\n"
        out += head("Option", "Decision", "Why")
        for a in d["alternatives"]:
            out += row(a["name"], "Chosen" if a["chosen"] else "Not chosen", a["reason"])
        out += (f"\n- **Disagreement (simulated):** {d['dissent']}\n- **For customers:** {d['customer_impact']}\n"
                f"- **We go back if:** {d['rollback_trigger']}\n"
                f"- **Who:** recommended by {d['recommender']}, to be decided by {d['approver']}, "
                f"run by {d['operator']}, appeals to {d['appeal_owner']}\n"
                f"- **Evidence:** {', '.join(d['evidence_ids'])}. Review on {d['review_date']}. "
                f"Ends {d['expiry'][:10]}\n")
    return out


def sourcing(s: dict[str, Any]) -> str:
    out = f"# Sourcing scorecard\n\n{NOTE}\nBoth vendors are invented. The author gave the marks.\n\n## The rule comes "
    out += "first\n\nThe data must stay in the United States. That is a yes or no. A low price cannot make up for it.\n\n"
    out += head("Offer", "Works in", "Result")
    for r in s["rows"]:
        out += row(r["name"], r["region"], f"{r['points']} of 500 points" if r["allowed"] else f"**Out.** {r['why_out']}")
    out += "\n## The marks, 1 to 5\n\n" + head("What counts", "Weight", *(r["name"] for r in s["rows"]))
    for k, w in s["criteria"].items():
        out += row(WORDS[k], w, *(r["scores"][k] for r in s["rows"]))
    out += "\n## The terms\n\n" + head("Term", *(r["name"] for r in s["rows"]))
    terms = {"Price of an attempt": lambda r: "own cost" if r["attempt_minor"] is None else fmt(r["attempt_minor"]),
             "Price rise capped at": lambda r: "no cap" if r["price_cap_bp"] is None else
             "own cost" if not r["price_cap_bp"] else f"{pc(r['price_cap_bp'])} a year",
             "Notice of a change": lambda r: f"{r['notice_days']} days",
             "Capacity kept for us, a year": lambda r: usd(r["reserved_capacity_minor"]),
             "Cost to leave": lambda r: usd(r["exit_cost_minor"]),
             "Time to replace": lambda r: f"{r['replace_days']} days"}
    for k, fn in terms.items():
        out += row(k, *(fn(r) for r in s["rows"]))
    first = next(r for r in s["rows"] if r["id"] == s["order"][0])
    out += (f"\n## What it says\n\n{first['name']} has the most points, because nobody can raise its price. The points "
            "do not include the yearly cost or the quality. So they do not decide alone: the [memo](CFO_MEMO.md) keeps "
            "the outside model today.\n\n**Concentration.** With option D, one vendor answers every task that the rules "
            "leave open. If it stops, so do we. The [exit plan](VENDOR_EXIT.md) is the answer to that.\n")
    return out


def vendor_exit(s: dict[str, Any], o: dict[str, Any]) -> str:
    a = next(r for r in s["rows"] if r["id"] == "alder")
    move = o["move_to_local"]
    out = f"# How we would leave the vendor\n\n{NOTE}\nThis is a plan. Nobody has tried it.\n\n"
    out += head("Step", "Who (simulated)", "Done when")
    for x in (("Freeze the version in use and keep its last test report", "Head of platform", "Stage 29 has the report"),
              ("Test the replacement on at least 73 critical cases", "Quality lead in Stage 29", "Both floors are met"),
              ("Run both side by side. The old one still answers", "Platform operations lead",
               "Two weeks without a critical difference"),
              ("Move one product at a time, the smallest first", "Platform operations lead", "All three have moved"),
              ("Ask the vendor to delete our data, and keep the answer", "CTO", "The answer is on file"),
              ("Give notice", "CFO", f"{a['notice_days']} days have passed")):
        out += row(*x)
    out += (f"\n- **Time:** {a['replace_days']} days until a replacement answers (made up).\n"
            f"- **Cost to leave:** {usd(a['exit_cost_minor'])} (made up). A move to our own machines costs "
            f"{usd(move['once_minor'])} once. The memo gives the payback with and without this cost.\n"
            "- **When:** the vendor raises prices past the budget, loses its verdict from Stage 29, or moves the data out "
            "of the United States.\n- **What keeps us free to go:** the rules, the tasks and the test set are ours. "
            "Only the model is not.\n")
    return out


def capacity(f: dict[str, Any], e: dict[str, Any], bench: dict[str, Any] | None) -> str:
    i = f["inputs"]
    out = (f"# Capacity forecast\n\n{NOTE}\n{f['meaning'][0].upper()}{f['meaning'][1:]}.\n\n{i['workers']} workers, "
           f"{i['service_seconds']} seconds a task on average, a line of {i['queue_limit']}, {i['cold_start_seconds']} "
           f"seconds to start, {i['hours']} hours. A refused task counts as an error.\n\n")
    out += head("Tasks an hour", "Half within", "95% within", "99% within", "Longest line", "Refused",
                "Runs with a refusal")
    for r in f["rows"]:
        out += row(r["tasks_an_hour"], f"{r['p50_s']} s", f"{r['p95_s']} s", f"{r['p99_s']} s", r["deepest_queue"],
                   f"{r['refused']} of {r['sent']:,}", f"{r['runs_with_refusals']} of {r['runs']}")
    out += (f"\nThe first columns show one run. The last one repeats it {f['rows'][0]['runs']} times with other random "
            f"arrivals. The planned peak is {i['planned_peak']} an hour. Up to {f['highest_load_without_refusals']} "
            "nobody was refused in any run. Two workers can do 600 at most, so add one before 500.\n")
    out += (f"\n## Energy\n\nAbout {e['kwh_a_year']:,} kWh a year for option E at {pc(e['utilization_bp'])} use "
            f"(synthetic · unverified (assumption)). The source is {e['source']}. No energy was measured.\n")
    out += "\n## What one laptop did\n\n"
    if not bench:
        return out + "Not measured yet.\n"
    m = bench["machine"]
    out += (f"This part is measured, once. It is this app with its small classifier, not a language model. "
            f"{m['cpus']} CPU threads, {m['system']}, Python {m['python']}, no GPU. An error is "
            f"{bench['error']}.\n\n")
    out += head("Clients at once", "Requests a second", "Half within", "95% within", "99% within", "Errors")
    for r in bench["loads"]:
        out += row(r["clients"], r["requests_per_second"], f"{r['p50_ms']} ms", f"{r['p95_ms']} ms", f"{r['p99_ms']} ms",
                   f"{r['errors']} of {r['requests']}")
    return out + f"\n{bench['limits']}\n"


def recovery(o: dict[str, Any]) -> str:
    g, h, c = o["goal"], o["by_hand"], config()["outage"]
    out = (f"# Recovery report\n\n{NOTE}\n**Our goal:** back within "
           f"{g['back_within_minutes']} minutes, and {g['accepted_tasks_lost']} accepted tasks lost.\n\n")
    out += head("", *("With reserved capacity" if d["reserved_capacity"] else "Without it" for d in o["drills"]))
    for name, key in (("Minutes without the model", "minutes_away"), ("Tasks accepted meanwhile", "accepted"),
                      ("Finished", "finished"), ("Lost", "lost"), ("Done by hand", "by_hand"),
                      ("Caught up after, minutes", "caught_up_after_minutes")):
        out += row(name, *(d[key] for d in o["drills"]))
    out += row("Goal", *("**Met**" if d["met"] else "**Missed**" for d in o["drills"]))
    s = c["steps"]
    out += (f"\n**What is real:** each task went into a file before it counted as accepted. The program closed that file "
            f"in the middle and opened it again. **What is not:** the clock and the step times. To notice takes "
            f"{s['notice']} minutes, to decide {s['decide']}, to switch {s['switch_reserved']} with reserved capacity and "
            f"{s['switch_unreserved']} without.\n\n## Critical work by hand\n\n{h['critical_an_hour']} critical tasks an "
            f"hour, {h['minutes_each']} minutes each and one in ten checked, need {h['people']} people. In charge: {h['role']}.\n\n")
    for n, x in enumerate(h["steps"], 1):
        out += f"{n}. {x}.\n"
    return out


def build() -> dict[str, str]:
    def load(folder: Any, name: str) -> Any:
        return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    rep = paths.reports(27)
    o, s = load(rep, "options"), load(rep, "sourcing")
    bench = load(rep, "bench") if (rep / "bench.json").exists() else None
    out = {"CFO_MEMO.md": memo(load(paths.exports(27), "decisions")["records"], o), "SOURCING.md": sourcing(s),
           "VENDOR_EXIT.md": vendor_exit(s, o),
           "CAPACITY_FORECAST.md": capacity(load(rep, "capacity_forecast"), load(rep, "energy"), bench),
           "RECOVERY_REPORT.md": recovery(load(rep, "outage"))}
    for text in out.values():
        check_claims(text)
    return out


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, text in build().items():
        (FOLDER / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote docs/stages/27/{name}")


if __name__ == "__main__":
    main()
