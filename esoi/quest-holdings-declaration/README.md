# Quest Holdings Declaration

**Vision statement:** Quest tells the hub what a person holds, placed in its quest and scope.

Breadcrumb: [Top](../README.md) > Quest Holdings Declaration

This sub-intent is an implementation of the solution `declare-what-quest-holds` of its parent intent [`quest-ai-runner`](../README.md).

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
checked_reply = quest_account_truth(account_and_reply, account_state_reads=account_state_reads)
```

## Problems and ideals

**Problems**

- **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.

## Solutions

### [State an account as it is now](SPECS.md#quest-account-truth) (`quest-account-truth`)

**Purpose:** Make what the AI says about an account the account as it is now.

**Approach:** Read the account back at reply time, compare the reply's claims with it, and correct the claims that do not match.

**Application question:** What do you want to know about your account as it is right now?

**Out of scope:** How a reply is shown (Quest Work Shown); general reply quality, which the hub's Response Quality owns.

- **Problems:**
  - **[Contradictory Account State](SPECS.md#prob-account-state-contradicts):** What the AI says about the person's own account (which quests exist, what changed, whether a change ran) is re-derived each turn from whatever slice it read, and a change it made is not read back, so within one session it can report the same state two ways, repeat a change it already made, or propose again what it said was done.
- **Ideals:**
  - **[Consistent Account State](../../quest_ai_runner/body/SPECS.md#ideal-consistent-account-state):** What the AI says about the person's own account is true of the account when it says it, every time in a session.
- **Uses:** [Change a quest as asked, once](../../quest_ai_runner/world/tools/SPECS.md#quest-change-executor), [Give each request the person's own Quest context](../../quest_ai_runner/body/SPECS.md#quest-context), [Plan and respond to a request](../../quest_ai_runner/intelligence/SPECS.md#plan-and-respond-to-a-request), [Store and find cards](../../quest_ai_runner/body/internal_context/SPECS.md#store-and-find-cards), [Use the best tool of each category](../../quest_ai_runner/world/SPECS.md#use-the-best-tool-of-each-category), [Edit files as asked](../../quest_ai_runner/world/tools/SPECS.md#edit-files-as-asked), [Declare what Quest holds and can do](../../quest_ai_runner/README.md), [Take in Quest requests](../../quest_ai_runner/consciousness/SPECS.md#quest-requests), [Put each request with its fitting representative](../../quest_ai_runner/consciousness/SPECS.md#quest-representatives), [Delegate work to agent sessions](../../quest_ai_runner/world/tools/SPECS.md#delegate-work-to-agent-sessions)
- **Used by:** [Declare what Quest holds](../../quest_ai_runner/README.md)
- **Entry call:** `quest_ai_runner.run("quest-account-truth", '')`
- **Selected implementation:** **[Managed Quest Card Plus Optional Live Reads (Today)](../../quest_ai_runner/body/SPECS.md#quest-account-truthcard_and_reads):** A managed card per quest, rebuilt when the quest syncs, grounds each turn, and the planner issues live reads through the host's retrieval adapter when it wants more.
- **Metric:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (build-a-world-for-a-request-to-act-on, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../quest_ai_runner/self/measuring_methods/SPECS.md#measurement-harness)**
    - **[build-a-world-for-a-request-to-act-on](../../quest_ai_runner/self/measuring_methods/SPECS.md#build-a-world-for-a-request-to-act-on)**

#### Top implementations of State an account as it is now

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Managed Quest Card Plus Optional Live Reads (Today) (`card_and_reads`) | 89% (8 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../quest_ai_runner/body/SPECS.md#metric-for-state-an-account-as-it-is-now)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[State an account as it is now](SPECS.md#quest-account-truth)**: Make what the AI says about an account the account as it is now.

## Solutions from a library

- [Judge response quality](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/critical_thinking/README.md) (`quest-account-truth`): Whatever is to be judged is judged by the asker's own criteria, never by a standard built into the judge: a person's own standard for a reply, or a metric's own questions and scale for a rating. Specializes the library `hub`.

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
