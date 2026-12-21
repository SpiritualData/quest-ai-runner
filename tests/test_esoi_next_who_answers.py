"""Who answers each ESOI next ask: real asks put through Quest's ask-carrying path (objectives/esoi_next.py) with the hub's Choose who answers a pending input, reached with
``quest_ai_runner.run``. A scripted esoi stands in for the program and a scripted model states the facts of each ask (the hub never sees a model). Sixteen of the forty real asks
(four of each class: only a person can answer, confirm an AI default, never should have been asked, should have been offered as buttons), wording neutral."""
import json
from datetime import datetime, timezone

import pytest
from hubofhubs.api import EsoiQueue

from quest_ai_runner.consciousness.ask_declarations.declarations import AnswersFromAskedActs, RoutesFromOpenAsks, note_scope
from quest_ai_runner.intelligence.higher_mind.objectives import esoi_next as adapter

NOW = datetime(2026, 12, 20, 9, 0, tzinfo=timezone.utc)
PERSON, ASSIGNEE, SYSTEM = "alice", "user-1", "system-ai"


class Done:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


class ScriptedEsoi:
    """Stands in for the esoi program: ``next`` gives the one act, ``pending`` lists it open, anything else is an applied reply."""

    def __init__(self, act):
        self.act, self.calls = act, []

    def __call__(self, argv, env, timeout):
        args = argv[argv.index("--config") + 2:] if "--config" in argv else argv[3:]
        self.calls.append(list(args))
        if args[0] == "pending":
            return Done(0, json.dumps([{"id": self.act["act_id"], "status": "open", "act": self.act}]))
        if args[0] == "next":
            return Done(0, json.dumps({"kind": "intent", "act": self.act}))
        return Done(0, "applied")

    def replies(self):
        return [c for c in self.calls if c[0] == "reply" and "--apply" in c]


class Client:
    def __init__(self):
        self.made = []

    def create_decision(self, summary, **kwargs):
        self.made.append((summary, kwargs))


def act_of(case):
    choices = [{"id": cid, "name": name, "command": None} for cid, name in case.get("choices", ())]
    return {"kind": case.get("act_kind", "place-intent"), "act_id": case["id"], "question": case["ask"], "choice_ids": [c["id"] for c in choices], "choices": choices}


def put(tmp_path, case, facts=None, standing_seed=None, system=(), assignee=ASSIGNEE, quest="q1"):
    """The real path: queue offers the act, the model states its facts, the hub chooses, Quest raises or the representative applies."""
    esoi = ScriptedEsoi(act_of(case))
    queue = EsoiQueue(folder="proj", runner=esoi, answers_path=str(tmp_path / "answers.json"))
    if standing_seed is not None:
        queue.answers.write({case["id"]: {"ok": True, "status": "applied", "person": PERSON, "choice_id": "x"}})
        note_scope(str(tmp_path / "esoi_next_scopes.json"), case["id"], standing_seed, "2026-12-01")
    stated = facts if facts is not None else adapter.facts_from_model(lambda prompt: json.dumps(case["model"]))
    client = Client()
    done = adapter.raise_decisions(client, PERSON, assignee, queue, quest_id=quest, facts=stated, system_accounts=system, now=NOW)
    return done, client, esoi


