# Decisions

How this repository was built, and why. The simulated business decisions are separate records, in `exports/stage-27/decisions.json`.

An AI coding assistant (Claude Code) drafted these. The owner approved D-01 to D-06, D-19 and D-23 on 2026-12-21, and decided D-75 on 2026-12-25. No review of
D-56 to D-60 is on record. The part about this stage says what the owner has reviewed there. Numbers follow the private working repository, so there are gaps. The missing ones are about other stages.

## Core

**D-01. Standard library only, one process, one SQLite file.** The app has no runtime dependencies. A reader can run it
offline with Python alone. The cost is a hand-written router and HTML templates. Revisit if a second service or more
than one writer is needed.

**D-02. State is the last event, never a separate field.** A restart recovers every case from the log. Database triggers
refuse edits and deletions on the append-only tables. The cost is that listing cases needs a join.

**D-03. Money is whole cents, rounded once, half away from zero.** Ratios stay exact until display. This keeps the two
$5,250 results equal instead of nearly equal.

**D-04. A simulated clock.** Nothing in the demo reads the real time, so two runs give identical files. Speed is the
exception. It is measured by `bench` and kept in its own report.

**D-05. Personas, not sign-in.** The app has a fixed list of identities to show who may do what, and each stage adds its own. This is not authentication, so
the server binds to this computer only and refuses any other host name.

**D-06. The manifest names the last commit that changed an input.** An export cannot contain the hash of the commit that
stores it. `code_dirty` says whether uncommitted changes were present.

**D-19. Notes are redacted before they are stored.** Email addresses, account numbers and phone numbers are removed first, so
they never reach the log or the exports. It works by pattern and can miss unusual formats.

**D-23. The snapshot is scanned before it is written.** Any finding blocks the whole export. The scan is pattern-based, so a
person should still read public files.

## Code that several stages share

**D-56. One list of stages.** The commands, server, snapshot and CI named Stages 23 and 24 one by one. Eight more stages would have edited the same lines, often
at the same time. A new stage now adds one entry to `meridian/stages/index.py` and its own files. We did not build a plugin system that finds stages
by itself: a list is easier to read, and the order matters, because each stage reads what earlier ones exported.

**D-57. The shared levers live in a child of the baseline.** A funding cut and a vendor price rise must change several stages under one scenario ID. The baseline
holds Ledgerline's assumptions and is never edited, so `SCN-FY27-GROUP` is its child. It must keep the baseline's seed, period, currency and boundary.

**D-75. Four statuses, and a note for made-up inputs.** A status is measured, projected, target or unverified. A planning input that somebody made up is
"unverified" with the note "assumption". It is not a fifth status. The publication scan lets "unverified" into a public file only with that note, in every file type.
Any other unverified figure still stops the snapshot. The owner decided this on 2026-12-25.

**D-58. One evidence ID holds one result.** `store` used to replace a record that had changed, which could turn an invalidated result back into a current
one. Now a new result needs a new ID. The demos rebuild from an empty database, so nothing else had to change.

**D-59. The group office is a tenant of its own.** Governance, assurance and the board belong to no division. Their people read published exports. The server
refuses them any division's case, like any other tenant.

## Stage 27, serving costs

The owner approved the plan on 2026-12-25 and asked for it to stay simulated. An AI coding assistant (Claude Code) made the choices below while building. They and the four recommendations,
[DEC-270001 to DEC-270004](stages/27/CFO_MEMO.md), are **drafted by AI, pending Vamsi's review**.

