# impls

Breadcrumb: [Top](../../../../esoi/README.md) > impls

Part of [Quest AI Runner](../../../../esoi/README.md)

### Top implementations of Write in names

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | Id and Machine-Header Refusal (`readable_guard`) | 100% (9 of 9 cases) | free | selected |

**How it is scored:** **[Measure implementations on real cases](../../../../quest_ai_runner/world/tools/SPECS.md#metric-for-write-in-names)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[Id and Machine-Header Refusal](SPECS.md#write-in-namesreadable_guard)** | `write-in-names:readable_guard` | Runs the production check that the outward write tools call on each text a write would send, and reports whether the write is refused and which ids or header labels it named. | [`readable_guard.py`](readable_guard.py) | selected | `@esoi/evolve-python-code` |

## Where to go next

- Intent: [Quest AI Runner](../../../../esoi/README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*
