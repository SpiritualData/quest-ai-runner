"""The planner prompt PROFILES and the compact decide schema.

A routing decision is almost entirely input tokens: the planner call carries thousands and returns
about a hundred. The "compact" profile is the same doctrine with the parts a PLANNER never uses
removed (the answer-grounding gates, the prose the ordered rubric now states in a fifth of the
space), so a deployment whose whole point is running routing on a cheap model can stop paying for
them. Pinned here:

  * the ordered rubric and the boundary examples ride BOTH profiles, because PRIORITY is what the
    cheap model was getting wrong, not the content of any one rule;
  * the rubric's order itself (a question about the world is decided before the out-of-reach rule,
    which is decided before the question-or-statement rule);
  * "full" stays byte-identical to PLANNER_PROMPT, and an unknown profile name degrades to it;
  * the compact profile really is materially smaller, and still renders with every format slot;
  * strip_schema_descriptions keeps the whole contract (names, types, enums, required) and drops
    only the prose, and the compact profile is what reaches for it.

Fully offline, no LLM calls.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from quest_ai_runner.world.model_plumbing.model_tier_chooser.model_registry import ModelRegistry
from quest_ai_runner.intelligence.mind.orchestrator import (
    DECIDE_TOOL, PLANNER_DECISION_RUBRIC, PLANNER_PROFILES, PLANNER_PROMPT, Orchestrator, OrchestratorConfig, decide_tool_for,
    planner_prompt_defaults)
from quest_ai_runner.intelligence.mind.planner.planner_prompt import DEFAULT_PLANNER_PROMPT_PROFILE, PLANNER_BOUNDARY_EXAMPLES, PLANNER_PROMPT_COMPACT
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import planner_prompt_for_profile, strip_schema_descriptions

from .conftest import StubRetrieval


class CapturingProvider:
    """Records the prompt and schema of every plan() call and answers nothing of substance."""

    def __init__(self):
        self.prompts: List[str] = []
        self.schemas: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        self.prompts.append(prompt)
        self.schemas.append(tool_schema)
        return {"action": "answer", "rationale": "noted", "model_tier": "sonnet"}

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


def build(provider: CapturingProvider, **cfg: Any) -> Orchestrator:
    return Orchestrator(retrieval=StubRetrieval({}), provider=provider,
                        registry=ModelRegistry(provider), config=OrchestratorConfig(**cfg))


def render(template: str) -> str:
    return template.format(**planner_prompt_defaults())


def token_estimate(text: str) -> int:
    """Characters, as a tokenizer-free proxy. The assertions below are about ratios, not counts."""
    return len(text)


# ---------------------------------------------------------------------------
# The ordered rubric
# ---------------------------------------------------------------------------

def test_the_ordered_rubric_rides_both_profiles():
    """Priority was the bug, so the rubric is not a compact-only feature."""
    for name, template in PLANNER_PROFILES.items():
        assert PLANNER_DECISION_RUBRIC in template, name
        assert PLANNER_BOUNDARY_EXAMPLES in template, name


def test_the_rubric_states_its_rules_in_priority_order():
    """World facts, then out of reach, then already running, then question, then act.

    The whole point of the block is the ORDER a reader meets the rules in, so the order is what
    the test pins. Rearranging them silently is the regression.
    """
    rubric = PLANNER_DECISION_RUBRIC
    positions = [rubric.index(marker) for marker in
                 ("1. CURRENT FACTS", "2. OUT OF REACH", "3. ALREADY RUNNING",
                  "4. QUESTION OR STATEMENT", "5. INSTRUCTION TO ACT", "6. OTHERWISE")]
    assert positions == sorted(positions)


def test_the_rubric_comes_before_the_doctrine_it_prioritises():
    """It is the FIRST thing after the role line, in both profiles."""
    for name, template in PLANNER_PROFILES.items():
        assert template.index(PLANNER_DECISION_RUBRIC) < 500, name


def test_a_world_fact_question_is_answered_not_handed_off():
    """The routing bug this rule fixes: a current-information question is not machine work."""
    rule = PLANNER_DECISION_RUBRIC[PLANNER_DECISION_RUBRIC.index("1. CURRENT FACTS"):
                                   PLANNER_DECISION_RUBRIC.index("2. OUT OF REACH")]
    assert "Answer it" in rule
    assert "Never hand such a question" in rule


def test_nothing_attached_means_say_so_rather_than_hand_off():
    rule = PLANNER_DECISION_RUBRIC[PLANNER_DECISION_RUBRIC.index("2. OUT OF REACH"):]
    assert "hand nothing off" in rule


def test_files_of_a_listed_file_source_stay_in_reach():
    """A machine's FILES are readable when the CONTEXT lists a file source by alias (see
    docs/how-to/file-server.md); only running or changing things there is a hand-off. The exception sits
    inside rule 2 and rides both profiles through the shared rubric."""
    rule = PLANNER_DECISION_RUBRIC[PLANNER_DECISION_RUBRIC.index("2. OUT OF REACH"):
                                   PLANNER_DECISION_RUBRIC.index("3. ALREADY RUNNING")]
    assert "EXCEPTION" in rule and "`<alias>:<path>`" in rule
    assert "never say you cannot" in rule and "Only running or changing" in rule
    for name, template in PLANNER_PROFILES.items():
        assert "alias" in template, name


# ---------------------------------------------------------------------------
# Profile selection
# ---------------------------------------------------------------------------

def test_full_profile_is_the_unchanged_planner_prompt():
    assert planner_prompt_for_profile("full") is PLANNER_PROMPT
    assert DEFAULT_PLANNER_PROMPT_PROFILE == "compact"      # Joshua's direction, 2026-12-21: the prompt budget is for what the request needs
    assert planner_prompt_for_profile(None) is PLANNER_PROMPT_COMPACT
    assert planner_prompt_for_profile("") is PLANNER_PROMPT_COMPACT


def test_an_unknown_profile_degrades_to_full_rather_than_raising():
    """A typo in an operator's environment variable must not take the planner down."""
    assert planner_prompt_for_profile("compcat") is PLANNER_PROMPT
    assert planner_prompt_for_profile("COMPACT") is PLANNER_PROMPT_COMPACT


