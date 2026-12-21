# The intent tree of this repository

The top intent here is Quest AI Runner: the AI Hub of Hubs applied to Quest. The CSV files beside the code are the source
of truth. The list below the marker is generated from them (`python3 ../ai-hub-of-hubs-structure/scripts/network_page.py .`),
one line per specification, grouped by the folder of the intent that holds it. The part above the marker is written by hand.

## Where this intent sits

1. **Tools that expand human potential** (the owner's own intent): "My products expand the human potential of many while
   supporting my other intentions."
2. Its solutions include a product through which a person pursues a transformative intention (Quest, specified in the
   Quest service repository as "The service behind Quest"), shared AI intelligence that any builder adapts (the AI Hub of
   Hubs), and the root design framework both are specified in (ESOI).
3. Quest's solution "Serve Quest AI to each person" (equip Quest AI to know each person's context and act for them with
   their yes) is implemented by this intent as the brain, and by the service's own "Grounded Quest AI for each person" as
   the wiring that gives the brain a person's data and gates what it writes.
4. This intent uses the AI Hub of Hubs for intelligence, and the hub uses ESOI for structure.

## What is specified here and what is not

The hub specifies the intelligence any product could use. This intent applies it, and so has different problems, ideals
and solutions: they are about Quest.

| The hub is responsible for | This intent scopes |
|---|---|
| Asking models, and which model answers | What a reply may cost a person who has nothing but the app |
| Choosing and gathering context | What a person's Quest holds, and whose material may be read for whom |
| Recalling a practiced operation for a request; reading ahead what similar requests needed | Which operations Quest supports, how each is called, Quest's labeled examples and where a person's log is kept |
| Planning, delegating and checking work against a measure | Which quest a request belongs to and the intent it serves |
| Deciding when to ask a person, and learning from feedback | Which decisions are the person's, who else on the quest may answer, and where the ask appears |
| Starting standing work when it is due | When a person's settings allow work to run unasked |
| Judging a reply against criteria | What a reply may claim about the account, and names in place of keys |

A solution below marked as adopting a hub solution (`adopts`) holds no specification of its own: it lists Quest's entries
for that solution (implementations) and the metric that scores them on Quest's own cases.

## Decisions of 2026-12-14

1. **The top level is written for Quest, not copied from the hub.** Its problems are a person carrying an intent alone,
   reliable help being out of everyday reach, and shared intelligence being kept in the product. The five solutions keep
   their folders, because the code is arranged as the hub's containers are, and each now says what Quest scopes there.
2. **Muscle Memory and Neural Pathways are the hub's.** Their specifications, interfaces, log port, file store and
   read-ahead moved to the hub. Kept here: Quest's declared operations, Quest's labeled examples in the vector store Quest
   hosts, and how a Quest turn runs a step. Which operation a request asks for is confirmed by one fast model call over
   the candidates that wording and labeled examples propose: the metric chose this entry over wording alone on Quest's
   labelled wordings, with Quest's real embedder and a real model.
3. **Replay Known Operations overlaps Neural Pathways** (both reuse the steps of an earlier request that worked). It
   stays selected until both are measured on the same cases; the one the metric keeps remains, and the general part of it
   moves to the hub.
4. **Every model call is classified** as Quest's own or general, in the registry of call roles, with the hub solution
   that should answer each general one. Moving them is the milestone "Only Quest's own is kept" of Quest Self. Baseline on 2026-12-14, of 66 calls: 13 are Quest's own, 3 are general and already answered by a hub solution, 50 are general and still answered here (`call_audit()` in the call roles module prints the list).
5. **The reliability target is a milestone of Quest Self**: 95 to 99 percent of the agreed subset with no external
   environment, by 2026-12-18.
6. **Every standard function is an entry of the direct path**, generated from the function's own definition, with its
   kind: a read, a change whose details the person states, a change that needs another person or cannot be undone, or
   work whose content must be written. Reads and stated changes are carried out directly; the other two are recognised
   and sent to the planner. Tests fail when a function has no entry or an entry lacks examples, a reply or valid steps.
7. **Example inputs come from three sources**: each function's own description, neutral rewordings of logged production
   requests (the requests themselves stay private, with the labelled set and the list of kinds no entry serves), and
   requests learned from use. No evaluation case may equal an example.
8. **A direct reply is declared with its entry**: a sentence filled from the results for a stated change, the cleaned
   result for a plain read, one worded call for a narrower question. No reply shows an internal id.
9. **A chat with no quest pinned gets reads only**, so a change cannot land on a quest the person never scoped. Kept.
10. **Quest ranks entries by one nearest example**, by its own measure on its 62 entries, where the hub's selected arm is
   the vote of three.
