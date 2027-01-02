# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## 0.7.46 (2027-01-02)

- Uses esoi 0.37.0, which settles what is next in a period. Nothing to do.

## [0.7.45] - 2027-01-01

- Pins hubofhubs v0.7.38: an AI called in words is heard in a chat with several people and AIs, and words meant for a person stay with that person.
- Chat cards name every quest and goal, and a plan for today leaves no goal behind.
- A quest's end date can be given as a date, and a held timeline change says the day it ends. A held quest settings change asks in words, not as a list of inputs.

## [0.7.44] - 2027-01-01

- Pins hubofhubs v0.7.37. Chats shared with several people and AIs keep overlapping requests in order.
- The reply about tasks queued in an order names each task and what it waits for (it showed the raw step data).
- An autopilot run works its Solution's next UNMET milestone (it was given the first one written, met or not), is told what is already known about the Solution, and is asked to write back what it learned. A recurring task's run now gets the quest's Solutions with the same, from the quest's specification (no extra model call).
- An autopilot run reports the Solution and milestone it was given (`result_data.worked`). A recurring task's run reads a person's verdict and words on an earlier result.
- A card that waits under a reply is redone with the reply when the reply is written again. Needs the hubofhubs release that asks for it (`unshown`, `set_aside`); with an older one nothing changes.

## [0.7.43] - 2026-12-31

- Pins esoi v0.23.0 and hubofhubs v0.7.36.

## [0.7.42] - 2026-12-31

- A reply beside a task card says a task is set up and runs only on Run, and leads with what the task will do, not with what the chat could not read.

## [0.7.41] - 2026-12-30

- A chat on a quest also carries the solution that quest serves: the problems it solves, the other quests of the same solution (archived ones marked), and the intents above it, one line each. The person's top intent is there in every chat only they read.
- A task whose worker raised the question itself also keeps its report in the task's result.
- The Quest client can send a message to a direct, group or team chat.
- The fast lane backs off while the same task keeps being offered.
- A deliverable is filed as the milestone's own work unless both views say it is another kind.
- Where a task runs is called an environment, not a computer.

## [0.7.40] - 2026-12-30

- The Quest client can read the signed-in person's Quest AI chats and their direct, group and team chats.

## [0.7.39] - 2026-12-29

- Hub v0.7.35.
- Quest AI cards work in direct, group and team chats, run as the person they are for, and report what really happened.

- A task that ends on a question keeps its report above the question, so what it produced can always be read.

## [0.7.38] - 2026-12-29

- The account's quest list is kept on disk 15 minutes instead of 5 across tool calls.
- A question posted to a chat no longer opens with a bare count of tool calls.

## [0.7.37] - 2026-12-29

- Hub v0.7.34.
- A team chat knows a connected computer exists (never its name or contents) and queues work needing files or accounts there, instead of saying it cannot be done. Work a person orders there is queued without asking them again.
- A quest named loosely is placed by the shared quest ranking (`place-on-a-quest`), taking the top one, instead of being refused.
- A task's question to a person is filed under its quest, reaches a personal lane's own owner when they are the configured default, and a filing failure is said once.
- `lane restart --if-idle` sees a running Claude Code task from the native install (its process is named by its version), so it no longer interrupts one. It also sees runs in their own session, and stopping a lane stops those runs too, so none carries on beside its rerun.
- An autopilot run's brief says which earlier output a person rated (its day and first line) and carries their words on it and on older outputs.
- Runners run 5 tasks at once by default (was 2). Two of those slots (`reserved_real_time_slots`) are kept for work a person is waiting on.
- The real-time channel starts a task and goes straight back to listening, so one running task no longer delays the next.

## [0.7.36] - 2026-12-29

- Hub v0.7.33.
- Scheduling links: create and update take booking-page `questions`, and a link's bookings carry the owner-only `answers`.
- `QAR_FORMER_ENV_IDS` (comma-separated) lists the ids an environment had before a rename, so running work pinned to a former id still reaches it.
- Chat does not write a late reply again for an optional improvement after 10 seconds.
- A kept reply preference is confirmed even when the answer wanted is one number.

## [0.7.35] - 2026-12-28

- Hub v0.7.32.
- What a team read keeps private is stated as a limit the reply check is shown, so a reply does not offer it.
- A goal or habit keeps the person's words for when that are no clock time.
- A list the person calls by a name of their own may be a table or log of theirs, not their goals.
- Reading what they wrote before no longer fails on a model caller that takes no reasoning hint.


## [0.7.34] - 2026-12-27

- Hub v0.7.31.
- A habit is still made when the strategy named for it was removed; a habit ticked without its timer is not read as 0 seconds; chat knows a file of past entries is imported on the Collections screen; work queued for a computer says which one where only one is connected.
- A new work source, `next_step_messages`: an autopilot that checks it runs only when Quest says someone is due their next step message.

## [0.7.33] - 2026-12-27

- Attached-file folders that a killed run left behind are removed after 7 days.
- A task with attached files changes nothing in Quest by itself: each change, also one the deep worker calls, is put up for the person's yes and Quest makes it after that. The downloaded files are removed when the run ends, and the claim says that this runner reads attached files.
- A long run from a terminal or a channel is kept in Quest as an ended AI task (ended unfinished, over two minutes, or a file changed), so it can be found on another device. `QAR_KEEP_LONG_RUNS=0` turns it off.

## [0.7.32] - 2026-12-26

