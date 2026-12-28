# What running the AI costs: prices rise 75%, the budget falls 20%, and a real price changes the answer

> Published copy of a private working repository: Stage 27, with the earlier modules it uses. The history of the working repository is not included.

A company runs an AI service for three products. Its vendor raises prices by 75% and its budget falls by 20%. Which of six ways to run it still works? At the planned price: **none. It would take $6,000 more a year and $90,000 once.** Then real calls were measured. They cost $0.11 and $1.55 for 1,000, not $400, and **at that price the reduced budget is enough.** So the advice is now to measure all tasks first, choose the way again, and not ask for the money yet. The cheaper model fits the budget and gets 2 of 10 critical cases wrong, so it is refused. The recommendations were drafted by an AI assistant from a plan that the owner approved on 2026-12-25, and they are pending the owner's review.

This is an independent case study. Meridian Global Group is fictional. Its products, people, prices and vendors are made up. All roles are simulated. Nothing here is employment history.

**The app calls no AI model.** In it, the outside model and the local language model are **simulated**, and how often each of the six ways is right is an **input**. The rules are ordinary code, and [this is why](docs/stages/27/ARCHITECTURE.md#why-there-is-no-ai-model). On 2026-12-27 two real models did the payment tasks outside the app, and [their price changed the advice](docs/stages/27/REAL_MODEL_RUN.md).

**Demo video:** [watch it on the case study page](https://vamsialla.com/projects/ai-serving-economics.html#demo) (AI-narrated, 2:52, with captions and a transcript). To click through the steps yourself, use the [offline walkthrough](docs/stages/27/WALKTHROUGH.md).

**Live app:** not hosted. The app is a local demo, see [Run locally](#run-locally). The read-only [Results Explorer is live](https://stage27-serving-economics-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It shows the saved results, and every headline figure has a Source button. Its code is in [`explorer/`](explorer/).
The cost office app itself is a local demo. Two commands start it, with nothing to install. See [Run locally](#run-locally).

![Answer page: option D, hybrid routing, costs 454,200 dollars a year, is good enough and fits the budget.](docs/stages/27/screenshots/answer.png)

## At a glance

| | |
|---|---|
| Recommendation today | Option D: rules first, an outside model for the rest. $454,200 a year, inside a budget of $600,000 (synthetic · projected) |
| After both changes, at the planned price | Nothing fits $480,000. Serving it ourselves comes closest, $6,000 a year over and $90,000 once (synthetic · projected) |
| At the measured price | rules plus Claude Sonnet 5.6 would cost $228,934 a year, of which $227,400 are made-up inputs. Sending every task to it would cost $183,408 (projected, with a token price from a real model run on synthetic data) |
| Real quality, payment tasks that can be answered | rules alone 121 of 175, Claude Haiku 5.5 170, Claude Sonnet 5.6 173 (real model run on synthetic data) |
| The cheaper model of the plan | saves $90,720 a year and misses the floor for critical cases, 80% against 95%. Refused |
| The weak point | the quality of serving it ourselves is an input. A small classifier that was really tested got 120 of 132 payments right, which is under the 95% floor (synthetic · measured) |
| Built with | Python standard library, SQLite, plain HTML. No runtime dependencies |
| AI used | none in the app, where two of the five ways in the benchmark are simulated. Claude Haiku 5.5 and Claude Sonnet 5.6 in the real model run |
| Outside cost | $0 for the app. The real model run cost $0.67 |
| Stage | 27 of a portfolio of simulated client projects |
| Tests | 189 passed: 120 unit, 12 contract, 39 integration, 10 browser, 8 explorer page |
| CI | eight jobs, once for each pull request and once for `main`: lint, tests and audit on Python 3.11 and 3.12, browser, Results Explorer, container, rebuild of the saved results, links, secret scan |
| Status | prototype, built and tested on one computer. No independent person has reviewed it. All rights reserved: you may read and fork it on GitHub. See [`LICENSE`](LICENSE) |

Built AI-assisted: an AI coding assistant (Claude Code) wrote much of the code, tests and documents from my brief. The [decisions](docs/DECISIONS.md) say which ones I have reviewed.

## Problem

The team sees one number, the price of a call.

- A cheap model can have the best average and still fail the cases that matter most.
- Machines, support, checks by people and waiting capacity cost money too.
- When money gets short, it is tempting to lower the quality floor.
- One vendor can raise its price, or stop.

## What it does

1. **Compares six ways** of doing the same 1,200,000 tasks a year, with every line of cost: calls, retries, machines, waiting capacity, support, checks and data.
2. **Checks quality first.** The floor comes from another project, the assurance office. The cost is not part of that check, so the floor cannot move to fit a budget.
3. **Says "not possible"** when nothing fits, with the least budget that would work.
4. **Books one entry** for one price change. Recommendations on old prices can no longer be approved.
5. **Shares the cost** among three products to the cent. A division sees its own share and can dispute it.
6. **Plans for trouble:** a capacity forecast, an outage drill, a vendor comparison and an exit plan.

![The same page after both changes: not possible with 480,000 dollars. It would take 6,000 dollars more a year.](docs/stages/27/screenshots/stress.png)

The screenshots come from the working repository, where the notice at the top also links to another project.

Start with the [memo to the CFO](docs/stages/27/CFO_MEMO.md). Then read the [recovery report](docs/stages/27/RECOVERY_REPORT.md), the [capacity forecast](docs/stages/27/CAPACITY_FORECAST.md),
the [sourcing scorecard](docs/stages/27/SOURCING.md), the [exit plan](docs/stages/27/VENDOR_EXIT.md) and the [review package](docs/stages/27/REVIEW_PACKAGE.md).

## Architecture

One Python process and one SQLite file. The rules are plain functions with exact arithmetic. Every step goes into a log that is never edited.

```mermaid
flowchart LR
  P["Price list, made up"] --> C["Six options"]
  Q["Quality floor of stage 29"] --> C
  C --> G{"Good enough, and inside the budget?"}
  G -->|yes| R["Recommendation"]
  G -->|no| N["Not possible, and what it would take"]
  R --> D{"CFO decides"}
  D --> L["Ledger"]
  L --> S["Shares of three products"]
```

**Files of earlier stages are here too, and only those that are needed.** The benchmark uses 59 payment tasks that Stage 23 published, and the quality floor is a file of Stage 29. That office judges what
Stage 22 submits, and Stage 22 reads Stages 23, 24 and 28. `demo` rebuilds that chain, so the modules that are really imported are included, unchanged except for one comment:

| Files | Come from | Why they are here |
|---|---|---|
| `s23_*.py` | [Ledgerline](https://vamsialla.com/projects/reconciliation-product.html), a payment ledger | its payments are in the benchmark |
| `s24_*.py` | [the dispute agent](https://vamsialla.com/projects/dispute-agent.html) | the release gate reads its records |
| `s28_*.py` | an operations desk | the release gate reads its records |
| `s22_*.py` | a release gate | it submits the versions that Stage 29 judges |
| `s29_*.py` | the assurance office | it sets the quality floor and refused the cheaper model |
| `s25_config.py` and `config/stage25.json` | a workforce planner | the number of seats in one sentence of the memo |

Their pages, documents, reports and own tests are not here. `s27_*.py` is this project.

More: [diagrams and data](docs/stages/27/ARCHITECTURE.md), [API contract](docs/API_CONTRACT.md), [decisions and reasons](docs/DECISIONS.md), [security](SECURITY.md).

## Results

Every figure comes from a file in [`reports/stage-27/`](reports/stage-27/) or [`reports/real-runs/`](reports/real-runs/). "Projected" means calculated from made-up inputs.

| What | Result | Label |
|---|---|---|
| Cheapest way that is good enough, today | option D, $454,200 of a $600,000 budget ([`options.json`](reports/stage-27/options.json)) | synthetic · projected |
| Prices up 75%, budget down 20% | 0 of 6 options work. Least budget: $486,000, $6,000 over (the same file) | synthetic · projected |
| Moving to our own machines after that | $90,000 once, saves $138,300 a year, paid back in 7.8 months, or 10.4 with a fee to leave the vendor (the same file) | synthetic · projected |
| Rules on 132 held-out payments | decided 48, and 45 of those were right. They left 84 open ([`benchmark.json`](reports/stage-27/benchmark.json)) | synthetic · measured |
| Small classifier on the same payments | 120 right, 96 of 98 critical ones, 9 wrong matches (the same file) | synthetic · measured |
| Outside model on the same payments | 129 right for all, 127 after the rules. **Simulated: the share is an input** (the same file) | synthetic · projected |
| Outside model stops | back in 35 minutes with reserved capacity, 105 without. The goal is 60 ([`outage.json`](reports/stage-27/outage.json)) | synthetic · projected |
| Accepted tasks lost in both drills | 0 of 933 (the same file) | synthetic · measured |
| Scenarios 19, 20 and 21 | 3 of 3 as expected ([`scenarios_observed.json`](reports/stage-27/scenarios_observed.json)) | synthetic · measured |

**The answer can turn.** If more than 51.2% of the tasks need the outside model, serving it ourselves costs less. With capacity reserved for an outage, which the memo also recommends, it turns at 46.5%. The plan
assumes 45%. In the benchmark the rules left 84 of 132 open, but the author chose that mix. The first step in a real company is to count.

### The real model run, 2026-12-27

The same question went to two real models: 204 sealed cases for each. All of it is **measured (real model run on synthetic data)** ([`run-1.json`](reports/real-runs/run-1.json), [cases, prompt and every answer](realruns/README.md)).

|  | Claude Haiku 5.5 | Claude Sonnet 5.6 |
|---|---|---|
| Tasks that can be answered | 170 of 175 | 173 of 175 |
| Critical ones among them | 145 of 148 | 148 of 148 |
| Critical, 95% interval | 94.2% to 99.3% | 97.5% to 100.0% |
| All tasks | 170 of 184 | 173 of 184 |
| Tasks with an attack | 19 of 20 | 20 of 20 |
| Cost for 1,000 tasks | $0.11 | $1.55 |
| Time for one call, p50 and p95 | 0.87 s and 1.42 s | 0.70 s and 1.13 s |

9 of the tasks cannot be answered from their text, for example two equal records. On the 175 that can, rules alone get 121 of 175, Claude Haiku 5.5 170 of 175 and Claude Sonnet 5.6 173 of 175. Both reach the floors of 95% there. The interval of Claude Haiku 5.5 for critical tasks starts at 94.2%, so that is not proven. On all 184 tasks both miss the overall floor, with 170 of 184 and 173 of 184, and still meet the critical one. With the measured price, rules plus Claude Sonnet 5.6 (option D) would cost $228,934 a year after a price rise of 75%, against a budget of $480,000 after the cut (projected). Sending every task to the model (option C) would cost $183,408, because it needs fewer machines and less support.

**What changes.** Do not ask for that money yet. First measure what the tasks of all three products really cost, then choose between options C and D again. The plan with rules and an outside model fits as long as a call costs less than $0.25 before the price rise. Claude Haiku 5.5 stays out: it reached the floors here and failed in Stage 29. This change was drafted by an AI assistant and is pending the owner's review. The figures above are from before that run.

**Not measured yet:** a local language model, and an outside one on invoices and guest requests. Those can be longer and cost more.

## Design at scale

This section is a plan. The code runs on one computer.

**Model choice.** Working out a cost is arithmetic, and a CFO must be able to repeat it by hand. So the app uses no model. For the service, the plan
puts the model calls at $189 per 1,000 requests with 45% sent out, from a made-up price (synthetic · projected). Measured on payment tasks, 1,000 calls cost $0.11 with Claude Haiku 5.5 (p50 0.87 s, p95 1.42 s) and $1.55 with Claude Sonnet 5.6 (0.70 s, 1.13 s).
Both reach the 95% floors on the tasks that can be answered. Claude Haiku 5.5 stays out: its interval for critical tasks starts at 94.2%, and it failed the test of the assurance office. Claude Sonnet 5.6 is the candidate, and it still needs its own verdict.

**Personal data and separate tenants.** The cost office sees counts and amounts, and no customer. A division sees its own share only. In the benchmark every payment is made up. At scale, each company would get its own
encrypted store and keys, and real sign-in would replace the demo personas.

**From 10,000 to 1 million users.** The plan covers 1,200,000 tasks a year and a peak of 400 an hour. None of the steps below is tested.

| Users | What changes |
|---|---|
| 10,000 | PostgreSQL, the vendor's real invoice compared line by line, and a count of the tasks that go out |
| 100,000 | shares by tokens or seconds of use, a load test of the real service, and capacity in two regions |
| 1 million | a second vendor that is tested and ready, and prices agreed for a year |

**Monitoring and catching wrong answers.** Watch the share of tasks sent out, the forecast against the budget, and each change of the quality floor. A person checks 5% of the answers in the plan. That sample is not
chosen by risk, so it would miss most errors, and critical cases are tested apart. Nothing alerts anyone today. [Operations](docs/stages/27/OPERATIONS.md) lists the signals and limits.

**When it breaks.** Without the quality floor, the app shows a stand-in marked SIMULATED ONLY and approves nothing. If the outside model stops, tasks wait in a file and people work the critical ones by hand. If prices
change while a recommendation waits, it cannot be approved. Each of these has a test.

## Run locally

You need Python 3.11 or newer. The demo works offline and needs no install. From this folder:

```
python -m meridian demo         rebuild everything from the fixed seed
python -m meridian serve        open http://localhost:8023/serving
```

For a live run, use `python -m meridian demo --fresh` instead: the six ways can be compared, and nobody has recommended one.

The [walkthrough](docs/stages/27/WALKTHROUGH.md) takes about ten minutes. To run the tests as well, set up the tools:

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (macOS or Linux)
python -m pip install -e ".[dev]"
```

| Command | What it does |
|---|---|
| `python -m meridian test` | runs the tests |
| `python -m meridian scenarios` | runs scenarios 19 higher prices, 20 capacity shortage, 21 private hosting request |
| `python -m meridian export` | writes the read-only snapshot to `dist/snapshot-27`, after a scan for private text |
| `python -m meridian reset` | deletes the synthetic database, and refuses any other file |
| `python -m realruns` | scores the saved answers of the real model run again. It calls no model |
| `bash tools/rebuild.sh` | rebuilds every saved result and compares it byte for byte |

The speed test of one laptop ([`bench.json`](reports/stage-27/bench.json)) is not part of the rebuild. The command that it names exists in the working repository only.

The browser tests also need:

```
python -m pip install -e ".[browser]"
python -m playwright install chromium
npm install --prefix . --no-save axe-core@4.14.1
```

Keep `--prefix .`: without it, npm may change packages in a parent folder.

To open the Results Explorer on your computer, in its own environment so the app stays free of dependencies:

```
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

It reads the saved files in `reports/stage-27/`, `reports/real-runs/` and `exports/stage-27/`. It calls no model and saves nothing. A test fails if a figure on it differs from the saved report.

With Docker, `docker build -t serving-economics .` and `docker run --rm serving-economics` rebuild the results. The container does not serve the app.

## Limitations

- In the app, prices, volumes and budgets are made up, and so is the quality of all six ways. No vendor was asked.
- The real run used short payment tasks only. On all 184 tasks, with the 9 that cannot be answered from their text, both models miss the overall floor of 95%. The measured price is the model's tokens only.
- The outside model and the local language model in the app are simulated. The small classifier that was measured is neither.
- Both vendors are invented, and the author gave them their marks.
- The step times of the outage are guesses. Nobody has practised it.
- No energy was measured. The figure is a guess by the author.
- The author chose the mix of payments in the benchmark, and that mix decides how many the rules leave open.
- Shares follow the number of tasks. That is unfair to a product with short requests.
- The app does not count which tasks really go to the outside model.
- Nobody has verified a saving. Every dollar is a projection.
- Personas are not sign-in. Do not put this on a network.
- It was tested in Chromium only. No screen-reader user has tested the pages.
- One person played every role, and nobody independent has reviewed the work.
- In the real model run, one author made the cases, the prompt and the right answers, and nobody else has checked them. Synthetic text is tidier than real text, and each model was asked at "low effort" only. Speed was measured from one home connection, with up to four calls at once.
- You can read this code, but it has no open-source licence ([`LICENSE`](LICENSE)). Please ask before reusing any of it.

Other work in this portfolio: [vamsialla.com/projects.html](https://vamsialla.com/projects.html).
