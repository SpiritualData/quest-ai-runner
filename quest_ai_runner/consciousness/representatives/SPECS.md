# Specifications of representatives

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Implementations

### quest-requests:personas

<!-- esoi-base: name=a1e0361a description=36512afc advantages=22ee47ec disadvantages=64172a36 artifacts=4e8a087b solution_id=a3990cad uses_solution_ids=61eb08a5 -->

**Name:** Configured Persona Resolver

**Description:** Chooses who runs a task from configuration, in order: a structured assignment field matching the registry, an optional model-judged explicit ask, then domain dominance, with optional auto-registration of unknown ids.

**Advantages:** Replaces hand-written resolvers, needs no model call for structural lanes, and never activates on a bare name mention.

**Disadvantages:** The judged and dominance steps depend on model judgement, and a wrong registry entry misroutes work.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/personas.py](personas.py)

**Solution id:** [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### quest-representatives:persona_resolver_precedence

<!-- esoi-base: name=20ef2482 description=be5e20f0 advantages=c78ee266 disadvantages=7abd9241 artifacts=4e8a087b solution_id=6f1a4603 uses_solution_ids=60b430bc -->

**Name:** Persona Resolver Precedence for Queued Tasks (Today)

**Description:** A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects.

**Advantages:** Built; no model call when the task names its owner; never raises, falling back to the plain assistant.

**Disadvantages:** Used for queued tasks only; does not know the thread a task came from; its accuracy on a labelled set is not measured.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/personas.py](personas.py)

**Solution id:** [quest-representatives](../../../esoi/request-and-decision-routing/SPECS.md#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.