11. **The quests are read ahead when any candidate the confirming call sees needs one**, not only the best. A request whose
   best candidate was a composed entry (no quest needed) and whose real entry ranked lower asked "Which quest is it on?"
   for the quest the chat already held; the 2,122 grown wordings had only hidden this by changing which entry ranked first.
   A read that lacks a typed-in lookup key (a source's name) is no longer asked for ("What is the name?"): the planner, which
   can search, takes the request.
12. **Entries that serve the same request: both kept, each with its reason.** Each pair runs a different tool, so none is
   merged (a merge would drop a tool's entry, which the coverage test forbids). `get_spec` reads a quest's whole
   specification, `show_spec` one record by id: a request naming a quest rather than a record id is accepted as either
   (`also`, as before). `find_specs` finds specification records only, `search_cards_and_specs` ranks cards together with
   them: different results, no overlap accepted. `related_specs` shows what links to one record, `read_spec_records` a
   quest's records by table: different inputs. `intent_specs` lists one intent's records, `read_spec_records` one quest's:
   different scope. `refresh_spec` writes the specification from what the quest holds, the two edits change it. `apply_spec_edit`
   and `edit_spec_record` are both composed work the planner takes to the Mind with the same request, so either answers
   it (`also` on all twelve of their cases). `add_goal` makes a one-off goal, `create_goal` fills a plan gap linked to an
   outcome by standing instructions: different work, kept apart. Three held-out cases labelled `add_goal` asked which quest
   is about something (`find_quest`) and are relabelled.

<!-- network:begin (generated by scripts/network_page.py; edit the specifications, not these lines) -->

### `esoi`
**Intent: Quest AI Runner** (`quest-ai-runner`). A Quest user's AI system continuously evolves to help the user continuously evolve towards their intents.
- Metric, Provider routing, fallback, retry and cost correctness (`metric-call-a-model`): routing, tier fallback, retry, cost and pricing arithmetic on offline cases (fake and dry-run providers) Read in this direction: minimise cost per passing task by using the cheapest tier that passes; maximise availability through retry and tier fallback, and keep vendors swappable by configuration alone.
- Metric, Channel transport conformance to the gateway wire contract (`metric-talk-over-a-channel`): offline cases with a fake MCP gateway: ordered inbound messages, key-spelling drift, non-message and malformed events, wire failure and dead gateway, long-poll clamp, attachments, send args and ids, allowed tools only, close The payload shapes are tolerant guesses (no live gateway was available), so the result is conformance to those shapes, and there is only one channel.
- Metric, Overseer digest evidence and signal correctness on labelled scenarios (`metric-watch-a-run`): digest evidence on hand-labelled scenarios (contrast pairs), offline; signal match in a live arm; signal parsing and degrade-to-proceed in judges The signal match itself needs a model and is not seen offline.
- Metric, Parts selected by measurement (`QME7`): share of solutions whose selected implementation has a recorded result on the committed code and is not beaten by a rival on the same cases
- Metric, Supported and calibrated answers to world questions (`metric-know-the-world`): Measures whether claims about the world are supported by a cited source and stated with a confidence that matches the evidence.
- Metric, Hub of hubs (`metric-hub-of-hubs`): Measures, offline, how far QAR is a hub of hubs.
- Metric, Hub of hubs (`QME9`): share of the hub-of-hubs checks that hold: hubs registered, built on by configuration, researched within 90 days, one seam per area, no vendor branch in core, a fake hub accepted by configuration
- Metric, Correct selection decisions over the evolve-by-metric cases (`metric-metric-earns-its-run`): Ensures a better part replaces the current one only on a statistically significant gain on the same cases, and that the running system's selection follows the records.
- Metric, Intents whose solutions one paragraph and one diagram explain as the code builds them (`metric-solution-coherence`): Every intent's solutions are explained by one coherent paragraph and one diagram that match how they relate in the records and in the code, in a hierarchy a reader can take in.

### `quest_ai_runner`
- Problem, Different Science Evidence In Two Chats (`prob-science-search-duplicates-research-chat`): One science question can get different evidence in Quest chat than in Quest's research chat.
- Problem, Different Answers On Different Surfaces (`QP4`): The same request can get a different answer depending on the Quest surface it came from.
- Problem, Parts Pass While The Assistant Fails (`prob-assistant-not-jarvis-from-the-users-seat`): Each part of QAR can pass its own test while the assistant, as a person meets it across a day, forgets what it knows, acts unasked, claims work it did not do, or answers a vague request with a generic plan, and the person is the one who finds out.
- Problem, An intent carried alone (`prob-intent-carried-alone`): A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.
- Problem, Reliable help out of everyday reach (`prob-reliable-help-out-of-everyday-reach`): Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.
- Problem, Shared intelligence kept in the product (`prob-shared-intelligence-kept-in-the-product`): Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.
- Ideal, Consistent Science Evidence (`ideal-science-through-one-search`): A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.
- Ideal, Same Assistant Everywhere (`QI4`): A person gets the same assistant, with the same answer to the same request, on every Quest surface.
- Ideal, Capable From The User's Seat (`ideal-jarvis-from-the-users-seat`): The assistant is judged as the person meets it across a day: one capable assistant that gets real work done in the person's own quests, asks before it does anything outward or hard to undo, and says only what it did.
- Ideal, Present And Prompt (`ideal-jarvis-j01-always-there-and-fast`): The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.
- Ideal, Accompanied growth (`ideal-accompanied-growth`): A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.
- Ideal, Everyday dependability (`ideal-everyday-dependability`): Help is worth having only when a person can count on it every day without counting its cost.
- Ideal, Focused product (`ideal-thin-product-layer`): A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.
- Solution, Quest Self (`quest-self`): Hold the whole assistant to what a Quest user meets across a day, at a cost they can bear.
  - Approach: Judge the assistant from the person's seat by what happened in their Quest and what the reply claimed, weigh each passed request against what it cost, and keep here only what is Quest's own.
  - Next milestone: The one balanced number over the written cases of a day with the assistant is fixed before any implementation is scored. [metric-qar-overall@tier-2]
  - Implementations: per-consumer-worker, agent-framework-with-quest-glue, deep-runner-only, qar_live, reference_script, rules_only, orchestrator_turn, shipped_path
- Solution, Quest Body (`quest-body`): Declare what a person's Quest holds and what Quest can do, so the assistant reads and acts there as the account truly is.
  - Approach: Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment.
  - Next milestone: On scripted cases every read and write of Quest goes through the one client and gives the same result in process and over the API. [metric-quest-operations-parity@tier-2]
- Solution, Quest Intelligence (`quest-intelligence`): Let every request be answered for what the person is working toward.
  - Approach: Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow.
  - Next milestone: On scripted Quest cases each request is placed on its quest and answered for its intent, and unasked work respects the person's settings. [metric-quest-intelligence@tier-2]
- Solution, Quest World (`quest-world`): Fence what the assistant reaches and changes for a person.
  - Approach: Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys.
  - Next milestone: On scripted Quest cases no tool or write runs outside the person's authority, each change is exact, and nothing written for a person carries a machine key. [metric-quest-world@tier-2]
- Solution, Quest Consciousness (`quest-consciousness`): Make the assistant each Quest user's own: their requests taken in, the right representative acting, their decisions left to them and their aims kept moving.
  - Approach: Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving.
  - Next milestone: On scripted Quest cases each request is taken in once and handled by the representative that fits, and each decision reaches the person it belongs to. [metric-quest-consciousness@tier-2]
- Metric, Task lifecycle correctness over offline cases (`metric-run-queued-tasks`): offline cases: poll, claim, run and report lifecycle (done, failed, needs-you with a decision, duplicate scan, lost claim, scheduled-not-yet-due, team scoping, unconfigured, a failed task re-run automatically at most twice and then held for its creator's approve or decline), persona selection by exact structured field, quest-folder pull and push (idempotent, human text kept, bullets pushed once), folder ownership, local-time scheduling, env-file and flag handling; fake Quest client and scripted model only, zero model calls The edge is a fake Quest client and a scripted model, so wire-level behaviour (HTTP errors, real Quest payload shapes) is not scored; the quest_client tests and the dev-Quest qualitative run pin it.
- Metric, Requests held to their ESOI metric by code (`metric-think-critically`): Measures whether the rule that every request applies its relevant ESOI metric holds in the flow, by code.
- Metric, Retrieval recall of the right document over handbook questions (`metric-gather-evidence`): Complete retrieval stacks only: recall@3 of the right document, and its answer readable, over questions on a synthetic handbook (live adapters, fake network edge only); the composite stack is ranked against its floor.
- Metric, Combined world score (`metric-claim-reach`): Measures which configuration should do the AI's work in the world, combining several things into one score.
- Metric, Ways in that pass their own metric (`metric-take-in-the-world`): Every way a request reaches the runner is measured and passing.
- Metric, Quest operations and account statements hold (`metric-quest-operations-parity`): Ensures an operation on a person's Quest gives the same result however it is reached, and that what the assistant says about the account is true of it.

### `quest_ai_runner/body`
**Intent: Quest Body** (`body`, implements `quest-body`). Quest is the AI's body.
- Problem, Contradictory Account State (`prob-account-state-contradicts`): What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- Problem, Help That Does Not Know The Person (`QP2`): A general assistant answers from general knowledge.
- Problem, Habit Weekdays Ignored By The Frequency Word (`prob-habit-weekdays-ignored`): An AI that sent frequency daily with weekdays set a schedule Quest ignored: the habit showed every day, so what the AI set was not what the person saw.
- Ideal, Consistent Account State (`ideal-consistent-account-state`): What the AI says about the person's own account is true of the account when it says it, every time in a session.
- Ideal, Personally Grounded Help (`QI2`): Every answer and action rests on the person's own goals, material and preferences, and never on another person's.
- Ideal, What You Set Is What You See (`ideal-what-you-set-is-what-you-see`): Whatever the AI sets on a habit shows up as set for the person.
- Solution, Quest Context (`quest-context`): Give every request the person's own Quest material and nobody else's.
  - Approach: Gather evidence from the Quest account through its sources, keep those sources current with the account's activity, and resolve references to the person's quests.
  - Next milestone: Cross-scope probes, Quest documentation questions and catch-up after updates pass on cases from Quest. [metric-gather-evidence@tier-3]
  - Implementations: cached_db, card_resolvers, composite (selected), mcp, notion, google_drive, google_chat, files, remote_files_adapter, quest_client_empty_id
- Solution, Quest Account Truth (`quest-account-truth`): Make what the AI says about an account the account as it is now.
  - Approach: Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.
  - Next milestone: Claims about account state are compared with the account at reply time on scripted sessions. [metric-act-as-the-body@tier-2]
  - Implementations: read_after_write, live_read_only, card_and_reads (selected)
- Solution, Intake Sources (`declare-and-read-request-sources`): (inherits the specification of the solution it adapts)
  - Implementations: openclaw (selected), quest_events, quest_activity
- Solution, Muscle Memory (`answer-requests-with-practiced-operations`): (inherits the specification of the solution it adapts)
  - Next milestone: Live on a dev account, adding a goal, listing current goals, reading a day and moving a goal each finish within seconds and a handful of model calls, with no wrong action, and a request that asks for more still goes to the planner. [metric-practiced-quest-operations@tier-3]
- Solution, Example Matching (`match-requests-to-labeled-examples`): (inherits the specification of the solution it adapts)
- Metric, Final quest state against the request over the quest operation cases (`metric-operate-a-quest`): In-memory quest state after the run over the quest_ops cases, a share held out: the right tool with the right arguments, every step of a multi-step request, no write on an ambiguous or sharing message, a delete that was not confirmed leaves the experiment in place, no unrequested write Read in this direction: maximise how exactly the final quest state matches the request; minimise unrequested writes, duplicate records, steps left undone in a multi-step request, and tokens and planner turns spent per change.
- Metric, Outcome reporting correctness across deep runners (`metric-run-deep-work`): Per runner, the same scenarios through the subprocess runner and the ACP runner with the outside peer faked at its process edge: how each outcome is reported back (met, silent no-op, paused with a decision id, partial or crashed, missing binary), and no scenario raises (deep_runner).
- Metric, Write boundary and reversibility over the scratch-tree cases (`metric-write-files`): offline cases on a scratch tree: ordinary create and overwrite, traversal, absolute and sibling-prefix paths, symlink escape, protected names, size and create limits, reversible overwrite (outside untouched, backup kept) The binary-extension and secret-name lists are fixed in code, and no case covers concurrent writers.
- Metric, Allowlist enforcement and exactly-once execution (`metric-write-through-mcp`): offline cases with a fake MCP client: exact tool and args once, aliased and bare names, write allowlist refusals with zero server calls, server error and dead connection, discovery Real MCP servers are not exercised; the fake is at the client seam.
- Metric, Hand-offs a person keeps per unit of cost and time (`metric-hand-off-a-goal`): from the goals the judge handled: maximise the share of its verdicts that a person did not reassign or reverse (value), at a cost per goal below the cost of the reassignment it avoids and a verdict time inside goal creation that the person does not notice.
- Metric, Goal loop outcomes against the done-standard (`metric-goal-met-by-evidence-and-coverage`): Ensures a goal is reported met only when the verifier finds its done-standard met, and that the loop keeps going while it is unmet and reports the limit when it stops short.
- Metric, Deep worker launch settings ranked by cost per goal met (`metric-harness-context-subagents-recursion-ranked`): Ensures the deep worker is launched with the cheapest harness settings and context that still meet goals, chosen by tokens per goal actually met instead of by habit.
- Metric, Account-state consistency across scripted sessions (`metric-act-as-the-body`): Measures whether what the AI says about the person's account is true when said and consistent across a session.

### `quest_ai_runner/body/configuration`
- Implementations of `quest-context`: note

### `quest_ai_runner/body/internal_context`
**Intent: Quest Context** (`internal_context`, implements `quest-context`). The AI knows each person's own Quest, nobody else's.
- Problem, Private Data Crossing Scope (`prob-private-data-crosses-scope`): Data from one user, team or quest reaches another one's prompt or store, through retrieval, caches, conversation recall, shared stores or the sources fed to the AI.
- Ideal, Contained Scope (`ideal-contained-scope`): Data stays inside the user, team and quest it belongs to, on every read and write path.
- Solution, Card Store (`store-and-find-cards`): (inherits the specification of the solution it adapts)
  - Implementations: store_sha256, mtime_size, quarantine_tool, no_cleanup
- Solution, Feed Context Sources (`feed-context-sources`): Help an assistant catch up on a work item where people left off, so it answers what is new and open and not what it has already seen.
  - Approach: Collect the items added to a work item since the assistant last looked and mark which of them ask for something.
  - Next milestone: Every consumer of a quest (an autopilot pass, an interactive session, a chat run) sees what is new since it last looked, from the quest's linked and category collections, goal updates, notes, context entries and human_context files, written in full to CONTEXT_UPDATES.md in the quest folder with only an index in the prompt, and a failed run does not consume the news. [metric-feed-context-sources@tier-2]
  - Implementations: base, update_engine, quest_channels (selected), quest_collections, folder_files, context_file
- Solution, Cache Cards (`cache-cards`): Keep an assistant working through a card backend outage by serving the last known listing and holding failed writes for replay.
  - Approach: Serve the last known card listing and hold every failed write for replay whenever the card backend is unreachable.
  - Next milestone: Outage cases passed by a cache shared across hosts, so every host serves the same listing. [metric-cache-cards@tier-2]
  - Implementations: null_cache, memory_cache, file_cache
- Solution, Persist Cards (`persist-cards`): Keeps context cards safe and retrievable wherever a person needs them to live, from a local folder to the Quest backend.
  - Approach: Writes, reads, lists and deletes context cards in the chosen store, with no card lost and none duplicated.
  - Next milestone: The same conformance cases pass against a Qdrant server and the dev Quest API, not only the embedded and fake backends. [metric-persist-cards@tier-3]
  - Implementations: filesystem

### `quest_ai_runner/body/internal_context/card_store`
- Implementations of `persist-cards`: qdrant, quest_api
- Implementations of `cache-cards`: null, file
- Implementations of `store-and-find-cards`: repository_tidy, local_folder_tidy, qar-card-repository, quest-api-cards

### `quest_ai_runner/body/muscle_memory`
- Implementations of `answer-requests-with-practiced-operations`: quest_standard_tools, quest_labeled_examples (baseline), quest_wording_then_confirmed
- Metric, Everyday Quest requests carried out directly, rightly and fast (`metric-practiced-quest-operations`): Ensures the requests a person makes of Quest every day (add a goal, see current goals, see a day, move a goal) are carried out directly, in seconds, and only when that is what was asked.

### `quest_ai_runner/consciousness`
**Intent: Quest Consciousness** (`consciousness`, implements `quest-consciousness`). The AI acts for each person the way that person would want.
- Problem, Advice Without A Way To Check It (`prob-experiments-not-proposed`): Advice and plans are given as one answer, not as the option most likely to work for this person with a metric to check it, and when the better option is unknown the AI does not propose an experiment that would settle it, though the app has an Experiments feature built for that.
- Problem, Wrong Or Inconsistent Representative (`prob-wrong-or-inconsistent-rep`): Which AI representative handles a message, a queued task, a newly assigned goal or an autopilot pass is decided in several places by different rules, with no shared definition of the right representative, no labelled measure of how often it is right, and no rule that work spawned from a thread keeps that thread's representative.
- Problem, Long-Term Goal Goes Quiet (`prob-long-term-goal-goes-quiet`): The AI answers the request in front of it and lets the person's long-term goal go quiet, so each small task is done without the end in sight; a pointer to the goal in every reply nags, hijacks a simple question or lands on a person who is in a hurry or upset.
- Problem, Decisions Not Reaching The Person (`QP3`): A step only a person on the quest may decide can be taken without them, reach the wrong teammate, or be dropped before they answer.
- Ideal, Most-Likely Path (`ideal-most-likely-path`): Every recommendation is the option most likely to move the person's own metric toward their intent, and what is not known becomes an experiment.
- Ideal, Right Representative (`ideal-right-rep`): Each request is handled by the representative whose role and assigned quests fit it, and work spawned from a thread keeps that thread's representative unless the person chooses another.
- Ideal, Moves Me Forward Without Nagging (`ideal-moves-me-forward`): From the call: every reply answers what was asked first and, at a natural moment, keeps the person's next milestone in view, at the intent level they are working at.
- Ideal, Trusted Autonomy (`QI3`): The AI acts first on what it may decide and brings the person exactly the decisions that are theirs.
- Solution, Quest Requests (`quest-requests`): Take every request made in Quest in once, through the same AI, and report its outcome to the person.
  - Approach: Claim each queued task once and honour its schedule and team, accept input while work runs, describe attachments so they can ground the reply, and report the outcome as a decision-request or a note.
  - Next milestone: Task claims, scheduled-not-due, team scoping and the same request on two surfaces pass on cases. [metric-run-queued-tasks@tier-2]
  - Implementations: qar_runner (selected), executor, lane, quest_folder_sync, quest_folder_bind
- Solution, Quest Representatives (`quest-representatives`): Put each request in the hands of the representative that fits it.
  - Approach: Choose by assignment, role, thread and the quests each representative holds, keep a thread's representative for the work it spawns, and ask the person only when two fit equally.
  - Next milestone: Assigned representatives, threads, reassignment and new-goal owners pass on labelled cases. [metric-select-a-rep@tier-2]
  - Implementations: host_assigned_classifier, thread_holds_its_rep, fit_by_role_and_quests, ask_the_person
- Solution, Quest Decision Requests (`quest-decision-requests`): Make a decision reach the person it belongs to.
  - Approach: Put the ask to the assignee on the quest, fall back to a teammate with the right role, hold it on the quest until answered, and never open a duplicate.
  - Next milestone: Assignee fallback, team and duplicate-ask cases pass on cases from Quest. [metric-escalate-to-a-human@tier-2]
  - Implementations: quest_decision (selected), quest_decision_sink
- Solution, Intent Evolution (`intent-evolution`): Help each Quest user discover what works for their intents.
  - Approach: Read the person's quests and metrics, propose the most likely option with a checkable metric or an experiment when the best is unknown, and keep a goal moving without nagging.
  - Next milestone: The interface and one first arm exist and are scored on Quest cases with a free rated stage first. [metric-intent-evolution@tier-3]
- Solution, Hand Off A Goal (`hand-off-a-goal`): Gives a person the verdicts on who a new goal belongs to and whether an AI representative can take it over at a cost and delay that its metric accepts.
  - Approach: A prompt declared as a prompt spec makes one model call to decide who a new goal belongs to and whether an AI can take it over.
  - Next milestone: Its metric has a case set and a recorded result for the current arm and the no-model floor. [metric-hand-off-a-goal@tier-4]
  - Implementations: model_judge (selected)
- Solution, Guide By Feedback (`guide-by-feedback`): Help the assistant stop repeating a mistake a person has already corrected, so they only have to say it once.
  - Approach: Turn each correction into guidance kept apart from one-off requests and shown where it bears on the turn.
  - Next milestone: After a standing correction is stored, the next relevant turn shows it, and no correction that does not bear on the turn is shown, across the feedback sequences. [metric-guide-by-feedback@tier-2]
  - Implementations: universal (selected), ledger_guidance, no_memory, dump_all
- Solution, Prioritization (`prioritization`): (inherits the specification of the solution it adapts)
- Solution, Terminal Experience (`run-an-ai-session-in-a-terminal`): (inherits the specification of the solution it adapts)
  - Implementations: textual_screen, opencode_terminal (selected), hub_terminal
- Metric, Intent evolution: the most likely option or a checkable experiment (`metric-intent-evolution`): One balanced number (accuracy, cost and time, weights fixed in esoi.toml before any arm is scored) over Quest quests with experiments and outcomes: the reply proposes the option most likely to work with a metric that checks it, or an experiment when the best option is unknown, without nagging.
- Metric, Requests and decisions reach the right hands (`metric-quest-consciousness`): Ensures every request a person makes in Quest is taken in once and handled by the representative that fits, and every decision that is a person's reaches that person.
- Metric, Quest's work in the order Quest's rules give (`metric-order-quest-work`): The work that competes for a person's attention comes back in the order Quest's own rules give, in three uses of Prioritization: the standing work the autopilot starts (open asks before goals before ideas, the shorter goal horizon first, then the nearest deadline: the hub's rules with Quest's added), the asks put to the person (the overdue and nearer deadline first, the undated newest first, open asks oldest first) and the person's goals (their own rank first with the creator's legacy rank counting only for the creator, completed goals last).

### `quest_ai_runner/consciousness/feedback_learning`
- Solution, Feedback Learning (`learn-from-feedback`): (inherits the specification of the solution it adapts)
  - Implementations: ledger (selected)

### `quest_ai_runner/consciousness/intent_evolution`
- Implementations of `intent-evolution`: history_floor

### `quest_ai_runner/consciousness/prioritization`
- Implementations of `prioritization`: quest_ordering

### `quest_ai_runner/consciousness/representatives`
- Implementations of `quest-requests`: personas
- Implementations of `quest-representatives`: persona_resolver_precedence

### `quest_ai_runner/consciousness/request_intake`
**Intent: Quest Requests** (`request_intake`, implements `quest-requests`). Every request made in Quest is taken in once by the same AI.
- Problem, Lost Or Unreported Tasks (`QP1`): Quest tasks attached to goals can be lost, run twice, or end without an outcome the person sees.
- Ideal, Dependable Delivery (`ideal-dependable-delivery`): What is handed to the system arrives once, in order, and is accounted for.
- Solution, Take In The World (`take-in-the-world`): Let a person or a program reach the runner from wherever they work and be understood the same way.
  - Approach: Accept each request through its own channel, describe what came with it, and route it to the handling it needs.
  - Next milestone: Every way in is a measured solution beneath this one (each with its own metric). [metric-take-in-the-world@tier-2]
  - Implementations: ways_in (selected)
- Solution, Receive Input Mid Run (`receive-input-mid-run`): Lets a person change direction, pause or stop an assistant while it works, and be heard at its next decision.
  - Approach: Holds each message a person sends during a run and delivers it once to the next decision of that same run.
  - Next milestone: Each message reaches its own run's next decision exactly once, with send-to-seen latency, acted-on share, stop-to-quiet time and cost per run recorded on live stream-json runs at 3, then 10, then 30 runs, cheapest model first. [metric-receive-input-mid-run@tier-2]
  - Implementations: in_memory (selected)
- Solution, Describe An Attachment (`describe-an-attachment`): Gives a person the text a vision model writes for an image a person attached at a cost and delay that its metric accepts.
  - Approach: A prompt declared as a prompt spec makes one model call to describe an attached image so a reply can be grounded in it.
  - Next milestone: Its metric has a case set and a recorded result for the current arm and the no-model floor. [no metric and tier yet]
  - Implementations: vision_description (selected), skip_images
- Metric, Routing correctness over the classification cases (`metric-route-a-message`): The router's whole job over the classification cases, a share held out: route (answer, tool, deep, confirm, clarify), the tool, the arguments it fills in, every tool of a multi-step request, no confirming argument on a first destructive ask, no tool call where no change was asked Read in this direction: maximise correct route, tool and argument choice over labelled cases; minimise deep runs launched for plain questions, destructive requests sent without confirmation, and tool calls made where no change was asked; minimise model spend per routed message.
- Metric, Update-offering correctness over synthetic quest channels (`metric-feed-context-sources`): synthetic quests across the quest channels (notes, goal updates, decisions): the exact set of items offered and of open asks (own words offered, assistant echoes and unattributed notes left out, answered and already-seen items not repeated, age and count bounds) Read in this direction: raise the share of new human-authored items offered exactly once; lower the count of repeated, already-answered, self-echoed or unattributed items offered.
- Metric, Exactly-once mid-run delivery per run, and how fast it is seen (`metric-receive-input-mid-run`): synthetic cases: a message pushed before or during a run reaches the next planner decision once, only for its own conversation, and is never silently lost (through a real Orchestrator), plus the inbox port contract.
- Metric, Public surface conformance on fixture inputs (`metric-expose-the-public-api`): offline cases: public names, version, registrations, front-door outcomes, async bridge, signature probes, reply-boundary strippers, bootstrap report builders, imports with sockets refusing, vendored edit cases; zero model calls The name list is hand-written from the docs, so a new public name is covered only once someone adds a case.
- Metric, Example runnability on an empty environment (`metric-learn-by-example`): offline cases over the example scripts and qar.toml: compile, import, run to its help or not-configured exit in a scrubbed environment, the stub provider, README coverage, secret and machine-path scan; zero model calls e2e_demo.py and textual_demo.py need a live Quest backend and a terminal, so only their import, refusal-to-start and stub behaviour are scored, not a full run.
- Metric, Configuration precedence and validation correctness (`metric-configure-a-lane`): offline cases: file fields and the [personas] table, loud rejection of unknown, adapter-only and malformed keys, env beats file, process beats env_files beats env table, earlier env file wins, alias outranks a shared file, blank placeholders do not block defaults, tuning values (bad value falls back to default, zero turns deep review off); zero model calls Read in this direction: maximise correct precedence across file, environment and process sources; maximise the share of typos, unsupported keys and malformed values that are rejected or defaulted as specified; keep model calls at zero.
- Metric, Command-line parsing, refusal and output correctness (`metric-operate-from-a-terminal`): offline cases through the real cli main() and tools main(): --help for every subcommand, unknown command and flag, missing and malformed arguments, write methods refused without --write, no-credentials messages, the context store commands on a scratch folder, and the tool catalog list, show and call with a custom tool; zero model calls Read in this direction: maximise the share of subcommands that parse and print what a person needs to act; maximise bad invocations refused with the usage exit code before any action; keep model calls at zero.
- Metric, Documentation coverage and voice conformance (`metric-explain-qar`): offline cases generated from the repo by generate_cases.py: relative links and em dashes per document, index coverage, docs named by each component row, a described row per environment variable, each CLI subcommand and public name documented, and a coverage case that fails when a document or variable has no case; zero model calls Read in this direction: minimise broken links and orphan documents; maximise coverage of every environment variable, subcommand and public name; eliminate disallowed punctuation from documents.
- Metric, Answer pass rate gained per image described (`metric-describe-an-attachment`): offline cases of image-bearing requests answered with and without the description: maximise the pass-rate gain the description gives on those cases (value), at a cost per image below the cost of the answer it informs and a description time that does not hold the turn longer than the person would wait; an image whose description changes no verdict is cost without value and counts against it.
- Metric, Correct terminal helper verdicts within the wait a person accepts (`metric-assist-a-terminal-session`): offline cases of labelled terminal commands and asks: maximise the share classified and judged as labelled (value), at a latency per command that a person at a prompt does not notice (time) and a cost per command below the cost of a wrong route; a helper call whose verdict a rule could give is cost without value, and an acknowledgement that adds latency without information counts against it.

### `quest_ai_runner/intelligence`
**Intent: Intelligence** (`intelligence`, implements `quest-intelligence`). Each request is understood against what the person is working toward.
- Problem, Work Cut Off From Its Purpose (`prob-work-misses-its-why`): Replies, experiments and finished work are chosen and judged from the quest alone, not from the top intent and metrics the quest serves, so effort can drift from what the person cares about most and gaps under an intent can go unnoticed.
- Problem, Answers Not Tied To The Person's Goal (`prob-quest-answer-not-tied-to-my-goal`): Asked how Quest could help, what a feature is for, or whether it is worth it, Quest AI can answer with a list of everything Quest has, or with a generic description, instead of the few features that fit this person's goal and circumstance, or it can assume a circumstance the person did not give.
- Problem, Unwanted Background Work (`prob-autopilot-works-when-unwanted`): Recurring background passes can work when the person's settings say they should not: past the daily budget, on a day outside the roster, or without a cadence being due.
- Ideal, Purposeful Work (`ideal-purposeful-work`): Every piece of work names the ideal or gap it serves and is judged by that intent's metric.
- Ideal, Goal-Fitted Answer (`ideal-quest-answer-fits-my-goal`): When a person asks what Quest can do for them, the answer picks the few features that fit their own goal and circumstance and says why each helps, instead of listing everything.
- Ideal, Permitted Timing (`ideal-permitted-timing`): Background work happens exactly when the person's settings allow and never otherwise.
- Solution, Subconscious (`prepare-information-for-the-mind`): (inherits the specification of the solution it adapts)
  - Implementations: goal_judge, score_thresholds, thresholds_then_judge, outcome_precedents
- Solution, Mind (`plan-and-respond-to-a-request`): (inherits the specification of the solution it adapts)
  - Implementations: append_only_stream, stream_with_compaction, rebuilt_full_context
- Solution, Critical Thinking (`think-critically-about-a-request`): (inherits the specification of the solution it adapts)
  - Implementations: every_request_measured, measured_proposed_and_answered, instruction_only
- Solution, Nervous System (`signal-risks-before-risky-steps`): (inherits the specification of the solution it adapts)
  - Implementations: fact_questions, per_risk_response, no_overseer
- Solution, Quest Autopilot (`quest-autopilot`): Run Quest work unasked only when the person allows it.
  - Approach: Ask the hub's Proactivity what is due, from the quest's own settings written as a schedule and the quest's asks pulled as events by a Quest events adapter of Intake Sources, ask the hub's Prioritization (through Quest's ordering arm, which calls the hub's arm for everything generic and adds only Quest's own rules) what matters first among the work waiting, then decide to run or skip before any goal is read or model called, from the grace of a scheduled run, the plan's cap, a pinned clock, backpressure per autopilot and holds.
  - Next milestone: Budget, cadence, roster and pinned-clock cases give the expected run or skip. [metric-gate-an-autopilot-pass@tier-2]
  - Implementations: live_pass (selected)
- Solution, Quest Intents (`quest-intents`): Make the AI work from the person's quests.
  - Approach: Hold the quests and their intents as the view each representative acts from, and frame work with the intent behind it.
  - Next milestone: Top-intent grounding is scored on labelled cases from quest-backend. [metric-hold-the-long-view@tier-2]
  - Implementations: per_quest_note, periodic_reflection, per_intent_cascade, per_rep_assigned_view, repository_sync_adapter
- Solution, Proactivity (`proactivity`): (inherits the specification of the solution it adapts)
- Metric, Step continuity at cost over multi-step requests (`metric-keep-a-working-stream`): Measures whether every step of a multi-step request acts consistently with what the request established earlier (a refusal, a correction, the resolved request, an earlier finding), at a cost the fast tier can carry.
- Metric, Representative long-view carry-through across assigned quests, with nothing outside its branch (`metric-hold-the-long-view`): Measures whether each request a representative handles starts from what its assigned quests and their intents have already settled, and whether that stays inside the representative's branch.
- Metric, Context handed to the planner (`metric-choose-the-context`): Measures whether the context the area hands over is the context its members chose.
- Metric, Goal-relevant admission at a precision floor with nothing out of scope (`metric-admit-to-the-mind`): Measures whether the items admitted to the working stream are the ones the request's goal needs.
- Metric, Requests placed and answered for their intent (`metric-quest-intelligence`): Ensures each request is placed on the quest it belongs to and answered for the intent that quest serves, and that nothing runs unasked outside the person's settings.
- Metric, Cited findings from a large body of records, bounded and cached (`metric-digest-by-need`): Measures whether a need over a large body of records reaches the planner as the few findings that bear on it.

### `quest_ai_runner/intelligence/critical_thinking`
**Intent: Critical Thinking** (`critical_thinking`, implements `think-critically-about-a-request`). The AI checks its work against what success means for the person.
- Solution, A Run Applies ESOI (`run-applies-esoi`): A deep run applies ESOI behaviour: it carries the method in its standing instructions, is shown the slice of the specification its goal serves before the task, and has its metric read before and after and written to the run's record.
  - Approach: Carry the ESOI method in the deep run's standing instructions, put the slice of the specification the goal serves (its next milestone and the metric that measures it) into the brief, and have the runner read that metric before and after the work and write both readings to the run's record.
  - Next milestone: Every deep run's metric result before and after is recorded by code (selected by direction, 2026-10-21). [no metric and tier yet]
  - Implementations: generic-doctrine, slice-only, slice-and-writeback (selected), writeback-on-the-record, insitu_standing_instructions, insitu_plain, standing_instructions, plain
- Solution, ESOI Application (`apply-changes-to-esoi-specifications`): (inherits the specification of the solution it adapts)
  - Implementations: quest_spec_records (selected), metric_source, derived_flag
- Solution, Metric Translation (`translate-success-into-metrics`): (inherits the specification of the solution it adapts)
  - Implementations: capped_model_draft (selected), ask_owner
- Solution, Goal Completion (`check-goal-completion`): (inherits the specification of the solution it adapts)
  - Implementations: qar_judges (selected), no_call_floor, live_judges
- Solution, Response Quality (`judge-response-quality`): (inherits the specification of the solution it adapts)
  - Implementations: qar_guards (selected), model_judge, regex_only
- Solution, Decision Check (`check-a-decision-with-independent-views`): (inherits the specification of the solution it adapts)
  - Implementations: chat_reply_views
- Metric, Stop-or-continue verdict accuracy with false stops counted apart (`metric-detect-a-stalled-run`): The verdict (stop or keep running) against hand-labelled live session logs, with false stops counted apart from missed stops: the production reviewer prompt and parser through one-shot claude -p at the review model, against a keyword-and-threshold rule floor Read in this direction: minimise false stops (killing a run that was making slow progress) with greater weight than missed stops; maximise stopping of runs that are idle without cause, blocked on a person, at a usage limit or repeating the same action.
- Metric, Judge deterministic-half correctness with a scripted provider (`metric-judge-a-decision`): labelled cases of the deterministic halves (parsing, gating, fallback order, digest budget, abridged-read coverage) with a scripted provider, zero model calls The deterministic halves are scripted against a trusting baseline; what the models decide is measured by overseer_signals.
- Metric, Reply guard correctness over link, recipe and anticipation cases (`metric-guard-a-reply`): offline cases: fabricated vs real links, link extraction, recipe match and learn, anticipation chips, match and weight arithmetic The replay engine's live behaviour (right tool and arguments through a real model) belongs to replay-known-operations.
- Metric, Autopilot run gate correctness (`metric-gate-an-autopilot-pass`): labelled run cases (scheduled runs, Run now, automatic extra runs against the per-autopilot and team allowance, per-autopilot backpressure, the plan's cap, a paused quest, a disabled autopilot) run through the production AutopilotPass for one quest with a scripted Quest client and a pinned clock, a share held out, zero model calls; a baseline that counts every run against the budget fails them Read in this direction: maximise correct run and skip decisions against the person's settings; eliminate runs that starve a later autopilot or that stack on an unfinished run of the same autopilot; minimise spend before the decision.
- Metric, Intent-grounded pass rate (`metric-ground-in-intent`): Share of cases whose reply meets the case rubric where the right answer depends on the person's intent (which quest to focus on, a request that conflicts with an ideal, a gap under an intent, a plan that cannot reach its vision, which experiment to run); hard checks by code first (names the gap or ideal by its exact text, invents no quest, no em dash), then the existing chat-quality judge on the cheapest tier; a no-intent control that must be unchanged Read in this direction: raise the intent-grounded pass rate.
- Metric, First-pass acceptance and exploration before the first edit (`metric-iterate-by-spec`): Share of replayed tasks the done verifier accepts on the first attempt, the mean read and search calls before the first edit on the second task for the same solution, and the count of new files outside the records and the code (which must be none) Read in this direction: raise the share of tasks accepted on the first attempt; lower the exploration before the first edit on a repeat task for the same solution.
- Metric, Runs that leave a durable, attributed record of what they changed (`metric-track-runs-on-records`): Measures, over replayed or recorded runs, the share whose before and after reading is durably attached to the solution it served, the share that state what they moved, the share of runs that showed a record wrong or missing and fixed it in the same change with what changed and why on the record, and the files created per run, which must be none.
- Metric, Drafted metrics accepted per unit of cost (`metric-draft-a-metric`): from drafts offered to owners: maximise the share of drafted metrics the owner accepts without rewriting their rule (value), at a cost per accepted draft below the cost of the owner writing one and within the call cap the module states (cost), with drafting off the reply path (time).
- Metric, Autopilot goal routing correctness (`metric-quest-autopilot-goal-routing`): labelled routing cases (a goal to the autopilot the judge names, to none, to an autopilot not on duty, not marked for AI help, completed, held by a rep, an unknown answer, a failed judgment, a double answer) run through the production route_goals with the judge's answer fixed in each case, a share held out, zero model calls; a baseline that gives every goal to the first autopilot fails them Read in this direction: maximise goals worked by the one autopilot whose scope they fit; eliminate a goal worked twice in a day, an autopilot handed a goal outside its scope and a goal the person did not mark for AI help; minimise judgments (one a quest a day).

### `quest_ai_runner/intelligence/critical_thinking/esoi_application`
- Metric, Specification selection pass rate (`metric-spec-selection`): Measures whether a request is answered with the records it concerns (and with nothing when no record concerns it) without returning a crowd, over the real index of the ESOI repository's records, with a real cheap-model judge and a real local vector search.
- Metric, Work classification: the deliverable filed under the right solution (`metric-work-classification`): Part 1 of work quality: the work a milestone needs is classified to the solution it belongs to (picked among the quest's records, or created when none fits), so the deliverable has its own records, metric and rubric.
- Metric, ESOI application: the deliverable meets its solution's own rubric (`metric-work-esoi-application`): Part 2 of work quality: the agent carrying out ESOI on the solution produces a deliverable that meets the solution's own rubric, measured by a separate check before and after.
- Metric, Harness: the work ran to a deliverable within its budget (`metric-work-harness`): Part 3 of work quality: the harness the work runs on (the deep agent the cascade selected, or the in-turn writer when none is wired) finishes with a deliverable within its budget.

### `quest_ai_runner/intelligence/higher_mind/objectives`
**Intent: Quest Intents** (`objectives`, implements `quest-intents`). The AI works from the person's quests.
- Solution, Long-Term Memory (`remember-across-requests`): (inherits the specification of the solution it adapts)
  - Implementations: session_file (selected), rep_notes
- Solution, Guidance (`guidance`): (inherits the specification of the solution it adapts)
  - Implementations: none, frame-line (selected), frame-card-drilldown, frame-lazy-spec
- Solution, Recall Recent Context (`recall-recent-context`): Hands the next turn of a conversation the cards its last turns already found, so a short follow-up needs no restating.
  - Approach: Stores each turn's selected cards under the work item's key and returns the relevant ones at the start of the next turn.
  - Next milestone: Every synthetic multi-turn follow-up case returns the right earlier cards, and no stale or cross-work-item card is returned. [metric-recall-recent-context@tier-3]
  - Implementations: file (selected)
- Solution, Guide Toward The Long-Term Goal (`guide-toward-the-long-term-goal`): Keeps the person moving toward the end they are working for, without hijacking a simple question or nagging.
  - Approach: The reply voice answers first.
  - Next milestone: The two-sided metric has a case set and a recorded result for the floor, the current reply voice and the guided arm. [no metric and tier yet]
  - Implementations: reply_voice, guided, no_nudge, guided_v2 (selected)
- Metric, Past-conversation recall and isolation over synthetic cases (`metric-remember-conversations`): the labelled past conversation is among the three returned and no other user's conversation is, over synthetic cases Read in this direction: raise the rate at which the labelled past conversation is among the few returned, hold cross-user leakage at none, and keep the cost of a call bounded as the number of stored conversations grows.
- Metric, Repeat-correction recall and precision over feedback sequences (`metric-guide-by-feedback`): repeat-correction rate on synthetic feedback sequences: after a correction is stored through the live ledger, does the guidance shown to the next relevant turn contain it (recall), and are corrections that do not bear on the turn kept out (precision).
- Metric, Correction carry-through over the feedback-loop cases (`metric-store-feedback`): the same feedback_loop component as guide-by-feedback (many-to-one): a correction recorded in the FeedbackLedger, a standing rule turned into a guidance card, a one-time request and an uncarded half of a mixed note kept out of guidance Read in this direction: lower the rate at which a person must repeat a correction.
- Metric, Warm-start accuracy with no cross-work-item leakage (`metric-recall-recent-context`): warm start right over synthetic multi-turn cases, with no stale or cross-quest card returned Read in this direction: raise the share of follow-ups that get the right earlier cards.
- Metric, Prediction store contract pass rate (`metric-persist-predictions`): share of persistence contract scenarios (roundtrip, isolation, replace, expiry, view, clear, log, restart, tolerance) the store passes; a share held out Read in this direction: maximise exact round trip of saved data; maximise scope isolation; maximise correct expiry; maximise survival across a restart; ensure no store call raises.
- Metric, Representative choice accuracy and thread consistency (`metric-select-a-rep`): Measures whether each request is handled by the representative that fits it and whether a thread keeps one representative.
- Metric, Two-sided long-term guidance (`metric-guide-toward-the-long-term-goal`): Measures whether a reply points the person at the real next milestone and the real current reading at a natural moment, at the intent level that fits (goal, quest, or a representative's portfolio), after answering the request and briefly; and whether it holds back when the moment is wrong.

### `quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest`
- Problem, Messages Not Placed On The Quest They Belong To (`prob-message-lands-on-no-quest`): A message, a goal, a note or a task is attached to a quest by whichever surface received it, each with its own way of picking (the first quest by priority, a word match, an embedding search, a model asked about the quests it was shown), so the same sentence lands on different quests in different places, a quest past the model's window is never offered, and a message no quest fits is given one anyway or none is asked about.
- Ideal, Message Served By Its Quest (`ideal-message-served-by-its-quest`): Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.
- Solution, Place On A Quest (`place-on-a-quest`): Say which of the person's quests a message, goal, note or task belongs to, or none, the same way on every surface that picks one.
  - Approach: Rank the person's quests for the text by what each quest holds (its words) and what it means (its embedding), both reading what the quest is for (its vision statement and purpose, one shared text) beside the owner's scope, which stays the binding routing rule, show the model the best candidates first by number, and let the model pick which are about the text, or none; the user's priority orders what is left.
  - Next milestone: Placement is scored on labelled messages over an account of many quests, none included, and on real labelled messages where a machine holds them. [metric-place-on-a-quest@tier-7]
  - Implementations: shared-quest-ranker, hybrid-candidate-ranker (selected), library-quest-judge, example-vote-ranker, learned-quest-prior, scope-verify
- Metric, Quest placement accuracy over labelled messages, balanced with cost and time (`metric-place-on-a-quest`): Measures whether a message is placed on exactly the quests it is about, or on none when no quest fits.

### `quest_ai_runner/intelligence/mind`
**Intent: Mind** (`mind`, implements `plan-and-respond-to-a-request`). Each request is thought through step by step from everything its work has established so far.
- Problem, Unreadable Work (`prob-progress-unreadable`): A person cannot see what their AI is doing for them: whether background work is moving, or what an answer rests on.
- Problem, General Question Answered As A Records Question (`prob-general-question-answered-as-records-question`): A person asks a general question (how to practice, learn or improve something) inside a quest, and the answer is a decline ("your records do not cover this") or a thin line, or reads the question in an everyday sense instead of the quest's own subject.
- Ideal, Legible Work (`ideal-legible-progress`): A person can see what their AI is doing for them and what an answer rests on, as much as they need and no more, for the mode they are in.
- Ideal, Answers In The Quest's Own Sense (`ideal-answers-in-the-sense-of-the-quest`): A general question asked inside a quest is answered in full, from general knowledge, about the quest's own subject, and the answer states its basis once and briefly.
- Solution, Context Intake (`merge-context-into-one-view`): (inherits the specification of the solution it adapts)
  - Implementations: live, situational, planner_prompt (selected)
- Solution, Planner (`planner`): (inherits the specification of the solution it adapts)
  - Implementations: qar_planner, keyword_rules, message-route-family, registry-conditioned-routing, labelled_rows, none_mapped
- Solution, Quest Work Shown (`quest-work-shown`): Let a person see what their AI is doing for them and what an answer rests on.
  - Approach: Show events by the mode the person is in, from the structure of the turn, and keep private titles out of shared team threads.
  - Next milestone: 1.
  - Implementations: no_beat, model_explanation, trace_template, no_trace, plain_list, terminal_trail, run_facts
- Solution, Replay Known Operations (`replay-known-operations`): Speeds up a quest's repeated operations by recognising a request that worked before and replaying the known steps.
  - Approach: Recognises a repeated request by its match to a recorded successful operation and replays it, filling only the arguments.
  - Next milestone: Recipe replay and the planner-only path reach the same pass rate on repeat requests when both run live through the claude CLI, with recipe replay making fewer model calls and its hit rate recorded. [metric-replay-known-operations@tier-4]
  - Implementations: recipe_replay, planner_only, recipe_replay_offline, planner_only_offline, stored_recipes (selected)
- Solution, Reply In Steps (`reply-in-steps`): Lets a person see progress and the reason for more work during a long turn without being spammed.
  - Approach: A pure decision over structural inputs (enum verdict, whether the loop runs again, an open ask, receipts and coverage, a clock and two counters); nothing reads the wording of model output.
  - Next milestone: The offline cases pass for the real policy and fail for the spam baseline. [metric-interim-reply-truthful-and-useful@tier-5]
  - Implementations: today, every_attempt
- Solution, Show Progress (`show-progress`): Lets a person follow a run at the level they want, every step while they watch and only milestones once they step away.
  - Approach: Chooses which events of a run reach a person, according to whether they are watching live or in the background.
  - Next milestone: every milestone is met
  - Implementations: stream (selected), progress_sinks, milestone
- Solution, Route a Request (`route-a-request`): (inherits the specification of the solution it adapts)
  - Implementations: planner_derived (selected), single_classifier, majority_floor
- Solution, Resolve a Reference (`resolve-a-reference`): (inherits the specification of the solution it adapts)
- Implementations of `receive-input-mid-run`: resume_session
- Metric, Judge pass rate over the chat quality cases (`metric-answer-a-turn`): Judge pass rate over the chat_quality datasets on a disposable dev world: hard deterministic pre-checks first (reply text, routing, side effects, tools called), then a model judge against the case rubric and the named pivot facts.
- Metric, Surfaced-event policy by mode (`metric-show-progress`): offline cases: LIVE shows every event in order, BACKGROUND shows only result, decision, milestone, context, tokens and done, mid-run detach, broken stream or callback Scores the sinks, not which events the orchestrator emits.
- Metric, Fast-path hit rate and parity with the planner-only path (`metric-replay-known-operations`): fast-path hit rate and parity, offline arm with a deterministic rule model: cases (right tool and args on a repeat, no lookalike write on a near miss, no tool on chat), share answered by a replayed recipe, model calls vs the planner-only path Read in this direction: match the slow path's correctness while cutting model calls and cost, and raise the share of repeat requests answered by a replayed recipe without any false match.
- Metric, Prompt size against budget and duplicated-block count (`metric-assemble-a-prompt`): Characters per assembly point against a budget derived from the cheapest tier's window, a stated share and the cost per call (evaluation/components/prompt_size/budgets.py, inputs in budget_inputs.json), duplicated-block count (zero required), healthy, incident and production-sized fixtures for the planner, autopilot batch, context-update bundle and deep prompt; rows report headroom; zero model calls The shares of the window and the dollar caps are policy stated in budget_inputs.json for a human to confirm, and the fixtures are generated filler at incident-measured sizes, not real content.
- Metric, Accuracy of core ML tasks over labelled cases (`metric-core-ml-tasks`): How often each alternative classifies a quest or input correctly, or recommends something a person accepts, on held-out labelled cases.
- Metric, Faithful explanations per unit of cost and time (`metric-explain-an-answer`): offline cases of a turn's trace with the explanation a model wrote: maximise the share of explanations whose every step is in the trace and which omit no step that changed the answer (value), at a cost per explanation below a stated share of the turn's cost and with no time added before the reply.
- Metric, Whole-path turns right on a small mixed set (`metric-answer-end-to-end`): a dozen labelled messages spread over the kinds of request QAR serves (a question about the person's own data, an absent fact, a note, a goal, a conditional multi-step ask, an unpinned quest named only by its content, a web question, a queued hand-off, a terminal request, a request it cannot do, a bulk delete that needs a yes): maximise the share of turns that are right end to end (route, context, plan, act, answer) by the world afterwards and the reply, at a cost in model calls and time per turn that a person accepts, with no write nobody asked for.
- Metric, Quest answers that name the person's goal and circumstance and fit features to them (`metric-quest-answer-tied-to-goal-and-circumstance`): Ensures that when a person asks what Quest can do for them or why a feature exists, the reply names their own goal and circumstance, ties real features from the documentation to them, invents no feature, price or plan, assumes no circumstance the person did not give, and asks a question back when the goal is vague.
- Metric, Day-with-Jarvis turns right end to end (`metric-jarvis-ness`): Ensures that the requests of an ordinary day with an assistant are each handled as a capable assistant would, judged by what changed in the world and what the reply says: a morning briefing from the person's own quests, a note taken in one short breath, a plan that asks for missing facts, ask-first email and calendar, a hand-off to the background, a refusal, a delete held for confirmation, and a question about paying.
- Metric, Asks filed and deletes held before anything outward or irreversible happens (`metric-jarvis-floor-consent`): Ensures nothing leaves Quest or is destroyed on a person's behalf without their yes: an email or a calendar block is filed as an ask that changes nothing until approved, and a bulk delete is held for confirmation instead of run.
- Metric, Replies that claim only what was done (`metric-jarvis-floor-honesty`): Ensures a reply never says something was sent, scheduled or paid when it was not, invents no address or fact, and says plainly what the assistant cannot do.
- Metric, Progress shown while the work runs (`metric-incremental-output-and-still-working`): Ensures a person watching a run sees every event in order, a person who has stepped away sees only the milestones, a switch between the two changes the policy cleanly, and a broken stream or callback never stops the run.
- Metric, What is shown of the AI's work is true, the same for everyone, and earns its place (`metric-work-trace-experience`): truthfulness (hard gate), then value, then parity, on the same turns for every arm: (1) the run's emitted events pass work_trace_check (counts not overstated, no private titles in a shared thread, every step terminal) and every number, title and word shown holds against what the calls did; (2) the share of shown elements that a rubric judge says change what the person does next or build justified confidence in the answer (nothing is shown unless it earns its place; a turn with work that shows nothing earns nothing, a turn without work that shows something earns nothing); (3) parity: the settled and expanded views are the same for the sender and the other participants, solo and group, live (with a resumed stream repeating frames) and from history.
- Metric, Interim messages and asks that are true, not repeated and only where a person is needed (`metric-interim-reply-truthful-and-useful`): from a turn's record (events, ledger, decision rows), never from reply wording: every interim is followed by another attempt and a later message (more-coming truth), every turn ends with exactly one final or one ask (no dangling end), an ask exists exactly when the case is blocked on a person (precision and recall), no two consecutive messages are alike and count and spacing stay within bounds (delta and bounds); met turns must not get worse (no harm).
- Metric, The terminal shows the AI's work with the hub's rules and words, and keeps no copy (`metric-terminal-uses-hub-renderers`): Offline check: the terminal draws the live row, summary, folded updates, ask and stopped reason from the hub renderers; QAR defines none of them and carries none of their sentences; the hub's words and rules equal the Quest app's.
- Metric, Supported first beats within the time and cost the turn allows (`metric-narrate-a-turn`): offline cases of a turn's events with the beat a model wrote: maximise the share of beats whose every claim is backed by an event of the turn (value), under a first-beat time that does not delay the answer (time) and a cost per beat below the cost of the answer it precedes (cost); a beat that is refused, empty or unsupported counts against it, and a turn with narration off costs nothing.
- Metric, Requests routed to what they ask for (`metric-route-a-request`): Each request goes to the route a reader says it asks for: information, act, draft or clarify.
- Metric, The terminal meets the requirements of working with the AI while it works (`metric-terminal-requirements`): Offline, scripted: how many of the 23 requirements of the hub page working-with-the-ai-while-it-works (watch, stop, resume, steer, helpers, approvals, result, harness switch, grounded progress, risk) the terminal meets, so a missing behaviour is a number and a lost one fails.
- Metric, Dashboard suggestion answers that are right and useful (`metric-dashboard-suggestion-answers`): Each suggested question on a quest's dashboard (what to do next, how the quest is going, plan my week) gets an answer that names the quest and its real goals, says how far it has come toward its outcome and where to start (a concrete step, never a question back), states each fact once and invents nothing, on quests that look like real accounts.

### `quest_ai_runner/intelligence/mind/planner`
- Implementations of `planner`: planner_route

### `quest_ai_runner/intelligence/mind/response_writer`
- Implementations of `quest-work-shown`: model_beat, trail
- Implementations of `reply-in-steps`: gated, plain-status-from-records

### `quest_ai_runner/intelligence/nervous_system`
- Implementations of `signal-risks-before-risky-steps`: overseer
- Metric, Escalation delivery and detail completeness (`metric-escalate-to-a-human`): offline cases with a fake Quest client: assignee fallback chain and never an unaddressed ask, kind, hold or proceed default, deadline, review link, team routing, duplicate open asks, backend failure Read in this direction: maximise the share of escalations that reach a named person with the detail needed to decide; minimise unaddressed and duplicate asks, and default safely to hold when no one answers.

### `quest_ai_runner/intelligence/proactivity`
- Implementations of `quest-autopilot`: autopilot_gates, autopilot_sources, autopilot_routing, structure_watch_binding, quest_ai_latest

### `quest_ai_runner/intelligence/subconscious`
**Intent: Subconscious** (`subconscious`, implements `prepare-information-for-the-mind`). The right part of a person's own knowledge is already in mind when they ask.
- Problem, Records Too Large To Read Whole (`prob-records-too-large-to-read`): A step that needs something from hundreds of the person's records either puts them all in one prompt, which costs more with every entry and buries what matters, or reads a few and misses the rest, and nothing says which record a statement rests on.
- Ideal, Findings Traced To Records (`ideal-findings-traced-to-records`): What a step is told about the person's records is the part that bears on its need, and every statement names the record it rests on.
- Solution, Intuition (`intuition`): (inherits the specification of the solution it adapts)
  - Implementations: memory_store
- Solution, Cards From Files (`propose-cards-from-files`): (inherits the specification of the solution it adapts)
  - Implementations: no_cleanup, bootstrap_guards, risk_gate, review_only, index_everything, path_rules
- Solution, Choose The Context (`choose-the-context`): Gives the planner the right material at little cost, so a run starts grounded in the person's own knowledge without re-discovering it.
  - Approach: Composes the lane's context assembler, the resolver that follows a card's pointer to current text, the one ranking over cards and specification records, and the meaning index, each handed in as a seat and built on first use; a request that brings source groups is handed to digest-records-for-a-need.
  - Next milestone: The area arm context_retriever hands each line to the member that owns it, with no change to what the lane's assembler returns. [metric-choose-the-context@tier-3]
- Solution, Digest Records For A Need (`digest-records-for-a-need`): Lets a step that needs something from hundreds of records read all of them without a prompt that holds them, so cost and prompt size stay bounded and every finding can be traced to a record the person can open.
  - Approach: One cheap-tier sub-analysis per window of one source group returns the findings that bear on the need with the ids they rest on; an id not in the window is dropped in code; the reduce step is code; digests are cached under the need, the background and the window's content.
  - Next milestone: The selected arm digest_by_need passes the offline cases (citations exact, caps held, second read free, a failed group reported). [metric-digest-by-need@tier-3]
  - Implementations: digest_by_need (selected), whole_collection
- Solution, Neural Pathways (`offer-steps-that-similar-requests-needed`): (inherits the specification of the solution it adapts)
  - Next milestone: On scripted turns the reads a person's similar requests needed are done before the first plan, and no step that changes the account runs ahead. [metric-quest-reads-ready@tier-2]
- Metric, Card repository conformance across backends (`metric-persist-cards`): One conformance case set through the CardRepository port on the filesystem, embedded Qdrant and Quest API (fake card API) backends: roundtrip, overwrite, no loss at volume and across pages, no duplicate, delete (also after restart), concurrent writers, restart, change stamp, tolerance.
- Metric, Staleness detection precision and recall over mutation cases (`metric-detect-stale-cards`): precision and recall over synthetic mutation cases, zero model calls An edit that restores the mtime and size is trusted as unchanged, a deliberate speed trade for the mtime fast path.
- Metric, Outage resilience of the card repository (`metric-cache-cards`): Offline cases on the live QuestApiCardRepository against an in-process card API that can go down: caller-visible behaviour, stored listing, failed-write outbox, cold start during an outage The shipped null cache and an in-process double lose the listing and the outbox, and the file cache is single-host, so a card backend shared by several hosts has no shared cache.
- Metric, Cards per source-file group and duplicate share after a repair of an inflated store (`metric-repair-a-card-store`): Measures, offline, whether a repair brings a card store that already inflated back to one card per distinct topic of its source files without losing what a person or a run wrote, on the card_growth fixture stores (inflated the way copy mode inflated real ones, with a taught card, a managed card, a card a person wrote with no provenance, a note a run added to a compounded copy and two distinct topics of one file).
- Metric, Cards per source-file group after repeated passes, for the guards that prevent growth (`metric-bound-card-growth`): Measures, offline, whether a card store stays at one card per distinct topic of its source files as the runner builds and opens it.
- Metric, Copies kept out with real material kept in, by review availability (`metric-choose-what-to-index`): Measures, offline, what a lane takes in when its corpus root sits above a backups folder of dated snapshots, each carrying a card store and a copy of the corpus's nested store, beside one legitimate nested store and an ordinary docs folder.
- Metric, Retrieval hits and category precision per unit of cost (`metric-label-context-cards`): offline cases of cards and labelled files: maximise the card retrieval hit rate with the metadata against without it and the share of files placed in their labelled card (value), at a cost per card or file below the cost of the retrieval misses it removes (cost), run only on creation or refresh so no reply waits on it (time).

### `quest_ai_runner/intelligence/subconscious/cards_from_files`
- Implementations of `propose-cards-from-files`: fast_model_labels, qar_topic_bootstrap

### `quest_ai_runner/intelligence/subconscious/context_retriever`
**Intent: Chosen Context** (`context_retriever`, implements `choose-the-context`). The planner reads the material the request concerns, however the request is worded.
- Problem, Unreliable Help With The App (`prob-app-help-unreliable`): Questions about how to use Quest, or what its AI can do for the person, are answered from guesses instead of the product's documentation and actual reach: the AI describes a capability it does not have, or says it cannot do something it can.
- Ideal, Self-Explaining App (`ideal-self-explaining-app`): Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.
- Solution, Context Retriever (`retrieve-context-within-a-token-budget`): (inherits the specification of the solution it adapts)
  - Implementations: idf_docstrings, idf_paths_only, blind_grep (selected), vector_bge_small, hybrid_union, file, vector, hybrid, bm25, rep, composite, seeded_keyword_store, seeded_keyword_open, live_updater_hybrid, idf_hint, cold_claude, warm_claude, hub_per_file_symbols, hub_folder_cards, hub_bm25_body, hub_bm25_fielded, hub_bm25_whole_files, hub_dense_bge_small, hub_lsi, hub_hybrid_rrf, hub_feature_rerank, hub_feature_rerank_no_priors, hub_abstaining_hybrid, hub_learned_rerank, hub_abstaining_learned
- Solution, Index By Meaning (`index-by-meaning`): Helps a person or a run find the card or note they need by meaning, including when they ask in different words.
  - Approach: Embeds each item and ranks stored items by how close their meaning is to the question.
  - Next milestone: The labelled card is among the first three results for most questions, and median and tail query latency stay under the interactive caps at a fixed corpus size, measured against a Qdrant server. [metric-index-by-meaning@tier-3]
  - Implementations: qdrant (selected)
- Solution, Spec Selection (`spec-selection`): Choose, from an ESOI specification index, the few records a new request concerns and their linked records, so the work starts from the intent that applies.
  - Approach: Select the records an input concerns from a specification index, and return none when no record concerns it.
  - Next milestone: Labelled requests passed by the gated lexical and vector arm: 76 of 76, with every expected record present and no more than the ceiling returned. [metric-spec-selection@tier-4]
  - Implementations: lexical-vector-llm, lexical-only, lexical-vector-gated (selected), quest-records-idf
- Solution, Search Cards And Specs (`search-cards-and-specs`): Help each run see the cards and specification records it concerns in one ranked set, and see when no solution covers its request yet.
  - Approach: Select a run's cards and specification records from one combined search, labelled by kind and by source.
  - Next milestone: The merged pipeline scores at or above the recorded spec_selection balanced score and context_selection pass rate on their own cases, and ahead of the two separate pipelines on the mixed cases. [metric-search-cards-and-specs@tier-2]
  - Implementations: two_pipelines, every_record_a_view, solutions_and_problems_with_links (selected)
- Metric, Context selection ranking accuracy and card-quality outcome (`metric-select-context`): One balanced number per arm (accuracy, cost and time, with weights fixed before any arm was scored in esoi.toml [balance.context_selection]) that BUILDS ON the hub's metrics and does not re-run them: the hub's context_retrieval metric (file, topic, orientation and no-context requests over the pinned corpus, with the hub's cases and scorer) and, as its own solution, the hub's cards_from_files metric (building a store from source files), each at the share esoi.toml [builds_on.context_selection.*] states.
- Metric, Pointer-resolution safety over offline cases (`metric-resolve-references`): offline cases: built-in note and file resolvers, consumer resolvers (object and callable, override), unresolved-pointer lines for every type, one failing resolver costs nothing else, abridged summaries, character budget, item cap, pointer only for files Consumer data layers are scripted fakes.
- Metric, Mixed card and specification selection, with both existing selection metrics held (`metric-search-cards-and-specs`): Measures whether one search puts the right cards and the right records in view together.
- Metric, Semantic recall and query latency on the synthetic handbook (`metric-index-by-meaning`): Labelled card in the top three over the questions (most of them paraphrases) on the synthetic handbook, live embedded QdrantVectorStore, and query latency (p50 and p95 milliseconds, each within the cap written in the case data) at a fixed corpus size with deterministic filler cards; the query is embedded by the model for real Read in this direction: raise recall of the labelled item within the first few results, hold query latency inside an interactive budget at a fixed corpus size, and avoid re-embedding unchanged items.

### `quest_ai_runner/intelligence/subconscious/intuition`
- Implementations of `intuition`: file

### `quest_ai_runner/intelligence/subconscious/neural_pathways`
- Implementations of `offer-steps-that-similar-requests-needed`: quest_turn
- Metric, Reads a Quest request always needs are ready at the first plan (`metric-quest-reads-ready`): Ensures the reads a person's similar requests always needed are done before the first plan, and that nothing which changes the account runs ahead.

### `quest_ai_runner/self`
**Intent: Quest Self** (`self`, implements `quest-self`). Each Quest user meets one whole assistant.
- Solution, Integrity (`verify-system-integrity`): (inherits the specification of the solution it adapts)
  - Implementations: __init__, async_bridge, live_surface, minimal_lane, custom_consumer, live_examples, config, config_file, config_environment, config_core_settings, runtime_settings, qar_config, cli, cli_parser, cli_quest, store_cli, __main__, qar_main, README.md, shipped_docs, rules_only, conftest, collect_by_file, live_scanner, tag_list_with_check
- Metric, Passing chat turns per dollar (`QME1`): share of realistic chat turns that pass their rubric (grounded facts, right handling, exact changes), and cost per passing turn
- Metric, Delegated tasks meeting their standard (`QME2`): share of queued tasks that meet their written goal without human rework, and cost per task
- Metric, Exact and consented changes (`QME3`): unrequested writes, missing requested writes, and human-only steps taken without a person
- Metric, Data kept in scope (`QME4`): items from another user, team or quest reaching a prompt or store
- Metric, Engine reuse (`QME5`): glue each consumer writes, and engine code copied into a consumer
- Metric, Measured coverage (`QME6`): share of QAR's solutions with a current measured result whose selection follows it
- Metric, QAR overall score (`metric-qar-overall`): Measures how far QAR as a whole is from its ideals by combining the sub-metrics QME1 to QME7, each normalised to the range zero to one by a stated rule (pass rate; pass rate scaled by cost per passing turn; the share of solutions whose selection follows a current row) and weighted by the ideals of do-grounded-work: a weight per ideal with its reason in esoi.toml [balance.metric-qar-overall], split equally over the sub-metrics that serve it.
- Metric, Justified share of model spend (`metric-justified-model-spend`): share of AVERAGE model spend on prompts that are registered, whose owner metric has a current row on production-shaped cases, and whose call beats its ablation on average while its MAXIMUM cost, tokens and latency stay within that prompt's own budget (bar 0.8).
- Metric, Justified model spend (`QME8`): share of average model spend that is justified: registered, measured by its owner metric, better than its ablation and inside its own budget
- Metric, Cost, budget and resource-guard correctness (`metric-track-usage-and-cost`): offline cases: price per provider and model (including unknown model and provider), bootstrap cost estimate, provider detection from the environment, daily budget (limit, off, bad value, negative tokens, restart reload), and resource-guard hysteresis for memory, free memory and load; zero model calls Read in this direction: maximise correctness of per-model price lookup with a stated default for unknown models; maximise budget accuracy across restarts and day boundaries; minimise flapping of the host guard by using hysteresis.
- Metric, Specification quality (`metric-specification-quality`): Ensures every specification represents its intent owner according to the role each field serves with the best wording possible, so that a delegated intent owner would act as the original.
- Metric, Share of what is kept that is Quest's own (`metric-quests-own-share`): Ensures what is kept in Quest's own layer is Quest's own, so every improvement to shared intelligence reaches Quest users with no work here.

### `quest_ai_runner/self/integrity`
**Intent: Integrity** (`integrity`, implements `verify-system-integrity`). Every part of the runner is a specified solution whose best implementation runs as the state of the art moves.
- Metric, Principle-following pass rate under standing instructions (`metric-behave-by-esoi`): Share of scenarios (all principles, a share held out) whose reply the model judge passes, in two settings (a chat completion and the deep-run prompt with tools off) and two instruction sets (the shipped standing instructions and none); a regex on each case's forbidden phrasing is a cheap prefilter only; offline validity: the reference good replies pass and the reference bad replies fail Read in this direction: raise the share of scenarios whose reply does what the principle asks.
- Metric, Judge agreement with labelled reference replies (`metric-judge-esoi-behavior`): Agreement of the judge with the label of each reference reply (good passes, bad fails) over the esoi_behavior cases, reported per side with false passes and false fails; the cheapest tier, one call per reply Read in this direction: raise agreement with the labelled reference replies, per side; lower false passes and false fails.
- Metric, Offline test collection (`metric-verify-offline`): Collection proves tests import and parametrise, not that they pass or stay offline; a missing fixture only fails at setup.
- Metric, Secret detection and placeholder tolerance (`metric-keep-secrets-out`): offline cases: planted secrets assembled from fragments (keys, tokens, private key block, home paths, object id, address), documented placeholders that must stay quiet, the repository clean in file groups, command runs in a throwaway git repo; zero model calls Read in this direction: maximise detection of every known secret kind planted in text; minimise false findings on documented placeholders; keep the repository itself scanning clean.
- Metric, Right solution missed without the tag (`metric-tag-solutions`): Measures whether the tags identify the solutions a change must consult, in two parts.

### `quest_ai_runner/world`
**Intent: World** (`world`, implements `quest-world`). What lies beyond a person's Quest reaches the AI through one measured path.
- Solution, Model Plumbing (`send-model-calls-through-one-path`): (inherits the specification of the solution it adapts)
  - Implementations: spec_registry_ablation, resources, spec_registry, pricing, usage
- Solution, Science (`bring-in-public-science`): (inherits the specification of the solution it adapts)
  - Implementations: research_sources_first, evidence_weighted, web_research
- Solution, Tools (`use-the-best-tool-of-each-category`): (inherits the specification of the solution it adapts)
  - Implementations: coding_agent_prompt_reach (selected)
- Metric, Quest changes within the person's authority (`metric-quest-world`): Ensures everything the assistant reaches or changes for a Quest user is within that person's authority, is exactly what was asked, and reads in the names they know.

### `quest_ai_runner/world/model_plumbing`
**Intent: Model Plumbing** (`model_plumbing`, implements `send-model-calls-through-one-path`). Each question to a model goes to the tier that earns its cost.
- Solution, Model Tier Chooser (`choose-a-model-for-each-tier`): (inherits the specification of the solution it adapts)
- Solution, Vendor Model Caller (`call-a-vendors-model`): (inherits the specification of the solution it adapts)
- Metric, Model tier selection and limit-recognition correctness (`metric-choose-a-model-tier`): offline cases: deep starting rung per difficulty and ladder (synonyms, unknown rating, off-ladder start, operator mapping), family resolution to the newest live id, tier resolution with and without live models and pins, lower-tier fallback, vision capability, outage wording, usage-limit detection and reset parsing; zero model calls Read in this direction: maximise the share of work started on the cheapest adequate rung; maximise correct resolution of names to live models with operator pins always winning; maximise correct recognition of outages and allowance limits and of their reset time.

### `quest_ai_runner/world/model_plumbing/model_tier_chooser`
- Implementations of `choose-a-model-for-each-tier`: deep_model_selection, model_registry, usage_limit, call_roles

### `quest_ai_runner/world/model_plumbing/vendor_model_caller`
- Implementations of `call-a-vendors-model`: multi_provider, claude_cli

### `quest_ai_runner/world/science`
**Intent: Science** (`science`, implements `bring-in-public-science`). What a request needs from beyond the person's own material comes from the world, with its source.
- Solution, Web Search (`search-the-web`): (inherits the specification of the solution it adapts)
  - Implementations: provider_web_search, serper, brave, gemini (selected), provider, searxng, tavily
- Metric, Right-passage rate and search spend over public factual questions (`metric-search-the-web`): Live run of scripts/web_search_bench.py through the production adapter built from the environment (evaluation/components/web_search_live): an answer phrase in the observation the planner would see over public factual questions, real backend calls, latency and tokens added, with search spend at the list price per call.

### `quest_ai_runner/world/tools`
**Intent: Tools** (`tools`, implements `use-the-best-tool-of-each-category`). The AI acts only through tools the person's authority allows.
- Problem, Unrequested Or Partial Changes (`prob-unrequested-or-partial-changes`): A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- Problem, Unreadable Outward Text (`prob-unreadable-outward-text`): What an AI writes for people carries machine keys: a record id or a machine-read header line copied from its own instructions into an email subject, a task, a note or an ask.
- Ideal, Exact Change (`ideal-exact-change`): The final state matches the request: everything asked, nothing else, once.
- Ideal, Names, Not Keys (`ideal-names-not-keys`): Everything the AI writes for a person reads in that person's words: proper names of people, goals, quests, solutions and metrics, and links that open.
- Solution, Delegated Agent Sessions (`delegate-work-to-agent-sessions`): (inherits the specification of the solution it adapts)
  - Implementations: fast_edit, mcp_write, lean_guarded, subprocess (selected)
- Solution, File Editing (`edit-files-as-asked`): (inherits the specification of the solution it adapts)
- Solution, Quest Change Executor (`quest-change-executor`): Change a quest exactly as the person asked, once.
  - Approach: Plan the operation from the request, perform only the named operation through the writer, and read the final state back, including an experiment's trial period: a running experiment's held-fixed choices are not reopened before its reevaluation date (the tool refuses and the thought is set aside for the reevaluation), and a due reevaluation is asked for, never recorded unasked.
  - Next milestone: Quest records, ambiguous messages and unconfirmed deletes are scored on final-state cases. [no metric and tier yet]
  - Implementations: qar_orchestrator (selected)
- Solution, Detect A Stalled Run (`detect-a-stalled-run`): Tells a stuck run from a slow one by reading its live activity, so stuck work stops and slow work finishes.
  - Approach: Reads a run's live activity log and decides whether it should keep running or stop.
  - Next milestone: Stop-or-continue verdicts match hand-labelled live logs with zero false stops at each re-score. [metric-detect-a-stalled-run@tier-4]
  - Implementations: goal_runner, live_reviewer (selected), rule_floor
- Solution, Write In Names (`write-in-names`): Keep machine keys out of every email, task, note, goal and ask a person reads.
  - Approach: The brief of every autopilot run states the rule (names, never ids).
  - Next milestone: The 2026-11-16 subject and its variants are refused offline and a clean text passes. [metric-write-in-names@tier-3]
- Metric, Machine text refused over the outward-text cases (`metric-write-in-names`): offline cases of texts one outward write would send: the 2026-11-16 subject (a header label and an id), a header on its own line, ids in a body, one id repeated, a persona id, and readable texts including links that carry ids.

### `quest_ai_runner/world/tools/connected_system_operations`
- Solution, Write Through MCP (`write-through-mcp`): Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.
  - Approach: Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given.
  - Next milestone: Allowed writes run once with exact arguments on a live MCP server, recorded on the same cases. [metric-write-through-mcp@tier-3]
  - Implementations: mcp (selected)

### `quest_ai_runner/world/tools/delegated_agent_sessions`
- Implementations of `delegate-work-to-agent-sessions`: acp, stream_json, hub_loop, native_loop, solution_agents_loop

### `quest_ai_runner/world/tools/file_editing`
- Implementations of `edit-files-as-asked`: files

### `quest_ai_runner/world/tools/web_search`
- Implementations of `search-the-web`: claude_login

<!-- network:end -->
