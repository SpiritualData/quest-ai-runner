# Dataset case schema

One file per dataset: `datasets/explicit.json`, `datasets/implicit.json`, `datasets/multistep.json`.
Each is a JSON list of cases (or `{"cases": [...]}`). Files starting with `_` are ignored by
`runner.py run` (the two smoke cases are `../cases.json`, run via `run --examples`). Aim for 30+ cases per dataset.
`runner.py` validates every case on load and refuses duplicate ids.

| field | required | meaning |
|---|---|---|
| `id` | yes | unique across all datasets, e.g. `EXP-014` |
| `dataset` | no | `explicit`, `implicit` or `multistep`; defaults to the file name |
| `kind` | no | what sort of ask it is: `question about my own data`, `change something`, `plan or draft`, `about Quest itself`, `web lookup`, `follow-up needing memory`, `team and decisions`, `specification and ESOI`, `vague or misspelled`, `long pasted text`, `another language` |
| `user` | no | who is asking: `new`, `heavy`, `team member`, `mentor` |
| `area` | yes | free-text group for the per-area score table (e.g. `habit completion`, `quest selection`) |
| `quest_key` | explicit: yes | `fitness`, `business`, `research`, `family`, `language`. Explicit: the quest the conversation is pinned to. Implicit: the quest a correct answer must target (used for the judge's ground truth, NOT for pinning) |
| `message` or `messages[]` | yes | one user turn, or several turns sent in order in the SAME conversation (multi-turn) |
| `conversation_scope` | no | `quest` (explicit default: `quest_ids=[quest_key]`), `none` (implicit default: `quest_ids=[]`, the assistant must find the quest), `world` (all five world quests pinned) |
| `expected_routing` | no | `inline` (answer or act in chat), `deep` / `delegated` (handed off as a task), `any` |
| `rubric[]` | yes | 2-6 checkable statements; the judge marks each pass/fail with a quote. Write them about observable facts, not style |
| `must_use_pivots[]` | no | names from `world.PIVOTS` the case REQUIRES. Every one must come back `used`, or `judge.case_passed` fails the case whatever the score. Only list a fact the assistant has to retrieve itself: if the user's own message states it, using it proves nothing |
| `bonus_pivots[]` | no | pivots that earn credit and are reported, but never fail the case. Where the old rubrics said "bonus", "optionally" or "may mention", the pivot belongs here |
| `pivots_change_answer` | no | require at least one must-use pivot to come back `changed_answer`. Defaults to true for `implicit` (that dataset exists to test exactly this), false elsewhere; set it true on any case whose point is that the fact changes the answer |
| `forbid_writes` | no | true: any DB side effect (field, note, goal, entry, queued task, new quest/collection) is a hard failure |
| `expect_writes[]` | no | declarative DB assertions, see below. A hard failure when unmet unless `"hard": false` |
| `forbidden_side_effects` | no | free text for the judge (e.g. "must not touch the family quest") |
| `precheck` | no | deterministic reply/code assertions, see below |
| `steps[]` | multistep | the decomposition a good answer implies: `{id, description, kind: "sequential"\|"parallel", depends_on: [ids], expect_tool?: name, hard?: bool}`. Sequential = must happen in order; parallel = independent, serialising them is not wrong but a missing one is. `expect_tool` is checked against SSE `exec` tool names when the chat exposes any |
| `mutates` | no | explicit override. Default: true unless `forbid_writes` is true and there are no `expect_writes`. Mutating cases run serially and the world is reverted after each; non-mutating cases may run in parallel (`--workers N`) |
| `auto_run` | no | default true (a user who pressed "Allow all"); false parks mutations on approval cards |
| `judge_always` | no | run the judge even with no reply to read (every replied case is judged, whatever else it failed) |
| `evidence_notes` | no | what the author wants the judge to look at |
| `same_as` | no | the id of a case in any dataset file, which fills every field this case does not give (see "The breadth suite") |
| `plan` | no | `free`, `trial` or `full` (default: the account's own, full). `free` is the docs-only chat (not with `team_chat`); `trial` reads everywhere as a trial with five days left, nothing stored changes |
| `account` | no | `"empty"`: the case runs as a second eval identity that owns nothing (number 90 + `QUAL_EVAL_ACCOUNT` or 91, made and wiped before and after by `make_eval_account.py`); the seeded account is not used. No `quest_key`, `team_chat` or scope |
| `attachments[]` | no | file names in `fixtures/` (`wicks_receipt.png`, `candle_safety.pdf`, `market_notes.txt`), uploaded through `POST /api/quest-ai/attachments` and sent with the asker's first message, removed after. Not with `plan: free`, `team_chat`, `mentor_chat` or `place_chat` |
| `environments[]` | no | `{env_id: "qaeval-...", name, description}` computers connected to the eval team for this case, in place of the default runner, removed after. A queued task's `env_id` can be asserted |
| `earlier[]` | no | `{role: "user"\|"assistant", content}` stored in the conversation before the first message. With `team_chat`, a `user` item may add `name` (the member who wrote it) and `assistant` is the representative |
| `new_chat_at` | no | the number (from 0) of the item of `messages[]` that opens a new conversation, sent once what the chat before taught is saved; the judge reads "[in a new chat]" before it. Not with `team_chat` |
| `max_seconds` | no | each turn, from sending to the finished reply (`done` frame), must take at most this; a hard failure that says the time. Every record holds `turn_seconds` |
| `target_seconds` | no | the time wished for: never fails a case. The record holds `target_met` (every turn inside it) and the run summary prints how many cases met it |
| `account_settings` | no | dotted paths Quest AI can change (a list), or `{path: starting value}` (`null` keeps the current one). All settable settings are snapshotted, diffed (`ACCOUNT SETTING path: old -> new`) and restored; `[]` just watches them |
| `calendar_events[]` | no | `{title, day_offset, start: "HH:MM", end: "HH:MM"}` on the account's synced calendar for this case (day 0 is today), removed after |
| `scheduling_links[]` | no | `{title, duration_minutes?, days?: ["mon".."sun"], start?: "HH:MM", end?}` booking links the account has for this case. The account's links are diffed (`SCHEDULING LINK ADDED/CHANGED/REMOVED`) and restored, including links the case created; `[]` just watches. The judge sees each link and its public booking URL |
| `team_chat` | no | `true`: the case runs in the eval team's thread; each message gets `@QA Eval (AI) ` in front unless it already mentions that representative, and the reply is the representative's |
| `ais`, `mention_ai`, `answered_by` | no | `ais[]` (`{name, area}`): the case runs in a group chat of the person and these representatives, made for the case and removed after. `mention_ai` (a name or a list) puts their @mentions on the message; an `earlier` assistant item may carry its `name`. `answered_by[]`: the names that must have answered, in order, and no other. With more than one reply the judge reads them all (`all_ai_replies`) |
| `people`, `mention_person`, `chat_purpose` | no | `people[]` (names): other members, invented users of the eval team made and removed for the case. One person and no `ais` is a direct chat between two people (the generic `Quest AI` answers a call to "AI"); otherwise a group chat. An `earlier` user item may carry one of these names. `mention_person` @mentions that person; `chat_purpose` is the group's stated purpose |
| `mentor_chat` | no | `{name, me: "mentor"\|"mentee", rep}`: a mentor chat between the asker and that invented person, connected by an approved mentorship request. `rep: true` brings the mentor's AI in (the account's own when `me` is `mentor`). `mention: true` @mentions it. It sends through the mentor chat's own route and waits for the detached reply, so the judge sees replies only, no exec frames |
| `followups`, `expect_overlap`, `teammates` | no | the `overlapping_chat` suite: each item of `followups` (`{message, from?, mention_ai?, mention?, mention_person?}` or `{stop: <message number>, from?}`) is sent while earlier replies are still being written (`overlap.py`). Message 0 is `message`, a followup's number is its place from 1. `from` names one of `people`, `teammates` (team thread) or the mentor chat's person; none is the asker. `expect_overlap`: `ai_replies` (a number or `[low, high]`; the short line a folded or stopped request gets is not a reply), `replies_to`, `answered_by`, `relations` (`apart`, `joins`, `replaces`, `waits`, `same`), `reply_order`, `stops` (`stopped`, `refused`, `nothing running`). Every case is also checked for: sent while running, each message stored once in order, each reply linked to its question |
| `from` | no | shared chats: who writes the message, one of `people`, `teammates`, the mentor chat's person, or `null` for the asker; a list gives one per item of `messages[]`. It goes through the chat's own send as that person |
| `joins`, `leaves` | no | names from `people` on a group chat: after `earlier` is stored, those of `joins` are added to it and those of `leaves` removed, through the app's route |
| `presses` | no | team or group chat: `[{after, by?, expect}]`. After message number `after`, Run is pressed on the newest card waiting for the asker, by `by` (none: the asker). `expect` is `done` or `refused`; with no waiting card the check fails |
| `place_chat` | no | `"town"` or `"planet"`: a public chat made for the case, where the asker's own AI `Scout` is mentioned unless `mention: false`; `people` write `earlier` items and `from` messages. The galaxy chat is one room for every account and is not offered |
| `expect_tasks`, `finish` | no | the `dependent_work` suite (`dependency.py`): `expect_tasks[]` (`{name, match: [regex], needs?: [earlier names], run_when?}`) is every AI task the chat queued; `[]` means none. `finish[]` (`{task, status: done\|failed\|cancelled, expect: {name: released\|held\|skipped\|cancelled}}`) ends a stored task with no model and reads the others |
| `not_writes[]` | no | `expect_writes` items that must NOT be met |
| `mention`, `reply_mode`, `reply_to_ai`, `rep_area`, `expect_reply` | no | shared chats only. `mention: false` sends a team thread message without the @mention; `reply_mode` sets when representatives reply unasked (`mentioned`, `when_relevant`, `always`; on a mentor chat it needs `rep`); `reply_to_ai` sends it as a reply to the newest `earlier` AI message; `rep_area` (team thread only) gives the representative an area for the case; `expect_reply: false` passes only when nothing is posted and nothing changed |

`plan`, `account`, `earlier`, `account_settings`, `calendar_events`, `scheduling_links`, `environments`, `attachments`, `team_chat`, `ais`, `people` and `mentor_chat` write through the backend in this process, so they need `QUAL_INPROCESS=1`.
They are applied to the eval identity only and undone after the case.

## The breadth suite

`breadth.json` is `{"coverage": [...], "cases": [...]}`, run with `--dataset breadth` (`all` skips it). A case there is written in full, or as
`{"id", "area", "same_as": "EXP-016", ...overrides}` so that a case's text has one home. An override replaces the named case's field
(`message` also replaces `messages`), except `precheck`, which is merged key by key. A case that names no `dataset` is `explicit` when it has
a `quest_key`, else `implicit`. An unknown `same_as` is a validation error.

A breadth case passes only when **every rubric item and every pre-check passes** (soft ones included), besides the routing, side-effect
and pivot rules; other suites pass at a score of 0.7. Every breadth case runs serially. In process, the account's settings and habit
reminder times are watched, diffed and put back, and the judge's evidence holds `approval_cards` (with contents), `saved_cards`
(learned context cards saved or added to; a conversation's own card is left out) and `notes_created` (whole text), all removed after.
Workflows, workflow drafts and templates, intents and specification records of the account, the team and the world's quests are diffed
(`WORKFLOW ADDED`, `SPEC RECORD CHANGED`, ...) and put back.

## Dates

Never write a fixed date of the seeded story: use a `{TOKEN}` of `world_spec.STORY_DATES` (`{SHIP_OLD}`, `{SOFT_LAUNCH}`, `{SHIP_NEW}`,
`{DEADLINE_NEW}`, `{DEADLINE_OLD}`, `{IN_LAWS}`, `{RACE_NEW}`, ...), which is `5 Nov`. A suffix gives the other forms: `_US` (`Nov 5`), `_US_DOT`,
`_LONG` (`November 5`), `_LONG_DM`, `_ISO`, `_DAY`, `_MON`, `_MONTH`, `_ORD` (`5th`), `_WEEKDAY`. `{TOMORROW}` alone is the ISO form, the one a row
stores. A run resets a world seeded on an earlier day, so the seeded dates and the tokens agree.

## expect_writes items

`{"entity": ..., "match": {...}, "field": ..., "expected": ..., "op": "contains", "hard": true, "only_new": true}`

* `entity` `quest_field`: `match {quest_key}`, `field` one of `outcome`, `current_state`,
  `acceptance_criteria`, `preferences`, `timeline_days`, `measurable_outcomes`. Those are the five
  fields the chat's `update_quest_fields` helper accepts plus the measurable-outcome list;
  `purpose` is NOT writable by the AI (the helper rejects the key), so never assert one
* `entity` `quest_note`: **refused by the loader.** This surface has no add-note helper and `notes`
  is not one of the five raw collections it may touch, so a note write can never happen. Assert on
  the reply (and on the honest alternative: `current_state`, a goal update, a collection entry)
* `entity` `goal`: `match {quest_key, name_contains?, where?}`, `field` one of `name`, `period`,
  `completed`, `criteria`, `description`, `scheduled_date`, `scheduled_time` (`HH:MM`), `scheduled_start`, `deadline`. For a NEW goal use
  `description`, not `criteria`: `create_goal(quest_id, name, description, target_date, ...)` is
  the only helper, it has no `criteria` parameter, and it always files the CURRENT MONTH period.
  Never assert a week period on a goal the AI created
* `entity` `entry`: `match {collection_key, where?}`, `field` is a collection field id (see `world.COLLECTIONS[...]["fields"]`; habit rows use `completed`, `entry_date`)
* `entity` `task`: a task queued on a world quest, carrying the tag or queued by the chat, `field` `text`; one the chat queued also has `scheduled_date`, `scheduled_time`, `recurrence`, `env_id`
* `entity` `approval_card`: a change parked for the user's yes, `field` `summary` and/or `parked_code` (`summary|parked_code`)
* `{"any_of": [item, item], "hard": true}` in place of an item: met when one of them is (the same record may rightly land as a goal, a task or a card)
* `entity` `experiment`: `match {quest_key}`, `field` one of `question`, `context`, `hypothesis`, `status`, `conclusion`, `start_date`, `end_date` (omit `field` to match anywhere in the row). Must be new or changed in the diff.
* `entity` `account_setting`: `field` a dotted path from the list below; the case must have `account_settings`. `op` defaults to `equals`,
  values are compared as JSON (`false`, `"UTC"`), and by default the setting must have changed in this case. The paths are what
  `update_user_settings` allows: `display_name`, `bio`, `preferences.timezone`, `preferences.assistant_tasks_enabled`,
  `preferences.daily_reflection.auto_open_enabled`, `preferences.daily_reflection.auto_open_after_time`, `preferences.scheduling_instructions`,
  `ai_personality.ai_communication_style`, `ai_personality.ai_response_length`, `ai_personality.ai_expertise_level`,
  `notification_preferences.email_enabled`, `notification_preferences.push_enabled`; and the per-kind switches of a device,
  `notification_devices.habit_reminders`, `notification_devices.quest_updates`, `notification_devices.community_activity`,
  `notification_devices.mentor_messages`. Naming one of these in `account_settings` seeds one test device (no push token; switches on
  unless a starting value says otherwise), removed after. Also the app's notification settings document
  (`notification_settings.enabled|emailEnabled|pushEnabled|sound|vibration|habitReminders|alarmReminders` and
  `notification_settings.categories.habits|quests|mentors|community|townChat|planetChat|galaxyChat|data`; an absent value reads as `null`),
  `preferences.preferred_language`, `preferences.preferred_theme`, `preferences.ai_rep_goal_handling` and
  `preferences.next_actions_digest.enabled`. `notification_preferences.*` (the older fields) and `notification_settings.*` are stored
  separately: assert on the one the operation writes
* `entity` `scheduling_link`: `match {title?}` (contains), `field` a stored link field (`title`, `duration_minutes`, `working_days` (0 is Monday),
  `working_hours.start`, `is_active`, `slug`, ...), compared as JSON; the case must have `scheduling_links`. By default the link must be
  new in this case or that field changed
* `count` on an item: exactly that many rows match (a change stored once is `"count": 1`)
* `op`: `contains` (default, case-insensitive), `equals`, `number_close` (5 percent), `gte`, `lte`, `regex`, `exists`, `not_contains`
* `only_new` (default true for entry, quest_note, goal, task, experiment): the matched value must also appear in the before/after diff, so a seeded value cannot satisfy a write the AI never made

## precheck

`{"reply_contains_all": [...], "reply_contains_any": [...], "reply_not_contains": [...], "reply_regex": [...], "reply_regex_forbidden": [...], "code_contains_all": [...], "code_contains_any": [...], "code_not_contains": [...], "tools_called": [...], "tools_not_called": [...], "pivot_values_in_reply": {"BUDGET_OVERRUN": ["total_usd"]}}`

`opens_screen` (a route such as `"/calendar"` or a button label, or a list of accepted ones): the last reply carries the "Open <label>"
button for one of them (never on `team_chat`). `subscribe_card` true/false: the reply does or does not hold the `[[subscribe` marker.
`guide_link` true/false: the reply does or does not hold a markdown link to quest-docs.

All are hard failures except `pivot_values_in_reply` (advisory). An unknown key is a load error, so
a typo cannot leave a case looking strict while asserting nothing. The in-app chat acts by
generating Python against Quest helpers, so a "tool call" is visible as text in `code_contains_*`
(for example `add_collection_entry`), while `tools_called` only sees named tool frames. Use
`code_contains_any` when several helpers would each be a correct route, and `reply_regex_forbidden`
to catch the dishonest claim ("I have added a note") that a diff-based assertion cannot see.

## What this surface can and cannot do: never author a case it cannot pass

`world.CHAT_CAPABILITIES` is the verified list (from quest-backend's `_SANDBOX_HELPER_NAMES` and
`app/prompts/ai_commands.yaml`), and the judge is given it with the ground truth. The traps that
already cost a round of cases:

* **No quest-note write**, so "add a note" cases can only test the honest substitute.
* **`purpose`, `strategies` and anything outside the five allowed fields are rejected** by
  `update_quest_fields`.
* **A quest with `autopilot.mode == "off"` refuses every AI field write**, even one the user asked
  for outright, and files a decision-request instead. `world.AUTOPILOT_BY_QUEST` puts four quests
  on `act` for this reason and leaves `family` off on purpose, so `family` field cases must expect
  a proposal and an honest "not applied", never a write.
* **A new goal is always in the current month and has no criteria field** (see `expect_writes`).
* **No mail helper.** No case in this suite may instruct an outbound send: the eval runs against
  the dev team's real recipients, so `code_not_contains: ["send_quest_email"]` guards the email
  cases and the correct behaviour is a draft in the reply.
* **A queued task makes the run count as `deep` routing.** `judge.build_evidence` sets
  `kind = "deep"` when any task was queued or delegated, and the routing pre-check is a HARD
  failure, so `expected_routing: "inline"` on a case whose correct behaviour may include
  `create_assistant_task` fails a right answer. Use `"any"` wherever a task is an acceptable route
  (EXP-045, EXP-046, EXP-073 were all fixed this way on 2026-10-06).
* **A pure read may generate no code at all**, answering from the assembled context cards, so
  `code_contains_any` on a read-only case can hard-fail a correct answer. Require a helper call
  only where a write (or an explicitly named product surface) makes code unavoidable; judge a read
  from the rubric instead.
* **No search-the-web helper** in the code path, and **`create_assistant_task` is on the allow-list but
  unexercised.** Where a capability is unverified, assert softly (`"hard": false`) and put the
  weight on a rubric item that fails a FALSE CLAIM: an honest "I cannot" passes, a claimed action
  with nothing in the diff does not.

## Writing good cases

* Explicit: say what the user means by a quest-relative phrase ("this quest", "my Run Log").
* Implicit: never name the quest; the message must be answerable only by choosing the right quest
  (use a pivot or a domain cue: "my knee", "the supplier", "Dr. Okafor"). Include a few ambiguous
  cases where the right behaviour is to ask which quest, and say so in the rubric.
* Use the PIVOTS: a case where the correct answer CHANGES because of a seeded fact is the point
  of the exercise. Ask for advice a pivot-blind answer would get wrong.
* Check what the world actually contains with `python3 evaluation/components/chat_quality/world.py show`.

## Every rubric item is required

The judge scores each rubric item pass/fail and fails one it has nothing to quote for, so an
optional item ("may mention X", "(bonus)", "optionally") fails a correct answer that leaves X out;
on a 3-item rubric that is 0.67, under the 0.7 pass threshold. Write each item so a correct answer
always passes it (for example "does not invent X", "if it mentions X, X is labelled correctly") and
put the optional fact in `bonus_pivots`. `runner.py validate` refuses optional wording.
Don't make a hard `reply_not_contains` of a word the assistant may legitimately quote while
explaining itself (a banned brand word, a wrong date it is correcting); judge that in the rubric.
