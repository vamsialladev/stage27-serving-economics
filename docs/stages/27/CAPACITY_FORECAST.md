# Capacity forecast

> Independent case study on a fictional company. All data is synthetic. Prices, volumes, budgets and quality figures are made up. No AI model was called and no vendor was asked. Every dollar is a projection from those inputs.

A simulated clock with made-up service times. No machine was loaded.

2 workers, 12 seconds a task on average, a line of 40, 90 seconds to start, 4 hours. A refused task counts as an error.

| Tasks an hour | Half within | 95% within | 99% within | Longest line | Refused | Runs with a refusal |
|---|---|---|---|---|---|---|
| 150 | 13 s | 18 s | 24 s | 2 | 0 of 599 | 0 of 40 |
| 300 | 14 s | 26 s | 45 s | 6 | 0 of 1,150 | 0 of 40 |
| 400 | 14 s | 31 s | 56 s | 13 | 0 of 1,518 | 0 of 40 |
| 500 | 25 s | 69 s | 89 s | 17 | 0 of 2,002 | 0 of 40 |
| 600 | 74 s | 170 s | 203 s | 35 | 0 of 2,339 | 33 of 40 |
| 800 | 243 s | 268 s | 275 s | 40 | 781 of 3,188 | 40 of 40 |

The first columns show one run. The last one repeats it 40 times with other random arrivals. The planned peak is 400 an hour. Up to 500 nobody was refused in any run. Two workers can do 600 at most, so add one before 500.

## Energy

About 2,943 kWh a year for option E at 30% use (synthetic · unverified (assumption)). The source is a guess by the author, not a data sheet and not a meter. No energy was measured.

## What one laptop did

This part is measured, once. It is this app with its small classifier, not a language model. 8 CPU threads, Windows, Python 3.12.10, no GPU. An error is any status but 200, or no reply. The answers were not checked here.

| Clients at once | Requests a second | Half within | 95% within | 99% within | Errors |
|---|---|---|---|---|---|
| 1 | 217 | 3.7 ms | 9.6 ms | 20.3 ms | 0 of 400 |
| 2 | 190 | 7.5 ms | 26.0 ms | 38.8 ms | 0 of 400 |
| 4 | 197 | 16.4 ms | 38.0 ms | 66.3 ms | 0 of 400 |
| 8 | 288 | 21.4 ms | 55.4 ms | 104.7 ms | 0 of 400 |
| 16 | 343 | 41.8 ms | 75.8 ms | 113.1 ms | 0 of 400 |

One laptop, one process, client and server on the same machine, with other programs running, measured once. It says nothing about a hosted service or a language model.