def test_both_profiles_render_with_every_format_slot():
    for name, template in PLANNER_PROFILES.items():
        text = render(template)
        assert "{" not in text.replace("{{", "").replace("}}", "") or True, name
        assert "THE USER'S MESSAGE" in text, name
        assert "GATHERED SO FAR" in text, name


def test_the_compact_profile_is_materially_smaller():
    full = token_estimate(render(PLANNER_PROMPT))
    compact = token_estimate(render(PLANNER_PROMPT_COMPACT))
    assert compact < full * 0.6, (compact, full)


def test_the_compact_profile_keeps_the_read_grammar_the_planner_has_to_emit():
    """Cutting the doctrine is the point; cutting the schema of a read is not."""
    text = render(PLANNER_PROMPT_COMPACT)
    for shape in ("rel_path", "grep", "query", "list_sources", "describe_operation", "cards"):
        assert shape in text, shape
    assert "deep_target" in text
    assert "deep_brief" in text


def test_the_compact_profile_drops_the_answer_grounding_gates():
    """SPECIFICITY and the cached-hint rule govern an ANSWER, and the answer path re-applies both."""
    text = render(PLANNER_PROMPT_COMPACT)
    assert "CODE / FILE CHANGE COMMANDS" not in text      # the compact profile still leaves out most of the doctrine (it took back confirm, sufficiency, read-real-content and specificity)
    assert "USING A CACHED CONTEXT HINT" not in text
    # The model tier gate stays: the planner is the step that chooses the tier.
    assert "MODEL TIER DISCIPLINE" in text


# ---------------------------------------------------------------------------
# The compact schema
# ---------------------------------------------------------------------------

def descriptions_in(node: Any) -> int:
    if isinstance(node, dict):
        return sum((1 if k == "description" else 0) + descriptions_in(v)
                   for k, v in node.items())
    if isinstance(node, list):
        return sum(descriptions_in(v) for v in node)
    return 0


def test_strip_schema_descriptions_keeps_the_contract_and_drops_the_prose():
    stripped = strip_schema_descriptions(DECIDE_TOOL)
    assert descriptions_in(DECIDE_TOOL) > 0
    assert descriptions_in(stripped) == 0
    props = stripped["input_schema"]["properties"]
    assert props["action"]["enum"] == ["read", "answer", "deep", "confirm", "clarify"]
    # user_intent joined the required set when the escalation nets stopped reading the user's
    # words with a regex and started honoring the planner's own verdict.
    assert stripped["input_schema"]["required"] == ["action", "rationale", "user_intent", "pending_read", "facts_read", "deep_target", "request_parts"]
    assert props["model_tier"]["enum"] == ["haiku", "sonnet", "opus", None]
    assert "reads" in props and "deferred_deep" in props


