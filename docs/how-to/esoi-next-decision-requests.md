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

## Who answers each ask

Every open act goes through the hub's Choose who answers a pending input (`quest_ai_runner.run("choose-who-answers-a-pending-input", ...)`) before it becomes a decision request. `pending_of` states the ask as what is known of it: its id as the input name, a kind from the act's own kind, how many real choices it has, and whether anyone can answer it (false when the assignee is in `system_accounts`, an account nobody reads). `facts` (a callable; `facts_from_model(ask_model)` builds one from a fast-tier model call) states the rest: the kind the input holds, the choice the record or the AI's own reading gives (`default_choice`), and whether it is on record, derivable, declared, reversible, free or internal. A model that fails or answers nonsense states nothing, and the hub that fails or answers in an unknown shape asks the person an open question. Nothing is ever blocked or dropped.

| The hub says | What Quest does |
|---|---|
| only-a-person (money, a credential, a verdict, a reflection, a policy) | One open ask with only the person's own buttons: decide later and a different topic. No default stands in. |
| confirm-default | One confirm ask: "Yes, <default>" first, the default and the date the three-day rule lets the person's AI representative apply it in the text, and a deadline three days out. When the default is reversible, free and internal the representative applies it at once and nothing is asked. |
| never-ask (known, on record, derivable, declared, covered by a standing answer, nobody to answer) | The representative applies the stated choice through the hub (once, under the allowlist) and `raise_decisions` lists it in `settled`. When no choice is known to apply, the ask is raised after all. |
| offer-buttons | One button per alternative with the default marked, a "Pass, let <default> stand" button when there is a default, then decide later and a different topic. |

Standing answers come from `declare-what-people-answer-and-correct` (`consciousness/ask_declarations/declarations.py`): the person's applied answers in the hub's answers store, each with the quest it was given in (a small scope book beside that file, written when an ask is raised). Only the answers given with no scope or in the ask's quest are passed to the hub as `standing`. `declare-where-requests-and-decisions-go` states whose each waiting decision is, whether anyone can answer it, and the representative declaration the hub's Representing solution takes.

The three-day rule is stated in the ask text and as the decision's deadline. Nothing in this module applies a default on silence yet; the person's AI representative that works the open asks does (see Hub gaps).

## What Quest adds

1. `raise_decisions(client, person_key, assignee_user_id, queue, ..., facts=, system_accounts=, standing=)` offers the person's open asks through the hub, decides who answers each, and raises the rest with `client.create_decision`. It returns `raised`, `settled` and `ways`. The person key is the authenticated Quest user's, never request text.
2. `to_decision_request(ask, chosen, default_choice, due)` maps a neutral ask to the decision-request payload: `buttons` of `{label, act_id, choice_id}` (never a command), a `dedupe_key` of `esoi-next:<id>`, and always a decide-later and a different-topic button.
3. `answer(person_key, act_id, choice_id)` and `route_reply(...)` call the hub's `EsoiQueue.answer` and `EsoiQueue.route`. A second answer to the same act runs nothing; a stale or unsafe answer is refused in plain words. `decide-later` leaves the ask open.

Pass `classifier` (the fast-tier model call, `text, candidates -> id`) to `queue_from_env` for free-text replies. This needs a hubofhubs release that contains the solutions (see CHANGELOG).

## Hub gaps

Recorded as knowledge on the two declaration solutions in `quest_ai_runner/solutions.csv`:

- The hub's standing answers are names with no quest scope, so Quest applies the scope before it asks the hub.
- The hub has no input for surfaces, the representative of each surface or the waiting decisions; only the representative declaration is read, and only by the hub's Consciousness, so Quest passes the standing names in the call itself.
- The ask the hub carries drops the act's own default, so a model states the facts; the hub's chooser output names no default choice, no date it applies and no button labels (only a count).
- No hub solution applies a stated default when nobody answers in three days.
- Quest's AI profile has no standing answers field; only answers given through asks stand.