ONLY_A_PERSON = [
    {"id": "r06", "ask": "Confirm the share of the prompt window and the dollar cap per call.", "act_kind": "waiting-for-person", "model": {"kind": "money"}},
    {"id": "r07", "ask": "Give a pass, fail or unsure verdict on the fifteen sheet cases.", "act_kind": "waiting-for-person", "model": {"kind": "verdict"}},
    {"id": "r10", "ask": "Sign the test account in once in the browser profile the AI uses.", "act_kind": "waiting-for-person", "model": {"kind": "credential"}},
    {"id": "r23", "ask": "Your message stopped after one word. What did you want to say?", "act_kind": "waiting-for-person", "model": {"kind": "reflection"}},
]
CONFIRM_DEFAULT = [
    {"id": "r08", "ask": "May a small metric run proceed inside the cap?", "choices": [("run", "Run it")], "model": {"kind": "approval", "default_choice": "run", "reversible": True}},
    {"id": "r14", "ask": "The setup milestone is past its date. Move it to the end of the month?", "choices": [("move", "Move the date")],
     "model": {"kind": "approval", "default_choice": "move", "reversible": True}},
    {"id": "r24", "ask": "Create the weekly Monday reminder starting next week?", "choices": [("create", "Create it")],
     "model": {"kind": "approval", "default_choice": "create", "reversible": True, "free": True}},
    {"id": "r30", "ask": "Create the quest and its first goal as drafted?", "choices": [("both", "Create both")],
     "model": {"kind": "approval", "default_choice": "both", "reversible": True, "free": True}},
]
QUIET = {"id": "r11", "ask": "Restart the dev backend, which still runs old code?", "choices": [("restart", "Restart now")],
         "model": {"kind": "approval", "default_choice": "restart", "reversible": True, "free": True, "internal": True}}
NEVER_ASK = [
    {"id": "r09", "ask": "Approve the narrower scope the AI proposed?", "choices": [("whole", "Whole tree"), ("narrow", "Narrow scope")],
     "model": {"kind": "approval", "declared_default": True, "default_choice": "whole", "reversible": True, "free": True}},
    {"id": "r21", "ask": "What time does the weekly office hour start?", "choices": [("eight", "08:00"), ("nine", "09:00")], "model": {"kind": "fact", "on_record": True, "default_choice": "eight"}},
    {"id": "r38", "ask": "How many progress updates may a long answer give?", "choices": [("three", "Three"), ("five", "Five")],
     "model": {"kind": "setting", "declared_default": True, "person_supplied": False, "default_choice": "three"}},
]
OFFER_BUTTONS = [
    {"id": "r04", "ask": "How much worse is a false stop than a missed stall?", "act_kind": "choose-intent", "choices": [("one", "1 miss"), ("three", "3 misses"), ("five", "5 misses")],
     "model": {"kind": "policy", "default_choice": "three"}},
    {"id": "r13", "ask": "Use the metric leader or keep the current version?", "choices": [("leader", "Use the leader"), ("keep", "Keep current"), ("pick", "Decide by default")],
     "model": {"kind": "choice", "default_choice": "leader"}},
    {"id": "r18", "ask": "Which of the four tools do you want to adopt?", "choices": [("a", "Tool A"), ("b", "Tool B"), ("c", "Tool C"), ("d", "Tool D")], "model": {"kind": "choice"}},
    {"id": "r35", "ask": "Put a better implementation into use automatically or wait for approval?", "choices": [("auto", "Automatically"), ("wait", "Wait for my approval")], "model": {"kind": "policy"}},
]


@pytest.mark.parametrize("case", ONLY_A_PERSON, ids=lambda c: c["id"])
def test_what_only_a_person_holds_is_an_open_ask_with_no_default_standing_in(tmp_path, case):
    done, client, esoi = put(tmp_path, case)
    assert done["ways"] == {case["id"]: "only-a-person"} and done["raised"] == [case["id"]] and done["settled"] == [] and esoi.replies() == []
    summary, kwargs = client.made[0]
    assert "Default:" not in summary and "deadline" not in kwargs and kwargs["assignee_user_id"] == ASSIGNEE
    assert kwargs["options"][-2:] == ["Decide later", "Something else, a different topic"]


@pytest.mark.parametrize("case", CONFIRM_DEFAULT, ids=lambda c: c["id"])
def test_an_ai_default_is_one_confirm_tap_that_stays_open_until_the_person_answers(tmp_path, case):
    done, client, esoi = put(tmp_path, case)
    assert done["ways"] == {case["id"]: "confirm-default"} and done["raised"] == [case["id"]] and esoi.replies() == []
    summary, kwargs = client.made[0]
    default_name = dict(case["choices"])[case["model"]["default_choice"]]
    assert f"Default: {default_name}." in summary and "Nothing is applied until you answer." in summary and "by 2026" not in summary      # not internal: never applied on silence
    assert kwargs["options"][0] == "Yes, " + default_name and "deadline" not in kwargs
    assert kwargs["options"][-2:] == ["Decide later", "Something else, a different topic"]


