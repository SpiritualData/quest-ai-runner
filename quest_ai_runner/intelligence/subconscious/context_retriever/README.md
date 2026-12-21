# Chosen Context

**Vision statement:** The planner reads the material the request concerns, however the request is worded.

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > Chosen Context

This sub-intent is an implementation of the solution `choose-the-context` of its parent intent [`subconscious`](../README.md).

Opportunities: Which material a planner reads is a retrieval problem with its own alternatives and its own public evidence, which the parent solution does not weigh: lexical, vector and hybrid rankers over a person's cards, files and conversations, a ranker per representative, references that must resolve to current text without failing a turn, and one ranking that holds the cards and the specification records of a repository together so a run also sees when no solution covers its request. Public benchmarks of similar rankers are shown beside the measurements made here.

## How the solutions fit together

Choose The Context gives the request the material a request concerns, however it is worded. Context Retriever ranks the cards, files and conversations and keeps what is confident enough. Index By Meaning finds a card by what it means, so a question phrased differently still reaches it. Spec Selection returns the few specification records that bear on a request. Search Cards And Specs shows the cards and specification records together, and says when no solution covers a problem.

## Problems and ideals

**Ideals**

- **[Self-Explaining App](SPECS.md#ideal-self-explaining-app):** Any question about how to use the app gets a correct answer from its own documentation, and the AI knows what it can do.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-retrieve-context-within-a-token-budget):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `hub_hybrid_rrf`, 114 of 185 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-give-each-request-the-persons-own-quest-context-resolve-references):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `card_resolvers`, 16 of 16 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-search-cards-and-specifications-together):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `solutions_and_problems_with_links`, 14 of 17 cases)
- **[Measure implementations on real cases](SPECS.md#metric-for-index-by-meaning):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `memory_cosine`, 16 of 17 cases)

## Specification files

- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [problems.csv](problems.csv), [ideals.csv](ideals.csv), [solutions.csv](solutions.csv), [implementations.csv](implementations.csv), [metrics.csv](metrics.csv)

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
