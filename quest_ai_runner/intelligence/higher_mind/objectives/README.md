# Quest Intents

**Vision statement:** The AI works from the person's quests.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > Quest Intents

This sub-intent is an implementation of the solution `quest-intents` of its parent intent [`intelligence`](../../README.md).

Opportunities: A representative works across many quests, so the standing view it needs is wider than any one request: past conversations, recent context, the guidance learned from corrections, the ledger of what was asked, the predictions made and the person's long-term goal. That opens questions the parent solution does not ask: how a correction is kept in the person's own words and tracked until it is followed, how a view is held per quest, per intent and per representative without crossing scopes, how a reply is aimed at the person's end without hijacking a simple question, and which representative a request runs as, the same way in chat, tasks and background work.

## How the solutions fit together

Place On A Quest says which of the person's quests a message, goal, note or task belongs to, or none, by what each quest holds and means and a model's pick among the best candidates, through the one function the host supplies, so every surface picks a quest the same way and a pinned quest is left alone. Quest Intents keeps the person's quests as the standing view every request is read against, and its view hands the person's goals to Prioritization as the milestones of their solutions so they come in the order that matters. Long-Term Memory keeps what was said across conversations and says what bears on a request. Recall Recent Context hands the next turn the cards its last turns already found. Guidance ties the work to its purpose by framing the intent a quest sits under. Guide Toward The Long-Term Goal points a reply at the quest's next milestone without nagging.

## Problems and ideals

**Ideals**

- **[Message Served By Its Quest](place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest):** Every message, goal, note and task is served by the quest it is about, or by none when no quest fits.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-remember-across-requests):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `session_files`, 9 of 10 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-guide-by-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-learn-from-feedback):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `ledger_guidance`, 12 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-recall-recent-context):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `file_store_filter`, 9 of 10 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-surface-useful-information-unasked):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `file_store`, 12 of 12 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-put-each-request-with-its-fitting-representative):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `persona_resolver_precedence`, 14 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-guide-toward-the-long-term-goal):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `guided_v2`, 9 of 10 cases)
- **[Measure implementations on real cases](place_on_a_quest/SPECS.md#metric-for-place-a-request-on-a-quest):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `example_vote_ranker_model`, 50 of 50 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/intelligence/higher_mind/objectives/place_on_a_quest](place_on_a_quest/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