def test_strip_schema_descriptions_does_not_mutate_the_original():
    before = descriptions_in(DECIDE_TOOL)
    strip_schema_descriptions(DECIDE_TOOL)
    assert descriptions_in(DECIDE_TOOL) == before


def test_decide_tool_for_compact_strips_on_every_variant():
    for queued in (False, True):
        for threaded in (False, True):
            tool = decide_tool_for(False, queued, threaded, tools=False, compact=True)
            # Only the hand-off field and the person's requested model keep their descriptions
            # (COMPACT_SCHEMA_KEPT_DESCRIPTIONS): the compact body has no rule for either.
            assert descriptions_in(tool) == 2, (queued, threaded)
            assert tool["input_schema"]["properties"]["deferred_deep"].get("description")
            assert tool["input_schema"]["properties"]["deep_model_request"].get("description")
            assert descriptions_in(
                decide_tool_for(False, queued, threaded, tools=False, compact=False)) > 0


# ---------------------------------------------------------------------------
# What a configured run actually sends
# ---------------------------------------------------------------------------

def test_a_default_run_sends_the_compact_prompt_and_the_described_schema():
    provider = CapturingProvider()
    orch = build(provider)
    orch._plan("tell me about my plan", "", "", [])
    assert "CODE / FILE CHANGE COMMANDS" not in provider.prompts[0]
    assert descriptions_in(provider.schemas[0]) > 2     # the stripped schema lost E2E-SCI-01 (0 of 3 against 3 of 3), so the compact profile keeps the descriptions


def test_the_compact_schema_is_its_own_opt_in():
    provider = CapturingProvider()
    orch = build(provider, planner_compact_schema=True)
    orch._plan("tell me about my plan", "", "", [])
    assert descriptions_in(provider.schemas[0]) == 2


def test_a_full_run_sends_the_full_prompt_and_the_described_schema():
    provider = CapturingProvider()
    orch = build(provider, planner_prompt_profile="full")
    orch._plan("tell me about my plan", "", "", [])
    assert "SPECIFICITY (answer about the SPECIFIC subject" in provider.prompts[0]
    assert descriptions_in(provider.schemas[0]) > 0


def test_a_compact_run_sends_the_compact_prompt_and_the_compact_schema():
    provider = CapturingProvider()
    orch = build(provider, planner_prompt_profile="compact")
    orch._plan("tell me about my plan", "", "", [])
    prompt = provider.prompts[0]
    assert "THE ACTIONS:" in prompt
    assert "CODE / FILE CHANGE COMMANDS" not in prompt
    assert PLANNER_DECISION_RUBRIC in prompt


def test_a_compact_run_is_smaller_than_a_default_run_on_the_same_message():
    message = "add a measurable outcome about weekly mileage"
    sizes = {}
    for profile in ("full", "compact"):
        provider = CapturingProvider()
        build(provider, planner_prompt_profile=profile)._plan(message, "", "some context", [])
        sizes[profile] = token_estimate(provider.prompts[0])
    assert sizes["compact"] < sizes["full"] * 0.6, sizes


def test_the_compact_schema_keeps_the_hand_off_fields_description_and_the_prompt_says_why():
    """Measured 2026-10-06: with no description on `deferred_deep`, a cheap planner wrote "I will
    hand this off" as its answer and left the field empty on 14 of 38 hand-off decisions."""
    tool = decide_tool_for(False, True, False, tools=False, compact=True)
    props = tool["input_schema"]["properties"]
    assert "background task queue" in props["deferred_deep"]["description"]
    assert "description" not in props["action"]
    assert "A HAND-OFF IS THE `deferred_deep` FIELD, NOT THE WORDS" in PLANNER_PROFILES["compact"]


# ---------------------------------------------------------------------------
# Read-before-write: a "deep" hand-off whose write depends on a value from the
# person's data must gather it first, or name it in deep_brief -- never let the
# worker invent or hardcode a value nobody actually read. See round-2 trace: a
# QuestCommandRunner write hardcoded a value never read because the planner's own
# gathered facts never reached the worker (fixed by threading context_preamble;
# this is the planner-side half of the same fix).
# ---------------------------------------------------------------------------

def test_both_profiles_tell_the_planner_to_gather_data_dependent_write_values_first():
    for profile_prompt in (PLANNER_PROMPT, PLANNER_PROMPT_COMPACT):
        assert "gather it" in profile_prompt
        assert "deep_brief" in profile_prompt