def test_a_reversible_free_internal_default_is_applied_by_the_representative_and_not_asked(tmp_path):
    done, client, esoi = put(tmp_path, QUIET)
    assert done["ways"] == {"r11": "confirm-default"} and done["raised"] == [] and client.made == []
    assert done["settled"] == [{"id": "r11", "choice_id": "restart", "by": "ai-representative", "reason": "an AI default can be stated, reversible, free and internal"}]
    assert len(esoi.replies()) == 1 and "restart" in esoi.replies()[0]


@pytest.mark.parametrize("case", NEVER_ASK, ids=lambda c: c["id"])
def test_what_is_known_is_answered_by_the_representative_and_never_asked(tmp_path, case):
    done, client, esoi = put(tmp_path, case)
    assert done["ways"] == {case["id"]: "never-ask"} and done["raised"] == [] and client.made == []
    assert done["settled"][0]["by"] == "ai-representative" and done["settled"][0]["choice_id"] == case["model"]["default_choice"] and len(esoi.replies()) == 1


@pytest.mark.parametrize("case", OFFER_BUTTONS, ids=lambda c: c["id"])
def test_alternatives_become_buttons_with_decide_later_and_the_default_a_pass_stands_for(tmp_path, case):
    done, client, esoi = put(tmp_path, case)
    assert done["ways"] == {case["id"]: "offer-buttons"} and done["raised"] == [case["id"]] and esoi.replies() == []
    summary, kwargs = client.made[0]
    options = kwargs["options"]
    for _, name in case["choices"]:
        assert any(name in o for o in options)
    assert options[-2:] == ["Decide later", "Something else, a different topic"]
    default = case["model"].get("default_choice")
    if default:
        name = dict(case["choices"])[default]
        assert f"{name} (default)" in options and f"Pass, let {name} stand" in options and "Nothing is applied until you answer." in summary and "deadline" not in kwargs
    else:
        assert "Default:" not in summary and not any("Pass" in o for o in options)


def test_an_ask_assigned_to_an_account_nobody_answers_is_settled_by_the_representative(tmp_path):
    case = {"id": "r20", "ask": "Approve the stale hold on the old structure ask?", "choices": [("close", "Close it")], "model": {"kind": "approval", "default_choice": "close"}}
    done, client, esoi = put(tmp_path, case, assignee=SYSTEM, system=(SYSTEM,))
    assert done["ways"] == {"r20": "never-ask"} and client.made == [] and len(esoi.replies()) == 1
    answered = put(tmp_path / "other", dict(case, id="r20b"), assignee=ASSIGNEE, system=(SYSTEM,)) if (tmp_path / "other").mkdir() is None else None
    assert answered[0]["ways"] == {"r20b": "confirm-default"}


def test_a_standing_answer_of_the_same_quest_covers_the_ask_but_not_another_quest_scope(tmp_path):
    case = {"id": "r12", "ask": "May the daily run fetch one small model file?", "choices": [("fetch", "Fetch it"), ("skip", "Skip")], "model": {"kind": "policy", "default_choice": "fetch"}}
    covered, client, esoi = put(tmp_path, case, standing_seed="q1", quest="q1")
    assert covered["ways"] == {"r12": "never-ask"} and client.made == [] and covered["settled"] == [] and esoi.replies() == []      # answered once already: not asked, not applied again
    other = tmp_path / "other"
    other.mkdir()
    elsewhere, client2, _ = put(other, case, standing_seed="q9", quest="q1")
    assert elsewhere["ways"] == {"r12": "offer-buttons"} and len(client2.made) == 1 and elsewhere["settled"] == []
    wide = tmp_path / "wide"
    wide.mkdir()
    assert put(wide, case, standing_seed="", quest="q1")[0]["ways"] == {"r12": "never-ask"}


