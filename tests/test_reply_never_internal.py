"""A person never reads the writer's own summary or the link check's note. Offline, no model."""
from types import SimpleNamespace

from quest_ai_runner.intelligence.critical_thinking.response_quality.link_provenance_pass import without_link_notes
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_text import is_landed_account, plain_landed_reply, tool_landed_account
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.world.model_plumbing.model_tier_chooser.model_registry import ModelRegistry

from quest_ai_runner.world.tools.tools_status import HELD_PHASE
from .conftest import StubProvider, StubRetrieval


def record():
    fact = lambda goal, phases=None: SimpleNamespace(goal=goal, succeeded=True, phases=phases or [])
    return SimpleNamespace(any_success=True, any_failure=False, facts=[
        fact("tool create_quest_goal: ok: create_quest_goal"),
        fact("tool draft_email_for_approval: raised for approval, not yet done", [HELD_PHASE])])


def test_the_account_is_recognised_and_written_in_plain_words():
    account = tool_landed_account(record())
    assert is_landed_account(account)
    plain = plain_landed_reply(account)
    assert "Changes made this turn" not in plain and "tool " not in plain and "NOT done yet" not in plain and ": ok" not in plain
    assert plain.startswith("Done: create quest goal.")
    assert "not done yet" in plain
    assert plain_landed_reply("You have two goals.") == "You have two goals."


def test_a_reply_swapped_for_the_account_reaches_the_person_in_plain_words():
    orch = Orchestrator(retrieval=StubRetrieval(), provider=StubProvider(decisions=[]), registry=ModelRegistry(StubProvider(decisions=[])), config=OrchestratorConfig())
    orch.reply_denies_landed_work = lambda *args, **kwargs: True
    rs = SimpleNamespace(landed_account=tool_landed_account(record()), landed_receipt=False, exec_record=record(), user_message="Do three things.")
    out = orch.keep_landed_work_reported(rs, "I could not add the goal.")
    assert not is_landed_account(out) and "Changes made this turn" not in out and out.startswith("Done:")


def test_the_link_removed_note_is_dropped_and_the_name_stays():
    assert without_link_notes("See the settings hub (link removed: that address does not exist) for more.") == "See the settings hub for more."
    assert without_link_notes("Sources:\n- Guide (link removed: could not verify it)\n- Docs") == "Sources:\n- Guide\n- Docs"
    assert without_link_notes("(link removed: that address does not exist)\nNext.") == "Next."
    assert without_link_notes("Plain text.") == "Plain text."
