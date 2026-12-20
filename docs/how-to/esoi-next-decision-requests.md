# Carry ESOI next acts to people as decision requests

The generic loop lives in the hub of hubs: the solution Carry an ask to a person and the answer back (`hubofhubs/consciousness/asks_and_answers`, `hubofhubs.api.EsoiQueue`). It fetches `esoi next` acts under a pinned contract, gives each as a neutral ask with id-only buttons, applies a pressed button once from ESOI's own record under an allowlist, and routes replies. Its how-to is in that repository. `quest_ai_runner/intelligence/higher_mind/objectives/esoi_next.py` keeps only what is Quest's. It runs in the dev lane first.

## Configure

| Variable | Meaning |
|---|---|
| `QAR_ESOI_COMMAND` | how to start ESOI, one line (default `python3 -m esoi`) |
| `QAR_ESOI_CONFIG` | the ESOI project folder (the one with `esoi.toml`) |
| `QAR_ESOI_PYTHONPATH` | an ESOI checkout's import path, when not installed |
| `QAR_ESOI_ANSWERS_PATH` | where answered act ids are kept (default beside `QAR_STATE_PATH`) |

`queue_from_env(env, classifier)` reads these into the hub's `EsoiQueue`; the hub reads no environment.

## What Quest adds

1. `raise_decisions(client, person_key, assignee_user_id, queue)` offers the person's open asks through the hub and raises each with `client.create_decision`. The person key is the authenticated Quest user's, never request text.
2. `to_decision_request(ask)` maps a neutral ask to the decision-request payload: `buttons` of `{label, act_id, choice_id}` (never a command), a `dedupe_key` of `esoi-next:<id>`, and always a "different topic" button.
3. `answer(person_key, act_id, choice_id)` and `route_reply(...)` call the hub's `EsoiQueue.answer` and `EsoiQueue.route`. A second answer to the same act runs nothing; a stale or unsafe answer is refused in plain words.

Pass `classifier` (the fast-tier model call, `text, candidates -> id`) to `queue_from_env` for free-text replies. A person answers everything for now: an AI answer cannot yet be rolled back. This needs a hubofhubs release that contains the solution (see CHANGELOG).
