# cards_from_files

Breadcrumb: [Top](../../../../esoi/README.md) > [Intelligence](../../README.md) > [Subconscious](../README.md) > cards_from_files

Part of [Subconscious](../README.md)

## Definitions

- **Hub** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI Hub of Hubs, the shared library that does the thinking any product could use: choosing what to read, planning, calling AI models, checking the work and learning from corrections.
- **Quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): The app where a person keeps what they are working toward, with its goals, habits, notes and tasks.
- **A quest** ([defined in Quest AI Runner](../../../../esoi/README.md)): One thing a person is working toward in Quest, with everything recorded about it.
- **Representative** ([defined in Quest AI Runner](../../../../esoi/README.md)): The AI character that answers for a person or a team in Quest.

### Top implementations of Propose cards from files

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Bootstrap Guards against Re-Import (`bootstrap_guards`) | 100% (12 of 12 cases) | free |  |
| 2 | `repository_tidy` | 100% (24 of 24 in 2 runs of 12 cases) | free |  |
| 3 | `quarantine_tool` | 83% (10 of 12 cases) | free |  |

How sure: `bootstrap_guards` and `repository_tidy` are level.

2 more compared; the full list is in the results log.

**How it is scored:** **[Measure implementations on real cases](../SPECS.md#metric-for-propose-cards-from-files-bound-card-growth)**. Per case: cards before and after, distinct groups, cards per group, duplicate share, groups lost, whether the cards that must be left alone remain and whether a run's note is still held; a card_growth case passes with one card per group, no group lost, every protected card kept and the note kept; a card_store_growth case passes when its stated invariant holds after the passes.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Fast-Tier Model Writes Metadata and Categories (Today)](SPECS.md#propose-cards-from-filesfast_model_labels)** | `propose-cards-from-files:fast_model_labels` | On card creation or refresh a fast-tier model writes the metadata, and after a run it places modified files into cards. | [`card_metadata_generator.py`](card_metadata_generator.py) |  | `@esoi/evolve-python-code` |
| **[QAR Topic Bootstrap](SPECS.md#propose-cards-from-filesqar_topic_bootstrap)** | `propose-cards-from-files:qar_topic_bootstrap` | The topic cards QAR's bootstrap proposes for files no card covers: areas discovered, topics written per area, duplicates folded into the cards ``existing`` holds. Returns ``{id, name, keywords, summary, files}`` (files as paths); the bootstrap stamps, limits and writes them. With no model nothing can be identified and the answer is an empty list. | [`qar_topic_bootstrap.py`](qar_topic_bootstrap.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Subconscious](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
