# response_writer

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Mind](../README.md) > response_writer

Part of [Mind](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Show Quest work and what an answer rests on

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | One Model Call Writes the Explanation from the Trace (Today) (`model_explanation`) | score not known (9 of 10 cases) | $0.0095 |  |
| 2 | Template over the Trace, No Model Call (Floor, Proposed) (`trace_template`) | score not known (7 of 10 cases) | $0.0080 |  |

How sure: no verdict between trace_template and model_explanation: of model_explanation, the score isn't known: an earlier version worked it out on the averages of the run, [balance.explain_an_answer] counts each case, and what is kept of its cases doesn't give that score. Next: `esoi run explain_an_answer --impl model_explanation --record`.

**How it is scored:** **[Judge response quality](../SPECS.md#metric-for-show-quest-work-and-what-an-answer-rests-on-explain-an-answer)**. Per implementation on the same cases, with cost per use and time per use; one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

### Top implementations of Reply in steps

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | The Structural Gate of core/interim_policy.py (`gated`) | 100% (24 of 24 cases) | free |  |
| 2 | Behaviour Before the Build (No Interim for an Unmet Attempt) (`today`) | 58% (14 of 24 cases) | free |  |
| 3 | An Interim on Every Unmet Attempt (Spam Baseline) (`every_attempt`) | 8% (2 of 24 cases) | free |  |

How sure: the lead of `gated` is large enough to expect it on other cases like these.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-reply-in-steps)**. Per implementation on the same labelled cases (a missing credential is blocked on a person, a tool fault is not): cases passed by kind, one row per run pinned to the commit and the cases hash.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[One Cheap Model Call per Turn Writes the Beat (Today)](SPECS.md#quest-work-shownmodel_beat)** | `quest-work-shown:model_beat` | The narrator asks the turn's model for one short line from the events so far; a refusal or error is dropped and never fails the turn. | `quest_ai_runner/intelligence/mind/response_writer/orchestrator_turn.py` |  | `@esoi/evolve-python-code` |
| **[The Trail (Live Line, One Summary Line, Expandable Groups)](SPECS.md#quest-work-showntrail)** | `quest-work-shown:trail` | A live line (the newest active kind) while working, one summary line after (records first, then sites, then papers, at most three clauses), and groups behind a tap with five rows each; the same reduced form for every viewer of a shared thread. | `quest_ai_runner/intelligence/mind/response_writer/work_trace.py` |  | `@esoi/evolve-python-code` |
| **[The Structural Gate of core/interim_policy.py](SPECS.md#reply-in-stepsgated)** | `reply-in-steps:gated` | Sends only when the verdict is more work, the loop runs again, no ask is open, there is a reason and something to show, something new since the last message, and the cap and spacing allow. The same arm files the one ask a person-only block needs (core/ask_policy.py): it asks when the verdict needs a person with a question, or a tool fails on an access refusal, resolves the teammate or falls back to the asker, and keeps one key per turn and gap. It also sends the status-first message of an act request (act_status.py): when the planner's user_intent is act and the plan changes something or escalates to deep work, one interim message says where things stand (the milestone's measure and its current value, or not recorded yet) and what happens now; the closing reply ends with the metric before and after, read again by code, and with anything already in place. | `quest_ai_runner/intelligence/mind/response_writer/interim_policy.py` |  | `@esoi/evolve-python-code` |
| **[First Message in Plain Words, Read from Goal and Milestone Records Only](SPECS.md#reply-in-stepsplain-status-from-records)** | `reply-in-steps:plain-status-from-records` | act_status.py: readings_in takes only a goal or milestone record line (never a Done when inside a task brief or a recalled message), and status_texts says the milestone, when it is done and where it stands now in plain words; the stored labels are never shown. | `quest_ai_runner/intelligence/mind/response_writer/act_status.py` |  | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Mind](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