def test_a_never_ask_with_no_answer_to_apply_is_still_raised_never_dropped(tmp_path):
    case = {"id": "r15", "ask": "Confirm the setup milestone that the metric already answers.", "choices": [("a", "Yes"), ("b", "No")], "model": {"kind": "approval", "derivable": True}}
    done, client, esoi = put(tmp_path, case)
    assert done["ways"] == {"r15": "never-ask"} and done["raised"] == ["r15"] and done["settled"] == [] and esoi.replies() == []


def test_a_hub_that_cannot_decide_never_blocks_the_ask(tmp_path):
    case = ONLY_A_PERSON[0]
    for broken in (lambda *a, **k: (_ for _ in ()).throw(RuntimeError("hub down")), lambda *a, **k: {"way": "someone-new"}, lambda *a, **k: None):
        client = Client()
        esoi = ScriptedEsoi(act_of(case))
        queue = EsoiQueue(folder="proj", runner=esoi, answers_path=str(tmp_path / "a.json"))
        done = adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, chooser=broken, now=NOW)
        assert done["raised"] == ["r06"] and done["ways"] == {"r06": "only-a-person"} and len(client.made) == 1


def test_a_model_that_fails_or_states_nonsense_states_nothing_and_the_ask_still_reaches_the_person(tmp_path):
    case = dict(CONFIRM_DEFAULT[0])
    for model in (lambda prompt: (_ for _ in ()).throw(TimeoutError()), lambda prompt: "no idea", lambda prompt: json.dumps({"default_choice": "not-a-choice", "kind": "nonsense"})):
        done, client, esoi = put(tmp_path, case, facts=adapter.facts_from_model(model))
        assert done["raised"] == ["r08"] and "Default:" not in client.made[0][0] and esoi.replies() == []
        tmp_path = tmp_path / "next"
        tmp_path.mkdir()


def test_decide_later_leaves_the_ask_open_and_a_real_choice_goes_to_the_hub(tmp_path):
    esoi = ScriptedEsoi(act_of(OFFER_BUTTONS[1]))
    queue = EsoiQueue(folder="proj", runner=esoi, answers_path=str(tmp_path / "a.json"))
    later = adapter.answer(PERSON, "r13", "decide-later", queue)
    assert later["status"] == "later" and esoi.replies() == []
    assert adapter.answer(PERSON, "r13", "leader", queue)["status"] == "applied" and len(esoi.replies()) == 1


def test_the_declarations_supply_the_standing_names_and_who_each_ask_belongs_to():
    answered = {"a": {"status": "applied", "person": "p1", "choice_id": "x"}, "b": {"status": "applied", "person": "p1", "choice_id": "y"},
                "c": {"status": "running", "person": "p1"}, "d": {"status": "applied", "person": "p2", "choice_id": "z"}}
    held = AnswersFromAskedActs().corrections("p1", answered, {"a": {"quest_scope": "q1", "when": "t"}, "b": {"quest_scope": "", "when": "t"}}, "q2")
    assert [c["name"] for c in held["corrections"]] == ["a", "b"] and held["standing"] == ["b"]
    routes = RoutesFromOpenAsks().routes("p1", ["chat", "email"], {"chat": "rep-1"}, [{"id": "k1", "assignee": "u1", "quest_id": "q1"}, {"id": "k2", "assignee": "sys"}, {"id": "k3"}], ["sys"], ["b"])
    assert routes["representative_for"] == {"chat": "rep-1", "email": "p1"} and [d["can_answer"] for d in routes["decisions_waiting"]] == [True, False, False]
    assert routes["declarations"]["p1"]["preferences"]["standing_answers"] == ["b"]


def test_the_wording_of_every_raised_ask_has_no_dash_and_no_command(tmp_path):
    for case in CONFIRM_DEFAULT + OFFER_BUTTONS + ONLY_A_PERSON:
        sub = tmp_path / case["id"]
        sub.mkdir()
        _, client, _ = put(sub, case)
        text = json.dumps(client.made[0], default=str)
        assert "—" not in text and "esoi " not in text.lower()


