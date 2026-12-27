# Recovery report

> Independent case study on a fictional company. All data is synthetic. Prices, volumes, budgets and quality figures are made up. No AI model was called and no vendor was asked. Every dollar is a projection from those inputs.

**Our goal:** back within 60 minutes, and 0 accepted tasks lost.

|  | With reserved capacity | Without it |
|---|---|---|
| Minutes without the model | 35 | 105 |
| Tasks accepted meanwhile | 233 | 700 |
| Finished | 233 | 700 |
| Lost | 0 | 0 |
| Done by hand | 12 | 35 |
| Caught up after, minutes | 49 | 149 |
| Goal | **Met** | **Missed** |

**What is real:** each task went into a file before it counted as accepted. The program closed that file in the middle and opened it again. **What is not:** the clock and the step times. To notice takes 5 minutes, to decide 10, to switch 20 with reserved capacity and 90 without.

## Critical work by hand

20 critical tasks an hour, 6 minutes each and one in ten checked, need 3 people. In charge: Platform operations lead (simulated).

1. Open the list of critical tasks.
2. Work each one from the written rule, about 6 minutes.
3. Record the answer and your name.
4. A second person checks one in ten.
5. Hand the list back when the model answers again.