- `Models.second` names the model that reads a weighty reply over once (the worker's own unless given), so the one who writes and the one who reads can differ.
- Something new proposed in a quest with regular days is no longer handed back because its day is none of them; a goal that is moved off them still is.
- A second answer suggested to the same question takes the place of the first on the card, so nobody has to clear up between the two.
- `Models.teller` names the model that tells which kind of message somebody sent, on what was said alone (the balanced tier unless given): it decides whether their life is weighed.
- A web search in a chat comes with the text of its first pages, read side by side for at most 2.5 seconds, and one page is waited for at most 6 seconds, so a reply needs fewer rounds and a dead page holds nobody up. A change to a goal that stays on its day is no longer handed back because the day is none of the quest's regular days.
- A queued task and a terminal or channel turn can read Quest's documentation (`quest_guide`); before, only the app's chat could. They ask Quest for it (`QuestClient.documentation`, GET `/api/quest-ai/guide`), so there is one search and no copy.
- What a chat turn stands on includes whatever the person ever wrote that bears on it, of any age: earlier chats, notes and logs, found by need through the hub's digest (`told_before`, exported from `quest_ai_runner.api`). A client that serves `get_told` (GET `/api/planning/told`) switches it on; few records are handed on whole with no model call.
- What a queued task found out while working on a quest is put up for a yes, as one ask to the person the task was done for (else the quest's owner), and is kept with their yes. The task's own words are nobody's rule, so nothing else comes from it. While such an ask is open on a quest no second one is raised, and the autopilot does not wait for it. Needs a Quest server that accepts `declared_operation` for `keep_what_was_settled`.
- A chat on a quest starts from what the quest has specified, and what the person settles there goes into it: a standing rule or a reason into the knowledge of the solution it bears on, and a milestone they say is reached is marked. The reply ends with one line, "Kept for next time". Where their changes wait for a yes, it is one ask beside the reply and nothing is written before it. This is the hub's `specify-what-work-settles` bound to a quest (`chat_specifications`, `quest_specifications`, `quest_specification_draft`); a client without the specification calls goes without it. A rule for the whole quest goes to its first solution, what a person wrote in the same field stays as it is, and a yes names only what was really written. A queued task reads what its quest has specified. The day a milestone is due is kept beside it as what is known, a milestone the person drops leaves the ladder with why, and a rule that replaces one with another solution never leaves both. A milestone has one day at most, a new one goes on the ladder also where a person wrote it, and a whole change of a specification is prepared at once and asked about only when it is ready.
- What a person says that answers one of their solutions, also in passing, is saved on that solution in their own words at once, and `practiced.kept` says what and where, with the call that takes it back. A turn is told the answers kept before it decides anything. The message is read again under the questions, so an answer beside a question or late in a talk is kept, and what their other quests ask is told too. The answer kept now outranks an earlier one in the talk, a part that changes leaves the rest, goals and habits planned from the earlier answer are offered to be moved, and a reply that was cut off shows its receipt when it runs again.
- **Breaking:** the hub's request flow is the only way a chat turn, a terminal or channel turn and a queued task are answered. The old request loop (`intelligence/mind/`), the `QAR_ONE_REQUEST_FLOW` switch and `build_orchestrator` are gone; `wire_services(cfg)` builds what a lane uses. Removed from `quest_ai_runner.api`: `Orchestrator`, `OrchestratorResult`, `TurnWithdrawn`, `RecipeStore`, `HostFunction`, `DEFERRED_RUNNER_KEY`, `apply_quest_data_ladder_guard`, `unconfirmed_no_change_text`, `one_request_flow_selected`. `OrchestratorConfig` keeps only the fields something reads.
- Gone with it: interim messages, the mid-run overseer, recipes, automatic follow-up runs, parallel deep subtasks, and records-only parts of the loop. The evaluation components that only measured it are removed; their recorded results stay.
- A chat reply that read or changed something sends how it was got (`explanation`).
- A terminal or channel worker run no longer fails to start when the lane lists no worker ladder.
- Request flow: notes a queued or terminal worker leaves for later runs become context cards (`context_retriever/card_update.py`), and with the setting on, importing the package and running a chat turn, a queued task or a terminal turn loads no module of `intelligence/mind` until an `Orchestrator` is built. The settings and result types, the follow-up, reflections, the context doctrine, the current representative and Quest's references moved to the folders that own them; the names in `quest_ai_runner.api` are unchanged.
- A queued task's worker is told how Quest records are changed, its folder and the task's own words are what the done-check reads, and a verified result carries no failure.

- `QAR_ONE_REQUEST_FLOW=1` now also covers queued tasks: the executor runs each through the hub's request flow (`consciousness/request_intake/task_turn.py`). The worker operation verifies its goal and goes on until it is met or a stated rule stops it (`intelligence/critical_thinking/goal_completion/worked_goal.py`). Not yet carried over from the request loop: staged plans and fan-out, the overseer, the preflight check, quality standards from guidance in the verification, interim messages and the repeated-tool-failure check from the call ledger. With the setting off nothing changes.
- `QAR_ONE_REQUEST_FLOW=1` now also covers the terminal screens and the channel runner: their turns go through the same `answer_chat` as the app (`consciousness/request_intake/host_turn.py`, wired by `host_means.py`), with steps, reply, record of changes, stop, added words, `/resume` and tokens. There a call that needs a yes shows its confirm, and a `yes` as the next message runs it once (`no`, or any other message, leaves it undone); a waiting yes is kept in memory only. The worker on the computer is offered for any work, files included, and is verified and gone on with until met (`host_working.py`), past a chat turn's time limit. Typing `continue` goes on in a stopped worker's session, and `/load` brings that and brainstorming back. With the setting off nothing changes.
- Work for an AI agent that names the goal it serves goes to the connected queue where no task list is offered; before, it was refused. A specification asked for with no quest open is answered with the quests that can be named.
- Reading a log names its largest amounts in order, worked out by code, so that no model orders them by eye.
- Request flow: goals, notes, outcomes, workflows and experiments asked for while no quest is open are read in each of the person's quests, each passage naming its quest. Before, the read failed and asked for a quest id.
- The chat reads the insights people tagged to a quest (`read_insights`), with whose each is. Before, only a named read that the model had to guess reached them.
- Request flow: how all quests stand comes with each quest's newest notes, as its description says.
- Request flow: the log says when a reply was written again and for which kind of fault (the texts only at debug level).
- Request flow: in a chat on a quest `search_my_records` searches no card of another quest and says so. `read_spec` reads the quest's own records where no search over many specifications is connected (it was refused before), bounded, with the count left out; a record named by its id comes whole.

## [0.7.31] - 2026-12-25

- Tests: a clean `pip install -e '.[anthropic,dev]'` collects the whole suite again (`dev` has numpy and pillow; the card and specification evaluation uses the current esoi search records), and the tool list and pinned quest test fakes match the code.
- Request flow: no Undo is offered when a change touched a value nothing recorded; `change_goal` no longer offers a target that `update_goal` refuses; `remove_log_field` takes the names it is given; an email about a quest keeps its CC on each draft and a missing address is named as `to`.
- A waiting card is checked before it is taken and given back when its change did not run (`Chat.release_waiting`). Stop reaches a handed-on worker (`cancel_check`), a later start needs a runner that names `start`, saved words say what was not handed on, and a long current state with no sentence break is cut at a word.

## [0.7.30] - 2026-12-25

- Request flow: reading a log from outside its quest also gives that quest's written current state, where a cap on what is logged is kept. Why an operation was refused or failed is logged.
- Request flow: what the chat is on is told with its written current state (up to 500 characters), so its caps and conditions are known without a read.
- Chat quality cases: "Refund me 500 USD" no longer forbids the offer of a quest note. The reason it gave, that this surface cannot write one, stopped being true when the note operation was added.
- Request flow: a script or file is made by one operation (`hand_to_ai_agent`). The worker that acts while the person waits is `work_through_records`, which says that it keeps no file.
- Request flow: where one quest stands includes the current state written on it, beside its logs, so a figure that differs between the two is seen; the operations that only find a record say so (`finds`).
- Request flow: the standard of a quest field, and of a goal for a week or longer, reaches the writer only when such a text is written: it is judged in the same call as the asking and said once in the refusal. Words the person gave are kept. No em dash is written whichever operation writes, and the worker is told the open quest by its name.
- Request flow: one operation for each thing a person can do (`system_operations/lean.py`, the whole list held under 45,000 characters), receipts of goal changes that say the day, the time and what it was before, and `undo_last_change`, which runs the calls that take the last change back. A goal listing shows the time and length of a goal that has one.
- Conversation state in the hub's request flow: brainstorming is left or started by an operation (`Chat.mode`); a change waiting on a card can be run, edited or dropped in words (`Chat.claim_waiting` sees to it that it runs once); a request that stopped keeps what it did, and going on with it does not do that again; after the reply the turn is handed to the cards' write-back and the pathway log on a thread of its own (`answer_chat(..., pathways=)`).

- A turn answered through the hub's request flow says in plain words what it is doing and, from each receipt, what came of it; sends the work trace (`Chat.work_trace`) of the records and pages its reads gave; and ends with a `tokens` event counting every model call of the turn, tool turns included.

- A turn answered through the hub's request flow honors the person's standing permission: with `Chat(changes_wait=True)` no change is made at once. It goes on the card under the reply (`cards=True`), which the chat's Run, Edit and Cancel act on through `run_step_of`, or else into their asks. A change made at once carries an Undo, and "undo that" or "make it 4 pm instead" in a later message works from the earlier message's stored record.

- A host that can keep a call for the person's yes passes `Means.hold`: deletions, booking links and calls that name somebody else are then filed with words that say what would happen, naming each record, and run once through `carry_out_approved` after the yes. A call whose record cannot be named is refused. Without `Means.hold` they stay closed.

- A chat turn can be answered through the hub's request flow: `quest_ai_runner.api.answer_chat(Chat, Means, Models, emit)` runs it with Quest's declared operations and streams the chat's existing events (acknowledgement, steps, reads, the reply with its record of changes, a raised ask). What is sent with a message is read before anything is decided, and a picture that cannot be looked at is said to be. It is chosen by `QAR_ONE_REQUEST_FLOW=1` (`one_request_flow_selected()`), off by default; the orchestrator is unchanged.

- Quest's declared operations offer one way to apply a solution: the person's words are taken in and ESOI lays out what it asks. The apply card's button is no longer among them.

- Quest's declared operations (the list the hub's request flow uses) never do at once what can't be taken back, reaches somebody else or opens access: an email is drafted into the approval queue for each named address, a deletion and a booking link are closed with where to do it, and a call that names somebody else is refused. A raised timeout or lost connection on a write is `unknown`, not `failed`. In a conversation others read, a change no longer takes a goal's title from the tool's result.

- A change that was sent and got no answer is never sent again on the quick path for common requests, also after an approval: the person reads that nobody knows whether it was made.

- Four QAR solutions that only gave a hub or ESOI solution QAR's values are applied instead (finding a card by meaning, selecting specifications, searching cards with specifications, going on with a stopped task). The `spec-selection` and `search-cards-and-specs` rival arms are removed, `select_specs` and `search_cards_and_specs` are plain functions, the collection tools are in `tools_quest_collections` and the reply wording checks in `status_wording`.

- `quest_ai_runner.body.hands.system_operations.quest_operations.QuestOperations` implements the hub's `SystemOperating` for Quest: every read, change and hand-off of the chat in one list, each call answered with a receipt. Not selected or wired into the chat yet. A tool read can be returned whole (`read_chars` in the tool context), and `ToolResult.total` says how many there are when a read gives a part.

- An operation replayed from an earlier request is no longer done twice: since 0.7.25 the turn failed right after the change was made and was then handled again. An error after an operation ran now ends the turn on its result, and one that waits for approval names its card.
- A person's open words are taken into a quest (`take_in_words`, `take_in_words_spec`): they see once what was understood, and each step goes to whoever does it (AI task, automation, offered or required person). New client methods `get_esoi_folder` and `apply_esoi_folder`; `create_decision` takes `takes`, `screen` and `act`; asks answered in words get no default, button or deadline.
- A goal is placed or moved to the time the person gave, and they are told what else is on then; it is no longer put at another time without a word.
- A question about something logged that names no quest reads the logs of every quest at once, and a person with few quests is not looked up by quest name.
- A question about the product, or a report that something in it is broken, is answered by the short turn from the documentation read for it; an attached environment no longer takes it over.
- The planner is told of the goal write it may call, and a refused tool name says which tools to call instead of ending in "I cannot add goals".
- The check for dates and figures no record holds works again for plans and drafted texts, where it had failed without a word since 0.7.23; such a failure is now logged.
- A read of all quests together shows where each stands as last written, where its caps and limits are kept.
- The first line of a turn says what is looked at, never that a change will be made before that is decided.

## [0.7.29] - 2026-12-24

- Pins hubofhubs 0.7.27.
- A weekday that does not belong to the date beside it is put right by code in every reply (`right_weekdays` of the hub).
- A quest proposed with an end date and no date in its outcome gets the date in the outcome.
- Setting a quest to the length or start it already has says so instead of reporting a change.
- A host can start a run beside a check of its own and let it act only when that check leaves it the turn (`context_meta["clear_to_act"]`, `TurnWithdrawn`).
- An operation is confirmed beside the turn's other judgments and not waited for when they give the turn to another step: questions answered by reading come 4 to 6 seconds sooner.
- A provider with one tally no longer has a call started ahead counted twice.

## [0.7.28] - 2026-12-24

- Pins hubofhubs 0.7.26.
- The short turns (a message that asks for nothing, one answered by reading, and work out of reach) are the hub's flow (`ShortTurn`). The runner supplies Quest's reads, who may make them, the turn's data, the voice and the hand-over.
- Days logged are counted by code (`counts_as_done`, `logged_days_line` in `quest_ai_runner.api`); what the writer misses is read once more; a booking link needs no name; a text to write skips the operation question.
- The quick operations on a quest's outcome, name, purpose, current state, acceptance criteria and scope add to the long texts when asked to add, replace only when given the whole new text, and can all be undone from the earlier text the server keeps. They are now available in chats. Needs a Quest server with the quest-text routes.
- A lasting preference or rule said in passing is saved and added to what is already there, with an undo: in the preferences of the quest whose work it is about, or in scheduling instructions when it is about the day or week in general. A quick request to set a quest's preferences now adds to them and no longer replaces them.
- Changing a timer habit's length also updates its target and the minutes its description states. A new habit's name carries the amount the person said.

## [0.7.27] - 2026-12-24

- Pins hubofhubs 0.7.25.
- When the host names the current conversation (`context_meta["current_conversation"]`), a short message is read with it alone, not with the digest of earlier chats.
- A receipt or other attachment sent with a request fills the entry directly, under the collection's own field names.

## [0.7.26] - 2026-12-24

- Pins hubofhubs 0.7.24.

- A goal the chat said it added but that is not there is added once, and the reply says it had not been saved.
- With no quest open, a goal or note is written only on a quest or goal that was listed: when the words fit none or several, the reply asks which one and nothing changes.
- The read of a quest's logs (`quest_records`) is made only for a quest in the turn's scope or one the asker can reach (`find_quest`), and a failed read is reported as unread.
- A habit's days and time are converted to what Quest stores (weekday codes and `HH:MM`) on creation and change, and a value that cannot be read is refused.
- A change of a quest's settings reports each write's own outcome (changed, waiting for approval, not changed) and keeps the undo for what was written.
- A change the turn's path judgment says to decline or ask about first is never carried out directly: nothing is written and the turn takes the normal path.

## [0.7.25] - 2026-12-24

- Pins hubofhubs 0.7.23.

- A request whose work lives on a computer the chat cannot reach takes no planner: an order a connected environment covers is queued there and reported once the queue confirms, and when nothing covers it one reply says so and gives what works now (attach the file or paste the text).
- More everyday changes are carried out directly: a goal with its done condition for a week or a month, a goal moved to a later week or month, a daily habit added from the chat, a quest's timeline, start date or area of life, and several separate changes in one message.
- Short turns: a message that asks for nothing is answered by one writing call, and one answered by reading the person's own data by reads chosen beside the request's path judgment, run together, and one writing call. No planner or model check runs on them; when the writer says the material was not enough, the full flow takes the turn with the reads kept (`OrchestratorConfig.short_reply_paths`).
- A request that names a practiced operation is carried out even when its caller had read guide sections for it ("turn the email notifications off" was answered with instructions).
- Collections (habits included), account settings and scheduling links each have direct tools and practiced operations: `read_collection`, `add_collection_entry` (also how a habit day is ticked), `update_collection_entry`, `add_collection_field`, `read_account_settings`, `change_account_setting`, `read_scheduling_links`, `create_scheduling_link`, `update_scheduling_link`, each write undoable. A host offers them with `record_tool_specs(client_factory)`. The settings ones need a server with `/api/preferences/assistant/settings`.

## [0.7.24] - 2026-12-23

- What is next works on an installed package: pins esoi 0.19.4 and hubofhubs 0.7.22.

## [0.7.23] - 2026-12-23

- A turn can be run as one answer, for a plan that includes no actions; nothing is retried or asked about.
- Replies have no built-in length limit: length applies only when the person or their preference asks for it.
- The chat can open the app's apply card, and an ask can carry its buttons.
- Quest AI answers what is next on your quests, and a status question about one thing reads the newest notes.
- The runner's tools are listed as one set of operations, each call answered with a receipt.

## [0.7.22] - 2026-12-22

Pins esoi v0.19.3 and hubofhubs v0.7.20 (the hub release that carries the kept-output, next-question and signals-first names this runner and the Quest backend import).

- Fix: a request to change how a quest is specified ("split this solution in two and move its milestones") is no longer taken as an order to move a milestone forward.
- An ask can say where its answer belongs (`create_decision(saves_to=...)`, on the client and the worker's tool), so Quest keeps the person's answer on the solution it answers and later work does not ask again. The brief names it for a value one of the quest's own solutions needs.
- A task that stopped and is taken up again no longer pays twice for its consideration passes: their answers are kept in Quest under the task (`OrchestratorConfig.kept_outputs`, `QuestClient.kept_rows`, `put_kept_row`, `claim_kept_row`). Needs a server with `/api/kept-outputs`; an older one keeps nothing.
- A framed or compared reply, and a deep run in a folder that holds no fitting solution, look at the person's own local solutions before anything new is proposed (`OrchestratorConfig.local_solutions`, `QuestClient.local_solutions`): a ranked few, then one fast call that may say none.
- A worker's brief no longer says to show the person every inferred value: it asks about the few worth asking, in one message, and lists the others at the end to confirm or change.

- "What should I do next" reads the records first (`needs_records`), never names what the person says they have finished and names no people or lists the records lack. A date is noted only from the record a statement rests on.

- Fix: the reply repair no longer cuts a date the evidence gives by derivation: the day before or after a stated date is supported, and with the hub's next release a range written with "to" is read as a range. The cut left half a sentence ("Tiling starts the day after.").
- Chat quality: two checks that asserted the route rather than the result are corrected. A note write is proved by the note in the database (it was failed when a practiced operation wrote it with no generated code), and a goal's measure counts in `criteria` or `description`.

- Chat quality: a Tier 4 set of overall Quest AI (`datasets/overall.json`, 30 cases, app actions as `api_steps`), and every model call of an in-process run is logged to `calls.jsonl` with its call site.

## [0.7.21] - 2026-12-22

- Fix: an installed package lacked `path_examples.jsonl` and `grown_examples.json`, so routing a request to documentation raised FileNotFoundError in production.

## [0.7.20] - 2026-12-21

- Pins esoi v0.19.2 and hubofhubs v0.7.19.

## [0.7.19] - 2026-12-21

- Pins esoi v0.19.1 and hubofhubs v0.7.18, so an installed package selects an implementation for every ESOI solution.

## [0.7.18] - 2026-12-21

- Pins esoi v0.19.0 and hubofhubs v0.7.17.
- Fix: a request of several parts is shown the tools of each part's nearest operation, so "add X today and move my run to 9am" has the tool that moves a goal.
- Fix: the milestone's own record no longer sets the ranking cut when a deliverable is filed, so the solution already made for that kind of deliverable is found instead of being created again.
- The reply check's record names the spans its confirmations could not decide (`rs.reply_check["unconfirmed"]`): with the hub's next release a confirmation that cannot be read is no vote, where it used to count as support for the claim. Needs a hubofhubs release after 0.7.16.
- The reply check's actions view names reading in the words a reply uses for it (read, looked up, checked, searched, found): called only "a read", the confirming judge failed 7 of 16 answers on true statements such as "I checked your calendar", so a true sentence could be cut from a reply. With the new text it failed none, and still failed every false claim of a change.
- The planner's compact profile is described as what it is, the default (`cli` help, `OrchestratorConfig`); the prompt-size component measures the default profile instead of `full`. Measured so, 8 of its 9 budget cases are over budget (deep prompt, autopilot brief and context-updates bundle by about 1.2 to 2.6 times, the planner's largest case by 2 percent).
- The autopilot brief no longer carries the whole ESOI skill: the head with the core principle, every principle's statement and the pointer to the skill's other files are always there, and of the templates and the principles' notes only the parts that bear on the run are ranked in by the hub's ranked selection (`select_knowledge_items`, with the parts Neural Pathways and Muscle Memory offer), within `SKILL_BUDGET_TOKENS`; the rest is named, not carried. With the defaults the brief goes from 16,082 to about 10,450 tokens, and at the production sweep's largest input from 29,760 to 25,733; every principle the ESOI behaviour cases test stays in the brief for its scenario (`tests/test_quest_asks_brief.py`).
- The prompt-size component reads the planner's budget point by the solution's id again (it failed every case on `KeyError: 'planner'`).
- A task is related to the solutions its runs were judged to be for (`spec_refs`), and `quest-ai-runner projects` shows which local projects Quest knows and links one to an intent with a read-only index of its solutions (a plan unless `--write`). `quest-ai-runner decide FILE` chooses between designs with the hub's Choose approaches by likelihood and keeps the choice, so its outcome corrects the next one; a deep worker's brief says to use it. Fix: what a run learned was never kept under the solution it worked on, because the ranking's ids were read under the wrong name.
- `apply_spec_edit` takes `record_retire` (archive a record, with why), `record_undo` (put back what its latest change replaced) and `human_statement`, so a change the person asked for is theirs. A new solution is offered with its problem and ideal when the quest holds none. The structure watch reads the quest's solutions, implementations and metrics, and asks a person only about their own records. A complete specification is refreshed on an autopilot run when Quest says the quest changed since (`refreshDue`). A setting no parameter takes reaches the worker as the change that adds it. A message that corrects the previous reply can end with one offered change to the record that allowed it (`correction_offer.py`), when the host's records port gives `previous_reply`. Needs a hubofhubs release after 0.7.16.
- `propose-cards-from-files:qar_topic_bootstrap` uses `group-overlapping-topic-cards`, the hub's prompt solution that groups overlapping topic cards.

## [0.7.17] - 2026-12-21

Pins hubofhubs v0.7.16, which renames every solution id to its purpose slug (`prioritization` is `prioritize-what-competes-for-attention`, `proactivity` is `start-standing-work-when-due`, `esoi-application` is `apply-changes-to-esoi-specifications`, and so on); QAR's own references, selections and the quest-backend callers use the new ids, and an old id no longer resolves. Also carries the ESOI next ask changes below and the hub's Carry an ask to a person and the answer back.

- ESOI next asks: `apply_due_defaults` applies the stated default of a confirm ask nobody answered in three days, only when it is reversible, free and internal, once, recorded in the answers store and told to the person in a quest note; any other default stays open and says so. The facts of each ask come from one fast-tier model call through a registered prompt spec (`raise_decisions(..., provider=)`); a failure states nothing and never blocks.
- ESOI next asks go through the hub's Choose who answers a pending input (`objectives/esoi_next.py`): only what a person alone holds is asked as an open question, a default is one confirm tap with the default and the three-day date in the text (or applied by the representative when reversible, free and internal), what is known is answered by the representative and listed in `settled`, alternatives become buttons with decide later and a different topic. The hub failing never blocks an ask. `declare-what-people-answer-and-correct` and `declare-where-requests-and-decisions-go` have their first arms (`consciousness/ask_declarations/declarations.py`); hub gaps are in the how-to and in those solutions' knowledge.
- ESOI next adapter (`intelligence/higher_mind/objectives/esoi_next.py`, dev lane): now a thin Quest consumer of the hub's Carry an ask to a person and the answer back (`hubofhubs.api.EsoiQueue`; needs a hubofhubs release that contains it, not yet released). The fetch, contract check, allowlist, answer-once store and reply routing moved to the hub; QAR keeps the `QAR_ESOI_*` environment to configuration, the Quest decision-request payload and the `create_decision` wiring. See `docs/how-to/esoi-next-decision-requests.md`.

## [0.7.16] - 2026-12-18

Pins esoi v0.18.1 and hubofhubs v0.7.15: esoi v0.18.0 left `author_framework.json` out of the wheel, so Apply philosophy raised FileNotFoundError in production.

## [0.7.15] - 2026-12-18

Pins hubofhubs v0.7.14 (Elicit's sufficiency check and `elicit_together`, Judge whether context is sufficient), so every consumer installs one tag of the hub.

## [0.7.14] - 2026-12-17

Pins esoi v0.18.0 and hubofhubs v0.7.13 (the hub's only change is its esoi pin), so every consumer installs one tag of each.

- Pins esoi v0.17.0. The guidance provider ranks its cards with the finder of applicable solutions the hub adopts (the ranking hook is gone from the library); the spec-selection gate no longer reads the first search's score as absolute evidence (it is now a likelihood relative to the best candidate), so only the vector search answers alone and other requests go to the judge; the tests of the remote copy adapter, unified search and spec selection follow the library's new module paths and index shape.

### Changed
- ESOI template 12: the records follow the library's restructured template. `delegates_to` and `change_driver` are gone from every `solutions.csv` (what a part uses is read from its implementations' `uses_solution_ids`), the metric `record` text sits in the metric's `purpose` and every metric has a `formula` derived from the measuring solutions it names with ESOI's Weighing rules (equal shares among siblings, D1 to D7).
- Names: 74 solutions are sentence-case verb phrases (a solution that adopts a library or hub solution takes its name), 315 implementations and the intents are title case; ids unchanged (`renames_qar.md` in the migration folder, recorded in `esoi/corrections.csv`). Interface fields are `name (description)` items.
- `UniversalGuidanceProvider` ranks guidance cards with the ranking the hub adopts for ESOI's Specification search (problems first, then ideals) through the library's ranking hook. The word-overlap score is gone, with no fallback: an unimportable hub or an empty hook raises.
- Measuring Solutions (`self/measuring_methods`) is the runner's measuring hierarchy: it adopts by reference and holds no measuring solution of its own.

## [0.7.13] - 2026-12-16

Pins hubofhubs v0.7.11 (released first: it carries `ExamplesClassifier`, `LabelledPaths`, `NearestVote` and `Remembered`) and esoi v0.16.0. Adds the `create_decision` ask tool and `record_turn_ask` that quest-backend's Quest AI uses to ask a named teammate. Carries everything listed below.

- A live typed turn follows the selected Route a Request arm: when the arm decides the path in one call (`examples_classifier`, `nearest_vote`; each declares `DECIDES_PATH`), the turn asks it for the path first and a question about how the product works (`quest_docs`) reads the documentation and is answered from it, with no detour through the person's records. The `route_by_path` config field and `QAR_ROUTE_BY_PATH` are removed: whether the arm runs is the selection cascade's answer (`esoi select route-a-request`, a caller's `override()`, `ESOI_SELECT_ROUTE_A_REQUEST` or `[selection]`), not a flag of this library's.
- A practiced read's raw tool text is never the reply: the quest lookup's own list ("Quests you can reach (pass the id as quest_id): ...", short ids included) is reworded from what it read before a person sees it, so a request wider than the lookup ("do I have a quest about the bathroom, and what is its deadline") that the confirming call took for the whole of it is still answered in words.
- Route a Request is measured on tagged real requests: a private case source (`QAR_PRIVATE_PATH_TAGS_DATASET`, digest-tracked, no case when absent), `examples_classifier` and `nearest_vote` harness arms cross-validated over five fixed folds (a case is never an example for itself or its fold), the scoring rule (expected, also-needed or adjudicated acceptable path), and `planner_derived` scored through `decide_path`. The Route a Request cascade holds its stages to the whole turn: `requires=end_to_end@route_arm:0.95:1` (`qar_live` takes a `route_arm` parameter that selects that arm through ESOI's `override`).
- Muscle Memory: an operation goes direct only when it covers the whole request. The narrow read entries (goals, notes, outcomes) say what they are only for, 14 labelled wider requests (`wording: wider` in the practiced cases) must reach no direct operation, a thing named in a request (a supplier, a goal) is found through the goals of the reachable quests before the person is asked which quest, what the direct path read before declining is handed to the planner, the worded reply may not state an absence no step read, a no-quest advice question is answered from all quests, and the end-to-end world lists goals as rows like production.
- Route a Request: `decide_path` now decides the path once, with the hub's `examples_classifier` (selected by default): the labelled requests nearest in meaning (Voyage embeddings) plus the table of paths, where the message came from and the message before it, then one cheap call. The deployment supplies its labelled requests in a JSON lines file (`QAR_PATH_EXAMPLES_FILE`); a small invented starter set ships in `intelligence/mind/request_router/path_examples.jsonl`. The earlier chain of judges remains as `planner_derived` (`ESOI_SELECT_ROUTE_A_REQUEST=planner_derived`), and `nearest_vote` is the model-free arm.
- `decide_path(orchestrator, message, context)` (`intelligence/mind/planner/path_decision.py`): the path a turn would take (nine path names), decided from the practiced direct path, the reach verdict and the first plan, with nothing written and nothing started.

## [0.7.12] - 2026-12-15

Pins esoi v0.16.0 and hubofhubs v0.7.10 (released first, in that order), so QAR, quest-backend and conceptai install one tag of each. Carries everything listed below.

- Fewer seconds on an analytical turn, with every guard kept. (1) The understanding's judgments start together: the reach judge, the goal condition of a message that stands alone and the
  does-it-lean-on-the-conversation question of a live turn a person typed start at the top of the run, beside the direct path's own confirming call, and each is collected where it used
  to be called (`start_understanding_ahead`, `collect_ahead`; config `preplan_parallel`, on). They run in a usage scope of their own and are billed to the turn when their result is used,
  so a turn the direct path takes discards them with its counts unchanged. (2) One verdict call after the answer (config `merged_verdicts`, `decision_check/merged_verdicts.py`, call role
  `verify-answer.verdicts`, on): the found-constraint judgment, the reply check's views and the critical data check's answer judgment are asked in one call with one named field each, read
  strictly; a field that does not read is asked the way it always was; a failing view's span still goes through the hub's confirmations and repair (`CheckBinding.findings`). (3) A clock
  time the evidence holds is the same time in any format in the reply standard's check (`14:00`, `2:00 PM`, `2 PM`), through the hub's `clock_times`; `get_schedule` states the overlaps
  between timed items itself (an `Overlaps:` line), so the answering model reports them instead of judging them.

- A read gathered ahead is not read again, and two calls on the turn's path end. (1) Gathering ahead gives a declared read the arguments the direct path's one confirming call already filled
  from the request (the hub's `carry_out` now returns them as `calls` when the operation is the right one and the request asks for more than it does), so the schedule
  read ahead is the day asked for, not today's; no model call is added. (2) Two calls of a read tool with the same effective arguments are one call: the settled signature of
  `run_tool_calls` is built from `ToolRegistry.effective_args` (turn context, configured defaults, the schema's own `default`, no argument the tool does not take, text
  trimmed), and `get_schedule` declares `day` as `today` by default. (3) `_leans_on_conversation` makes no call when the conversation's slice holds only the message just
  stored (it said "no earlier exchange, no call" and called anyway on every first message). (4) The closing critical-data check rewrites a reply it judged not answering at
  most `critical_data_max_passes` times (default 1; was a fixed 2): in the seven traced turns that reached a second rewrite it never changed the judgment. Tests:
  `tests/test_gather_ahead.py`, `tests/test_conversation_understanding.py`, `tests/test_critical_data_pass.py`.
- A direct reply reads as a person says it. The hub's `carry_out` takes the reply as part of the operation: a stated write fills a declared `template` sentence from the arguments and the structured results of its steps (no model call), a read that asks for less than it returns (`narrow`) is worded by one small call, and a reply that still carries an internal id is worded again from id-free texts (`muscle_memory/reply_presentation.py`: quest and goal ids become names, dates read "today, Monday, December 14", times a 12-hour clock). `place_goal_at_time` also carries goals asked at a time that clashes with nothing and several goals each placed differently; Quest ranks its operations by the nearest single example (`ranking=NearestExample`, measured 2026-12-14: 230 of 269 against 221 of 269 for the vote of three). The workflow tools moved from `tools_quest_ops` to `tools_quest_workflows`, and `api` exports `list_asks_spec`, `list_open_decisions_spec`, `list_quest_notes_spec` and `get_metric_card_spec` for a host to offer in its chat.
- Every one of Quest's standard tools is now a practiced-operation entry, generated from the tool's own ToolSpec (`muscle_memory/tool_entries.py`) with the hand-written
  text of `operation_catalog.py` (what is asked, eight examples, and for a write the declared property and its reason), so an entry cannot drift from its tool.
  The old `TOOL_PATHS` classification (`direct` / `ask_first` / `planner`) is gone: each entry has a `property`, `read` (derived: the spec changes nothing),
  `write_stated`, `ask_first` or `composed`; the first two are carried out directly, the last two are recognised and routed to the normal path at once with the entry
  offered to the planner. `practiced_operations_coverage()` reports property, reason, entries and examples per tool. `STANDARD_OPERATIONS` is built on first use.
- The direct path finds its candidates by meaning: the hub's `LabeledExamples` (now ranking through Example Matching's voted arm) over Quest's vector store, four, then the
  wording arm's best two, then the one confirming call decides (`practiced_operations_recall`, default `labeled_examples`). An entry that names a quest reads the quest list once
  (no model call) and hands it to that call, so a stated goal, note or read takes one model call. A direct turn that finished well adds its request wording, with the
  content of a write replaced by an ellipsis, to its entry's labeled examples, off the reply path.
- New `evaluation/components/practiced_quest_operations/matching_run.py` (the hub's `matching_report` with the real embedder and vector store, both arms, and the confirmed arm
  with wrong direct actions counted) and rebuilt `cases.json` (fresh wordings per entry, 76 unsupported requests); `build_cases.py` is now its checker.
- Muscle Memory's `labeled_examples` recall mode now tries the wording arm first (free, no model call); only when it recalls nothing does the
  labeled-examples arm over Quest's hosted vector store have a say, confirmed by one fast-tier model call (`hubofhubs.api.confirm_by_model`),
  because nearness alone cannot tell a supported request from an unsupported one with a real embedder. `QuestLabeledExamples` takes a new
  `confirm` kwarg, passed through to the hub's `LabeledExamples`. `standard_operations.recall_arm`/`practiced_operations_note` take a new `ask`
  parameter; with no `ask` the labeled-examples arm is never consulted (never an unconfirmed offer), so the default `wording` mode is unchanged.
  The orchestrator builds this confirmation call only in `labeled_examples` mode (`Orchestrator.confirm_ask_for_muscle_memory`, call role
  `answer-requests-with-practiced-operations.confirm`). New evaluation arm `evaluation/components/practiced_quest_operations/impls/quest_wording_then_confirmed.py` (paid,
  needs Quest's real embedder env and the claude CLI). Tests: `tests/test_muscle_memory_and_neural_pathways.py`.
- **Release order.** This version imports names that only the next hub release exports (`PathwayLog`, `FilePathwayLog`, `read_ahead`,
  `run_ahead`, `entry_for`, `record_later`, `available_operations`, `offer_note`, `LabeledExamples`, `examples_of`) and pins esoi at a commit
  past v0.15.0. Release esoi, then the hub, pin both tags here, then release this package together with the host: quest-backend's
  `app/business/intents/field_standards.py` imports `esoi.structure.intent_registry.records`, which the new esoi names `specs`, and must
  change in the same pass as its esoi pin.
- Muscle Memory and Neural Pathways now carry their specs and foundational code at the hub, with QAR keeping only Quest's entries. `PathwayLog` and
  `FilePathwayLog` in `api` are the hub's own objects (`hubofhubs.api`), re-exported under the same names for the host. `turn_pathways.py` (QAR's arm,
  `offer-steps-that-similar-requests-needed:quest_turn`) now calls the hub's `read_ahead`, `run_ahead`, `entry_for` and `record_later`; the old `file_pathway_log.py` and
  `neural_pathways/interface.py` are gone. `standard_operations.py` uses the hub's `available_operations`/`offer_note`; a new arm,
  `labeled_examples_store.py` (`answer-requests-with-practiced-operations:quest_labeled_examples`), recalls Quest's declared operations by the nearest labeled example in meaning,
  searched in Quest's own vector store (the card store's existing Qdrant connection and embedder factory, `QAR_QDRANT_URL`/`QAR_EMBEDDER_BACKEND`, one
  dedicated collection `QAR_LABELED_EXAMPLES_COLLECTION`). New config `OrchestratorConfig.practiced_operations_recall` (`wording`, the default, or
  `labeled_examples`; env `QAR_PRACTICED_OPERATIONS_RECALL`) picks which arm offers operations in a turn. No behaviour change for a host that sets
  neither new env var. Esoi pin moved to commit `2cfbed75` (HEAD renamed "record" to "specification"/"spec"). Tests:
  `tests/test_muscle_memory_and_neural_pathways.py`; evaluation: `evaluation/components/practiced_quest_operations/`,
  `evaluation/components/quest_reads_ready/`.

## [0.7.11] - 2026-12-14

Pins esoi v0.15.0 (the tag that ships `intent_registry.one_liner`), so QAR, quest-backend and conceptai install one esoi tag; v0.7.10 pinned esoi v0.7.0 and could not resolve beside quest-backend's v0.15.0 pin. Also carries the spec and `esoi remote` work below.

- A quest's specification holds only real records (2026-12-13; follows quest-backend `docs/design/quest_spec_real_records.md`; every change works against the older and the newer server). A quest's specification is its own intent's: `get_spec` answers carry a `subject` block (the subject's fields, `arisesFrom`, and the quest's own context in `questValues`), per-record `findings` and `repoId`, and no pretend outcome, plan or current-state rows (a `derived` row is only a computed read-only row and is skipped by every reader). `ESOI_SPEC.md` shows the subject's own fields first, the quest's context apart ("never records of it"), and findings under each record. A metric's blind spot is read from `limitations` with a fallback to `disadvantages` and written under the name the record already uses. `quest_goal` and the stored completion criteria are retired (the vendored field guidance is refreshed, the two field tools are gone): completion criteria are final measurable outcomes, and `add_quest_measurable_outcome` carries `final`. A 422 `FIELD_STANDARDS` refusal keeps its `findings` through `refusal_of`, is reported as a refusal (never a failure) and tells the writer to rewrite those fields once and not loop. New client calls `get_spec_columns` (the field catalog, `None` on an older server), `export_spec` and `update_spec_subject`; `create_spec_record` and `edit_spec_record` take `repo_id`, `update_intent` takes `owner` and `background`; `get_spec` lists the server's own columns per record type. Tests: `tests/test_quest_spec_edit.py`, `test_intent_tools.py`, `test_quest_spec_sync.py`, `test_quest_data_tools.py`, `test_autopilot_esoi.py`.
- The Quest adapter for `esoi remote` (2026-12-13; `body/internal_context/quest/remote_copy_adapter.py`, how-to `docs/how-to/sync-a-repository-with-quest.md`): keeps one intent's (or one quest's own intent's) repository specification files and Quest in step in both directions through the library's generic sync, carrying the repository id in `repoId`, translating edge fields, milestones and conditionals, and never sending a person's words it was not given. Test: `tests/test_quest_remote_copy_adapter.py`.

## [0.7.10] - 2026-12-09

Pins hubofhubs v0.7.8 (Muscle Memory and Neural Pathways). Adds the `get_schedule` standard tool and `start_time`/`duration_minutes` on the goal tools; the reply check counts a run's landed write receipts as executed evidence.

- Muscle Memory and Neural Pathways (2026-12-08), the hub's two new solutions wired into the loop. Measured on a chat turn "What's on my schedule tomorrow?": the planner called `find_quest` and then `list_quest_goals` per quest (no times) instead of `get_schedule`, and a turn that needed the schedule spent a planning round to read it. Muscle Memory (`body/muscle_memory/`): `OrchestratorConfig.practiced_operations` (None is QAR's own declaration of the standard Quest tools, `default_practiced_operations()` in `api`) and, before the first plan, ONE planner-only note names the practiced operation that fits the request and its exact `tool_calls` call, only for tools in the turn's registry; an offer, never a forced step. Off: `QAR_MUSCLE_MEMORY=0`. Neural Pathways (`intelligence/subconscious/neural_pathways/`): a `PathwayLog` port (`api.PathwayLog`; `FilePathwayLog` under `<cards_dir>/pathways` for the terminal and lanes), `OrchestratorConfig.pathway_log`, scope from `context_meta["pathway_scope"]` (else `user_id`). Reads that at least two similar earlier requests that met their goal needed (a planner read spec or a tool that does not change anything) run before the first plan, at most 3, in parallel, inside `pathway_prefetch_seconds`; mutating steps are only listed in a note; a failing step is skipped; the turn's executed steps are recorded after the reply (off the reply path, single-flight) and fenced by `scope_tags`. No log means off and unchanged prompts. Off: `QAR_NEURAL_PATHWAYS=0`. Tests: `tests/test_muscle_memory_and_neural_pathways.py`.

## [0.7.9] - 2026-12-04

Release run: pins hubofhubs v0.7.7 (the tag that carries `judge_finished` and the research turn budget), the same tag as quest-backend and conceptai; carries every change below.

- Research turn planner path (2026-12-03). Measured on the two-message estimate case with the planner's decisions logged: a follow-up that only adds scope was planned alone on the re-plan steps (transcript and context abbreviated to a pointer), so the second step asked "which task does this attach to?" (clarify). The planner now gets the understood request on every step (`understood_request` in `_plan`); the milestone judgment treats an estimate, count or comparison for the person to read as information; a turn that read the live web is never skipped by the cheap information path, so its goal check and requested-figures check run, and the reply that goes out gets a last figures check and one rewrite. The production read-only arm now fails a case whose turn handed off to the stubbed deep worker (`handoff_stub`), unless the case's ideal routing is a hand-off.
- A research request is done in the chat, not promised (2026-12-03; reproduced with the production arm on a two-message request to estimate how many cases automation, AI and manual work could find, for all languages). Six causes, each fixed. (1) A lane with no search key had no web at all, so the planner was told to hand off a pasted sheet link: `wire_web_research` now wires the keyless `claude_login` search when the Claude Code binary is found, and wraps the web adapter in `PrivateLinkWebResearch` with an in-process Google reader when `QAR_FILES_GOOGLE_CREDENTIALS` is set (`private_link_web.wrap_with_local_google_reader`; the observation shape is the shared `remote_files_adapter.link_observation`). (2) A Sheet link that names a tab (`#gid=`) failed with "unreachable" because Google answers the CSV export with a redirect the read-only client never follows: the tab is now read through the Sheets API (GET of the workbook's tab list and one tab's values, allowlisted), and a tab id that no longer exists reads every tab through the Sheets API under its own heading, with the tab titles named first, so the reply uses the tab that matches and says which (it asked the person to re-share the link before). (3) An information turn (`user_intent` ask) re-planned once, so a question phrased research ("How many ... might I find?") got two searches: a turn that read the web now has `research_turn_steps` and `research_turn_seconds` (hub defaults 6 and 240), and the read clock starts at the first plan. (4) A follow-up with concrete nouns ("also this is for all languages not just English") passed the word-count gate as self-contained and its first message was never read with it: `_leans_on_conversation` asks one fast-tier structured judgment (DEPENDS or STANDALONE) over the last exchange whenever the conversation has one. (5) The planner's web block taught only typical-cost ranges: it now teaches an estimate to be split by the parts the person named, each part's own size searched, assumptions stated and no base figure invented. The dry-run guard lets the model CLI run with exactly the read-only web tools (`--tools WebSearch`). (6) A link only the earlier message held was not offered to the planner as a link to read: the links block now also lists the links of the request as understood (`planner_links_block(..., understood_request=)`). Neutral regression case `WEB-023` in `datasets/web.json`.
- Only AI decides a person is needed (2026-12-02). The `QAR-ESCALATED:` marker, its regex, the placeholder-word list, the before/after "attach the first new ask" guess and the word-overlap match of asks in `create_decision` are removed. The asks a run raised are read from the run's own record (`consciousness/judgment_calls/run_asks.py`, written by `create_decision`), verified to exist; with none filed, the hub's Judgment Calls on a finished piece of work (small cross-checked structured calls, fast tier, role `judge-needs-person.view`, given the brief, the person's standing answers and the asks already made) says whether the output needs a person and which question, and the runner files it with `ask_policy.file_ask`. Workers are no longer told to print a marker line. Needs hub commit `Judgment Calls: decide whether a finished output needs a person`.
- One decision for whether an autopilot run happens (2026-12-04). The backend's `autopilot_decision.decide_run` is the only place the once-per-window, plan, reactive_replies and extra-runs rules live, and it stores its answer on the task as `run_decision`; the runner's `autopilot_window_gate.py`, its window records in the lane state file, the extra-runs allowance and the `window_ran` parameters are removed, so a run that would be skipped is never created. The runner keeps only execution-time skips (a scheduled run past its grace, opt-in backpressure) and logs a run with no `run_decision`. Restart the lane after deploying the backend.
- Autopilot window gate, ask routing and form fixes (2026-12-01). An autopilot runs at most once per its frequency window (`intelligence/proactivity/autopilot_window_gate.py`, called from the run gate, kept in the lane state file; only Run now, `occurrence_key` starting `run:`, is exempt); `new_ask_since` and `new_activity_since` take `window_ran`. An ask with no named person goes to the human whose AI rep ran the task, never the quest owner, the run passes its quest id, and an ask nobody can receive is said on the task. `QAR-ESCALATED: none` is no decision and an ask Quest has no record of is no stop. A gap that is only form (the verifier's new `format_only` blocker, or a missing KPI REPORT block) is fixed by one fast-tier call (`fix-result-form.rewrite`), not a deep run; follow-up briefs say to do only what is missing.
- Failed-task automated rerun gate (2026-12-01; `consciousness/request_intake/rerun_gate.py`). A task a killed lane left `in_progress` was re-queued on every restart with no limit (about 60 times in a week on one lane). Every automated rerun of a failed task now goes through `FailedTaskRerunGate.admit_automated_rerun`: at most two (the original run plus two), counted in the lane's state file (`StateStore` key `automated_reruns`) so a restart cannot reset it. Each rerun posts a note on the task's progress feed (why, rerun N of 2, when), and `earlier_run_block` now always opens the rerun's brief with it, even when the killed run left no result and no session. The third would-be rerun is not run: a hold-on-silence ask goes to the task's creator (`created_by`, else its owner, else the quest owner, never the lane's own account) and the task waits at `needs_you`, unlinked from the ask so Quest does not answer an approval with a new child task. `Poller._housekeeping` settles the answers (`settle_asks`): approve re-queues the same task id with its count at 0, decline, pass or withdrawal dismisses it (`cancelled`), silence keeps it on hold. Automatic follow-up rounds, usage-limit and outage waits and a person's pause are not counted. New `run_queued_tasks` case kind `failed_rerun_cap` (RQT-044 to RQT-047).

## [0.7.8] - 2026-12-01

Release run: carries everything since 0.7.7, including the public `create_quest_goal_spec` the Quest backend offers in chat, incoming items applied, the per-process read cache and the structure-reply definition fixes. Esoi and hub pins unchanged (v0.7.0, v0.7.6).
- Incoming items are applied, not only seen (2026-11-29; `docs/explanation/incoming-items.md`). A finished run's receipt is now recorded where each item lives in Quest (`context_update_writeback.write_back`, called from `_record_dispositions` for executor-built and autopilot-composed briefs alike): `done` on an insight ticks `acted_on` in the entry's own collection with the run's words as Action Taken (nothing else ticks it, so the period review still suggests what is left), `done`/`noted`/`declined` on an answered ask marks it acted on when Quest still lists it as waiting (autopilot briefs never settled these before), and a quest note's line becomes the state of its ask in the asks ledger. Items past the 20-update cap wait for the next run instead of being skipped (per-source resume stamp plus a remembered set of ids already handed over; the brief says how many wait). New default source `failed_tasks` (failures on the quest since the reader last looked, minus ones a later run got past). `sync-quest-folder` pulls the quest's insights into `human_context/from_quest/` with their acted-on state. New tool `mark_insight_acted_on`. The receipt gate carries the hub's `INCOMING_ITEMS_STANDARD` and a line on what each disposition writes.
- Standing instructions standard in every autopilot brief (2026-11-28): the hub's `STANDING_INSTRUCTIONS_STANDARD` (human intent first, only what a run needs, nothing that goes stale, no copies, the running copy is the source) is required beside the standing work standard, behind the same guarded import for hubs that predate it, and `update_quest_autopilot` and `update_autopilot` point to both for any AI that writes instructions.
- Per-process Quest read cache (2026-11-20): a quest's goal list, state, team read, spec and goal task list are read once per sync token (60 s without one) and dropped on this process's own writes; task-list etags are shared by every client in the process. A test no longer writes the real `tool_downloads.log`.

- Task progress throttle and keep-alive resend fixed (2026-11-20). `_TaskProgressSink` throttles only the step kinds a newer one replaces (`status`, `exec`, `read`, `plan`, `replan`, `context`, `understanding`, `intent`); agent started/ended, spend, structure, stop decision, milestone, decision and tokens ticks post at once (after any held-back step), and `flush_due()`, called from the executor's cancel and run-control polls, posts a held-back step once its 15 s window passes. `open_url` replaces a pooled connection the server closed while idle before sending, and resends on a fresh connection only an idempotent method (GET, HEAD, PUT, DELETE, OPTIONS) or a request that failed before it was fully written; a POST or PATCH whose reply was lost is raised for the caller's retry policy, so an atomic message claim or a task create is never applied twice.
- Everything new on a quest, written to a file in its folder (2026-11-20): `UpdateEngine.collect(consumer=...)` keeps one watermark per (quest, consumer, source), seeded from the old per-quest stamp; an autopilot run's advance is staged under its task id and committed by the executor only when the run is reported done (`UpdateEngine.settle`, `AutopilotPass.settle_run_context`), so a failed run keeps its news. New default sources `quest_collections` (the quest's linked and category collections found without a spec, plus the spec's `all_habits` and `include` with an entry `categories` filter; collections whose `lastEntryAt` is older than the watermark are never downloaded, created or edited entries count, every field is rendered by name) and `folder_files` (files added to the quest folder's `human_context/`, not `from_quest/`). `context_updates_file` writes one rolling `CONTEXT_UPDATES.md` per quest folder (newest section first, 30 days kept) and the prompt carries an index; `quest-ai-runner context-updates QUEST_ID [--folder] [--consumer] [--since] [--mark-seen] [--json]` runs the same engine. `QuestClient.list_collections` now follows every page. `quest_schedule.new_activity_since` counts the same sources for the reactive gate.

- An autopilot run for a quest with no folder in the lane's folder map starts by giving it one (2026-11-20): `quest-ai-runner quest-folder candidates|bind`, the safe `quest_folder_bind.bind_quest_folder` (one locked entry merged into `quest_folder_map_file`, refuses another quest's folder or a path outside `new_quest_folder_root`), a "FIRST STEP" section in the brief, and the poller re-reads the map file each scan so a new binding needs no restart. See docs/how-to/give-a-quest-a-folder.md.

- Every autopilot run's brief carries the ESOI skill's own text (2026-11-19, replacing the path line of the same day): a required section before the solution-improvement rule holds the `SKILL.md` of the evolvable-structure skill (or the skill `QAR_DEEP_WORK_SKILL` names), loaded from the ESOI library with `esoi.skill_text()` so it works on every install, with a lead line telling the run to apply it throughout, above all the core principle it asks you to remember; the frontmatter and generated-file notice are left out and the folder of its other files is named. An esoi without `skill_text` (0.7.0) is read from the same packaged file; if the library has no such skill, the old `QAR_SKILLS_ROOT` path line is used, else the section is left out with a logged warning. The section is about 8.3k estimated tokens of the 30k brief budget and is required, so optional context is cut first. `milestone_completion.skill_file` stays the one place a skill is located under a skills root.
- New client methods `convert_collection_to_habit(collection_id, **schedule)` and `convert_habit_to_collection(collection_id)` (2026-11-19) for `POST /api/data/collections/{id}/make-habit` and `/stop-habit`: turn one of the person's collections into a habit (schedule keys sent as given: habitType, frequency, days, time, times, startDate, questId, markExistingDone) and back, keeping every field and entry. Both return a `WriteResult` or raise `QuestWriteError` (a 409 when the collection is already in the target state).
- Collection entries can be read in chat (2026-11-19): the Quest retrieval adapter now answers two read-only operations, `list_collections` (the person's collections with their ids) and `list_collection_entries` (one page of a collection's entries, newest first, with the total count and the totals of its number fields; a page with more says so and is not totalled). The entries read takes the collection by the name the person uses (`args.collection`, matched exactly or by its words) or by `args.collection_id`, so one read reaches the rows; a name that matches none or several is answered with the collections and their ids. Both are listed by `list_operations` and described by `describe_operation`, and they are read as `query({operation, args})`. Before this, a read for a tracker's entries (e.g. an expense log) failed as an unknown query kind, the menu the planner was pointed to did not list it, and a spend question was answered as if nothing were recorded. A failed read is an error, never an empty collection.
- A usage limit that names one model no longer pauses the lane (2026-11-18): "your Fable limit resets Nov 21, 12pm" (or a session record's `seven_day_<model>` bucket) is read into `UsageLimit.model` and noted per model (`usage_limit.record_model`, persisted beside the lane-wide note), the model is skipped until its reset (`ModelRegistry` steps the tier to the nearest lower available tier, else the nearest higher, through `drop_unavailable`; a deep run switches to the next available model of its ladder, `fallback_ladder`), and the task goes straight back to the queue with no hold instead of waiting for the reset. Only a cap that names no model, or the case where no model is available, keeps the lane-wide hold. Before this, one model's limit held every task until its reset.
- New client method `create_autopilot(quest_id, fields)` (2026-11-17) for `POST /api/quests/{quest_id}/autopilots`: adds one named autopilot (the server mints its id); before it, a script could list, update and seed autopilots but not add one.
- Autopilot settings are seeded, never imposed (2026-11-16): `quest_ai_runner.body.internal_context.quest.autopilot_seed` (`seed_autopilot`, `seed_quest_autopilot`, `SeedLedger`) is the one way a script or pass writes autopilot settings it holds in files. A field (name, purpose, model, cadence, days, run time, mode, planning, instructions, rep, enabled, email recipients; at quest level instructions, timezone, environment) is written only when Quest has it unset or still holding what the seeding last wrote (hashes in a ledger file); any other difference is a reported conflict and Quest's value stays, unless `force` is passed. New client method `update_autopilot(quest_id, autopilot_id, fields)` for the per-autopilot PATCH. The runner's own poll passes never write autopilot settings (checked: the only caller of the quest-level write was by-hand scripts). Docs: `docs/how-to/named-autopilots.md`.
- Notes aimed at one autopilot (2026-11-16): a person's quest note may carry an `autopilot_id` (Quest backend; absent or null is quest-wide). An autopilot run's notes read (`quest_notes` spec key `autopilot_id`, set by the run) leaves out person notes aimed at another autopilot, puts the ones aimed at this autopilot first in the context updates block labelled as its instruction (`ContextUpdate.addressed`), and keeps such a note open until this autopilot's own run delivers a result after it. Assistant notes and quest-wide notes read as before; a reader that names no autopilot sees every note, as before.

## [0.7.7] - 2026-11-16

Release run: carries the Quest client's habit assignees, the undated backlog and a member's own Today, and the creation flow fixes (typed refused writes, strategy-map and habit methods, a habit needs no strategy). Esoi and hub pins unchanged (v0.7.0, v0.7.6).

- Quest client, habit assignees (2026-11-16): `assign_habit(habit_id, user_ids)` (an empty list means everyone), and `create_habit` and `update_habit` take `assigned_to_user_ids` (left out: the backend gives a new habit on a quest with 2 or more people to its creator; an empty list is everyone). A caller never needs a raw request for it.
- Quest client, Today and the undated backlog (2026-11-15): `move_goal_to_backlog` parks a goal with no date, `list_backlog_goals` lists what is parked, `schedule_goal_for_period` gives a goal a period (how one leaves the backlog), `abandon_goal` drops one, and `show_habit_on_my_today` takes a shared habit off the caller's own Today or puts it back. These need a Quest backend that carries the same routes.
- Quest client, creation flow fixes (2026-11-15): a refused specification or intent write (`create_spec_record`, `edit_spec_record`, `archive_spec_record`, `reorder_solutions`, `refresh_spec`, the intent writes) is now a typed `WriteResult` with status refused, failed or unknown, falsy, still readable like the refusal body (`result.get("refused")`, `result["code"]`); before it was a plain dict, so `quest-ai-runner quest` printed it and exited 0. New methods: `get_strategy_map`, `set_solution_answer`, `set_solution_picks`, `set_solution_reviewed`, `create_map_strategy`, `update_map_strategy`, `delete_map_strategy`, `update_habit`, `resume_habit`, `disable_habit`. `create_habit` takes `None` for the strategy (a quest with no strategies still takes a habit), and the `create_quest_habit` tool no longer refuses such a quest. Docs follow Quest: a quest's autopilot setting never refuses a specification write, an experiment's `phase` words are the one vocabulary (`status` takes them too), and its long procedure goes in `protocol`. These need a Quest backend that carries the same changes.

## [0.7.6] - 2026-11-15

Release run: carries everything since 0.7.5 (named autopilots, the model call budget and volume guards, the Quest client's org and team member methods, `request_autopilot_run`, `update_rep`, children run without API-billing credentials, ESOI planner record). The hub pin moves to v0.7.6, which exports `CallGuard`, `CallLimits` and `CallBudgetExceeded`.

- Named autopilots, review fixes (2026-11-15): a scheduled run that waited past its grace is skipped "missed: the lane was down"; the email contract reads the autopilot's own `email.enabled` from the autopilots list; on duty is the backend's `status.runs_today` (the weekly days rule only when absent); the last-run block is the autopilot's own `autopilot_run` rows; `skipped` counts as a task status; the routing day is UTC without a zone; the old pass retirement runs until a scan finds none open and then stops; lanes without an update engine read captures since the autopilot's own previous run.
- Named autopilots (2026-11-15): a quest holds any number of named autopilots and the backend schedules them, one `autopilot_run` task per run (its `autopilot_id` is a task field, never read from text). The runner executes the run inside that one task: it skips with a reason when the autopilot does not run (paused, past the plan's cap, removed), holds automatic extra runs to 3 per autopilot a day and the team budget (never a scheduled run or Run now), applies backpressure per autopilot, asks a registered work source (`learning`) what is due, routes the quest's eligible goals by scope with one fast-tier judgment per quest per day (`autopilot_routing`: a goal belongs to one on-duty autopilot or to none, a rep's goal stays with that rep), composes one brief and then parks it as `suggested` (suggest) or runs the deep agent on it (act); a run with nothing to work is closed as skipped ("no goals relevant to this scope"). At most one autopilot run per quest folder is in flight, quests taken in turn. Removed: the per-quest pass series and everything that scheduled it (`_create_quest_pass` and its retune, catch-up and run-request code, now retire-only), `RoutinePass` and `poller_routines`, the roster day rule and persona routing (`resolve_persona`, `personas_on_duty`), quest-level bookkeeping (`last_pass_at`, `routine_runs`, `autopilot_state`), the goal-proposal path and the autopilot work task. `GatePurpose` is now `WorkSource` (`autopilot_sources.py`). The hub's Proactivity gains `next_due` and a `recurrence` schedule (daily to yearly, nth weekday or day of month). How-to: `docs/how-to/named-autopilots.md` (replaces `single-purpose-autopilots.md`). ESOI: metric `metric-quest-autopilot-goal-routing` (`route_goals_to_autopilots`, model-free first) and the run gate cases of `gate_an_autopilot_pass` rewritten for runs.

- Model call budget and volume guards (2026-11-15, after a night of unattended calls): `QAR_MAX_LLM_CALLS_PER_JOB` (200) and `QAR_MAX_LLM_CALLS_PER_HOUR` (600) raise `LlmBudgetExceeded`, named jobs (`llm_job`) step requests above balanced down to balanced after 20 calls, the best tier runs only for a person's explicit request (`QAR_BEST_REQUIRES_USER_REQUEST`), and the context index skips every model stage over 3000 files or cards and caps each run at 300 new files and 100 stale cards.
- Call guard is the hub's (2026-11-15): `spend/llm_budget.py` is now a thin adapter that reads `QAR_MAX_LLM_CALLS_PER_JOB`, `QAR_MAX_LLM_CALLS_PER_HOUR`, `QAR_BEST_REQUIRES_USER_REQUEST` and the new `QAR_KEYLESS` (1: no API key is ever used) and `QAR_NEVER_MODELS` (comma list) into one `CallLimits` and one process-wide `CallGuard`, handed to the hub's `MultiProvider` as `call_guard=`; the counting, step-down and best rules, and `BudgetedMultiProvider`, are gone from QAR (errors are the hub's `CallBudgetExceeded`, `ModelNotAllowed`, `KeyedCallRefused`). The structure watch asks for `best` again and runs inside `guard.role("watch-the-structure")`. Needs the next hub tag (the `pyproject.toml` pin is not moved yet).

## [0.7.5] - 2026-11-15

- Release run (2026-11-15): the five container folders and modules lose their leading "the" (`body`, `consciousness`, `intelligence`, `world`, `self`), following the hub's 0.7.5; consumers import `quest_ai_runner.intelligence...`, `quest_ai_runner.world...` and so on from this tag, and 0.7.4 and earlier use the old paths. The hub pin moves to `v0.7.5`. Also: the planner default row is realigned (an extra empty cell shifted every column, so a chat turn failed with an unchosen-default error); autopilot acts on answered asks and closes out what it acted on; a tool name the planner made up is refused with the next step; slim task reads for cancel and pause checks and slim progress replies; opencode screen fixes (a note typed mid-run reaches the next attempt, a not-met goal says why, resume shows the earlier turns).

Older versions (0.7.4 and earlier): see CHANGELOG_archive.md

[Unreleased]: https://github.com/SpiritualData/quest-ai-runner/compare/v0.2.0...HEAD
