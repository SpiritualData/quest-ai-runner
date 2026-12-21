# Model Plumbing

**Vision statement:** Each question to a model goes to the tier that earns its cost.

Breadcrumb: [Top](../../../esoi/README.md) > [World](../README.md) > Model Plumbing

This sub-intent is an implementation of the solution `send-model-calls-through-one-path` of its parent intent [`world`](../README.md).

Opportunities: Models change faster than the assistant does, so choosing the tier by measurement and keeping the vendor behind one caller lets a better model run as it appears.

## How the solutions fit together

Model Plumbing asks a model through one path whose model can change unseen. Model Tier Chooser picks the model that earns its cost for each tier. Vendor Model Caller asks the chosen model of its vendor.

## Metrics

- **[Measure implementations on real cases](SPECS.md#metric-for-choose-a-model-for-each-tier):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use. (leader `qar_selection`, 42 of 42 cases)

## Specification files

- Specifications beside the code: [quest_ai_runner/world/model_plumbing/model_tier_chooser](model_tier_chooser/README.md), [quest_ai_runner/world/model_plumbing/vendor_model_caller](vendor_model_caller/README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)
- Specifications: [intent.csv](intent.csv), [solutions.csv](solutions.csv), [metrics.csv](metrics.csv)
- This intent's solutions, problems and ideals are kept in the folders beside the code listed above; `esoi specs where ID` names the file of any specification

*Generated from the CSV files beside this page by `esoi readmes`. Edit the CSV files, not this page.*
