# Memo to the CFO

> Independent case study on a fictional company. All data is synthetic. Prices, volumes, budgets and quality figures are made up. No AI model was called and no vendor was asked. Every dollar is a projection from those inputs.

**Later:** real models were asked the same question on 2026-12-27, and that changed or added to the advice: [what they did](REAL_MODEL_RUN.md). This page shows the result from before that run.

**Status: Recommendation drafted by an AI assistant from a plan that the owner of this project approved on 2026-12-25. The wording is pending the owner's review. The simulated approvals inside the demo run are scripted. No independent person has reviewed it.**

## Six ways, one floor

| Way of serving | All tasks | Critical | Today | Prices +75% | Good enough? |
|---|---|---|---|---|---|
| A. Rules only | 88% | 90% | $180,000 | $180,000 | No. All tasks 88%, and 95% is needed. Critical tasks 90%, and 95% is needed |
| B. Rules with selective AI | 93% | 90% | $358,800 | $472,200 | No. All tasks 93%, and 95% is needed. Critical tasks 90%, and 95% is needed |
| C. Commercial API | 97% | 100% | $684,000 | $1,062,000 | Yes |
| D. Hybrid routing | 96% | 100% | $454,200 | $624,300 | Yes |
| E. Local serving | 95.5% | 100% | $486,000 | $486,000 | Yes, if a test confirms it |
| F. Hybrid routing, cheaper model | 98% | 80% | $363,480 | $465,540 | No. Critical tasks 80%, and 95% is needed. Stage 29 refused version 1.2.0 |

These are planning values, not test results. The floor is 95% of all tasks and 95% of the critical ones. The budget is $600,000 today and $480,000 in the stress test.

## DEC-270001: Which way of serving is good enough and costs least today?

**Send easy tasks through rules and the rest to an outside model (option D).** It costs $454,200 a year against a budget of $600,000. Three cheaper options miss the quality floor. Option F has the best average and still gets 2 of 10 critical cases wrong. The answer turns when more than 51.2% of the tasks go out: then option E costs less. The plan assumes 45%. In our benchmark the rules left 84 of 132 payments open, but we chose that mix ourselves. So count the real share first. The reserve in DEC-270004 is not in this figure. With it, option D costs $478,200, its lead over option E falls from $31,800 to $7,800, and the answer already turns at 46.5%.

| Option | Decision | Why |
|---|---|---|
| A. Rules only, $180,000 | Not chosen | All tasks 88%, and 95% is needed; Critical tasks 90%, and 95% is needed. |
| B. Rules with selective AI, $358,800 | Not chosen | All tasks 93%, and 95% is needed; Critical tasks 90%, and 95% is needed. |
| C. Commercial API, $684,000 | Not chosen | Good enough, $84,000 over the budget. |
| D. Hybrid routing, $454,200 | Chosen | Good enough and inside the budget. |
| E. Local serving, $486,000 | Not chosen | Good enough and inside the budget, $31,800 more than D. |
| F. Hybrid routing, cheaper model, $363,480 | Not chosen | Critical tasks 80%, and 95% is needed; Stage 29 refused version 1.2.0. |

- **Disagreement (simulated):** The CFO's analyst wanted option F, because it fits the budget and has the best average. The answer: the average hides the cases that matter most.
- **For customers:** No change in quality. Critical disputes stay with the version that got them right.
- **We go back if:** Stage 29 withdraws the version in use, the yearly forecast passes the budget, or more than 51.2% of the real tasks go to the outside model.
- **Who:** recommended by the AI assistant that drafted it, as head of platform (simulated), to be decided by CFO (simulated), run by Platform operations lead (simulated), appeals to CTO (simulated)
- **Evidence:** EV-270001, EV-270005, EV-270006, EV-270011. Review on 2027-04-07. Ends 2027-07-05

## DEC-270002: Prices rise 75% and the budget falls 20%. What still works?