**D-106. No code here can call an outside model.** *(Drafted by AI, pending Vamsi's review.)* The plan had a runner that was switched off. It is left out, so there is nothing to switch on by mistake. The two arms with an outside
model are simulated and say so.

**D-107. A stress test and a real price change are two different things.** *(Drafted by AI, pending Vamsi's review.)* A stress test works on a copy of the assumptions and changes no price list. A recorded change makes a new price
list, books one entry and ends older results.

**D-108. The money asked for must be exactly the missing sum.** *(Drafted by AI, pending Vamsi's review.)* A recommendation over the budget is refused unless it names that sum, so the CFO never approves an overrun without seeing it.
The one-time cost of $90,000 is shown beside it, and it is not part of the yearly budget.

**D-109. Local serving is recommended only on a condition.** *(Drafted by AI, pending Vamsi's review.)* Its 95.5% is an input. The small classifier we could measure got 120 of 132. So the memo asks for a verdict from Stage 29 on
at least 73 critical cases before anybody moves. The app enforces it: option E can be recommended, and it cannot be approved for today's plan while no version of it is tested.

**D-110. The head of platform recommends and the CFO decides.** *(Drafted by AI, pending Vamsi's review.)* Nobody can do both, and a division sees only its own share. To record a new vendor price takes one person, because the vendor decides it. The page then says
if the plan is over the budget.

**D-111. Shares follow the number of tasks.** *(Drafted by AI, pending Vamsi's review.)* It is the only count that all three products have. It is unfair to a product with short requests, and the page for disputes says who answers.

**D-112. The calls to the model are a part of Stage 25's $1,800,000.** *(Drafted by AI, pending Vamsi's review.)* They are not added to it. In the stress test only that part rises, which takes 1 of 39 seats and not 7.

**D-113. Stage 25 now runs last.** *(Drafted by AI, pending Vamsi's review.)* It reads Stage 27, so Stage 27 has to come first. Every figure of Stage 25 stays the same. Its manifest names another source.

**D-115. The reserve for an outage stays outside option D's price.** *(Drafted by AI, pending Vamsi's review.)* It is a decision of its own, DEC-270004. Both decisions say what it does: option D's lead over option E falls from
$31,800 to $7,800 a year, and the answer turns at 46.5% of tasks and not at 51.2%.

**D-114. The region is a gate, not a score.** *(Drafted by AI, pending Vamsi's review.)* An offer outside the United States is out, whatever it costs. The gate is made up, like the vendors.

## The real model run

**D-150. Real models are asked beside the apps, never inside them.** *(Drafted by AI, pending Vamsi's review.)* The runner has its own folder, needs a key and has caps. The apps call no model, and their saved results give the same files every time. So the exports stay as they were, and a note on six first pages points to the later result.

**D-153. No request for $6,000 a year and $90,000 once yet (Stage 27, DEC-270002).** *(Drafted by AI, pending Vamsi's review.)* Measured calls cost far less than the planned $0.40, counting tokens only. First measure the tasks of all three products. At the measured price, sending every task to the model (option C) is cheaper than rules plus a model (option D), so DEC-270001 is worked out again too. Claude Haiku 5.5 reached the floors on these tasks and stays out, because it failed in Stage 29.

**D-154. Claude Sonnet 5.6 instead of the default where a wrong answer costs money (Stages 22, 23, 24, 27 and 29).** *(Drafted by AI, pending Vamsi's review.)* Claude Haiku 5.5 is the default because it is about 20 times cheaper. It missed both 95% floors in run 3, 121 of 150 critical cases against 150 of 150, and drafted 5 wrong refunds and 8 wrong declines in run 5. On payment tasks in run 1 its interval for critical ones starts under 95%. No model is released by this. Each one still goes through the gate of Stage 22.

## About this public copy

A script builds it from the private repository: this stage's files, one commit, and no history. This stage reads what earlier ones published, and its code uses some of
theirs. So the modules that are really imported are here too, unchanged except for one comment: Stage 23 (a payment ledger, whose payments are in the benchmark), Stage 24 (a dispute agent), Stage 28 (an operations desk), Stage 22 (a release gate) and Stage 29 (the assurance office that sets the quality floor). Of Stage 25 (a workforce planner) only its settings are here, for the number of seats. Their pages, documents, reports and own tests are not. The saved results come
out the same to the byte. The real model run is here with its cases, its answers and its scoring. The code that called the models needs a key, and it stayed in the private repository. The cost: `code_revision` in the exports names a commit that a reader cannot look up.
