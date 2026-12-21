# Specifications of model_tier_chooser

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Model Plumbing](../SPECS.md#model_plumbing)

## Implementations

### choose-a-model-for-each-tier:deep_model_selection

<!-- esoi-base: name=21c8f63b description=8b0c1a2a advantages=69f502d2 disadvantages=41c473b8 artifacts=8bdb74cf solution_id=258a2881 -->

**Name:** Hub Tier Rule for a Deep Run

**Description:** Starts a deep run on the tier the hub's rule gives (the person's requested start tier, which may still escalate, else standing guidance (a card, then the environment's default work model), else the cheapest tier measured good enough; the environment's allowed models limit every rung), resolved to a model through the registry; an operator's start models count as standing guidance; an escalation moves one rung for one task and needs a specific reason; sub-agents default to the hub's sub-agent tier.

**Advantages:** Follows the owner's rule in one place, names no model in code, records tier, source and reason with every run, with no additional model call.

**Disadvantages:** Depends on the hub's measured pass rates for what is good enough; a failed check retries on a higher tier only when the verifier names what was missing.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/model_tier_chooser/deep_model_selection.py](deep_model_selection.py)

**Solution id:** [choose-a-model-for-each-tier](../../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### choose-a-model-for-each-tier:model_registry

<!-- esoi-base: name=6c7b0993 description=7a1c8cc1 advantages=5de222b1 disadvantages=d60cd8c1 artifacts=0c3caf64 solution_id=258a2881 -->

**Name:** Live Tier Registry

**Description:** Maps a tier name to the newest live model id by bucketing a provider's latest-first list by family, caching the result, using a last-known fallback only when the live list is empty, and exposing the next lower tier and vision capability.

**Advantages:** Tracks new releases automatically and never fails resolution when the provider is unreachable.

**Disadvantages:** The fallback map can go stale, and bucketing by family substring depends on provider naming conventions.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/model_tier_chooser/model_registry.py](model_registry.py)

**Solution id:** [choose-a-model-for-each-tier](../../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### choose-a-model-for-each-tier:usage_limit

<!-- esoi-base: name=224ac996 description=2a366d4f advantages=e014cdc9 disadvantages=207d6411 artifacts=ccc82732 solution_id=258a2881 -->

**Name:** Subscription Allowance Limit Detector

**Description:** Detects a subscription usage-limit message in a run's result, parses its reset time and zone, computes a resume time, and records the limit lane-wide with optional persistence so other work waits.

**Advantages:** Resumes after the real reset instead of retrying uselessly, and survives a restart when persistence is configured.

**Disadvantages:** Depends on parsing human-readable wording and time zones, which can change without notice.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/model_tier_chooser/usage_limit.py](usage_limit.py)

**Solution id:** [choose-a-model-for-each-tier](../../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### choose-a-model-for-each-tier:call_roles

<!-- esoi-base: name=98e551ea description=bf185384 advantages=9f6dd8b1 disadvantages=f62d3175 artifacts=264b9372 solution_id=258a2881 -->

**Name:** Call Roles over the Hub's Tier Table

**Description:** Binds each Quest AI Runner model call (a prompt spec id or a direct call) to a role of the hub's role table, which gives the tier, and applies a person's or lane's explicit tier under three guards: classification never above fast, a response never below balanced, best only by a person's explicit tier or the watch-the-structure role. Deep work defaults to balanced. The legacy word science reads as its role's tier.

**Advantages:** One table decides every call's tier; a prompt spec cannot declare a tier the table does not give, and a new call without a role fails where it is written.

**Disadvantages:** The hub's table rows are the owner's policy and unmeasured; a lane that sets a tier by name still moves the calls that are neither classification nor a response.

**Artifacts:**
- [quest_ai_runner/world/model_plumbing/model_tier_chooser/call_roles.py](call_roles.py)

**Solution id:** [choose-a-model-for-each-tier](../../../../esoi/transitional-hub-parts/SPECS.md#choose-a-model-for-each-tier) (Choose a model for each tier)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.
