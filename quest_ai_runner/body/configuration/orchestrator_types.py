"""``OrchestratorConfig``: the settings of a lane's turns and workers."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from hubofhubs.api import DEFAULT_CARD_MERGE_SIMILARITY, DEFAULT_DEEP_MAX_TURNS
from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import tier_for_call


@dataclass
class OrchestratorConfig:
    deep_max_turns: int = DEFAULT_DEEP_MAX_TURNS
    # OUR OWN GOAL LOOP (replaces Claude Code's /goal). After the deep worker runs, the brain
    # verifies the done-standard with one cheap LLM call; if it is not yet met, it feeds back what
    # went wrong / what to do next and re-runs, up to this many attempts. 1 = no verify-retry (single
    # shot). This is more token-efficient than /goal (which re-verifies inside the worker every turn)
    # and lets the brain steer the next attempt. NOTE: now a HARD SAFETY CAP on attempts; the PRIMARY
    # stop is the token budget below.
    deep_goal_max_iterations: int = 8
    # Attempts a deep goal gets once the verifier reports ``tool_failure`` (a tool or service the
    # work needs is failing in a way a retry cannot fix). One retry covers a transient blip; more
    # only re-run a model, a stronger one each time, against the same broken tool.
    deep_tool_failure_attempts: int = 2
    # Overall TOKEN BUDGET for one turn's deep goal loop (sum of the worker's reported tokens across
    # attempts). The loop keeps iterating + escalating the model WHILE under budget; None disables it
    # (then only the attempt cap applies). The consumer sets this from an env var so it is operator-
    # tunable. Default allows a few full deep attempts.
    deep_goal_token_budget: Optional[int] = 300_000
    # A QUEUED TASK'S FIRST RUN GOES STRAIGHT TO A DEEP RUN: the task executor passes the task's own
    # text as ``deep_goal``, so the run makes no planner call (the largest prompt of a background
    # run, thousands of tokens) and no turn-start context search. The deep worker reads what it
    # needs itself and the goal check still judges the result. Off by default: a task that is only
    # a question then costs a deep run instead of a cheap answer, and a library cannot know which
    # it is running. A deployment whose tasks are work orders (and whose deep runs are free, as on
    # a Claude subscription) turns it on with QAR_TASK_DIRECT_DEEP.
    task_direct_deep: bool = False
    # A task whose person already chose an environment (``env_id``) or listed its work types
    # (``work_types``) skips the planner too: nothing is left for it to decide. On by default.
    task_route_declared: bool = True
    # The deep-worker MODEL LADDER: models tried in order, escalating to a STRONGER one when a goal
    # is not met (the failure may be a model-capability gap). The deep worker is Claude Code, so
    # these are Claude models/aliases (fast -> strong, e.g. ["haiku","sonnet","opus"]). None = use the
    # single model the orchestrator was given (back-compat). The consumer sets it (e.g. from
    # QAR_DEEP_MODELS); an explicit per-task model request or a guidance "model preference" pins the
    # model and disables auto-escalation.
    deep_model_ladder: Optional[List[str]] = None
    # THE START OF A DEEP RUN nobody pinned is the hub's tier rule (``deep_model_selection.plan_start``): the cheapest tier measured
    # good enough, unless a guidance card or the operator's configuration names one. ``deep_model_ladder`` (``QAR_DEEP_MODELS``) is the
    # escalation ladder; unset, it is the registry's tiers in order. ``deep_auto_model`` False (``QAR_DEEP_AUTO_MODEL=0``) uses the
    # resolved ladder from its first rung, as before. ``deep_difficulty_models`` holds ONLY what an operator set
    # (``QAR_DEEP_MODEL_SIMPLE`` / ``_NORMAL`` / ``_HARD``): operator configuration counts as standing guidance, so a model here is
    # the start for work of that difficulty; empty means the hub rule decides.
    deep_auto_model: bool = True
    deep_difficulty_models: Dict[str, str] = field(default_factory=dict)
    # Every ``*_tier`` default below is its call's tier from the hub's role table (``tier_for_call``); a lane's explicit setting (QAR_PLANNER_TIER and the
    # like) is passed as ``requested`` to ``resolve_role`` and applied under the guards, so no default here names a tier.
    planner_tier: str = tier_for_call("route-a-message.planner")
    # The tier a milestone progress turn writes its deliverable on (QAR_MILESTONE_WRITER_TIER overrides it); the structured judgments stay on the cheap tier.
    milestone_writer_tier: str = tier_for_call("milestone-progress.deliverable")
    # The skill the deep worker carries out on a milestone deliverable's solution (by name; the lane that runs the work finds it under its skills root,
    # QAR_SKILLS_ROOT). QAR_DEEP_WORK_SKILL overrides it; empty sends the plain brief.
    deep_work_skill: str = ""
    # Absolute folders this deployment works in (the corpus root, the deep worker's folder). A final reply shows a path under one of
    # them relative to it, and the folder itself as "the working folder" (the hub's machine path helper). Empty = nothing hidden.
    private_path_roots: List[str] = field(default_factory=list)
    # GUIDANCE PRE-SELECTION: how many use-case-specific guidance cards the orchestrator asks a
    # wired GuidanceProvider to pre-select (via select()) for the "APPLICABLE GUIDANCE" block
    # before planning. Only consulted when a GuidanceProvider is wired; otherwise inert.
    guidance_topk: int = 3
    # GOAL-VERIFICATION JUDGE TIER. The tier ``_verify_goal`` (the met/not-met + claims-honesty
    # verdict) resolves its model from. This verdict is the run's risk gate: it decides done vs
    # needs_you/failed and whether a reply's completion claims are honest, so a wrong verdict either
    # ships a false "done" or triggers a full regeneration / deep re-run — both far costlier than
    # the tier delta on ONE small call whose inputs are already hard-capped (~12.5k chars). Spend
    # the strong model on judgment, keep the cheap tiers for gathering. Empty string falls back to
    # ``planner_tier`` (the previous behavior).
    verify_tier: str = tier_for_call("verify-goal.verdict")
    # INTENT-DIRECTIVE JUDGE: the FALLBACK for a turn whose planner gave no usable ``user_intent``
    # verdict (the planner's structured verdict decides every other turn for free, on the call it
    # already makes). ONE structured LLM call judges the message instead of guessing. This is a
    # ROUTING decision, not the run's outcome gate (``verify_tier`` is that), so it defaults to the
    # cheaper "balanced" tier. The call is hard-timeout-guarded (``intent_judge_timeout_seconds()``)
    # and falls back to "not a directive" on any failure/timeout/parse miss, so it can never block
    # the turn.
    intent_judge_tier: str = tier_for_call("judge-a-decision.intent-directive")
    # THE PERSON'S LOCAL SOLUTIONS (``higher_mind/objectives/local_solutions``): ``source(request) -> ranked candidates`` over the indexes of their own projects, so a reply or a deep run uses what
    # exists before proposing something new. None never looks.
    local_solutions: Any = None
    # WHERE STOPPED WORK KEEPS WHAT IT MADE (hub: continue-a-path-from-kept-outputs): a store with ``read``, ``put`` and ``claim``. A task that stops and is taken up again answers the model calls it
    # already paid for from here. None keeps nothing.
    kept_outputs: Any = None
    # ASYNC POST-DEEP CONTEXT-CARD UPDATER. After a deep task finishes (answer already delivered),
    # an ASYNC, best-effort LLM process updates THIS user's context cards to prepare for future
    # similar requests: it appends a "future context" instruction to each deep brief, parses that
    # section back out of the result, makes ONE cheap LLM call to plan card edits (fields + content,
    # corrections, removals), and applies them via the card-update API. ON by default; fully inert
    # when no card-update-capable store, no provider, or this toggle is off (then deep is byte-for-
    # byte unchanged, including the brief: the future-context block is appended ONLY when active). The
    # consumer can disable it from env/config. The updater never blocks the answer and never raises.
    async_card_update: bool = True
    # Hard cap on how many CARDS the updater will touch in one run (keeps a best-effort background
    # write bounded regardless of what the LLM returns).
    async_card_update_max_cards: int = 6
    # Hard cap on edit OPERATIONS (add/replace/remove items + field edits) applied per card.
    async_card_update_max_edits_per_card: int = 12
    # SEMANTIC CARD-MERGE threshold (cosine). When the updater would CREATE a new card, it first asks
    # the card store's optional ``find_similar_card`` capability whether a card this similar already
    # exists for THIS user and, if so, redirects the edit to UPDATE that card (no near-duplicate twin).
    # HIGH by default (clear-twin only); 1.0 effectively disables the behavior, and a store without
    # embeddings (no ``find_similar_card``) skips it entirely. See DEFAULT_CARD_MERGE_SIMILARITY.
    card_merge_similarity: float = DEFAULT_CARD_MERGE_SIMILARITY
    # WARM RECENT-CONTEXT FALLBACK (see core/recent_context.py). ON by default. When a
    # RecentContextStore is wired (``Orchestrator.recent_context``), each turn synchronously loads
    # the small set of cards the CONVERSATION's own recent turns selected (a fast local file read,
    # no LLM call) and gates them through ``filter_relevant`` (pure lexical overlap, no LLM) before
    # merging any survivors into context_view. This is what keeps a follow-up turn warm even when
    # the fresh background assembly times out or nothing is wired at all. False disables the
    # fallback even when a store is wired. Env: QAR_RECENT_CONTEXT ("0"/"false" disables; read in
    # cli.py's _config_from_env).
    recent_context_enabled: bool = True
    # Hard cap on how many recent-turn cards ``filter_relevant`` may let through in one turn (these
    # are ADDITIONAL to whatever the fresh assembly finds, so kept small). Env:
    # QAR_RECENT_CONTEXT_MAX_CARDS (read in cli.py's _config_from_env).
    recent_context_max_cards: int = 6
    # Whether the WARM recent-context store's "global" scope (everything recently selected anywhere,
    # not just this conversation/quest) is consulted at all. True by default. Setting this False
    # turns off ONLY cross-conversation/cross-quest memory -- conv- and quest-scoped warm context
    # keep working unchanged. Env: QAR_RECENT_CONTEXT_GLOBAL ("0"/"false" disables; read in
    # cli.py's _config_from_env).
    recent_context_global_enabled: bool = True
    # QUEST AI ANTICIPATION ENGINE (see core/anticipation.py), opt-in (default OFF -- with the
    # flag off, or no Anticipator wired, the run is BYTE-FOR-BYTE identical: zero anticipation
    # calls, zero threads, zero events, no store files touched; the same guarantee the overseer
    # gives). When ON and an Anticipator is wired (``Orchestrator.anticipator``), each turn:
    #   * at TURN START, observes the actual message against the live predictions planned after
    #     the previous turn (every prediction gets an outcome score -- the logged objective
    #     function -- and its source pattern gets the EMA hit/miss update), and when the best
    #     match clears MATCH_SERVE, seeds the turn with that prediction's PRECOMPUTED context as
    #     a cheap discardable hint (CACHED_HINT_GATE doctrine; the normal path is untouched);
    #   * at TURN END, learns the ask pattern and plans the next predictions (with precomputed
    #     bundles) in a background daemon thread that never blocks the returned answer.
    # Pattern-based only in this lane: NO LLM calls anywhere in the engine. Env: QAR_ANTICIPATION
    # ("1"/"true" enables; read in cli.py's _config_from_env).
    anticipation_enabled: bool = False
    # OPTIONAL one-LLM-call-per-turn refresh of the anticipation predictions (see
    # core/anticipation.py ``Anticipator.refresh``): refines chip display text, drops
    # conversation-obsoleted predictions, adds a few follow-ups. Default OFF so the lane stays
    # zero-LLM by default; enabling it only takes effect when an Anticipator with a wired ``refiner``
    # is present (``resolve_anticipator`` builds one from ``cfg.model_provider`` when this is on).
    # Env: QAR_ANTICIPATION_LLM ("1"/"true" enables; read in cli.py's _config_from_env).
    anticipation_llm_enabled: bool = False
    # NEURAL PATHWAYS (the hub's Pathing; ``intelligence/subconscious/neural_pathways/``): a ``PathwayLog`` the consumer supplies (None, the default, means off and
    # prompts unchanged). The turn's scope is ``context_meta["pathway_scope"]`` (the consumer passes its user id). Reads that at least two similar earlier requests
    # that met their goal needed run before the first plan within ``pathway_prefetch_seconds``; the turn's executed steps are recorded after the reply.
    # ``neural_pathways_enabled`` False (env QAR_NEURAL_PATHWAYS=0) turns it off.
    pathway_log: Optional[Any] = None
    neural_pathways_enabled: bool = True
    # "EXPLAIN HOW I GOT THIS" (see core/answer_explanation.py), opt-in (default OFF -- with the
    # flag off the run is byte-for-byte what it was: zero extra calls, no extra event).
    # When ON, a turn that PASSES the model-free eligibility predicate (it read, executed, ran
    # deep, answered on assembled context, took more than one step, searched the web, or the runner
    # kept a metric result for it) emits ONE extra EVENT_EXPLANATION carrying a user-facing account
    # of how the answer was reached, with the metric before and after in its ``metrics`` list.
    # Placement is deliberate: the call runs AFTER EVENT_RESULT and BEFORE EVENT_DONE, so the
    # answer is already on the reader's screen while it is being written. The answer is never
    # delayed by it. Ineligible turns (plain small talk) emit nothing, so a consumer's toggle
    # simply does not appear. Env: QAR_EXPLAIN_ANSWER ("1"/"true" enables).
    explain_answer: bool = False
    # A long run from a terminal or a channel is kept in Quest as an ended AI task (see consciousness/request_intake/kept_run.py). Env: QAR_KEEP_LONG_RUNS ("0" turns it off).
    keep_long_runs: bool = True
