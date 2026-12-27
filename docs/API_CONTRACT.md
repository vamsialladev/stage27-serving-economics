# API contract

Version 1. The server is [`meridian/web/server.py`](../meridian/web/server.py). It listens on `127.0.0.1` only, and all data is synthetic. Other projects
read the [export files](../exports/stage-27/), not this API. Money is in whole US cents, in fields that end in `_minor`. Rates are in basis points, in fields that end in `_bp`.

## Identity

Send `X-Meridian-User: <user id>`. Pages use a `persona` cookie instead. The IDs are in
[`config/identities.json`](../config/identities.json). They are simulated personas, **not authentication**.

## Stage 27, serving costs

Addresses begin with `/api/v1/stage27`. Staff of Enterprise Technology get in. A reviewer of a division reaches only its own share. Amounts are whole cents and changes are basis points.
[`test_s27_pipeline.py`](../tests/integration/test_s27_pipeline.py) checks this part over HTTP.

| Route | Who | Body |
|---|---|---|
| `GET /options?scenario=`, `/ledger`, `/cases`, `/cases/{id}`, `/tasks/{id}/route`, `/export` | head of platform, CFO, CTO, operations, director | none |
| `GET /my-share` | a division's reviewer | none |
| `POST /scenarios` | head of platform, CFO | `changes`: `vendor_price_change_bp`, `serving_budget_minor`. A stress test |
| `POST /prices` | head of platform | `action_key`, `change_bp`, `reason`. A new price list |
| `POST /recommendations` | head of platform | `action_key`, `scenario_id`, `option`, `ask_minor`, `reason`. 409 below the floor, or if the sum asked for is not exactly the missing one |
| `POST /decisions/{id}` | CFO who did not recommend it | `action_key`, `outcome` (`approved`, `declined`), `reason`. 409 if the prices or the floor changed, if nobody tested the option, or if the floor is a stand-in |
| `POST /disputes` | a division's reviewer | `action_key`, `text` |
| `POST /disputes/answer` | CTO | `action_key`, `about`, `message` |

Export: `exports/stage-27/`. Stage 25 reads `cost_assumptions.json`. Stage 21 reads `cost_ledger.json` and `unit_costs.json`. Stage 30 reads `cost_ledger.json` and `feasibility_report.json`.

## Answers and errors

Errors look like `{"error": {"code": "...", "message": "..."}}`.

| Status | Code | Meaning | What the caller should do |
|---|---|---|---|
| 200 | | read, or a repeat of a finished action | nothing |
| 201 | | a new action was recorded | keep the receipt |
| 400 | `invalid_request`, `invalid_scenario` | bad field, value or JSON | fix it, then send a new action key |
| 401 | `unknown_identity` | no known identity | send one |
| 403 | `not_allowed` | wrong role, tenant or customer, or not independent | another person must act |
| 403 | `not_local` | wrong host name or origin | use `localhost` |
| 404 | `not_found` | no such case, report or address | check the ID |
| 409 | `action_key_conflict` | the key was used for a different request | send a new key |
| 409 | `invalid_state` | the case is not in a state that allows this | read the case again |
| 500 | `server_error` | our fault. Nothing was saved | send the same key again |

`GET /api/v1/health` answers anyone on this computer with `status`, `version` and the number of cases. `POST /session` switches persona.
