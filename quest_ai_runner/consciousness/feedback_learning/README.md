# Learn from feedback

Breadcrumb: [Top](../../../esoi/README.md) > [Quest Consciousness](../README.md) > Learn from feedback

Part of [Quest Consciousness](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## [Learn from feedback](README.md) ([`learn-from-feedback`](SPECS.md#learn-from-feedback))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Put each request with its fitting representative](../../../esoi/request-and-decision-routing/SPECS.md#quest-representatives), [Work from the person's quests](../../intelligence/SPECS.md#quest-intents), [Remember across requests](../../intelligence/higher_mind/objectives/SPECS.md#remember-across-requests), [Make the assistant each Quest user's own](../../README.md)
- **Entry call:** `quest_ai_runner.run("learn-from-feedback", 'quest-id')`
- **Selected implementation:** **[File-Backed Feedback Ledger](SPECS.md#learn-from-feedbackledger):** Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer. The class is the hub's (learn-from-feedback:ledger); here it is measured with Quest's guidance cards.
- **Metric:** **[Measure implementations on real cases](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: Its misses are guidance-selection precision, not storage; fidelity of the stored words is pinned by tests/test_feedback_ledger*.py.
  - **Formula:** [(measurement-harness, 0.3333), (reference-set-check, 0.3333), (resource-metering, 0.3333)]
  - **Measured by:**
    - **[measurement-harness](../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../self/measuring_methods/SPECS.md#resource-metering)**
- Implemented by: [`quest_ai_runner/consciousness/feedback_learning/__init__.py`](__init__.py), [`quest_ai_runner/consciousness/feedback_learning/failing_parts.json`](failing_parts.json), [`quest_ai_runner/consciousness/feedback_learning/feedback_processor.py`](feedback_processor.py), [`quest_ai_runner/consciousness/feedback_learning/interface.py`](interface.py), [`evaluation/components/feedback_loop/impls/ledger_guidance.py`](../../../evaluation/components/feedback_loop/impls/ledger_guidance.py), [`quest_ai_runner/body/internal_context/card_store/__init__.py`](../../body/internal_context/card_store/__init__.py), [`quest_ai_runner/body/internal_context/card_store/card_cache_file.py`](../../body/internal_context/card_store/card_cache_file.py), [`quest_ai_runner/body/internal_context/card_store/card_limit_report.py`](../../body/internal_context/card_store/card_limit_report.py) and 71 more

### Top implementations of Learn from feedback

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `ledger_guidance` | 75% (24 of 32 in 2 runs of 16 cases) | free |  |
| 2 | `dump_all` | 50% (16 of 32 in 2 runs of 16 cases) | free |  |
| 3 | `no_memory` | 25% (8 of 32 in 2 runs of 16 cases) | free |  |

How sure: not yet. The lead of `ledger_guidance` over `dump_all`, `no_memory` isn't enough to expect the same on other cases, and more would settle it.

**How it is scored:** **[Measure implementations on real cases](../../intelligence/higher_mind/objectives/SPECS.md#metric-for-learn-from-feedback)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[File-Backed Feedback Ledger](SPECS.md#learn-from-feedbackledger)** | `learn-from-feedback:ledger` | Keeps every tracked item in one small JSON document beside the lane's state, locked across threads and processes and written atomically, with a state machine of open, in progress, partially applied, needs reapplying and done. It exposes a two-method store seam so another store can replace the file, and offers standing rules to a guidance writer. The class is the hub's (learn-from-feedback:ledger); here it is measured with Quest's guidance cards. | [`interface.py`](interface.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../README.md)
- Intent: [Quest Consciousness](../README.md)
- Repository: [top README](../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
