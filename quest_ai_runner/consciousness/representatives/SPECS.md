# Specifications of representatives

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Consciousness](../SPECS.md#consciousness)

## Implementations

### quest-requests:personas

<!-- esoi-base: name=a1e0361a description=36512afc advantages=22ee47ec disadvantages=64172a36 artifacts=4e8a087b solution_id=a3990cad -->

**Name:** Configured Persona Resolver

**Description:** Chooses who runs a task from configuration, in order: a structured assignment field matching the registry, an optional model-judged explicit ask, then domain dominance, with optional auto-registration of unknown ids.

**Advantages:** Replaces hand-written resolvers, needs no model call for structural lanes, and never activates on a bare name mention.

**Disadvantages:** The judged and dominance steps depend on model judgement, and a wrong registry entry misroutes work.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/personas.py](personas.py)

**Solution id:** [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### quest-representatives:persona_resolver_precedence

<!-- esoi-base: name=20ef2482 description=be5e20f0 advantages=c78ee266 disadvantages=7abd9241 artifacts=4e8a087b solution_id=6f1a4603 uses_solution_ids=a3990cad -->

**Name:** Persona Resolver Precedence for Queued Tasks (Today)

**Description:** A structured assignment field first, then a model-judged explicit ask, then domain-card dominance with names excluded, then a structural fallback; a bare mention never selects.

**Advantages:** Built; no model call when the task names its owner; never raises, falling back to the plain assistant.

**Disadvantages:** Used for queued tasks only; does not know the thread a task came from; its accuracy on a labelled set is not measured.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/personas.py](personas.py)

**Solution id:** [quest-representatives](../SPECS.md#quest-representatives) (Put each request with its fitting representative)

**Uses solution ids:**
- [quest-requests](../SPECS.md#quest-requests) (Take in Quest requests)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

### declare-what-people-answer-and-correct:from_answered_asks

<!-- esoi-base: name=64b98e16 description=e3f28d2e advantages=edbb9c4d disadvantages=a5b81c48 artifacts=6ccc17a0 solution_id=febedd5a -->

**Name:** From Answered Asks

**Description:** Each applied answer of the person in the hub's answers store, with the scope and time of the book; the standing names of a quest scope are the answers given with no scope or in that scope.

**Advantages:** Free and instant: a person's applied answers become standing names for the quest scope they were given in, so an input settled once is never asked again, and it needs no new store beyond a small scope book beside the hub's answers file.

**Disadvantages:** The hub takes only names, so the scope is applied here before the hub is asked; an answer given before the scope book existed counts for every quest. Quest's AI profile has no standing answers field yet, so only answers given through asks stand.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/declarations.py](declarations.py)

**Solution id:** [declare-what-people-answer-and-correct](../../SPECS.md#declare-what-people-answer-and-correct) (Declare what people answer and correct)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### declare-where-requests-and-decisions-go:from_open_asks

<!-- esoi-base: name=35596dea description=14d5aed8 advantages=8610a916 disadvantages=bfee32b4 artifacts=6ccc17a0 solution_id=093a8482 -->

**Name:** From Open Asks

**Description:** The waiting decisions as given, each marked answerable unless its assignee is an account nobody answers for (or it has none); the surfaces and their representatives as given.

**Advantages:** Free and instant: each waiting decision says whose it is and whether anyone can answer it, so an ask never waits on an account nobody reads, and the representative declaration is exactly the shape the hub's Representing solution takes.

**Disadvantages:** It trusts the surfaces, representatives and system accounts the caller names; the hub has no input for the surface-to-representative map or the waiting decisions, so only the representative declaration and the standing names reach it.

**Artifacts:**
- [quest_ai_runner/consciousness/representatives/declarations.py](declarations.py)

**Solution id:** [declare-where-requests-and-decisions-go](../../SPECS.md#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.