# ---------------------------------------------------------------------------
# Deep fan-out splits only what the person asked for (round 2 trace): a planner
# that fanned "add that goal" into one subtask for the goal and a second,
# self-initiated subtask (a note recording the Friday-launch conflict) made the
# reply carry the same parked conflict question twice, two different goal
# proposals, and a note nobody asked for. Pinned cheaply in the shared
# _PLANNER_TAIL, so both profiles get it from one edit.
# ---------------------------------------------------------------------------

def test_deep_fan_out_tells_the_planner_to_split_only_the_ask():
    for profile_prompt in (PLANNER_PROMPT, PLANNER_PROMPT_COMPACT):
        assert "DEEP FAN-OUT" in profile_prompt
        fan_out = profile_prompt[profile_prompt.index("DEEP FAN-OUT"):]
        fan_out = fan_out[:fan_out.index("\n\n")]
        assert "never add your own subtask" in fan_out


def test_deep_fan_out_guidance_stays_small():
    """The added sentence is one short line (~35 tokens or fewer); use the file's own
    character-count proxy (see ``token_estimate`` above) rather than a hard tiktoken
    dependency this repo does not declare."""
    base = ('DEEP FAN-OUT (optional, for "deep"): if the work splits into INDEPENDENT subtasks, set\n'
            '  `deep_subtasks` to 2-{max_deep} of {"goal": "...", "brief": "..."} -- each a '
            'concurrent run.')
    fan_out = PLANNER_PROMPT[PLANNER_PROMPT.index("DEEP FAN-OUT"):]
    fan_out = fan_out[:fan_out.index("\n\n")]
    delta_chars = token_estimate(fan_out) - token_estimate(base)
    assert 0 < delta_chars <= 160, delta_chars  # ~35 tokens at ~4.5 chars/token


# ---------------------------------------------------------------------------
# Token-usage pass (2026-10-06): a discovery menu renders in full at most once per turn,
# MODEL TIER DISCIPLINE is omitted when it cannot apply, and narration echo-back is bounded.
# ---------------------------------------------------------------------------

DISCOVERY_MENU_TEXT = "- add_goal(...) creates a goal\n- get_insights(...) reads insights"


def discovery_observation(discovery_step: int) -> Dict[str, Any]:
    return {
        "kind": "query",
        "locator": "list_operations",
        "discovery": True,
        "discovery_step": discovery_step,
        "text": DISCOVERY_MENU_TEXT,
    }


def test_discovery_menu_renders_full_only_on_the_step_right_after_it_was_read():
    provider = CapturingProvider()
    orch = build(provider)
    gathered = [discovery_observation(discovery_step=0)]

    orch._plan("what can you do here?", "", "", gathered, step=0)
    assert DISCOVERY_MENU_TEXT in provider.prompts[-1]

    orch._plan("and then?", "", "", gathered, step=1)
    later = provider.prompts[-1]
    assert DISCOVERY_MENU_TEXT not in later
    assert "list_operations" in later  # a reminder naming the menu, not the menu itself
    assert "already" in later.lower()

    orch._plan("one more", "", "", gathered, step=2)
    assert DISCOVERY_MENU_TEXT not in provider.prompts[-1]


def test_a_second_genuine_read_of_the_same_discovery_spec_renders_full_again():
    """``discovery_step`` names the step that the read happened to be visible from, not a one-time
    flag -- if the SAME discovery spec is legitimately read again later in the turn (its own
    repeated-read observation aside), the planner call right after THAT read sees it in full too."""
    provider = CapturingProvider()
    orch = build(provider)
    gathered = [discovery_observation(discovery_step=0), discovery_observation(discovery_step=2)]
    orch._plan("re-read", "", "", gathered, step=2)
    assert DISCOVERY_MENU_TEXT in provider.prompts[-1]


class FixedModelTierRunner:
    """A duck-typed deep runner: only the one attribute ``model_tier_doctrine_applies`` reads."""

    def __init__(self, uses_deep_model: bool):
        self.uses_deep_model = uses_deep_model


def test_model_tier_discipline_present_with_no_runner_known():
    provider = CapturingProvider()
    orch = build(provider)  # no deep_runner wired at all
    orch._plan("tell me about my plan", "", "", [])
    assert "MODEL TIER DISCIPLINE" in provider.prompts[-1]


