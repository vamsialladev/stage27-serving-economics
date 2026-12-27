# Offline walkthrough

The group is fictional, the data is synthetic and every price is made up. Everything runs on your computer with Python 3.11 or newer. It needs no internet, account or key.

You will try to buy a cheaper model, get the right way of serving approved, raise the vendor's prices, and find out what is left. Allow about ten minutes.

## Start

From the repository folder. The first command rebuilds what the earlier stages published, and stops before anybody has recommended anything.

```powershell
python -m meridian demo --fresh
```

```powershell
python -m meridian serve
```

When a step names a person, open http://localhost:8023/serving, pick them under **Viewing as** and press **Switch**. Then open the address in the step. The first time, the page
says **You cannot open this**. The menu is there all the same. After each button, press **Show the updated page**.

## 1. Read the answer (1 minute)

As **CFO**, open http://localhost:8023/serving. Option D costs $454,200 a year and is good enough. Option F costs less and is right more often. The table says why it is out: 80% of
the critical tasks, and 95% is needed.

## 2. Try the cheaper model (1 minute)

As **Head of platform**, open http://localhost:8023/serving/decisions. Choose **F. Hybrid routing, cheaper model**, write a reason and press **Recommend**. The app refuses.

## 3. Recommend the right one (1 minute)

On the same page choose **D. Hybrid routing** and press **Recommend**. Open http://localhost:8023/serving/case/CASE-270001. You see no button, because somebody else must decide.

## 4. Approve it (1 minute)

As **CFO**, open the same case. Write what you checked and press **Approve**. Then open http://localhost:8023/serving/costs. The ledger has five entries, and the three products
share $454,200.

## 5. What if prices rise and the budget falls? (2 minutes)

Still as **CFO**, open http://localhost:8023/serving. Leave 75 and 480000 in the form and press **Compare again**. The answer is **Not possible with $480,000**. It would take $6,000 more a
year, and $90,000 once. Press **Back to today's prices**: nothing has changed there.

## 6. The vendor really raises its prices (2 minutes)

As **Head of platform**, recommend **D** again on http://localhost:8023/serving/decisions. Then open http://localhost:8023/serving/costs, enter 75, say where it is written and press **Record the
change**. The ledger has one new entry of $170,100 marked **Plan**. The other one, marked **Stress test**, comes from step 5.
The page also says that the plan is now $24,300 over the budget. As **CFO**, open http://localhost:8023/serving/case/CASE-270002 and try to approve it. The app refuses: the prices changed.

## 7. A division disputes its share (1 minute)

As **Hospitality reviewer**, open http://localhost:8023/serving/my-share. You see one share, your own. Write what is wrong and press **Send**. As **CTO**, open
http://localhost:8023/serving/costs and answer.

## 8. Look around

**Outage**, **Sourcing** and **Capacity** show the results of the full run. For the finished story, run the full demo under Reset.

![Answer page after the full demo: option D costs 454,200 dollars a year, is good enough and fits the budget.](screenshots/answer.png)

## Reset

Press Ctrl+C, then run `python -m meridian reset` and `python -m meridian demo`. That plays the whole story and gives the same files each time. For the stress cases (higher
prices, capacity shortage, private hosting request), run `python -m meridian scenarios`.

## If something goes wrong

| You see | Do this |
|---|---|
| "Stage 27 has already run on this database" | Run `python -m meridian demo --fresh` again |
| "There is no shared workload" | A file of Stage 23 is missing or damaged. Run `python -m meridian reset` and `python -m meridian demo` |
| "You cannot open this" | Switch to the person named in the step |
| The port is in use | Add `--port 8030` to `serve`, and use that number in the address |
