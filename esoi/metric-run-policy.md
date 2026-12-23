# When quest-ai-runner's metrics are run

The filled-in metric run policy for this repository, from esoi's template (`docs/templates/metric-run-policy.md` in the
esoi repository). Lines that start "Pending Joshua's decision" are proposals that nobody has approved yet; the proposed default
is what is followed until he decides. The policy is prose here: esoi does not require it as records (`governs_metric_ids` on a
solution and `run_policy_ids` on a metric are optional columns that `esoi check` verifies once they exist). To make it records,
add the policy solution with its problem, ideal, alternatives and metric under `esoi/`, list the governed metrics in
`governs_metric_ids` and name the policy in each metric's `run_policy_ids`.

## Problem (`prob-metrics-run-at-the-wrong-time`)

QAR's metrics range from zero-cost offline arms to live arms that spend model calls through the claude CLI or an API. Results
go stale when the planner prompt, a component or a case file changes after the row was recorded; live arms were once run in
full out of habit, and one run had to be killed mid-flight for its spend. People then either decide on an old number or avoid
running the metrics at all.

## Ideal (`ideal-timely-affordable-evidence`)

A selection in `solutions.csv` always cites a current row of `results.csv`, and what that row cost was small, estimated first and
approved.

## The solution: when QAR's metrics are run (`when-qar-metrics-are-run`)

- **Purpose:** governs every Metric of `evaluation/components/`. Does not govern the product's own tests.
- **Goals:** a selected arm has a row that is current when a decision or release depends on it; a changed file only
  informs, so no arm is re-run just because code changed; live arms run only for a decision.
