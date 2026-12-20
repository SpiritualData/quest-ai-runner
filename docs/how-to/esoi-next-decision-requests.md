# Carry ESOI next acts to people as decision requests

`quest_ai_runner/intelligence/higher_mind/objectives/esoi_next.py` is the adapter between `esoi next` (the specification library says what a person should decide next) and a Quest decision request. It makes no model call and holds no organization's names. It runs in the dev lane first.

## Configure

| Variable | Meaning |
|---|---|
| `QAR_ESOI_COMMAND` | how to start ESOI, one line (default `python3 -m esoi`) |
| `QAR_ESOI_CONFIG` | the ESOI project folder (the one with `esoi.toml`) |
| `QAR_ESOI_PYTHONPATH` | an ESOI checkout's import path, when not installed |
| `QAR_ESOI_ANSWERS_PATH` | where answered act ids are kept (default beside `QAR_STATE_PATH`) |

## The loop

1. `fetch_acts(person_key, focus=None)` runs `esoi next --json --person KEY` and returns the open acts, or a plain error when the JSON is not the pinned contract (`CONTRACT_VERSION`, described in the module).
2. `to_decision_request(act)` returns the keyword arguments for `create_decision` plus `buttons`. Each button is `{label, act_id, choice_id}`: never a command. Every request ends with a "different topic" button. Kinds carried: `place-intent`, `choose-intent`, `owners-disagree`, `waiting-for-person`, `recover`.
3. `answer(person_key, act_id, choice_id)` is what a button does. The Quest layer passes the authenticated user's key; it is never read from request text. The adapter looks the act up again with `esoi pending --json`, finds the choice by id and rebuilds the command from that record. Only `esoi` with `place`, `specs`, `intent`, `reply`, `defer`, `accept`, `override`, `run-flow`, `retire` or `away` runs, with `--apply` once, and `--person` and `--by` are the caller's key. A choice that needs words from a person, or whose command is not an allowed esoi command, is refused. A second answer to the same act id returns the first result and runs nothing; a stale act id is refused in plain words.
4. `route_reply(...)` decides what a reply is about: an explicit button, then an explicit focus, then `classify_free_text(text, candidates, classifier)` with the caller's fast-tier classifier (ESOI reads no free text), else one question with two buttons.

A person answers everything for now: an AI answer cannot yet be rolled back.
