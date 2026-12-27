# Operations

The group is fictional and the data is synthetic. This runs on one computer. No service level is promised to anyone.

## Targets and measurements

The targets are proposals for a pilot.

| Objective | Target | Result |
|---|---|---|
| Back after an outage of the outside model | 60 minutes | 35 with reserved capacity, 105 without (synthetic · projected, [outage.json](../../../reports/stage-27/outage.json)) |
| Accepted tasks lost | 0 | 0 of 933 in two drills (synthetic · measured, the same file) |
| Ledger entries for one price change | 1 | 1 (synthetic · measured, [story.json](../../../reports/stage-27/story.json)) |
| Tasks refused at the planned peak of 400 an hour | 0 | 0 of 1,518, and none in 40 more runs (synthetic · projected, [capacity_forecast.json](../../../reports/stage-27/capacity_forecast.json)) |
| Speed of a hosted language model on short payment tasks | not set | p50 and p95 of one call are in [REAL_MODEL_RUN.md](REAL_MODEL_RUN.md) (measured, real model run on synthetic data) |
| Speed of a local language model | not set | not measured yet |

## What to watch

Nothing alerts anyone today, and nothing runs on a schedule. The limits are proposals.

| Signal | Where | Act when |
|---|---|---|
| Share of tasks sent to the outside model | not counted in the app yet | above 51.2%, or 46.5% once capacity is reserved. Then local serving costs less, if it passes its test |
| Yearly forecast against the budget | **Answer** page | 90% of the budget |
| Price list | **Costs** page | the vendor announces a change |
| Quality floor and refused versions | Stage 29's export | any change |
| Refused tasks and the length of the line | **Capacity** page, a forecast only | the line passes 20 of 40 |
| Open disputes | **Costs** page | one waits longer than 10 working days |

## When something fails

| What happens | What the app does | Test |
|---|---|---|
| Stage 29's file is missing or damaged | a floor marked SIMULATED ONLY, and no approval | `test_nothing_is_approved_on_a_stand_in_floor` |
| Stage 23's file is missing or damaged | nothing runs | `test_without_the_shared_workload_nothing_runs` |
| The prices change while a recommendation waits | it can be declined, not approved | `test_new_tariff_invalidates_old_results` |
| Stage 29 refuses the version in use | open recommendations for it stop. **The approved plan stays in the ledger until somebody recommends another one** | `test_a_lower_quality_floor_verdict_stops_an_open_case` |
| The same request is sent twice | one effect | `test_price_change_recorded_once` |
| The approved plan passes the budget after a price rise | **Costs** says by how much, and that the CFO has not decided | `test_a_price_rise_shows_that_the_plan_is_over_the_budget` |
| Four approvals at the same moment | one booking | `test_two_clicks_at_the_same_time_book_once` |
| The program restarts | it goes on from the log | `test_a_restart_goes_on_where_it_stopped` |
| No tasks, or no right answer | the cost of a right answer is empty, with a reason | `test_zero_successes_undefined_unit_cost` |
| Somebody changes the exported file | the reader refuses it | `test_a_changed_export_is_noticed` |

## The outside model stops

The full report is in [RECOVERY_REPORT.md](RECOVERY_REPORT.md).

1. Write down the time. Senders keep sending: each task goes into a file before it counts as accepted.
2. Three people work the critical tasks by hand, about 6 minutes each, and check one in ten.
3. The platform operations lead switches to the reserved capacity.
4. Work off the line, the oldest first. Then hand the critical tasks back.

## The vendor changes its prices

1. As head of platform, open **Costs**, enter the change and say where it is written.
2. Open **Answer**. If another option wins, recommend it. If none fits, ask for exactly the missing money. Local serving needs its verdict from
   Stage 29 first, so until then the choice is to pay more for option D.
3. The CFO decides. The floor does not move.
4. Rebuild the exports with `python -m meridian demo`. **That starts from the first price list**, because no command writes only the export. A real system needs one.

## Back up, restore and roll back

- **Demo data** needs no backup. `python -m meridian demo` rebuilds it.
- **Restoring a copy of the database** was not tested for this stage.
- **The software:** go back to the commit before. Stage 25, a project of its own, then uses its stand-in vendor cost of the same amount.
