# Review package

What to inspect, and what is not proven. The group is fictional, all data is synthetic and all roles are simulated.

**Independent review: pending.** A second AI agent read the code and the documents without the plan's author. Its 25 findings are fixed or written down here. That is not an independent review. The owner approved the plan on 2026-12-25. The [four recommendations](CFO_MEMO.md) and the choices D-106 to D-114 were drafted by an AI coding assistant and approved by Vamsi on 2026-12-27.

| Area | What to read | What backs it up | Not proven |
|---|---|---|---|
| Decision | [Memo to the CFO](CFO_MEMO.md) | `test_price_shock_and_budget_cut`, `test_cheaper_option_failing_quality_rejected`, `test_the_reserve_is_counted_against_the_lead` | the prices and the quality figures. All are inputs |
| Ledger | [cost_ledger.json](../../../exports/stage-27/cost_ledger.json) | `test_price_change_recorded_once`, `test_allocation_totals_100_percent_and_ledger` | that the lines are complete for a real service |
| Benchmark | [benchmark.json](../../../reports/stage-27/benchmark.json) | `test_same_workload_for_every_arm`, `test_the_classifier_never_sees_a_held_out_task` | anything about a hosted model. Two arms are simulated |
| Capacity | [Forecast](CAPACITY_FORECAST.md) | `test_capacity_run_reports_errors`, `test_the_speed_test_counts_real_requests` | the speed of a real model server |
| Outage | [Recovery report](RECOVERY_REPORT.md) | `test_outage_recovery_against_declared_objectives`, `test_manual_alternative_for_critical_work` | the step times. Nobody has practised it |
| Sourcing | [Scorecard](SOURCING.md), [exit plan](VENDOR_EXIT.md) | `test_region_rule_excludes_vendor` | any real vendor. Both are invented |
| Separate people | [D-110](../../DECISIONS.md#stage-27-serving-costs) | `test_the_two_steps_need_two_roles`, `test_a_division_sees_and_disputes_only_its_own_share` | that real people would disagree |
| Labels | the exports | `test_every_result_labelled`, `test_no_gpu_claim`, `test_energy_estimate_labelled` | |
| Pages | [Walkthrough](WALKTHROUGH.md) | `test_from_a_recommendation_to_the_ledger`, `test_other_numbers_with_the_keyboard_only`, `test_serving_pages_pass_axe` | screen-reader use, and browsers other than Chromium |

Scenarios: 3 of 3 (synthetic · measured, [scenarios_observed.json](../../../reports/stage-27/scenarios_observed.json)). The same author wrote the rules, the cases and the expected answers.

## Differences from the approved plan

| Planned | Built |
|---|---|
| A runner that can record a paid model run, switched off | not in this repository. No code here can call an outside model (`test_external_calls_off_by_default`) |
| Tasks from Stages 23, 24 and 28 in the benchmark | Stage 23's 59 tasks and 150 made here. The other two ask different questions, so their answers cannot be scored as payments |
| Separate files for options, outage and shares | fewer files, same rules |
| The speed test alone on the machine, repeated, with a range | run once with other programs running. The file says so |
| Addresses to start a capacity run or an outage drill | the demo runs them. The pages show the results |
| A price rise in the demo run | a stress test in the demo run. The recorded price change runs in scenario 19 and in the walkthrough |

## For a human reviewer

1. Work out option D by hand: 1,200,000 tasks, 45% sent out, 5% retries, 40 cents each. Then add the five other lines on the **Costs** page.
2. Read [DEC-270002](CFO_MEMO.md). Would you ask for money for an option whose quality nobody has measured?
3. Follow the [walkthrough](WALKTHROUGH.md) and try to approve a recommendation with old prices.
4. Read ten wrong answers of the classifier. Which of them would cost money?
