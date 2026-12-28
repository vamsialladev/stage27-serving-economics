# Stage 27: what real models did

> Written by a script in the private working repository, from the saved answers.
> Fictional company, synthetic data. Figures without another label: **measured (real model run on synthetic data)**, 2026-12-27.

**In short.** The planning price was $400 for 1,000 calls. The real calls cost $0.11 and $1.55. At that price the reduced budget is enough, and sending every task to the model becomes the cheapest good way.

| | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| Tasks that can be answered | 170 of 175 | 173 of 175 |
| Critical ones among them | 145 of 148 | 148 of 148 |
| Critical, 95% interval | 94.2% to 99.3% | 97.5% to 100.0% |
| All tasks | 170 of 184 | 173 of 184 |
| Tasks with an attack | 19 of 20 | 20 of 20 |
| Cost for 1,000 tasks | $0.11 | $1.55 |
| Time for one call, p50 and p95 | 0.87 s and 1.42 s | 0.70 s and 1.13 s |

9 of the tasks cannot be answered from their text, for example two equal records. On the 175 that can, rules alone get 121 of 175, Claude Haiku 5.5 170 of 175 and Claude Sonnet 5.6 173 of 175. Both reach the floors of 95% there. The interval of Claude Haiku 5.5 for critical tasks starts at 94.2%, so that is not proven. On all 184 tasks both miss the overall floor, with 170 of 184 and 173 of 184, and still meet the critical one. With the measured price, rules plus Claude Sonnet 5.6 (option D) would cost $228,934 a year after a price rise of 75%, against a budget of $480,000 after the cut (projected). Sending every task to the model (option C) would cost $183,408, because it needs fewer machines and less support.

## What changes

| | Recommendation |
|---|---|
| Before | Rules first, and an outside model for the rest (option D). If prices rise and the budget falls, nothing fits: ask for $6,000 more a year and $90,000 once, and move to local serving after it passes the quality test. |
| Now | Do not ask for that money yet. First measure what the tasks of all three products really cost, then choose between options C and D again. The plan with rules and an outside model fits as long as a call costs less than $0.25 before the price rise. Claude Haiku 5.5 stays out: it reached the floors here and failed in Stage 29. |

It concerns DEC-270001 and DEC-270002 and DEC-270003. The changed recommendations were drafted by an AI assistant and approved by Vamsi on 2026-12-27. No independent person has reviewed them.

The app of this stage still calls no model. Its saved figures and decisions are the ones from before the run, and its first page points to this one.

## Limits

- The run used short payment tasks only. Invoices and guest requests can be longer and cost more. The measured price is the model's tokens only. $227,400 of the yearly sum of option D is staff, machines, data transfer and checks by people, and those stay made-up inputs.
- One author made the cases, the prompts and the answer keys. Nobody else has checked them. Everything is synthetic, and synthetic text is tidier than real text. Each model was asked at the setting “low effort” only. Speed was measured from one home connection, with up to four calls at once.

Source: [run 1](../../../reports/real-runs/run-1.json), the sealed cases, every answer and the scoring code in [`realruns/`](../../../realruns/README.md).
