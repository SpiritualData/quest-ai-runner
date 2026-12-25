"""``OrchestratorConfig`` (every knob of the loop) and ``OrchestratorResult`` (what a run returns).

Split out of ``orchestrator.py`` by definition; ``orchestrator`` re-exports every name here.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence
from dataclasses import dataclass, field

from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import tier_for_call
from quest_ai_runner.intelligence.mind.planner.planner_prompt import DEFAULT_PLANNER_PROMPT_PROFILE
from hubofhubs.api import DeepResult
from hubofhubs.api import ExecutionRecord
from quest_ai_runner.intelligence.mind.orchestrator_constants import (
    AUTO_FOLLOWUP_MAX_RUNS, AUTO_FOLLOWUP_TOKEN_BUDGET, DEFAULT_CARD_MERGE_SIMILARITY, DEFAULT_DEEP_MAX_TURNS, DEFAULT_MAX_CONSECUTIVE_READS,
    DEFAULT_MAX_DEEP_SUBTASKS, DEFAULT_MAX_PLAN_STAGES, DEFAULT_MAX_PLAN_TASKS, DEFAULT_MAX_ELAPSED_SECONDS, DEFAULT_MAX_GATHERED_CHARS,
    DEFAULT_MAX_GATHER_CHARS, DEFAULT_MAX_PARALLEL, DEFAULT_MAX_READS_PER_STEP, DEFAULT_MAX_STEPS, DEFAULT_MAX_SUBQUESTIONS,
    DEFAULT_PLANNER_ABBREVIATE_REPEAT_CONTEXT, DEFAULT_PLANNER_COMPRESS_OVER, DEFAULT_PLANNER_CONTEXT_MAX_CHARS,
    DEFAULT_PLANNER_GATHERED_MAX_CHARS, DEFAULT_PLANNER_TRANSCRIPT_MAX_CHARS, DEFAULT_PLANNER_RECENT_FULL,
    DEFAULT_MAX_RESEARCH_SECONDS, DEFAULT_RESEARCH_TURN_STEPS)


@dataclass
class OrchestratorConfig:
    max_steps: int = DEFAULT_MAX_STEPS
    max_elapsed_seconds: float = DEFAULT_MAX_ELAPSED_SECONDS
    max_gathered_chars: int = DEFAULT_MAX_GATHERED_CHARS
    max_reads_per_step: int = DEFAULT_MAX_READS_PER_STEP
    # RECORDS GATE (second stage). The consumer's way of turning the assembled context into read specs for the record sources it names (the ids of
    # the logs and collections the context lists, in the consumer's own read-spec shape). Called only when the planner twice answered
    # an answer it reported as resting on the person's records without reading any this turn; None (the default) leaves the gate at its note.
    owed_record_reads: Optional[Callable[[str], List[Dict[str, Any]]]] = None
    # PAST-ACTIVITY GATE. The consumer's read-only operation that finds what people asked the AI and how it answered (by person and time),
    # limited to what the asker may read. When the person's message names someone and the planner would ask them for a title or a date,
    # the code runs it once first (``tool_guards.past_activity_reads_owed``). None (the default) leaves the gate off.
    past_activity_operation: Optional[str] = None
    max_parallel: int = DEFAULT_MAX_PARALLEL
    max_subquestions: int = DEFAULT_MAX_SUBQUESTIONS
    max_deep_subtasks: int = DEFAULT_MAX_DEEP_SUBTASKS
    # STAGED PLANS (hubofhubs.orchestrate.staged_plan). True lets the planner write ``deep_subtasks`` with nesting,
    # a list of lists: a list is a sequence, and a step of a sequence may itself be a list of tasks
    # that run together; a task may say ``run_when`` (always, prev_met, prev_not_met). A deep runner
    # that offers ``run_staged_plan`` realises the plan its own way; otherwise it runs in process,
    # step by step. False (default): the schema and normalizer accept the flat list only, unchanged.
    staged_plans: bool = False
    max_plan_stages: int = DEFAULT_MAX_PLAN_STAGES
    max_plan_tasks: int = DEFAULT_MAX_PLAN_TASKS
    deep_max_turns: int = DEFAULT_DEEP_MAX_TURNS
    max_gather_chars: int = DEFAULT_MAX_GATHER_CHARS
    max_consecutive_reads: int = DEFAULT_MAX_CONSECUTIVE_READS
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
    # AUTOMATIC FOLLOW-UP RUNS for a queued task (``runner/auto_followup.py``): when a task's deep
    # run ends with the original ask clearly unfinished and nothing is waiting on a person, the task
    # executor starts up to this many further deep runs for the remaining items. 0 turns it off.
    auto_followup_max_runs: int = AUTO_FOLLOWUP_MAX_RUNS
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
    # Token budget over the whole chain of runs (the first run plus its follow-ups); None disables
    # the guard (then only the run cap applies).
    auto_followup_token_budget: Optional[int] = AUTO_FOLLOWUP_TOKEN_BUDGET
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
    # The SAME goal loop applied to plain ANSWERS (not just deep execution): after an answer is
    # written, the brain verifies it meets the goal at the quality bar (the guidance cards selected
    # for the input) and, if unmet, regenerates with steering — up to this many attempts. Only
    # engages when a GuidanceProvider is wired (there is a quality bar to check). 1 = no verify-retry.
    answer_goal_max_iterations: int = 2
    # Every ``*_tier`` default below is its call's tier from the hub's role table (``tier_for_call``); a lane's explicit setting (QAR_PLANNER_TIER and the
    # like) is passed as ``requested`` to ``resolve_role`` and applied under the guards, so no default here names a tier.
    planner_tier: str = tier_for_call("route-a-message.planner")
    # Per-step planner-view leaning (see DEFAULT_PLANNER_* above). The full ``gathered`` is always
    # kept for the final answer; these only trim what the cheap PLANNER re-reads each re-plan step.
    planner_recent_full: int = DEFAULT_PLANNER_RECENT_FULL
    planner_compress_over: int = DEFAULT_PLANNER_COMPRESS_OVER
    # Character caps on what the planner prompt carries (0 = uncapped). Transcript and gathered keep
    # the NEWEST text, context keeps its head; each cut leaves a "[truncated N chars]" marker.
    planner_transcript_max_chars: int = DEFAULT_PLANNER_TRANSCRIPT_MAX_CHARS
    planner_context_max_chars: int = DEFAULT_PLANNER_CONTEXT_MAX_CHARS
    planner_gathered_max_chars: int = DEFAULT_PLANNER_GATHERED_MAX_CHARS
    # On re-plan steps (step > 1), replace the unchanged transcript + static context_view with a
    # short reference note (they were sent in full on step 1). Default off → unchanged behavior.
    # The final ANSWER path is never affected — it always grounds on the full transcript/context.
    planner_abbreviate_repeat_context: bool = DEFAULT_PLANNER_ABBREVIATE_REPEAT_CONTEXT
    # WHICH PLANNER PROMPT this run sends: "compact" (the default since 2026-12-21) or "full", the
    # whole doctrine; compact is the same doctrine with the parts a planner does not use removed. See PLANNER_PROFILES. The reason to
    # pick "compact" is cost and small-model reliability: a planner call is almost all input
    # tokens, and the compact profile cuts them by about 30 percent, which matters when the point
    # of the deployment is to run routing on a cheap model.
    planner_prompt_profile: str = DEFAULT_PLANNER_PROMPT_PROFILE
    # THE DECIDE SCHEMA WITHOUT ITS FIELD DESCRIPTIONS (the compact schema), on its own: the doctrine of the full profile already says what each field is for, and a
    # provider that renders the schema into the prompt (the claude CLI) pays for the descriptions on every planner call. The one description the hand-off needs stays
    # (``COMPACT_SCHEMA_KEPT_DESCRIPTIONS``). Off by default and NOT implied by the "compact" profile: measured 2026-12-21, the stripped schema lost E2E-SCI-01 (0 of 3 runs
    # against 3 of 3 with the descriptions), a literature answer that must cite the works it read.
    planner_compact_schema: bool = False
    # THE ROUTING DECISION'S OWN MODEL. Empty (the default) resolves ``planner_tier`` as before.
    # A model id here is used verbatim for the decide call ONLY, so a deployment can put the
    # routing decision on a different model from everything else that shares ``planner_tier``
    # (card updates, request understanding, summaries, fallbacks). Routing is mostly input
    # tokens, so it is the call most worth moving to a cheap model, and it is the only one that
    # was measured there (docs/explanation/cheap-model-routing.md).
    planner_model: str = ""
    # THE OVERSEER CASCADE for routing decisions. Off by default. When on, the planner also
    # reports how sure it is of each decision (one extra enum field on the call it already makes,
    # zero extra calls), and a decision it is NOT sure of is re-decided by a STRONGER model that
    # sees only a short digest: the request, the cheap model's choice and reasoning, and the
    # grounding it needs, rather than the whole planner prompt again. The point is to buy the
    # strong model's judgment on the few percent of decisions that need it without paying its
    # input cost on all of them. See core/planner_cascade.py.
    # FINISH THE JOB BEFORE REPORTING (opt-in). On: the planner classifies the work (``work_shape``) and, for an
    # analysis, writes the checkable evidence that would show it done (``done_evidence``) on the planning call it
    # already makes; one pre-flight plan-sufficiency call runs ONLY for an analysis (core/orchestrator_preflight.py);
    # the goal verifier judges the evidence and the run's declared ``DeepResult.coverage``; and a run that has
    # partial results and keeps going emits an ``interim`` event with them. A lookup, action or conversation turn
    # makes no extra call and carries no extra prompt text. Off (default): none of this exists, and the planner
    # prompt and schema are byte-identical to a build without it. (The structural coverage gate in the goal loop
    # needs no flag: it reads only what a runner declares in ``DeepResult.coverage`` and is inert without it.)
    done_evidence_enabled: bool = False
    # INCREMENTAL REPLIES (docs/explanation/incremental-replies-and-asks.md). Off (default): the interim event fires only
    # as described above. On: when a turn's goal is not met and the goal loop WILL run again, the reader gets what exists
    # now, why more is coming and what happens next, as a separate message, decided by ``core/interim_policy.py`` from
    # structure only (verifier enum, receipts, coverage, a clock, two caps). The consumer persists it (turn id and
    # sequence are its to stamp). The ask-on-block path (a ``needs_person`` verdict files one deduplicated decision-
    # request) is NOT behind this switch: it only replaces text that looked like an ask but created nothing.
    interim_replies: bool = False
    # The tier a milestone progress turn writes its deliverable on (QAR_MILESTONE_WRITER_TIER overrides it); the structured judgments stay on the cheap tier.
    milestone_writer_tier: str = tier_for_call("milestone-progress.deliverable")
    # A milestone deliverable is made through the harness the ESOI cascade selected for work (the deep agent): inline when the deployment runs deep work
    # inline, as a background task when it queues it (the turn acknowledges). Off, or with no deep runner wired, the in-turn writer and depth loop make it.
    milestone_work_on_deep_harness: bool = True
    # The skill the deep worker carries out on a milestone deliverable's solution (by name; the lane that runs the work finds it under its skills root,
    # QAR_SKILLS_ROOT). QAR_DEEP_WORK_SKILL overrides it; empty sends the plain brief.
    deep_work_skill: str = ""
    # think-critically-about-a-request:every_request_measured -- a chat turn that plans a change reads its metric before and after by the deep goal's own code
    # (``turn_metrics``). Off keeps ``critical_thinking``; set from the selection of ``think-critically-about-a-request`` (``body/configuration/config.py``).
    measure_every_request: bool = False
    max_interims_per_turn: int = 4
    min_seconds_between_interims: float = 15.0
    # What the consumer's data and code paths CANNOT do, in plain words, handed to the pre-flight plan check so a plan
    # is judged against the real limits (for example: "a read returns at most 200 rows and a total is available by a
    # separate count; generated code cannot call a model"). Free text, consumer-written, empty = no stated limits.
    consumer_limits: str = ""
    # Absolute folders this deployment works in (the corpus root, the deep worker's folder). A final reply shows a path under one of
    # them relative to it, and the folder itself as "the working folder" (the hub's machine path helper). Empty = nothing hidden.
    private_path_roots: List[str] = field(default_factory=list)
    planner_cascade: bool = False
    planner_cascade_tier: str = tier_for_call("route-a-message.cascade-review")
    # WHICH DECISIONS get reviewed. A comma list of confidence levels ("low", "low,medium") and
    # of actions written "action:read". The default is the ACTION signal, not confidence, because
    # self-reported confidence was measured and did not work: a cheap planner answered "high" on
    # 84 of 86 decisions including 36 wrong ones (see core/planner_cascade.py). A decision with no
    # confidence reported is NEVER escalated on the confidence signal, so a parse failure cannot
    # escalate everything; the action signal has no such hole.
    planner_cascade_escalate_on: str = "action:read"
    # Hard ceiling on the digest the stronger model sees, in characters. The whole value of the
    # cascade is that the second call is small, so this is a real cap, not a hint.
    planner_cascade_digest_chars: int = 9000
    # THE REACH JUDGE (see core/reach_judge.py). One small question answered by a STRONGER tier
    # before planning: does what this request needs live inside the readable sources, outside them,
    # or in the world right now. Its verdict is stamped into the planner prompt as settled fact.
    # Off by default, and inert without ``read_reach_summary``, which only a consumer can write.
    # RECIPE FAST PATH (core/recipes.py). With a ``RecipeStore`` wired on the Orchestrator, a request
    # that matches an operation already worked out once (a tool call that succeeded) runs that
    # operation immediately, before understanding and context search, and the tool's receipt is the
    # answer. Inert without a store. ``recipe_allow_mutating`` False limits the fast path to
    # read-only tools. A new operation is learned from every successful planner ``tool`` action.
    recipe_fast_path: bool = True
    recipe_allow_mutating: bool = True
    # DEEP RECIPES: the same idea for a consumer whose operations are generated code run by a deep
    # runner rather than registered tools (Quest chat). A quest-data deep run that succeeded is
    # remembered; the next matching request skips the planner and the turn-start context search and
    # goes straight to that deep run, which still applies all of its own gates (approval cards,
    # write review). Needs a deep runner and a store; inert otherwise.
    recipe_deep: bool = True
    planner_reach_judge: bool = False
    planner_reach_judge_tier: str = tier_for_call("claim-reach.reach-judge")
    # The judge starts at the top of run(), concurrently with request understanding and context
    # assembly, and the first plan only COLLECTS it. This is how long that collect may wait before
    # planning proceeds without a verdict (exactly as with the judge off). It bounds a stuck judge;
    # it is not a latency target, since the judge normally finishes before context assembly does.
    planner_reach_judge_timeout_seconds: float = 20.0
    # CONSUMER-SUPPLIED: a short statement of what this deployment's reads can reach, and what its
    # attached execution environments handle. The library cannot know either, and a judge given a
    # generic guess would be worse than no judge, so an empty value disables the judge outright.
    read_reach_summary: str = ""
    # INSTANT ACK: when True, emit an immediate "Looking into this..." status at the top of run()
    # and launch a cheap one-sentence acknowledgment LLM call IN A BACKGROUND THREAD so it runs
    # CONCURRENTLY with context assembly + the first planner step.  The ack is emitted as an
    # EVENT_PARTIAL when it returns (~1 s); a failure is swallowed silently.  Default False so
    # existing callers see no behavior change.
    instant_ack: bool = False
    # CONVERSATIONAL NARRATION: when True, the orchestrator narrates the turn as ONE continuous,
    # human "thinking out loud" train of thought (the instant ack is just its first beat, not a
    # separate path): a short conversational line at each meaningful stage — the new message,
    # gathering context, running the deeper work — each CONTINUING the same thought and reacting to
    # what just came in (e.g. the planner's reasoning), the way a person says new things as they
    # occur to them. Lines are emitted as EVENT_PARTIAL (shown live in the chat bubble, not
    # persisted; spoken on voice). Generated at the cheap planner tier; the first beat runs
    # concurrently so quick turns add no latency, and slow stages (gather/deep) absorb the cheap
    # line since there is real wait to fill. Failures are swallowed (the turn never depends on
    # narration). Speaks in the selected rep's persona (rep_preamble) when available. Supersedes
    # instant_ack when set.
    narrate: bool = False
    # Consumer-supplied system prompt defining HOW to narrate (voice, style, rules). When None, a
    # sensible generic default is used. The selected rep persona is always applied on top of it.
    narration_system_prompt: Optional[str] = None
    # GUIDANCE PRE-SELECTION: how many use-case-specific guidance cards the orchestrator asks a
    # wired GuidanceProvider to pre-select (via select()) for the "APPLICABLE GUIDANCE" block
    # before planning. Only consulted when a GuidanceProvider is wired; otherwise inert.
    guidance_topk: int = 3
    # BROKEN-PROMISE CHECK, folded into the goal verification. When on, every answer turn's goal
    # verdict also judges whether actions the reply CLAIMS it completed are backed by the turn's
    # EXECUTION RECORD (the brain itself can never change files/data; only deep runs can). An
    # unsupported claim remediates inside the answer goal loop: execute the work for real via a
    # deep run when NOTHING ran this turn (safe), otherwise regenerate the reply to be honest and
    # flag the result partial (so a background task maps to needs_you/failed, not done). ON by
    # default. ``max_remediations`` caps the execute-for-real re-runs (only when no action ran).
    verify_claims: bool = True
    # CHEAP INFORMATION TURNS: a turn that only asks to be told something (the planner's ``user_intent`` is ``ask``, it answers, it
    # changes nothing) spends few model calls. Later context reads in the turn search and score without the model passes and
    # escalate to the full assembly only when the cheap result is weak or empty; the goal-verifier loop is skipped; the "how I got
    # this" panel is built from the turn's record without its prose call. False is the other arm: every turn takes the full path.
    cheap_information_turns: bool = True
    # RESEARCH TURNS: an information turn that has read the live web (a ``web`` or ``web_page`` read ran this turn) is research, and a
    # question that needs several searches (a count to estimate, sources to compare) cannot be answered after one re-plan. It keeps the
    # plain two-step budget of an information turn until it has searched, then up to this many steps (never above ``max_steps``).
    research_turn_steps: int = DEFAULT_RESEARCH_TURN_STEPS
    # The reading time of such a turn (``max_elapsed_seconds`` otherwise); the clock of both starts at the first plan, not at the turn's start.
    research_turn_seconds: float = DEFAULT_MAX_RESEARCH_SECONDS
    # Rounds of reading the closing goal check may start when it finds the answer unmet (a source unread, figures missing), before the answer is rewritten.
    verify_read_rounds: int = 2
    # The most times the closing critical-data check rewrites a reply it judged not to answer the request (``critical_data_pass.check``). One: a second rewrite by the same
    # writer, from the same reads and the same steering, did not change the judgment in any of the traced turns (it cost a rewrite and a judgment, about 2.5 seconds),
    # which is the stall the hub's stop decision exists to end. 2 restores the earlier two rewrites; 0 judges the reply and never rewrites it.
    critical_data_max_passes: int = 1
    max_remediations: int = 1
    # SUPPORT CHECK, folded into the SAME verdict as ``verify_claims`` (no extra call): the verdict
    # also flags factual claims or advice the reply states as certain that nothing this turn
    # supports (``claims_unsupported``). A flagged reply is rewritten ONCE to state its basis,
    # hedge, or drop the claim. Only consulted when ``verify_claims`` is on.
    verify_support: bool = True
    # REPLY CHECK (the hub's Decision Check, ``decision_check/reply_views.py``): before the reply is sent, independent cheap-tier views hold it to what the turn read and
    # to the actions it executed, and only a span an independent call confirms is rewritten or removed. Off until its measured result says it pays.
    reply_check: bool = False
    reply_check_tier: str = tier_for_call("reply-check.view")
    reply_check_max_calls: int = 40            # a runaway guard only: confirmations of every flagged span run on top of it, every call on the fast tier
    reply_check_mistakes_path: str = ""      # where the reply check's confirmed-but-removed spans are kept as mistake records for the learning loop; "" keeps none
    # LAST-RESORT DEEP RUN: when the turn's goal verdict is definitively NOT met and no deep run
    # was attempted this turn, run ONE deep pass before handing the user a non-answer (for example
    # "I don't have material on that, which file should I look in?"). Only applies when a deep
    # execution path is wired. The in-loop ``need_more_context`` escalation still comes first.
    deep_before_giving_up: bool = True
    # PURSUING AN UNMET GOAL (Critical Thinking's ``pursue``). The last net above (``deep_before_giving_up``) runs through the hub's bounded replan: while the goal is
    # unmet and the read-only deep search is untried, it runs before the reply is sent (``pursue_max_replans`` rounds, ``pursue_wall_seconds`` in all).
    # A search estimated longer than ``pursue_inline_seconds`` sends the current reply first with one plain "still working" line, and continues
    # as a queued follow-up that posts to the same conversation when a queue runner is wired, else inline. ``pursue_deep_seconds`` is the estimate.
    pursue_max_replans: int = 2
    pursue_wall_seconds: float = 300.0
    pursue_inline_seconds: float = 60.0
    pursue_deep_seconds: float = 120.0
    # STRUCTURAL SUFFICIENCY GATE (see hubofhubs.critique.sufficiency). The prose SUFFICIENCY gate in the
    # planner prompt is an instruction the model may simply not follow: a real turn answered from a
    # card item that held only a short synthesized SUMMARY of a note, and spent its reply telling
    # the user it had "only the header" and asking whether to go and fetch the rest. When on, a plan
    # that terminates in "answer" while a declared-ABRIDGED context item's ``full_ref`` read spec
    # has NOT been executed this turn is turned into ONE "read" step that executes it, and the loop
    # re-plans with the full text in GATHERED. Keyed entirely off structured data (the item's own
    # declared fetch spec vs the read specs that actually ran), never off words in the model's
    # output. INERT unless a content item declares ``full_ref``: with no declaration there is
    # nothing to fetch, no notice is rendered, and the turn is byte-for-byte what it was.
    full_read_before_answer: bool = True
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
    # Before a tool call that CHANGES something runs on a person's question-shaped message, the intent judge is asked once whether
    # it orders a change; "no" refuses the call back to the planner (a "how do I add a habit?" is answered, not done).
    # None or a failed judgment lets the call through. Off with False.
    order_gate: bool = True
    # BRAINSTORM-RELEASE JUDGE TIER. The tier ``judge_brainstorm_release`` (does THIS message lift
    # the no-action hold?) resolves its model from. Deliberately NOT the planner tier: the planner
    # is cheap by design, and a cheap model reads any imperative -- including one purely about the
    # subject matter ("create a goal called X and add it to my plan") -- as "the user is asking to
    # proceed", which silently releases the latch and executes work in a conversation the user put
    # on hold. "balanced" buys the judgment that distinguishes an instruction ABOUT THE WORK (held)
    # from a release OF THE MODE (exit), on ONE small call that only ever runs while the latch is
    # held. Fail-safe: any failure/timeout/parse miss HOLDS (see judge_brainstorm_release).
    mode_release_tier: str = tier_for_call("judge-a-decision.mode-release")
    # EXECUTION MODE for this run, supplied by the CONSUMER per run (the orchestrator is stateless
    # about it; the consumer owns the latch and persists it wherever its conversation state lives).
    #   * "normal" (default): today's behavior, byte-for-byte.
    #   * "brainstorm": the user is thinking out loud and nothing may be acted on this turn.
    #     Reads, context assembly, and answers are UNTOUCHED (full context, full intelligence);
    #     what is disabled is ACTING: a planner "deep" or "confirm" degrades to "answer", and the
    #     nets that can only ADD execution (deferred deep, the message-intent escalation fallback,
    #     overseer escalations, claim-remediation and insufficient-context deep re-runs) are
    #     skipped. Any unrecognized value of this field behaves as "normal" (fail-safe). A
    #     consumer may drive this mode purely from its own state (a settings toggle, a slash
    #     command) without ever enabling planner-detected signals below.
    execution_mode: str = "normal"
    # ANSWER ONLY: a consumer whose person may be answered but nothing may be run for them (a plan that includes no actions). The turn is the one answer:
    # deep, confirm, clarify and acting tools degrade to it, and it is not checked, retried, escalated or turned into an ask, since a plan limit is not an
    # unmet goal. The consumer's system prompt says what the plan allows; no brainstorm wording is added.
    answer_only: bool = False
    # PLANNER-DETECTED MODE SIGNALS, opt-in (default OFF -- with the flag off, behavior is
    # byte-identical to a build without the feature: the planner prompt carries no MODE SIGNAL
    # block, the decide tool schema has no ``mode_signal`` field, and a stray ``mode_signal`` in
    # a response is ignored, so a planner misfire can never silently suppress a turn's actions
    # for a consumer that never asked for modes). When ON, mode CHANGES are detected by the
    # planner itself (LLM judgment on the planning call that already runs every turn, never
    # phrase matching) and reported via ``PlanDecision.mode_signal`` -> EVENT_MODE_SIGNAL +
    # ``OrchestratorResult.mode_signal``; an "enter_brainstorm" signal engages the gating for the
    # SAME turn. The orchestrator stays stateless; the consumer owns persisting the latch.
    #
    # EXIT is different, and deliberately does NOT ride the planner call. While the latch is held
    # (``execution_mode="brainstorm"``), a planner "exit_brainstorm" is IGNORED; the release is
    # decided once per turn by ``judge_brainstorm_release`` (a dedicated structured call at
    # ``mode_release_tier``), whose verdict is what sets ``mode_signal="exit_brainstorm"`` and
    # releases the gating for the same turn. See ``mode_release_tier`` for why: a cheap planner
    # judges a subject-matter imperative ("create a goal called X and add it to my plan") as a
    # request to proceed, which broke the latch exactly when it mattered most.
    mode_signals_enabled: bool = False
    # PER-IDEA THREADING, opt-in (default OFF -- with the flag off the planner prompt carries no
    # TOPIC block, the decide-tool schema has no ``card_thread`` field, a stray ``card_thread`` in a
    # response is ignored, no EVENT_CARD_THREAD is emitted, and no thread meta reaches the
    # assembler: byte-identical to a build without the feature, so other consumers are unaffected).
    #
    # When ON, THE IDEA IS THE CARD (see core/card_thread.py). Every turn is assigned to a context
    # card by the SAME planning call the orchestrator already makes (ZERO extra LLM calls): the
    # planner emits ONE field, "continue" | "switch_to:<card_id>" | "new:<label>", after being shown
    # a cheap PRIOR (the cards this turn's hybrid retrieval already scored, plus whatever the
    # consumer always wants offered). The prior only NARROWS and SURFACES; the model's judgment
    # decides, and any parse failure or ambiguity CONTINUES the current card. The resolved
    # assignment is reported via ``OrchestratorResult.card_thread`` + EVENT_CARD_THREAD; the
    # orchestrator stays stateless, exactly as it is about modes: the consumer owns the card store
    # and stamps its own messages.
    #
    # A topic switch is NOT a mode signal: it never touches the brainstorm latch (a new idea in a
    # held conversation is still held; a returning idea does not release it).
    card_thread_enabled: bool = False
    # DEFERRED DEEP IS QUEUED. Set True by a consumer whose wired deep runner QUEUES a planner
    # ``deferred_deep`` as a background task (confirming the enqueue and returning
    # ``DeepResult(met=True, deferred=True)`` with a hand-off sentinel as its output) instead of
    # executing it inline. Three things change, all so words and behavior stay truthful:
    #   1. The planner doctrine + decide-tool schema describe deferred_deep as queued background
    #      work the user is told about when it finishes (with the flag off they keep the inline
    #      same-turn wording; each wording is only ever shown when it is true).
    #   2. A CONFIRMED hand-off (a deferred deep result with met=True) rewrites the reply via the
    #      queued synthesis prompt (report the work as queued, never as done) and skips the
    #      answer goal-verification loop (the deferred contract: trust met, no re-verify of a
    #      sentinel, no relaunch); the result's exit_reason becomes "deferred".
    #   3. A deferred attempt that produced NO confirmed hand-off, AND no real inline output to
    #      report, regenerates the reply with an honesty steer so it never claims the work was
    #      queued or done (the honest-enqueue rule: "queued" may only be claimed after the enqueue
    #      is confirmed). A hand-off is only CONFIRMED when the result is deferred, met, error-free
    #      and carries a non-empty receipt; anything else is treated as a failed enqueue. If the
    #      deep work actually RAN inline this turn (e.g. the deferred runner key is missing from
    #      ``deep_runners``, so the normal wiring executed it for real), its output is folded back
    #      and reported as done: a turn that produced real work is never described as "not queued".
    # False (default): deferred_deep runs inline right after the answer, exactly as before.
    #
    # WIRING PRECONDITION: register the queue runner under ``deep_runners[DEFERRED_RUNNER_KEY]``.
    # That alone is enough for a planner-chosen ``deferred_deep`` to reach the queue: the hand-off
    # pins the runner explicitly, so it needs neither a ``deep_runner`` nor a
    # ``deep_runner_classifier``. The escalation nets that INFER deferred work from an answer
    # (answer_contains_work_to_execute, the described-work net, the message-intent fallback) also
    # fire for a queue-only wiring. Every OTHER deep path (a planner "deep" action, an overseer
    # escalate_deep, claim remediation) still needs real inline capability: a ``deep_runner`` or
    # ``deep_runners`` + a ``deep_runner_classifier``.
    deferred_deep_queued: bool = False
    # MINIMAL-INTERVENTION OVERSEER. A high-quality model reads a tiny digest of the run and writes a
    # tiny signal, watching the loop the way a person's awareness watches their own body walk: almost
    # always silent, occasionally sending one small course correction. It is consulted at two points
    # (inside the plan loop, and once at the answer checkpoint) and can redirect (nudge the next plan
    # with one hint), answer_now (stop reading and answer), escalate_deep (hand off to deep execution,
    # routine AI-doable work) or escalate_human (a genuine human-only fork). ON by default: a run
    # nobody is watching is the failure mode this exists to prevent, and every consult is pre-filtered
    # by a free non-LLM gate, capped per run, and non-blocking, so the cost of leaving it on is small
    # and bounded. Set ``overseer=False`` to opt out; when off the run is byte-for-byte identical
    # (zero overseer calls, no events, no threads). The overseer NEVER raises: any failure degrades
    # to "proceed" (do nothing).
    overseer: bool = True
    overseer_tier: str = tier_for_call("watch-a-run.overseer")       # the tier the overseer model resolves to (the hub resolves it by this name)
    overseer_every_steps: int = 1        # consult once every N plan steps (>= overseer_min_step)
    overseer_max_signals: int = 3        # hard cap on overseer consultations per run (both hooks)
    overseer_min_step: int = 1           # earliest plan step (1-based) the overseer may run
    overseer_digest_char_budget: int = 1600  # hard cap on the digest string fed to the overseer
    # NON-BLOCKING overseer (hooks A and B; see docs/explanation/overseer.md). The overseer's provider call runs
    # in a BACKGROUND thread and its result is polled with this timeout, so consulting it never
    # stalls the loop or the answer. 0.0 = a pure, non-blocking ``future.done()`` check (the design
    # default: never block). A small positive value lets the poll briefly WAIT for a still-running
    # consult; it always degrades to proceed (hook A) / ships the draft as-is (hook B) on timeout, so
    # it can never hang the run. Used mainly by tests to make the async apply deterministic.
    overseer_poll_timeout_seconds: float = 0.0
    # Hook B (final answer checkpoint) is the LAST look before the draft reaches the user, so unlike
    # hook A there is no later step to apply a correction one step late. Fix 11 made it fully
    # non-blocking by reusing ``overseer_poll_timeout_seconds`` (0.0), which removed its latency cost
    # but also removed its AUTHORITY: no provider call resolves in zero seconds, so in practice the
    # draft always shipped first and the verdict landed in a background finisher that, by design,
    # never touches the already-returned answer. A checkpoint that can never stop anything is not a
    # checkpoint. Hook B therefore has its OWN small bounded wait: long enough for a quick judge to
    # correct the same answer it is judging, short enough that a slow one still degrades to shipping
    # the draft and finishing in the background. Hook A stays at 0.0 (never stall the walk).
    # Set 0.0 to restore the fully non-blocking Fix-11 behavior.
    overseer_answer_checkpoint_timeout_seconds: float = 2.5
    # SITUATION STANDARDS (core/reply_standards.py). When the planner's ``reply_shape`` names a situation with a standard, or a
    # measurement of the draft already fails one (a date or name the turn never held), the checkpoint has real authority: it waits
    # this long for the verdict, may regenerate the reply up to ``reply_standard_max_repairs`` times (re-measuring after each, the
    # hint built from the measurements), and a draft that still fails is repaired deterministically (the unsupported sentence
    # dropped). ``reply_standards=False`` restores the plain checkpoint.
    reply_standards: bool = True
    reply_standard_wait_seconds: float = 12.0
    reply_standard_max_repairs: int = 2
    # STRUCTURE IN THE REPLY (hub: ground-conversations-in-structure; ``structure_reply``). The host's records port for the open subject's structure: ``read(subject) ->
    # {table: {id: row}}``. None leaves every reply plain whatever move the planner names.
    structure_records: Any = None
    # THE PERSON'S LOCAL SOLUTIONS (``higher_mind/objectives/local_solutions``): ``source(request) -> ranked candidates`` over the indexes of their own projects, so a reply or a deep run uses what
    # exists before proposing something new. None never looks.
    local_solutions: Any = None
    # WHERE STOPPED WORK KEEPS WHAT IT MADE (hub: continue-a-path-from-kept-outputs): a store with ``read``, ``put`` and ``claim``. A task that stops and is taken up again answers the model calls it
    # already paid for from here. None keeps nothing.
    kept_outputs: Any = None
    # Whether a framed or compared reply gets its closing paragraph from the single answer call (True) or from one small second call that code appends (False, the default).
    structure_in_one_call: bool = False
    # This bounds how long the BACKGROUND finisher will wait before giving up entirely (a late
    # resolution past this point is simply dropped; nothing is waiting on it).
    overseer_background_finish_timeout_seconds: float = 30.0
    # CHEAP, NON-LLM PRE-FILTER GATE for hook A (Fix 12): submitting a consult to the expensive
    # overseer model on a blind fixed cadence wastes calls on runs that are obviously fine. Hook A
    # only submits when at least one free signal suggests the step is actually worth a look:
    #   - consecutive_reads has crossed ``overseer_gate_min_consecutive_reads`` (a stuck read loop),
    #   - the plan repeats the previous step's action+goal (``overseer_gate_repeat_plan``, a sign of
    #     looping on the same idea), or
    #   - elapsed time OR gathered-read volume has crossed ``overseer_gate_spend_fraction`` of budget.
    # Hook B (the final answer checkpoint) is NOT gated by this -- it always consults (subject only
    # to overseer_max_signals), since it is a one-time final check, not a cadence.
    overseer_gate_min_consecutive_reads: int = 2
    overseer_gate_repeat_plan: bool = True
    overseer_gate_spend_fraction: float = 0.6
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
    # MUSCLE MEMORY (the hub's Practicing; ``body/muscle_memory/``): the operations the consumer practices, each declared as ``name``, ``when``, ``examples``, ``call``,
    # ``parameters``, ``response``, ``read_only`` (and optional ``tools``, the registry tools it needs). At the start of a person's turn the ones close to the request
    # are offered to the planner in ONE planner-only note, with the exact call; the planner still decides. None (the default) means QAR's own declaration of
    # Quest's standard tools, narrowed to the tools the turn's registry offers; an empty sequence offers nothing. ``muscle_memory_enabled`` False (env
    # QAR_MUSCLE_MEMORY=0) turns it off: the planner's input is then byte-for-byte what it was.
    practiced_operations: Optional[Sequence[Mapping[str, Any]]] = None
    muscle_memory_enabled: bool = True
    # Which arm offers operations in a turn: "wording" (the hub's DeclaredOperations, TF-IDF over ``when``/``examples``; the incumbent, kept until the
    # labeled-examples arm is measured at the same tier) or "labeled_examples" (the hub's LabeledExamples, searched by meaning in the vector store Quest
    # hosts; recalls nothing when that store is unreachable, never an error). Env: QAR_PRACTICED_OPERATIONS_RECALL.
    practiced_operations_recall: str = "labeled_examples"
    # THE DIRECT PATH (the hub's ``carry_out``): at the top of a live typed turn, before understanding, context search and the planner, a confirmed
    # practiced operation is carried out itself (one or two small model calls through the turn's own governed tool path), and the turn ends there
    # with exit_reason "practiced". A request beyond one operation, an unsupported request, a missing argument, a tool needing the person's consent,
    # or a failing step all fall through to the normal path unchanged (and the confirmed candidate, if any, is still offered to the planner so the
    # confirming call is not paid twice). ``practiced_operations_direct`` False (env QAR_PRACTICED_OPERATIONS_DIRECT=0) turns the direct path off; the
    # offer-only behaviour above is unaffected either way.
    practiced_operations_direct: bool = True
    # NEURAL PATHWAYS (the hub's Pathing; ``intelligence/subconscious/neural_pathways/``): a ``PathwayLog`` the consumer supplies (None, the default, means off and
    # prompts unchanged). The turn's scope is ``context_meta["pathway_scope"]`` (the consumer passes its user id). Reads that at least two similar earlier requests
    # that met their goal needed run before the first plan within ``pathway_prefetch_seconds``; the turn's executed steps are recorded after the reply.
    # ``neural_pathways_enabled`` False (env QAR_NEURAL_PATHWAYS=0) turns it off.
    pathway_log: Optional[Any] = None
    neural_pathways_enabled: bool = True
    pathway_prefetch_seconds: float = 8.0
    # GATHERING AHEAD (Neural Pathways' ``MatchedPaths`` arm; ``neural_pathways/turn_pathways.py``): before the first plan of a person's turn that no practiced operation carried out,
    # the read-only operations whose labeled examples lie nearest the request in meaning (and the log's steps nearest in meaning) run in parallel, so the planner starts with their
    # results. Needs ``neural_pathways_enabled``; a log is not required (declared reads serve a first-day system). Env QAR_GATHER_AHEAD. ``gather_ahead_search_seconds`` bounds the
    # embedding and search that choose the reads.
    gather_ahead_enabled: bool = False
    gather_ahead_search_seconds: float = 3.0
    # THE UNDERSTANDING'S JUDGMENTS TOGETHER: the reach judge, the goal condition and the does-it-lean-on-the-conversation question of a live turn a person typed are started at the top of
    # the run, beside the direct path's own confirming call, instead of one after another (each is collected where it used to be called; a turn the direct path takes discards them,
    # unbilled). Off restores the order they ran in.
    preplan_parallel: bool = True
    #: A message that asks for nothing gets one writing call, and one answered by reading gets the chosen reads and one writing call (``orchestrator_short_paths``).
    short_reply_paths: bool = True
    # ONE VERDICT CALL AFTER THE ANSWER (``intelligence/critical_thinking/decision_check/merged_verdicts.py``): the found-constraint judgment, the reply check's views and the critical
    # data check's answer judgment ask a model about the same reply and the same evidence; with this on they are asked in one call that returns one field per judgment (each keeps its own
    # question and pass rule), read strictly, and a field that does not read is asked the way it always was. A failing view's span still goes to the hub's confirmations and repair.
    merged_verdicts: bool = True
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
    # The tier the explanation call resolves to. This is a summary of a turn that already happened,
    # not a gate on its outcome (that is verify_tier), so it gets the cheap tier.
    explain_tier: str = tier_for_call("explain-an-answer.how-i-got-this")
    # LINK GUARD (see hubofhubs.critique.link_guard): every terminal reply is scanned and no link the guard
    # could not verify reaches the reader. A model writes plausible, wrong URLs; a reader who taps
    # one and lands nowhere stops trusting the real links too. ON by default because sending a
    # fabricated address is worse than sending none. Env: QAR_LINK_GUARD ("0"/"false" disables).
    link_guard: bool = True
    # JSON file describing what "verified" means for THIS host app: its route table (or a
    # ``routes_file`` pointing at a generated one), its own origins, trusted hosts, in-app schemes
    # and rewrite rules. Unset means external URLs are still checked over the network while in-app
    # paths have nothing to be checked against, so they come back unverified and are stripped.
    # Env: QAR_LINK_POLICY_FILE.
    link_policy_file: str = ""
    # The same thing built in code: a ``hubofhubs.critique.link_guard.LinkPolicy``. Wins over ``link_policy_file``
    # when both are set, so a consumer that derives its routes and origins at runtime does not have
    # to write a temporary file.
    link_policy: Optional[Any] = None
    # LINK PROVENANCE (core/link_provenance_pass.py): a link or file address in a reply stays only if the turn's own material
    # held it, or its host is one the link policy trusts. Independent of the policy, so a lane with no policy file is covered too.
    link_provenance: bool = True

    def __post_init__(self) -> None:
        if self.answer_only:      # one answer: no check of it, no second pass, no interim message
            self.answer_goal_max_iterations = 1
            self.verify_claims = self.reply_check = self.reply_standards = self.overseer = False
            self.deep_before_giving_up = self.interim_replies = False


class TurnWithdrawn(Exception):
    """The caller, asked before the run could act (``context_meta["clear_to_act"]``), said the turn is answered another way."""


@dataclass
class OrchestratorResult:
    """What the loop produced. Exactly one terminal kind."""
    kind: str                          # "answer" | "deep" | "confirm" | "cancelled"
    text: Optional[str] = None         # for answer
    deep_results: List[DeepResult] = field(default_factory=list)   # for deep (1..N)
    goals: List[str] = field(default_factory=list)                 # the goal(s) run
    decision_id: Optional[str] = None  # for confirm, or an "answer" turn whose deferred work
                                        # parked on an approval card (exit_reason == "parked")
    question: Optional[str] = None     # for confirm
    rationale: str = ""
    steps: int = 0
    gathered: List[Dict[str, Any]] = field(default_factory=list)
    partial: bool = False              # answer assembled before fully exploring
    # Durable per-turn EXECUTION FACTS (what mutating work ran + whether it succeeded/failed),
    # populated by the loop from deep results + EVENT_EXEC ticks. Used by the broken-promise guard
    # and available to consumers for their own auditing. None until the loop attaches it.
    execution_record: Optional["ExecutionRecord"] = None
    # Set True by the broken-promise guard when it rewrote the reply to be honest about an
    # overstated/unfulfilled claim. Distinct from ``partial`` (which it also sets), purely for tracing.
    claim_corrected: bool = False
    # The model id used for the final answer/deep step (set by the loop; None for confirm turns).
    model: Optional[str] = None
    # Total token counts across all LLM calls this turn (plan + answer). Populated by finish()
    # from provider.tokens_in / tokens_out when the provider supports tracking.
    tokens_in: int = 0
    tokens_out: int = 0
    llm_calls: int = 0      # the provider's model calls this turn (its own, apart from a deep worker's), for the task's reported token usage
    # Why the loop exited. One of: "verified" | "max_turns" | "escalated_deep" | "read_budget" |
    # "unverified" | "deferred" (a queued deployment confirmed a deferred hand-off this turn; the
    # external runner verifies the real outcome out-of-band) |
    # "parked" (deferred work resolved to a parked approval decision with nothing landed; see
    # ``decision_id``, never re-verified against the goal -- the goal is intentionally not met
    # yet) |
    # "deep_met" | "deep_not_met" | "clarify" | "confirm" |
    # "overseer_answer_now" | "overseer_escalated_deep" | "overseer_escalated_human" (set when an
    # overseer signal decided the path) | "cancelled" (a caller-supplied ``cancel_check`` reported
    # the run was cancelled mid-execution; see ``kind == "cancelled"``).
    exit_reason: str = ""
    # The last goal-verification verdict: {"met": bool, "reason": str, "next_action": str, ...}.
    # Populated whenever _verify_goal ran. None when goal verification did not run this turn.
    goal_verdict: Optional[Dict[str, Any]] = None
    # Every minimal-intervention OVERSEER consultation this run, oldest first, each a dict
    # {"signal", "hint", "reason", "step"}. None when the overseer did not run (off / no consult).
    overseer_signals: Optional[List[Dict[str, Any]]] = None
    # Structured retrieval constraints parsed alongside the goal condition (spec v3, work package
    # C): {time_range, topic_terms, actor, content_kind}, any subset. None when nothing in the
    # message called for filtering (today's behavior) or Step 1 took the conversation-context path
    # (goal-condition derivation, which parses constraints, only runs for self-contained input).
    retrieval_constraints: Optional[Dict[str, Any]] = None
    # EXPLICIT execution-mode change the planner detected in the user's message this turn:
    # "enter_brainstorm" | "exit_brainstorm" | None (no signal / detection failed safe). Also
    # emitted live as EVENT_MODE_SIGNAL. The orchestrator does NOT persist a mode; the consumer
    # owns the latch (see OrchestratorConfig.execution_mode).
    mode_signal: Optional[str] = None
    # PER-IDEA THREADING (opt-in; see OrchestratorConfig.card_thread_enabled): the TOPIC CARD this
    # turn was assigned to, as ``CardThreadDecision.as_dict()``:
    # {"action": "continue"|"switch"|"new", "card_id": <id or None>, "label": <label or None>,
    # "raw": <what the planner emitted>, "fell_back": <True when the fail-safe fired>}. For a "new"
    # decision ``card_id`` is None: the CONSUMER creates (or dedupes onto) the card, since it owns
    # the store. Also emitted live as EVENT_CARD_THREAD. None when threading is off.
    card_thread: Optional[Dict[str, Any]] = None
    # Every narration line actually spoken THIS turn (ack + relayed rationale beats, oldest first),
    # when narration is on. Empty when narration is off/disabled or nothing was said. A caller that
    # wants the narrator's ack to stop reopening every turn with its own recent generic shape (see
    # ``Narrator`` / ``run(prior_narration=...)``) reads this back and passes the last few lines
    # forward as the next turn's ``prior_narration``. The orchestrator persists nothing itself.
    narration_said: List[str] = field(default_factory=list)
    # How the quick model acknowledgement went this turn: {"outcome": emitted | quiet | repeat | dropped_late | failed | None,
    # "seconds": turn start to the ack, "error", "target_seconds"}. Empty when narration is off.
    narration_ack: Dict[str, Any] = field(default_factory=dict)
    # The USER-FACING "how I got this" payload for this turn, when one was produced (see
    # core/answer_explanation.py and OrchestratorConfig.explain_answer). Also emitted live as
    # EVENT_EXPLANATION; carried here as well so a NON-streaming consumer can persist it from the
    # returned result without having to observe the event stream. None whenever the feature is off
    # or the turn was judged not worth explaining.
    explanation: Optional[Dict[str, Any]] = None
    # One entry per link the LINK GUARD judged in this turn's reply (see hubofhubs.critique.link_guard):
    # {"url", "verdict": "ok"|"dead"|"unknown", "reason", "replaced_with"}. Empty when the guard is
    # off or the reply carried no links. This is the record of WHY a link was kept or stripped, so
    # a stripped link is auditable rather than a silent edit.
    link_checks: List[Dict[str, Any]] = field(default_factory=list)
    # The metric record of the turn's deep goals, for a consumer that reads the result and not the events: the
    # ``metrics`` payload entries of every deep result in order (``DeepResult.metric_results``; shape in
    # docs/explanation/metric-results.md), and whether any goal changed something and ended with no metric result recorded.
    # Written by the loop when it finishes, from the deep results alone. Empty/False for a turn with no deep goal.
    metric_results: List[Dict[str, Any]] = field(default_factory=list)
    metric_missing: bool = False

    def end_data(self) -> Dict[str, Any]:
        """The end facts of this turn for a task's terminal report (``run_facts.end_report_data``)."""
        from quest_ai_runner.intelligence.mind.delegation.run_facts import end_report_data
        return end_report_data(self)