**If it happens, nothing fits. Ask for $6,000 more a year and $90,000 once, and move to local serving after it passes the quality test.** Option D would cost $624,300 and option E $486,000, against $480,000. The move saves $138,300 a year and pays back in 7.8 months, or in 10.4 if leaving the vendor also costs what the exit plan says. A move on the first day would save $48,300 in the first year. Staying would take 1 of the 39 seats in Stage 25's plan. Moving would take none.

| Option | Decision | Why |
|---|---|---|
| E. Serve it ourselves and ask for $6,000 more a year | Chosen | The least that keeps the quality. It also needs $90,000 once. |
| D. Stay and pay | Not chosen | $144,300 over the budget, every year. |
| F. Take the cheaper model | Not chosen | It fits, and Stage 29 refused it. |
| Lower the quality floor | Not chosen | The floor protects customers. It does not move because money is short. |

- **Disagreement (simulated):** The platform operations lead does not believe the quality figure of option E, because it is an input. Our own small classifier got 120 of 132 right, which is under the floor. The answer: agreed. The money is asked for now, and the move waits for a test by Stage 29.
- **For customers:** None until the move. After it, the same floor holds.
- **We go back if:** Local serving misses either floor on at least 73 critical cases, or costs more than option D.
- **Who:** recommended by the AI assistant that drafted it, as head of platform (simulated), to be decided by CFO (simulated), run by Platform operations lead (simulated), appeals to CTO (simulated)
- **Evidence:** EV-270002, EV-270003, EV-270004, EV-270007, EV-270008. Review on 2027-04-07. Ends 2027-07-05

## DEC-270003: May the cheaper model be used, because it is right more often?

**Do not use the cheaper model.** It would save $90,720 a year. Cost is not a reason to go below the floor.

| Option | Decision | Why |
|---|---|---|
| No | Chosen | Critical tasks 80%, and 95% is needed. Stage 29 refused it. |
| Yes, for small payments only | Not chosen | Nobody tested that split. It would need its own verdict from Stage 29. |
| Yes, a person checks 5% anyway | Not chosen | Those 5% are not chosen by risk, so most errors would pass. |

- **Disagreement (simulated):** Head of platform (simulated): the saving would pay for the reserve in DEC-270004. The answer: ask for that money openly.
- **For customers:** Customers with large disputes keep the version that got those cases right.
- **We go back if:** Nothing to roll back. It opens again with a verdict from Stage 29.
- **Who:** recommended by the AI assistant that drafted it, as head of platform (simulated), to be decided by CFO (simulated), run by Platform operations lead (simulated), appeals to CTO (simulated)
- **Evidence:** EV-270005. Review on 2027-04-07. Ends 2027-07-05

## DEC-270004: Should we pay for capacity that waits for an outage?

**Reserve capacity for the outside model.** Today's plan leaves $145,800 of the budget, so it fits. After a price rise of 75% it would not. It takes most of option D's lead over option E: $7,800 a year is left. Critical work needs 3 people by hand meanwhile.

| Option | Decision | Why |
|---|---|---|
| Reserve it, $24,000 a year | Chosen | Back in 35 minutes, and the goal is 60. |
| Do not reserve it | Not chosen | Back in 105 minutes. That misses the goal. |
| Buy from Birch Compute, which costs less | Not chosen | It works outside the United States, and our data must stay in the United States. |

- **Disagreement (simulated):** The CFO asks whether an hour matters. The answer: nobody has measured what an hour costs. The goal is a proposal, and it stands in the configuration.
- **For customers:** A late answer instead of a lost one. Critical cases get a person.
- **We go back if:** Two quarters in which it was not used, or a vendor that promises the same at no cost.
- **Who:** recommended by the AI assistant that drafted it, as head of platform (simulated), to be decided by CFO (simulated), run by Platform operations lead (simulated), appeals to CTO (simulated)
- **Evidence:** EV-270009, EV-270010. Review on 2027-04-07. Ends 2027-07-05
