# Chosen Context

**Vision statement:** The planner reads the material the request concerns, however the request is worded.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > Chosen Context

This sub-intent is an implementation of the solution `choose-the-context` of its parent intent [`subconscious`](../README.md).

**Opportunities:** Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

**Description:** The lane's context assembler, reference resolver, mixed card and specification search and vector index, each handed in as a seat and built on first use; each line delegates to the member that owns it.

**Advantages:** Built; adds nothing before the reply and changes nothing the lane's assembler returns; the members stay separately measured and swappable.

**Disadvantages:** The assembler the lane runs is still chosen in the lane's configuration, not by this arm.

**Artifacts:** [quest_ai_runner/intelligence/subconscious/area_context_retriever.py](../area_context_retriever.py)

## How the solutions fit together

Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

## Code view

Each solution as a function call: inputs by position, parameters by name, outputs on the left.

```python
retrieve_context_within_a_token_budget()
search_hits, counts, deleted_count = index_by_meaning(search_input, upsert_input, collection_prefix="qar_ctx", storage="the lane's Qdrant server when one is named, else .quest-context/qdrant beside the cards", embedder="the local default, or the embedder the lane names", per_call="the card scope of the run, and as many results as the caller asks for")
relevant_specifications, nothing_relevant_indication = spec_search(task, specifications, adopted_finder, own_ranking, changed_files, result_count=4, connections="what a chosen record links, one step", tags="none")
relevant_specifications, nothing_relevant_indication = spec_search(task, specifications, adopted_finder, own_ranking, changed_files, result_count=5, connections="ideals, metrics, intents and implementations, brought through links", tags="none unless the run passes some")
```

## Problems and ideals

**Ideals**

- **[Self-Explaining App](SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

## What it applies

Solutions, each with this intent's own answer ([the file](applied_solutions.csv)).

- **In the lane's Qdrant server when it names one, else in a folder beside its cards.** ([Index by meaning](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/body/README.md))
  - With: collection_prefix: qar_ctx; storage: the lane's Qdrant server when one is named, else .quest-context/qdrant beside the cards; embedder: the local default, or the embedder the lane names; per_call: the card scope of the run, and as many results as the caller asks for
  - A draft: its owner hasn't said yet whether to keep it
- **Use 4 as the result count, what a chosen record links, one step as the connections, and none as the tags.** (Search specifications)
  - With: result_count: 4; connections: what a chosen record links, one step; tags: none
  - A draft: its owner hasn't said yet whether to keep it
- **Use 5 as the result count, ideals, metrics, intents and implementations, brought through links as the connections, and none unless the run passes some as the tags.** (Search specifications)
  - With: result_count: 5; connections: ideals, metrics, intents and implementations, brought through links; tags: none unless the run passes some
  - A draft: its owner hasn't said yet whether to keep it

## Solutions

### [Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget) ([`retrieve-context-within-a-token-budget`](SPECS.md#retrieve-context-within-a-token-budget))

- **Uses:** `@esoi/evolve-python-code`
- **Used by:** [Prepare information for the Mind](../../SPECS.md#prepare-information-for-the-mind), [Think critically about a request](../../SPECS.md#think-critically-about-a-request), [Work from the person's quests](../../SPECS.md#quest-intents), [Choose the context](../SPECS.md#choose-the-context)
- **Entry call:** `quest_ai_runner.run("retrieve-context-within-a-token-budget", 'What should I work on first this week?')`
- **Selected implementation:** **[Blind Text Search](SPECS.md#retrieve-context-within-a-token-budgetblind_grep):** Counts how many distinct task tokens appear anywhere in each source file and ranks by that count, with no cards, docstrings or index. It is a real method (how a coding agent finds context with grep) and the one any context layer must beat to justify existing.
- **Metric:** **[Measure implementations on real cases](SPECS.md#metric-for-retrieve-context-within-a-token-budget):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The embedder is the small local one and the tasks are synthetic; whether the hint helps an agent (the claude_code_ab live arms) is unmeasured.
  - **Formula:** [(measurement-harness, 0.2), (reference-set-check, 0.2), (resource-metering, 0.2), (real-use-replay, 0.2), (parent-confirmation, 0.2)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[reference-set-check](../../../self/measuring_methods/SPECS.md#reference-set-check)**
    - **[resource-metering](../../../self/measuring_methods/SPECS.md#resource-metering)**
    - **[real-use-replay](../../../self/measuring_methods/SPECS.md#real-use-replay)**
    - **[parent-confirmation](../../../self/measuring_methods/SPECS.md#parent-confirmation)**

#### Top implementations of Retrieve context within a token budget

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | BM25 and Dense Fused by Reciprocal Rank (Hub) (`hub_hybrid_rrf`) | score 0.72 (114 of 185 cases) | $0.0013 |  |
| 2 | Fielded BM25 over Title, Path and Body (Hub) (`hub_bm25_fielded`) | score 0.69 (105 of 185 cases) | $0.0013 |  |
| 3 | BM25 over Unit Bodies (Hub) (`hub_bm25_body`) | score 0.66 (97 of 185 cases) | $0.0017 |  |
| 18 | Blind Text Search (`blind_grep`) | score not known (67 of 738 cases) | $0.0250 | selected |

How sure: not yet. The lead of `hub_hybrid_rrf` over `hub_bm25_body`, `hub_bm25_fielded`, `hub_feature_rerank`, `hub_feature_rerank_no_priors` isn't enough to expect the same on other cases, and more would settle it.

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

15 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](SPECS.md#metric-for-retrieve-context-within-a-token-budget)**. The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## One level below

This intent is implemented by the sub-intents and solutions below it; each shows whether it goes deeper. A link to SPECS.md goes to a solution with no page of its own: its full specification, with its implementations, is there.

- **[Retrieve context within a token budget](SPECS.md#retrieve-context-within-a-token-budget)**

## Solutions from a library

- [Retrieve context within a token budget](https://github.com/SpiritualData/ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/README.md) (`retrieve-context-within-a-token-budget`): Cuts a corpus (files, the text of cards, or the turns of a conversation) into units at natural boundaries and returns, for a request, the units that answer it best first within a token budget, or nothing when the request needs no context. Adopted from the library `hub`.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references):** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. (leader `card_resolvers`, 16 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-choose-the-context-search-cards-and-specs):** Per arm on the same cases: the mixed-case pass rate (every expected card and record present, no more than the ceiling returned, the "no solution yet" mark where expected), the spec_selection balanced score and the context_selection pass rate on their own cases, and model calls per assembly; one row per run pinned to the commit and the cases hash. An arm that drops either existing metric does not win. (leader `solutions_and_problems_with_links`, 14 of 17 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-choose-the-context-index-by-meaning):** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: A card is embedded from its first 2000 characters, so VEC-012 (answer at the end of a long card) misses. (leader `memory_cosine`, 16 of 17 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
