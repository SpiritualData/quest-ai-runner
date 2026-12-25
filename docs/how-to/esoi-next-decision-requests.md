# Carry ESOI next acts to people as decision requests

The generic loop lives in the hub of hubs: the solution Carry an ask to a person and the answer back (`hubofhubs/consciousness/asks_and_answers`, `hubofhubs.api.EsoiQueue`). It fetches `esoi next` acts under a pinned contract, gives each as a neutral ask with id-only buttons, applies a pressed button once from ESOI's own record under an allowlist, and routes replies. Its how-to is in that repository. `quest_ai_runner/intelligence/higher_mind/objectives/esoi_next.py` keeps only what is Quest's. It runs in the dev lane first.

## Asks answered in words

An act of `esoi next` that `takes` words (`keep-applied`, `answer-application-question`, `carry-out`, `look-back`) is apart from everything under "Who answers each ask": no facts model, no default, no button that keeps or cuts, no deadline. `raise_decisions` files it with `client.create_decision(..., takes="words", screen=..., act=...)` (kind `check`, a one-line summary), and routes a line that is handed over as below.

A host calls `take_in_words(client, person, words, ask_model, quest_id="", new=False, act=None, conv_id="")` from `quest_ai_runner.api`:

1. It reads the quest's complete ESOI folder (`client.get_esoi_folder`), or with `new` starts an empty one, in a temporary folder that is always deleted.
2. The hub's `reply_in_words` reads the words on it. `may_decide` tells the hub that the host checked access (anyone who can edit the quest settles it); the intent's `owner` says whose perspective it is, not who may act.
3. With `new`, it creates the quest through `client.start_quest` (the words are the person's `human_statement`) and lays the result into that quest's folder.
4. It saves only what changed (`client.apply_esoi_folder`), all of it or nothing, and then puts what comes next with whoever it belongs to.

It returns `{"status", "message", "quest_id", "ask", "handed", "written", "dropped"}`, `status` being `written`, `contradiction`, `not_understood` or `refused`. `act` is the `act` of the ask being replied to, so that a reply about a line that is not the first is read against that line.

| Who does a line | What happens |
|---|---|
| AI, or nobody is named and AI can do it (one fast-tier judgement) | a queued AI task with the line, its values and its usage notes |
| an automation | nothing is asked; where no autopilot or workflow of the quest has that name, one quest note says so |
| a person, not required | offered to them as an ask |
| a person, `required` | an ask with no deadline and one quest note saying who it waits for; the other lines go on |

A role is matched to a member by name, then by `role_text`. With no single match the quest's current owner is asked once; "the owner" means them (`current_owner_id` of the quest, which empty reads as the creator). What was handed over is noted in the folder's `hub_answers.json`, so a later reply does not hand it over again.

### In a chat

`take_in_words_spec(client_factory, person, message, ask_model, conv_id=..., open_ask=...)` is the operation a host registers for a turn. The words it takes in are the person's own message, never an argument a model writes, and the screen travels as the ask, never through a model. While a words ask is open in the conversation, pass it as `open_ask` (`{"decision_id", "quest_id", "act", "summary"}`): a message that replies to it goes to the same function, and the result's `answered` names the ask for the host to resolve with those words.

The client methods it calls: `get_esoi_folder`, `apply_esoi_folder`, `create_decision`, `list_assignable_members`, `get_my_quest`, `create_task`, `add_quest_note`, `list_autopilots`, `list_quest_workflows`, and for a new quest `list_areas` and `start_quest`.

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
| confirm-default | One confirm ask: "Yes, <default>" first and the default in the text. When the default is reversible, free and internal the representative applies it at once and nothing is asked; if that application failed, the ask is raised with the date three days out when the representative applies it (see below). Any other default stays open: "Nothing is applied until you answer." |
| never-ask (known, on record, derivable, declared, covered by a standing answer, nobody to answer) | The representative applies the stated choice through the hub (once, under the allowlist) and `raise_decisions` lists it in `settled`. When no choice is known to apply, the ask is raised after all. |
| offer-buttons | One button per alternative with the default marked, a "Pass, let <default> stand" button when there is a default, then decide later and a different topic. |

Standing answers come from `declare-what-people-answer-and-correct` (`consciousness/ask_declarations/declarations.py`): the person's applied answers in the hub's answers store, each with the quest it was given in (a small scope book beside that file, written when an ask is raised). Only the answers given with no scope or in the ask's quest are passed to the hub as `standing`. `declare-where-requests-and-decisions-go` states whose each waiting decision is, whether anyone can answer it, and the representative declaration the hub's Representing solution takes.

### Applying a default nobody answered

`apply_due_defaults(client, person_key, queue, now)` (run at the start of every `raise_decisions`, or on its own) applies, through the hub, the stated default of each ask that passed its three-day deadline with no answer, and only when the default was reversible, free and internal when the ask was raised (the same test as the quiet apply). Nothing else is ever applied on silence, however old the ask. The application is recorded in the hub's answers store (`by: ai-representative`, `on_silence`, `applied_at`) and in the scope book, listed in `settled` with a note, the Quest decision is withdrawn (kept as history) and a quest note says what was applied and that the person can change it. A second run applies nothing twice; an ask the person answered first is never overwritten; a refused application stays open and is tried again. Pressing decide later does not stop it.

### Where the facts come from

`raise_decisions(..., provider=lane_provider)` states the facts of each ask with `facts_from_provider`: one fast-tier call (the hub's role table gives the tier of `declare-where-requests-and-decisions-go.state-ask-facts`, classification, never a named model) with the registered prompt `FACTS_SPEC`, which forbids em dashes. A failing call or a reply that is not JSON states nothing.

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
- No hub solution applies a stated default when nobody answers in three days; Quest does it (`apply_due_defaults`) for the quiet kind only.
- Quest's AI profile has no standing answers field; only answers given through asks stand.
