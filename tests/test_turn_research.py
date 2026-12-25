"""Research a turn already did is kept on its quest after the reply: from the turn's own web reads, through the hub's recorded_research arm and the quest's store, with no
new search; and a deferred investigation (the deep path) records through the same Quest call."""
import json
import time
from datetime import date, timedelta
from types import SimpleNamespace

from quest_ai_runner.body.hands.quest_operations.tools_quest_investigations import investigate_for_quest_spec
from quest_ai_runner.world.science.research_memory import ResearchMemory
from quest_ai_runner.world.tools.tools import ToolContext

QUEST, FUEL = "quest_a", "strategy_fuel"
SOLUTIONS = [{"id": QUEST, "name": "The whole quest"}, {"id": FUEL, "name": "Fuel"}]
TODAY = date.today().isoformat()
HITS = [{"title": "Fuelling a long run", "url": "https://example.org/fuel", "snippet": "Carbohydrates delay fatigue on long runs.", "query": "carbs long run"},
        {"title": "Race nutrition guide", "url": "https://example.com/guide", "snippet": "Most guides suggest practising fuelling in training.", "query": "carbs long run"}]
GATHERED = [{"rel_path": "web_search:carbs long run", "hits": HITS, "text": "WEB RESULTS"}, {"locator": "web extract: https://example.org/fuel", "text": "The page text in full."},
            {"locator": "query:other", "text": "not web"}]
PLAN = SimpleNamespace(research_decision="what to eat on long runs", research_criteria="independent guides or studies", research_change="a study that finds no benefit")


class Client:
    def __init__(self, earlier=()):
        self.earlier, self.recorded = list(earlier), []

    def investigation_solutions(self, quest_id):
        return SOLUTIONS

    def list_investigations(self, quest_id, **filters):
        return self.earlier

    def earlier_investigations(self, quest_id, solution_ids=(), research_question_id=""):
        return self.earlier

    def list_experiments(self, quest_id):
        return []

    def record_investigation(self, quest_id, question, **fields):
        self.recorded.append({"question": question, **fields})
        return {"investigation_id": "inv_new", "question": question, "items": fields.get("items"), "synthesis": fields.get("synthesis"), "limitations": fields.get("limitations"),
                "queries": fields.get("queries"), "knowledge": [{"item_id": "i1", "status": "proposed", "reason": "Autopilot is off for this quest"}]}


def ask(prompt):
    if "You place one question" in prompt:
        return json.dumps({"solution_ids": [FUEL], "within_scope": True})
    if "A person asked a question and an answer was written" in prompt:
        return json.dumps({"known": "Carbohydrates help on long runs.", "contested": "No disagreement seen.", "unknown": "How much per hour.", "moves": "slow"})
    return json.dumps({"answered_by": "inv_new"})


def memory(client):
    return ResearchMemory(client, QUEST, ask, TODAY)


def test_a_deferred_investigation_task_records_through_the_same_quest_call_and_says_what_became_of_the_knowledge():
    """The deep path runs the investigate_for_quest tool; it ends in the same ``record_investigation`` call as a turn's own research, and passes on what Quest did with the findings."""
    hub_record = {"investigation": {"decision": "what to eat", "size": "quick", "done_on": TODAY, "refresh_on": TODAY, "kind": "review", "limitations": "snippets only",
                                    "synthesis_known": "Carbohydrates help.", "synthesis_contested": "", "synthesis_unknown": "How much."},
                  "items": [{"item_id": "i1", "claim": "Carbohydrates delay fatigue.", "source": "https://example.org/a", "independent": "yes", "verified": "snippet", "grade": "B"}],
                  "queries": [{"source": "web search", "query": "carbs", "date": TODAY, "hits": 5}], "screened_out": {}, "gaps": []}
    client = Client()
    handler = investigate_for_quest_spec({}, client_factory=lambda: client, ask=ask, carry_out=lambda question, decision, size, **kw: hub_record).handler
    result = handler({"quest_id": QUEST, "question": "Does oats help before long runs?", "decision": "what to eat", "informs": "quest_decision"}, ToolContext(quest_id=QUEST))
    assert result.ok and len(client.recorded) == 1 and client.recorded[0]["carried_out_by"] == "quest_ai"
    assert "NOT added to the strategy's knowledge (Autopilot is off for this quest)" in result.text
