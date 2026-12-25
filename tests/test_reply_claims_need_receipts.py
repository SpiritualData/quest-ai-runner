"""A reply never states an action happened without its receipt in this turn.

The failing case (real dev turn): the investigation tool ran and succeeded, the planner never called the note tool, and the reply said a note was added. The verifier's structured
``claims_unexecuted`` finds it; a tool succeeding earlier made the deep re-run unsafe and the rewrite attempts ran out, so the false claim shipped. The reply is now written from
the receipts.
"""
from typing import Any, Dict

from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

from .conftest import StubProvider, StubRetrieval

CLAIM = "I added a note to your quest with what I found on daily qigong and focus."


class ClaimingProvider(StubProvider):
    def answer(self, messages, *, model, system=None) -> str:
        super().answer(messages, model=model, system=system)
        return CLAIM

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if tool_schema.get("name") == "goal_verdict":
            return {"met": False, "reason": "claims a note with no receipt", "next_action": "", "claims_unexecuted": True, "blocker": "more_work"}
        return super().plan(prompt, model=model, tool_schema=tool_schema)


RECORD = {"question": "How long does daily qigong need to be to notice a change in focus?", "best_grade": "C",
          "items": [{"claim": "Ten to twenty minutes a day is the usual advice for beginners.", "grade": "C", "source": "https://www.nccih.nih.gov/health/tai-chi", "verified": "opened"},
                    {"claim": "Effects build over several weeks of regular practice.", "grade": "C", "source": "https://learnqigong.com/x", "verified": "snippet"}],
          "synthesis": {"known": [], "unknown": ["a validated minimum number of minutes"]}}


def test_the_research_note_is_composed_from_the_record_and_is_short_and_readable():
    from quest_ai_runner.world.science.investigate import research_note
    from quest_ai_runner.world.tools.placeholder_guard import placeholder_reason
    note = research_note(RECORD)
    assert note.startswith("Research note: How long does daily qigong need to be to notice a change in focus?")
    assert "How sure:" not in note and "(1 source, read in full; nccih.nih.gov)" in note and "Not established: a validated minimum number of minutes" in note
    assert "1 of 2 findings was read in full; the other comes from search results" in note and "—" not in note and len(note) < 800
    assert placeholder_reason(note) is None
    assert research_note({"question": "q", "items": [], "synthesis": {}}) == ""


def test_the_review_s_generic_synthesis_lines_never_become_the_findings():
    from quest_ai_runner.world.science.investigate import research_note
    record = {**RECORD, "synthesis": {"known": ["Supported by a graded source: a.com, b.com"], "unknown": ["Not established: licence of a.com", "licence of b.com", "a validated minimum"]}}
    note = research_note(record)
    assert "Supported by a graded source" not in note and "licence" not in note and "Not established: a validated minimum" in note
    assert "Ten to twenty minutes a day" in note


def test_the_same_finding_from_several_sites_is_one_finding_and_the_reply_is_composed_from_the_note():
    from quest_ai_runner.world.science.investigate import research_note, research_reply
    items = [{"claim": "Five minutes a day is enough to start.", "grade": "C", "source": f"https://s{n}.example/a", "verified": "snippet"} for n in range(3)]
    note = research_note({**RECORD, "items": items + RECORD["items"]})
    assert note.count("Five minutes a day is enough to start.") == 1
    reply = research_reply(note)
    assert reply.startswith("I looked into this and saved a note on the quest: How long does daily qigong need") and "How sure" not in reply
    assert "Not established: a validated minimum number of minutes" in reply and "—" not in reply
    assert research_reply("a hand-written note") == ""


def test_a_note_says_the_hosts_written_findings_and_never_a_snippet():
    from quest_ai_runner.world.science.investigate import research_note, summary_text
    record = {"question": "How long?", "best_grade": "C", "queries": [{}], "synthesis": {"known": [], "unknown": []},
              "items": [{"item_id": "i1", "claim": "Ten minutes a day can boost mood The key is consistency, with research indicating...", "grade": "C", "source": "https://a.example/x", "verified": "opened"},
                        {"item_id": "i2", "claim": "no timeline given", "grade": "D", "source": "https://b.example/y", "verified": "snippet"}],
              "findings": [{"item_id": "i1", "claim": "A daily walk of ten minutes lifts mood within a few weeks.", "grade": "B", "source_kind": "research", "source": "https://a.example/x", "also": 2}]}
    note = research_note(record)
    assert "- A daily walk of ten minutes lifts mood within a few weeks. (1 study and 2 sources agree, read in full; a.example)" in note
    assert "..." not in note and "no timeline given" not in note and "Limits" not in note
    assert "A daily walk of ten minutes" in summary_text(record)
    assert research_note({**record, "findings": []}) == ""
