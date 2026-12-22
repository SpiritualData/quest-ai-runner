"""QAR asks for the Interface values a request leaves out and converts the hub's per-use record to Quest's answer shape."""
import json

import pytest

from quest_ai_runner.intelligence.critical_thinking.esoi_application.application_answers import applications_for, needs_block, quest_answer

INTERFACE = {"solution_id": "plan-a-trip", "application_question": "Where do you want to go, and how many days can you stay?",
             "parameters": [{"name": "days", "what": "how many days", "default": "7"}], "inputs": [{"name": "place", "what": "the place", "user_can_supply": True}]}
BRIEFS = {"solutions": [{"solution_id": "plan-a-trip", "interface": INTERFACE}]}
CONSIDERED = {"findings": [{"solution_id": "plan-a-trip", "applies": True}]}


def test_the_brief_carries_only_the_trimmed_question():
    ask = lambda prompt: json.dumps({"values": {}, "asked_by": {"place": 1}})
    block = needs_block(applications_for("plan a trip", BRIEFS, CONSIDERED, ask))
    assert "Where do you want to go?" in block and "how many days" not in block and "—" not in block
    assert 'saves_to {"solution_id": "plan-a-trip"}' in block, "the worker is told where the answer belongs"


def test_a_record_becomes_quest_s_answer():
    record = {"solution_id": "s", "values": {"place": "Lisbon"}, "certainty": 0.5, "certainty_name": "Between a few", "by": "person"}
    assert quest_answer(record) == {"solution_id": "s", "text": "place: Lisbon", "certainty": "comparing", "drafted_by": "person"}
    assert quest_answer({**record, "certainty": None, "by": "ai draft"})["certainty"] == "unsure"
    with pytest.raises(KeyError):
        quest_answer({**record, "certainty": 0.3})


def test_a_setting_no_parameter_takes_reaches_the_worker_as_the_change_that_adds_it():
    from types import SimpleNamespace
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.solution_consideration import propose_parameters
    ask = lambda prompt: json.dumps({"values": {"place": {"value": "Lisbon", "how": "stated"}}, "unplaced": ["nothing before 10am"]})
    applied = applications_for("Lisbon, nothing before 10am", BRIEFS, CONSIDERED, ask)
    propose_parameters(SimpleNamespace(row=lambda sid: {"parameters": "days (how many days, default 7)", "inputs": "place (the place)"}), applied)
    change = applied["applications"][0]["findings"][-1]["change"]
    assert change["target"] == "plan-a-trip" and change["value"].startswith("days (how many days, default 7)\nnothing_before_10am (")
    assert '"field": "parameters"' in needs_block(applied) and "Follow what they said" in needs_block(applied)
