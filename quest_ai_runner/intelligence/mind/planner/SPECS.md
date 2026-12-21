# Specifications of planner

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Mind](../SPECS.md#mind)

## Implementations

### plan-a-request-into-pieces:planner_route

<!-- esoi-base: name=80fd6ce3 description=d993f005 advantages=402ed7d3 disadvantages=c32a08d9 artifacts=dedd0eaf solution_id=52ff1c49 uses_solution_ids=204542ee -->

**Name:** The Loop Planner Decides the Route

**Description:** The loop makes one planning call over the model and its decision is the route, returned as data; no tool runs and no worker starts.

**Advantages:** Returns the real decision with arguments, confirm and clarify handling.

**Disadvantages:** Costs one planning call per message.

**Artifacts:**
- [quest_ai_runner/intelligence/mind/planner/message_routing.py](message_routing.py)

**Solution id:** [plan-a-request-into-pieces](../../../../esoi/transitional-hub-parts/SPECS.md#plan-a-request-into-pieces) (Plan a request into pieces)

**Uses solution ids:**
- [call-a-vendors-model](../../../../esoi/transitional-hub-parts/SPECS.md#call-a-vendors-model) (Call a vendor's model)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
