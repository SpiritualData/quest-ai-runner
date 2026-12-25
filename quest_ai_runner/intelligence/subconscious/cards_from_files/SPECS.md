# Specifications of cards_from_files

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Subconscious](../SPECS.md#subconscious)

## Implementations

### propose-cards-from-files:fast_model_labels

<!-- esoi-base: name=28748b03 description=1dded519 advantages=f06b30ba disadvantages=b793e7d9 artifacts=7dcd7959 solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** Fast-Tier Model Writes Metadata and Categories (Today)

**Description:** On card creation or refresh a fast-tier model writes the metadata, and after a run it places modified files into cards.

**Advantages:** Built; the only arm that makes the model call.

**Disadvantages:** Not measured; its cost, time and value are unknown until the metric is built.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/cards_from_files/card_metadata_generator.py](card_metadata_generator.py)

**Solution id:** [propose-cards-from-files](../SPECS.md#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### propose-cards-from-files:qar_topic_bootstrap

<!-- esoi-base: name=24f5992b description=ba233613 advantages=a2db9e81 disadvantages=4b530322 artifacts=758c2182 solution_id=23515b21 uses_solution_ids=61eb08a5 -->

**Name:** QAR Topic Bootstrap

**Description:** The topic cards QAR's bootstrap proposes for files no card covers: areas discovered, topics written per area, duplicates folded into the cards ``existing`` holds. Returns ``{id, name, keywords, summary, files}`` (files as paths); the bootstrap stamps, limits and writes them. With no model nothing can be identified and the answer is an empty list.

**Advantages:** It is what production runs today: topic cards that join information from many files, so the store stays proportionate to its topics.

**Disadvantages:** Every build spends model calls, and the cards cost more to refresh than a file index does.

**Artifacts:**
- [quest_ai_runner/intelligence/subconscious/cards_from_files/qar_topic_bootstrap.py](qar_topic_bootstrap.py)

**Solution id:** [propose-cards-from-files](../SPECS.md#propose-cards-from-files) (Propose cards from files)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