# the asks that waited three to six days, and the answer that said approve but wait
def failing_then_working(esoi, fail):
    """A scripted esoi whose reply is refused while ``fail`` holds a truthy flag, so the quiet apply at raise time fails and the ask is raised with its default."""
    def run(argv, env, timeout):
        args = argv[argv.index("--config") + 2:] if "--config" in argv else argv[3:]
        if args[0] == "reply" and fail["on"]:
            return Done(1, "", "esoi is busy")
        return esoi(argv, env, timeout)
    return run


class Quest(Client):
    def __init__(self):
        super().__init__()
        self.withdrawn, self.notes = [], []

    def create_decision(self, summary, **kwargs):
        super().create_decision(summary, **kwargs)
        return type("Made", (), {"id": f"d{len(self.made)}"})()

    def withdraw_decision(self, decision_id):
        self.withdrawn.append(decision_id)

    def add_quest_note(self, quest_id, text):
        self.notes.append((quest_id, text))


def raise_unapplied(tmp_path, case):
    esoi, fail, client = ScriptedEsoi(act_of(case)), {"on": True}, Quest()
    queue = EsoiQueue(folder="proj", runner=failing_then_working(esoi, fail), answers_path=str(tmp_path / "answers.json"))
    stated = adapter.facts_from_model(lambda prompt: json.dumps(case["model"]))
    first = adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, quest_id="q1", facts=stated, now=NOW)
    return queue, esoi, fail, client, stated, first


def test_a_quiet_default_nobody_answered_is_applied_after_three_days_and_the_person_is_told(tmp_path):
    queue, esoi, fail, client, stated, first = raise_unapplied(tmp_path, QUIET)      # restart of the dev backend: waited three days for a yes that was never in doubt
    summary, kwargs = client.made[0]
    assert first["raised"] == ["r11"] and "by 2026-12-23" in summary and "you can change it afterwards" in summary and kwargs["deadline"] == datetime(2026, 12, 23, 9, 0, tzinfo=timezone.utc)
    early = adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, quest_id="q1", facts=stated, now=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc))
    assert early["settled"] == [] and len(esoi.replies()) == 0 and client.withdrawn == []
    fail["on"] = False
    due = adapter.apply_due_defaults(client, PERSON, queue, datetime(2026, 12, 23, 10, 0, tzinfo=timezone.utc))
    assert [(d["id"], d["choice_id"], d["by"]) for d in due] == [("r11", "restart", "ai-representative")] and len(esoi.replies()) == 1
    assert "You can change it." in due[0]["note"] and "Restart now" in due[0]["note"] and client.notes == [("q1", due[0]["note"])] and client.withdrawn == ["d1"]
    recorded = queue.answers.read()["r11"]
    assert recorded["status"] == "applied" and recorded["by"] == "ai-representative" and recorded["on_silence"] is True


def test_a_second_run_applies_nothing_twice(tmp_path):
    queue, esoi, fail, client, stated, _ = raise_unapplied(tmp_path, QUIET)
    fail["on"] = False
    later = datetime(2026, 12, 24, 9, 0, tzinfo=timezone.utc)
    assert len(adapter.apply_due_defaults(client, PERSON, queue, later)) == 1
    assert adapter.apply_due_defaults(client, PERSON, queue, later) == [] and len(esoi.replies()) == 1 and len(client.notes) == 1
    assert adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, quest_id="q1", facts=stated, now=later)["settled"] == [] and len(esoi.replies()) == 1


def test_an_answer_given_before_the_deadline_is_never_overwritten(tmp_path):
    queue, esoi, fail, client, _, _ = raise_unapplied(tmp_path, QUIET)      # the approve-but-wait answer: the person answered, so silence never applies the default
    fail["on"] = False
    assert adapter.answer(PERSON, "r11", "restart", queue)["status"] == "applied" and len(esoi.replies()) == 1
    assert adapter.apply_due_defaults(client, PERSON, queue, datetime(2026, 12, 30, tzinfo=timezone.utc)) == [] and len(esoi.replies()) == 1 and client.notes == []