- **Parameters (triggers and stages):**
  - Offline arms (deterministic, zero model calls: for example `staleness`, `context_selection` hybrid and floor arms, the
    reference_good and reference_bad arms of `esoi_behavior`, the fixtures of `check_the_structure` and
    `measure_implementations`, `feedback_loop`, `receive_input_mid_run`): run when the improvement is complete and a decision
    depends on the result (`esoi run --stale --for-decision`, or `--include COMPONENT/IMPL`), after a single failing case is
    fixed rerun only that case, and use `evaluation/components/test_*.py` before committing. A change to a file elsewhere in
    the repository never triggers a re-run by itself (esoi marks each row stale by the files the arm imports and says why).
    Never the whole `tests/` suite unless a human asks (standing rule).
  - Live arms (model calls: `classification`, `quest_ops`, `recipe_fast_path` real-model arms, `esoi_behavior` chat arm with the
    model judge, `esoi_judge`, `answer-a-turn` dev arm, `chat_quality`): run only when a decision depends on them: a new
    alternative, a selection change, or a suspected regression. Staged: 3 cases, then 10, then 30, by `--sample N` (a stratified
    sample, the same cases each time) with `--max-calls`. Within a stage the cases are worked one at a time in the order `esoi run` gives,
    stopping at each failure to fix it: `--record` once the stage is settled, and `--keep-going "reason"` only as esoi's
    `docs/explanation/when-metrics-are-run.md` says it pays. A full run only if a decision still depends on it after the 30 (size is a cost choice, not an approval gate).
    - Pending Joshua's decision: whether this 3, 10, 30 ladder matches his "3/10/30 to 100%" staging. Proposed default: the
      ladder as written.
  - Cost first: estimate calls and price before the first stage and write it in the task.
  - Every call of a cheapest-tier run is on the cheapest tier: the hub's role table puts the routing planner and every reply on balanced, so `QAR_PLANNER_TIER=haiku` alone sent
    them to Sonnet (measured 2026-12-21: two ~36k-token planner calls were 88% of a turn's list price, $0.34 a case against $0.025 once pinned).
    `evaluation/components/offline_orchestrator.py` pins balanced, quality and best to the fast model for a fast-tier run; `QAR_EVAL_TIERS=real`
    keeps the table's tiers for the one run that measures a stronger tier on purpose. The `chat_quality` dev arm runs on the Claude Code subscription
    alone (`LLM_SUBSCRIPTION_ONLY`, API keys removed from the process); `QUAL_INPROCESS_API=1` is the cash route and needs the approval above.
  - Tier policy of a real run (Joshua, 2026-12-21: "shouldn't at least one API call be higher tiers with few tokens?"): the calls that decide what a turn does run on balanced
    (the routing planner `request_planning`, critical review `critical_review`: plan sufficiency, the cascade's review, the reach judge), the bulk calls run on the cheapest
    (extraction `request_extraction`, card building, context retrieval, labels), and classification stays fast only (the hub's `role_tiers.csv`, constraints
    `decisive_balanced_min` and `bulk_fast_only`; the metric alone still picks what it picked and the row shows it). Quest placement stays classification, fast only (his standing rule, so no
    stronger tier even to test). A metric run is unaffected: `QAR_EVAL_TIERS=cheapest` pins every tier to the fast model, and a run that measures the policy sets `QAR_EVAL_TIERS=real` and
    states its price first. Estimated list price per case on the 60-case `end_to_end` set (2026-12-21, subscription, planner tokens as the claude CLI reports them): the cheapest tier for every
    call $0.011; the policy with the planner on balanced (Sonnet, $2 and $10 per million tokens) $0.12 at the planner's measured 32,000 input tokens per call (1.5 calls a case), or about $0.09 with the compact planner prompt that is now the default (22,000 tokens per call, reported as 3 runs of the 60 cases passing 55, 55 and 55 against 54, 54 and 55 for the full prompt; those six runs are not in `evaluation/components/runs.csv`, and the four rules taken back were chosen on the same cases, so the claim stands unverified until a recorded run includes cases the choice did not see). A planner call is priced on what it is sent, so the prompt is cut before
    the tier is raised; critical review did not run in these 60 turns, so its added price is not measured here (planner output priced at 1,100 tokens a call, an assumption; list prices without the cache multipliers).
  - The planner prompt's budget (hub knowledge `k-planner-3`): content retrieved for this request, never a full catalogue. Measured on one planner call of about 36,000 input tokens: 56 percent
    doctrine, 22 percent tool guidance, 9 percent the output schema, 6 percent web instructions, 5 percent the request and its context. The tools of the practiced operation muscle memory matched come first with
    their whole guidance, at most two ranked others are added and shown briefly, and a paragraph shared by several tools prints once. The default planner prompt is the compact profile (Joshua, 2026-12-21), which cuts the average planner call 30 percent (31,700 to 22,000 tokens). It keeps the schema's field descriptions (stripping them lost E2E-SCI-01, 0 of 3 against 3 of 3, so `QAR_PLANNER_COMPACT_SCHEMA=1` is its own opt-in) and took back the confirm rule (E2E-JARVIS-10, 0 of 3 to 3 of 3) and three grounding rules; `QAR_PLANNER_PROMPT_PROFILE=full` restores the whole doctrine.
- **Inputs:** committed code, the component's case files, the model backend named by the environment, a disposable world for
  the dev arm (never real user data).
- **Outputs:** a row in `results.csv` with `git_sha`, `cases_sha`, `model`, calls, tokens and cost.
- **Effects:** model spend on live arms; the dev arm drives a development server only.
- **Who approves spend:** approved by Joshua on 2026-10-19 and widened on 2026-10-21 ("You don't need to ask me for every eval
  run, only if total across Spiritual Data for the day would be over $5"). A run on the cheapest tier against development, of any
  size including a full set, an AI may approve for itself, inside a call budget written in the task before the run, whenever the
  day's total including the run stays within the cap. The cap is
  **$5 across all of Spiritual Data in any rolling 24 hours** (his words: "budget is $5 across all of Spiritual Data in a given
  24 hours"). The cap is counted in one ledger shared by every repository and every AI run, which Spiritual Data keeps
  outside this public repository: before the run the AI reserves its estimate there, and a reservation that would take
  the last 24 hours past $5 is refused, so that run goes to Joshua instead; after the run it records the actual cost from
  the results row. A run that
  would take the day past $5, a stronger tier, or anything against production or user data goes to Joshua through the
  approval-gate as a decision-request. Run size alone no longer does (this replaces his 2026-10-06 rule on full runs). Mirror:
  quest-backend's `esoi/metric-run-policy.md`; commit a293903a (checks on the esoi library) and the October follow-up that
  moved the policy into `esoi/`.
- **Stale when:** the row has no `git_sha` or `cases_sha`; the case files changed (hash differs); it was recorded on uncommitted code
  (`-dirty`); the measured code or the arm's files changed since its commit (`esoi check --strict`); or the model, its price or
  the provider's behavior changed. The first four are checked by the tool; the last needs the scheduled re-measurement below.
  - Pending Joshua's confirmation: `qar_overall` (QME6, QME7) counts a row as stale only when a commit since it touches code that arm
    declares it depends on (`esoi/components.csv`, the implementations' files, its own evaluation folder, the shared helpers);
    an arm that declares nothing keeps the repository-wide rule, and `esoi check --strict` still applies the repository-wide rule.
- **Re-measure when models or prices change:** when a model alias or price table changes (for example a new tier default or a
  price correction), re-run the selected arm and its nearest rival at the 10-case stage, then 30 if the verdict is not WIN.
  - Pending Joshua's decision: a quarterly re-measure of the selected arms of the live components. Proposed default: no
    schedule; re-measure only on a model or price change.

## Alternatives (implementations of the policy)

| Alternative | Used for |
|---|---|
| On a decision or a changed case | offline arms (a changed file informs and is never a trigger by itself) |
| On a decision | live arms (staged, budgeted) |
| On drift | model or price changes: re-measure the selected arm and its rival |
| On a schedule | considered for a periodic re-measure of the live selections; not adopted until a model change slips through |

## The metric of the policy

The share of selection changes (edits of `selected` in `solutions.csv`) that cite a current row at the time of the commit, and the
spend of the runs behind each. Counted from `git log` of `solutions.csv` and `results.csv` until a harness run records it.

## Governed metric runs (rows for `metric_runs.csv`)

| metric_id | arm | trigger | stages | call_budget | cost_estimate | approver | stale_when |
|---|---|---|---|---|---|---|---|
| each offline component's metric | offline | a decision depends on it, or its cases changed | whole set | none | none | none | cases changed (a run), the code the arm imports changed since commit (informs), dirty |
| classification, quest_ops, recipe_fast_path, esoi_behavior (chat arm), esoi_judge, chat_quality | live | a decision | 3, 10, 30 | set per run in the task before the first stage, inside the $5 per rolling 24 hours cap across Spiritual Data | calls x price, written first | AI for dev 3 and 10-case stages within the cap, Joshua beyond | as above, and a model or price change |
| answer-a-turn (dev arm) | live | a decision | 3, 10 | set per run | calls x price | AI for dev, Joshua beyond | as above, and any change to the dev world |

## Approved waivers

Approved by Payal via decision `teamdec_53070164972e` (read as accepting the recommendation),
each kept valid and re-run by the staged ladder when budget allows:

- Serper and Brave search-the-web fallbacks: `web_search_live` (waiver `S20,search-the-web` in `esoi/waivers.csv`).
- The `claude -p` reference worker (`run-deep-work` subprocess): `evaluation/components/deep_runner`.
- The fast-tier arm of label-context-cards: waiver `S10,label-context-cards:fast_model_labels_fast` in `esoi/waivers.csv`.
- Paid live runs stay inside the daily cap set in this file.

