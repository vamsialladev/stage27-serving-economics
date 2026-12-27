# Architecture

The group is fictional and the data is synthetic. Prices, volumes, budgets and quality figures are made up. No AI model is called and no vendor was asked.

The rules are plain functions. `s27_costs.py` works out the six options, the shares and the budget. `s27_capacity.py` holds the queue and the outage drill, `s27_workload.py`
the benchmark, and `s27_sourcing.py` the offers. `s27_office.py` checks the role, writes each step to a log that is never edited, and books the ledger. The choices behind it are
[D-106 to D-114](../../DECISIONS.md#stage-27-serving-costs).

## Why there is no AI model

**Later, on 2026-12-27, two real models were asked this stage's question:** [what they did, and what changes](REAL_MODEL_RUN.md). The app still calls none.

This stage decides how to pay for a model. It does not need one. Every dollar is arithmetic, and a CFO must be able to repeat it by hand. The two arms with an outside model are
simulated, and each page says so. A real run needs an API key and the owner's approval. The default would be Claude Haiku 5.5, tested on held-out cases first.

## Context

```mermaid
flowchart LR
  s23["Stage 23<br/>59 payment tasks"] --> bench
  s29["Stage 29<br/>quality floor, refused versions"] --> compare
  prices["Price list<br/>with versions"] --> compare
  subgraph app["Cost office, on this computer only"]
    bench["Benchmark<br/>one workload, five arms"]
    compare["Six options<br/>good enough? inside the budget?"] --> case["Recommendation"]
    case --> ledger["Ledger"]
    ledger --> shares["Shares by product"]
  end
  plat["Head of platform"] -->|recommends| case
  cfo["CFO"] -->|approves or declines| case
  div["Division"] -->|disputes its share| shares
  ledger --> out["exports/stage-27"]
  out --> s25["Stage 25<br/>vendor line"]
  out -.->|planned| later["Stages 21 and 30"]
```

## A price change

```mermaid
sequenceDiagram
  participant P as Head of platform
  participant S as Server
  participant C as CFO
  P->>S: recommend option D on price list 1
  P->>S: the vendor raised its prices by 75%
  S->>S: price list 2, one ledger entry, old evidence ends
  C->>S: approve the recommendation
  S-->>C: refused, the prices changed
  P->>S: compare again
  S-->>P: at $600,000 only option E fits
```

The stress test is a different thing. It asks "what if" on a copy of the assumptions. No price list changes, and an approval there books nothing.

## The rule

1. An option must reach both floors of Stage 29: 95% of all tasks and 95% of the critical ones. The version it uses must not be refused there.
2. Of the options that are left, the cheapest wins, if it fits the budget.
3. An option that nobody has tested, like local serving, can be recommended. **It cannot be approved for today's plan until Stage 29 has judged it.**
4. If none fits, the answer is "not possible". The app names the least budget that would work. **The cost is not an input of rule 1**, so the floor cannot move to fit a budget.

## The money

| Part | How |
|---|---|
| Rounding | exact fractions in cents, rounded once at the end of each line |
| Lines of a year | outside calls with retries, machines, waiting capacity, support, checks by people, data out |
| Shared cost | by number of tasks. The largest remainder gets the last cent, so the parts add up |
| No tasks at all | the platform keeps the cost, and it is shown as unallocated |
| Cost of a right answer | total divided by right answers. With no right answer it is empty, with a reason, and never infinite |
| One price change | one new price list and one new ledger entry. A repeat of the request changes nothing |

## What is measured and what is not

| Result | Label |
|---|---|
| Rules and a small classifier on 132 held-out payments | synthetic · measured |
| The two arms with an outside model | simulated. The share of right answers is an input |
| Every dollar, the queue, the time without the model | synthetic · projected |
| No accepted task lost in the outage drill | synthetic · measured, with a real file that was closed and opened once |
| Energy | synthetic · unverified (assumption) |

**The measured shares and the planning shares differ.** The plan assumes that rules alone are right on 88% of tasks. On our payments the rules decided 48 of 132, and 45 of those were right.
They left 84 open. An open payment counts as "no match", which was correct 47 times, so the table says 92 of 132. The six options use the planning values. Nobody has counted a real month.

## Data in and out

- **In:** [`representative_tasks`](../../../exports/stage-23/representative_tasks.json) of Stage 23 and [`quality_constraints`](../../../exports/stage-29/quality_constraints.json) of Stage 29, with every checksum tested. Without Stage 29's
  file a stand-in marked SIMULATED ONLY gives the floor. The pages say so, and nothing can be approved. Without either file the full demo stops.
- **Out:** six files in `exports/stage-27/`, with a schema each and a manifest with checksums. Stage 25, a workforce planner that is not in this repository, reads `cost_assumptions.json`.

**What changed for Stage 25:** its vendor cost stays $1,800,000 and every figure stays the same. Its manifest now names the real file instead of the stand-in. The calls to the
outside model, $226,800, are a named part of that line.

**Entries and evidence.** Each ledger entry names the evidence behind it. Only the full demo stores those records. In the short start for the walkthrough the names lead nowhere.

## What would change in production

| Today | In production |
|---|---|
| Made-up prices | the signed contract and the monthly invoice, compared line by line |
| Planning values for quality | counts from the real workload, judged by Stage 29 |
| Shares by number of tasks | by tokens or seconds of use |
| A queue on a simulated clock | a load test of the real service, with targets written first |
| One SQLite file | a database with access rights for each role |
| Pick a person from a menu | company sign-in |