def test_decide_later_does_not_stop_the_default_a_quiet_ask_stated(tmp_path):
    queue, esoi, fail, client, _, _ = raise_unapplied(tmp_path, QUIET)
    fail["on"] = False
    assert adapter.answer(PERSON, "r11", "decide-later", queue)["status"] == "later"
    assert len(adapter.apply_due_defaults(client, PERSON, queue, datetime(2026, 12, 24, tzinfo=timezone.utc))) == 1


def test_a_default_that_touches_something_the_person_owns_is_never_applied_on_silence_even_after_six_days(tmp_path):
    case = CONFIRM_DEFAULT[1]      # the setup milestone date that waited six days: reversible, but not internal and not free
    esoi, client = ScriptedEsoi(act_of(case)), Quest()
    queue = EsoiQueue(folder="proj", runner=esoi, answers_path=str(tmp_path / "answers.json"))
    adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, quest_id="q1", facts=adapter.facts_from_model(lambda prompt: json.dumps(case["model"])), now=NOW)
    six = datetime(2026, 12, 26, 9, 0, tzinfo=timezone.utc)
    assert adapter.apply_due_defaults(client, PERSON, queue, six) == [] and esoi.replies() == [] and client.withdrawn == [] and client.notes == []
    assert "Nothing is applied until you answer." in client.made[0][0] and "deadline" not in client.made[0][1]


def test_a_refused_application_stays_open_and_is_tried_again(tmp_path):
    queue, esoi, fail, client, _, _ = raise_unapplied(tmp_path, QUIET)
    later = datetime(2026, 12, 24, 9, 0, tzinfo=timezone.utc)
    assert adapter.apply_due_defaults(client, PERSON, queue, later) == [] and client.notes == []
    fail["on"] = False
    assert len(adapter.apply_due_defaults(client, PERSON, queue, later)) == 1


# the facts come from a fast-tier model through the registered prompt, with a scripted provider
class ScriptedProvider:
    def __init__(self, reply):
        self.reply, self.sent = reply, []

    def answer(self, messages, model=None, **kwargs):
        self.sent.append((messages, model))
        return self.reply


def test_the_facts_come_from_the_provider_on_the_fast_tier_with_the_registered_prompt(tmp_path):
    case = dict(CONFIRM_DEFAULT[0], id="r08p")
    provider = ScriptedProvider(json.dumps(case["model"]))
    esoi, client = ScriptedEsoi(act_of(case)), Client()
    queue = EsoiQueue(folder="proj", runner=esoi, answers_path=str(tmp_path / "a.json"))
    done = adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, provider=provider, now=NOW)
    assert done["ways"] == {"r08p": "confirm-default"} and "Default: Run it." in client.made[0][0]
    (messages, model), = provider.sent
    prompt = messages[0]["content"]
    assert "May a small metric run proceed inside the cap?" in prompt and "run = Run it" in prompt and "never use an em dash" in prompt and "—" not in prompt
    from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import CALL_ROLES, tier_for_call
    assert CALL_ROLES[adapter.FACTS_SPEC.id] == "request_classification" and adapter.FACTS_SPEC.tier == "fast" and isinstance(model, str) and model


def test_a_provider_that_fails_or_none_at_all_states_nothing_and_never_blocks(tmp_path):
    class Broken:
        def answer(self, *a, **k):
            raise TimeoutError("down")
    case = dict(CONFIRM_DEFAULT[0], id="r08q")
    for provider in (Broken(), ScriptedProvider("not json"), None):
        sub = tmp_path / str(id(provider))
        sub.mkdir()
        client = Client()
        queue = EsoiQueue(folder="proj", runner=ScriptedEsoi(act_of(case)), answers_path=str(sub / "a.json"))
        done = adapter.raise_decisions(client, PERSON, ASSIGNEE, queue, provider=provider, now=NOW)
        assert done["raised"] == ["r08q"] and "Default:" not in client.made[0][0]
    assert adapter.facts_from_provider(None) is None