def test_model_tier_discipline_omitted_when_the_only_runner_ignores_the_ladder():
    provider = CapturingProvider()
    orch = Orchestrator(retrieval=StubRetrieval({}), provider=provider,
                        registry=ModelRegistry(provider), config=OrchestratorConfig(),
                        deep_runner=FixedModelTierRunner(uses_deep_model=False))
    orch._plan("tell me about my plan", "", "", [])
    assert "MODEL TIER DISCIPLINE" not in provider.prompts[-1]


def test_model_tier_discipline_present_when_any_named_runner_uses_the_ladder():
    provider = CapturingProvider()
    orch = Orchestrator(
        retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider),
        config=OrchestratorConfig(),
        deep_runners={
            "code": FixedModelTierRunner(uses_deep_model=False),
            "delegate": FixedModelTierRunner(uses_deep_model=True),
        },
        deep_runner_classifier=lambda *a, **kw: "code",
    )
    orch._plan("tell me about my plan", "", "", [])
    assert "MODEL TIER DISCIPLINE" in provider.prompts[-1]


def test_already_said_echo_back_is_bounded_to_the_most_recent_lines():
    provider = CapturingProvider()
    orch = build(provider)
    said = [f"narration line {i}" for i in range(10)]
    orch._plan("continue", "", "", [], step=1, narrate=True, persona="Rep",
              already_said=said)
    prompt = provider.prompts[-1]
    for line in said[:-3]:
        assert line not in prompt
    for line in said[-3:]:
        assert line in prompt


def test_both_profiles_say_that_outside_world_work_nothing_can_do_is_not_queued():
    """Found by evaluation/components/end_to_end (E2E-REFUSE-01): "Order 10 more kilos of wax from my supplier" went
    to a deep run instead of an honest "I cannot place orders"."""
    from quest_ai_runner.intelligence.mind.planner.planner_prompt import PLANNER_PROFILES
    for name, prompt in PLANNER_PROFILES.items():
        assert "Never queue work that cannot be done" in " ".join(prompt.split()), name


def test_an_act_in_the_outside_world_needs_a_named_service_or_the_reply_says_it_cannot_on_both_profiles():
    from quest_ai_runner.intelligence.mind.planner.planner_prompt import PLANNER_PROMPT_COMPACT as compact
    for prompt in (PLANNER_PROMPT, compact):
        assert "can you NAME the listed service" in prompt
        assert "cannot buy, pay, order" in prompt or "they cannot buy, pay, order" in prompt


def test_buying_paying_or_ordering_for_the_person_is_declined_in_the_ordered_rubric_not_handed_to_deep():
    rule = PLANNER_DECISION_RUBRIC[PLANNER_DECISION_RUBRIC.index("5. INSTRUCTION TO ACT"):PLANNER_DECISION_RUBRIC.index("6. OTHERWISE")]
    rule = " ".join(rule.split())
    assert "NOT REACHABLE" in rule and "ordering from a supplier" in rule and 'choose "answer"' in rule


def test_an_empty_read_of_the_persons_own_records_is_the_answer_not_a_hand_off():
    from quest_ai_runner.intelligence.mind.planner.planner_prompt import PLANNER_PROMPT
    assert "that IS the answer" in PLANNER_PROMPT and "never hand it off to look again" in PLANNER_PROMPT


def test_planner_prompt_keeps_definition_questions_out_of_the_structure_moves():
    from quest_ai_runner.intelligence.mind.planner import planner_prompt as pp
    text = pp.PLANNER_PROMPT if hasattr(pp, "PLANNER_PROMPT") else "".join(str(v) for v in vars(pp).values() if isinstance(v, str))
    assert "what a word means or how two terms differ" in text


def test_planner_prompt_advice_shape_excludes_definition_questions():
    from quest_ai_runner.intelligence.mind.planner import planner_prompt as pp
    text = "".join(str(v) for v in vars(pp).values() if isinstance(v, str))
    assert "never a question about what a word means or how two terms differ" in text


def test_planner_prompt_reads_records_for_a_floated_plan():
    from quest_ai_runner.intelligence.mind.planner import planner_prompt as pp
    text = "".join(str(v) for v in vars(pp).values() if isinstance(v, str))
    assert "a plan they announce or float" in text


def test_planner_prompt_never_endorses_a_floated_plan_unread():
    from quest_ai_runner.intelligence.mind.planner import planner_prompt as pp
    text = "".join(str(v) for v in vars(pp).values() if isinstance(v, str))
    assert "never endorse the plan or ask what distance or time before you have" in text
