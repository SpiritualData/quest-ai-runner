"""What a chat on a quest settles is specified in that quest, and what is specified there guides the next chat: a scripted model and Quest in memory."""
import json

from hubofhubs.api import OneReadingThenTheWriter, Specified
from quest_ai_runner.api import Chat, Means, Models, answer_chat
from quest_ai_runner.body.hands.system_operations.quest_operations import carry_out_approved
from quest_ai_runner.body.internal_context.quest.quest_specification_draft import keep_after_yes
from quest_ai_runner.body.internal_context.quest.quest_specifications import QuestSpecifications
from tests.test_chat_turn import NOW, Vendor, of, registry_for, says, turn
from tests.test_quest_operations import HOME, Quest

LADDER = [{"id": "m1", "sentence": "The roof is dry.", "metAt": None}, {"id": "m2", "sentence": "The attic is warm.", "metAt": None}]


class SpecifiedQuest(Quest):
    """``Quest`` with the specification calls of the client, answering in the shapes the server does."""

    def __init__(self, locked=()):
        super().__init__()
        self.locked, self.made, self.records = set(locked), [], {}
        self.create_spec_record("quest", HOME, "solution", {"name": "Repair the roof", "approach": "Fix the leak before anything inside."})
        self.records["r1"]["milestoneEntries"] = [dict(entry) for entry in LADDER]
        self.made.clear()

    def get_spec(self, subject_type, subject_id):
        assert (subject_type, subject_id) == ("quest", HOME)
        return json.loads(json.dumps({"records": list(self.records.values())}))

    def create_spec_record(self, subject_type, subject_id, record_type, fields, **more):
        ident = f"r{len(self.records) + 1}"
        self.records[ident] = {"recordId": ident, "type": record_type, "revision": 1, "fields": dict(fields)}
        self.made.append((record_type, more))
        return dict(self.records[ident])

    def edit_spec_record(self, record_id, fields, expected_revision, **more):
        if self.locked & set(fields) and not more.get("human_statement"):
            return {"refused": True, "code": "FIELD_LOCKED", "lockedFields": sorted(fields)}
        self.records[record_id]["fields"].update(fields)
        if more.get("milestone_entries") is not None:
            self.records[record_id]["milestoneEntries"] = more["milestone_entries"]
        self.records[record_id]["revision"] += 1
        self.made.append((record_id, more))
        return dict(self.records[record_id])

    def set_milestone_met(self, record_id, milestone_id, met, *, human_statement=None):
        assert human_statement      # only a person marks a milestone met
        next(entry for entry in self.records[record_id]["milestoneEntries"] if entry["id"] == milestone_id)["metAt"] = "2026-03-05T00:00:00Z"
        return dict(self.records[record_id])


def settled(quest, words, *lists):
    asked, left, first = [], list(lists), lists[0] if lists else []

    def ask(prompt, tier):
        if asked == [prompt]:      # the model that writes what is kept finds the same as the one that saw that there is something
            return json.dumps({"keep": first})
        asked.append(prompt)
        return json.dumps({"keep": left.pop(0) if left else []})
    return Specified(OneReadingThenTheWriter(ask=ask), QuestSpecifications(quest, HOME, "Home", "My home is warm and dry.")).settle({"words": words}), asked


def rule(claim, words, **more):
    return {"type": "knowledge", "about": ["r1"], "claim": claim, "kind": "assumption", "words": words, **more}


def test_a_rule_is_kept_with_the_solution_it_bears_on_and_read_from_there():
    quest = SpecifiedQuest()
    kept, asked = settled(quest, "Never call a builder on Sundays.", [rule("No builder is called on a Sunday.", "Never call a builder on Sundays")])
    assert kept == ("No builder is called on a Sunday.",) and "My home is warm and dry" in asked[0]
    line = quest.records["r1"]["fields"]["knowledge"]
    assert line.startswith("- No builder is called on a Sunday. (assumption; source: person:") and "Never call a builder on Sundays" in line
    assert quest.made == [("r1", {})]      # the AI's own write: nothing a person wrote is unlocked by it
    assert settled(quest, "Never on Sundays!", [rule("No builder is called on a Sunday.", "Never on Sundays")])[0] == ()


def test_a_later_word_takes_the_place_of_the_earlier_one_and_a_line_somebody_wrote_stays():
    quest = SpecifiedQuest()
    quest.records["r1"]["fields"]["knowledge"] = "Ask Ada first."
    settled(quest, "Never call a builder on Sundays.", [rule("No builder is called on a Sunday.", "Never call a builder on Sundays")])
    old = next(ident for ident, row in QuestSpecifications(quest, HOME).read()["knowledge"].items() if "Sunday" in row["claim"])
    settled(quest, "Sundays are fine now.", [rule("Builders may be called on Sundays.", "Sundays are fine now", replaces=old)])
    text = quest.records["r1"]["fields"]["knowledge"]
    assert "No builder" not in text and "Builders may be called on Sundays." in text and text.startswith("Ask Ada first.")


def test_what_a_person_wrote_stays_as_it_is_and_what_they_say_is_added_to_it():
    quest = SpecifiedQuest(locked={"knowledge"})
    theirs = "Ask Ada first.\n\n- Tools:\n    - the long ladder\n    - two buckets"
    quest.records["r1"]["fields"]["knowledge"] = theirs
    assert settled(quest, "Never on Sundays.", [rule("Not on Sundays.", "Never on Sundays")])[0] == ("Not on Sundays.",)
    assert quest.records["r1"]["fields"]["knowledge"].startswith(theirs + "\n- Not on Sundays. (") and quest.made == [("r1", {"human_statement": "Never on Sundays"})]
    kept, asked = settled(quest, "It is about the garden now.", [{"type": "change", "about": HOME, "field": "name", "value": "Garden", "words": "about the garden now"}])
    assert kept == () and "person's own" in asked[1]


def test_a_solution_somebody_changed_meanwhile_is_read_again_and_both_stay():
    class Moved(SpecifiedQuest):
        moved = False

        def edit_spec_record(self, record_id, fields, expected_revision, **more):
            if not self.moved:
                self.moved = True
                self.records[record_id]["fields"]["knowledge"] = "- Ada wrote this just now."
                self.records[record_id]["revision"] += 1
            if expected_revision != self.records[record_id]["revision"]:
                return {"refused": True, "code": "REVISION_CONFLICT"}
            return super().edit_spec_record(record_id, fields, expected_revision, **more)
    quest = Moved()
    assert settled(quest, "Never on Sundays.", [rule("Not on Sundays.", "Never on Sundays")])[0] == ("Not on Sundays.",)
    assert quest.records["r1"]["fields"]["knowledge"].startswith("- Ada wrote this just now.\n- Not on Sundays.")


def test_a_rule_for_the_whole_quest_goes_to_its_first_solution_and_is_given_back_where_there_is_none():
    whole = {**rule("Nothing costs more than 900.", "Nothing may cost more than 900"), "about": [HOME]}
    quest = SpecifiedQuest()
    kept, asked = settled(quest, "Nothing may cost more than 900.", [whole])
    assert kept == ("Nothing costs more than 900.",) and len(asked) == 1 and "Nothing costs more than 900." in quest.records["r1"]["fields"]["knowledge"]
    quest.records.clear()
    kept, asked = settled(quest, "Nothing may cost more than 900.", [whole])
    assert kept == () and "it has none yet" in asked[1]


def test_a_reached_milestone_is_marked_in_quest():
    quest = SpecifiedQuest()
    kept, _ = settled(quest, "The roof is dry since today!", [{"type": "milestone", "about": "r1", "sentence": "The roof is dry.", "met": "2026-03-05", "words": "The roof is dry since today"}])
    assert kept and quest.records["r1"]["milestoneEntries"][0]["metAt"] and not quest.records["r1"]["milestoneEntries"][1]["metAt"]
    assert "1. The roof is dry. (met 2026-03-05) 2. The attic is warm. (not met yet)" == QuestSpecifications(quest, HOME).read()["solutions"]["r1"]["milestones"]


def test_the_day_a_milestone_is_due_is_kept_beside_it():
    quest = SpecifiedQuest()
    kept, _ = settled(quest, "The floor has to be laid by 1 March 2027.", [{"type": "milestone", "about": "r1", "sentence": "The floor is laid.", "target": "2027-03-01", "words": "The floor has to be laid by 1 March 2027"}])
    assert kept == ("To reach by 2027-03-01: The floor is laid.",) and "- Due 2027-03-01: The floor is laid. (" in quest.records["r1"]["fields"]["knowledge"]


def test_a_milestone_that_is_dropped_leaves_the_ladder_and_why_is_kept():
    quest, why = SpecifiedQuest(), "The warm attic is dropped because Ada moves out."
    kept, _ = settled(quest, "Ada moves out, so we drop the warm attic.", [{"type": "retire", "about": "r1", "milestone": "The attic is warm.", "why": why, "words": "we drop the warm attic"}])
    assert kept == (why,) and [entry["id"] for entry in quest.records["r1"]["milestoneEntries"]] == ["m1"] and why in quest.records["r1"]["fields"]["knowledge"]


def due(quest):
    return [line for line in quest.records["r1"]["fields"].get("knowledge", "").splitlines() if line.startswith("- Due ")]


def test_a_day_that_moves_takes_the_place_of_the_earlier_one_and_goes_with_the_step():
    quest, sentence = SpecifiedQuest(), "The attic is warm."
    for day, words in (("2027-03-01", "The attic has to be warm by 1 March 2027"), ("2027-04-01", "The attic has until 1 April 2027")):
        settled(quest, words, [{"type": "milestone", "about": "r1", "sentence": sentence, "target": day, "words": words}])
    assert len(due(quest)) == 1 and due(quest)[0].startswith(f"- Due 2027-04-01: {sentence}")
    settled(quest, "Ada moves out, so we drop the warm attic.", [{"type": "retire", "about": "r1", "milestone": sentence, "why": "The warm attic is dropped because Ada moves out.", "words": "we drop the warm attic"}])
    assert due(quest) == [] and [entry["id"] for entry in quest.records["r1"]["milestoneEntries"]] == ["m1"]


def test_one_more_step_on_a_ladder_a_person_wrote_is_added_with_their_words_and_the_others_stay():
    class Theirs(SpecifiedQuest):
        def edit_spec_record(self, record_id, fields, expected_revision, **more):
            if more.get("milestone_entries") is not None and not more.get("human_statement"):
                return {"refused": True, "code": "FIELD_LOCKED", "lockedFields": ["milestones"]}
            return super().edit_spec_record(record_id, fields, expected_revision, **more)
    quest, words = Theirs(), "We also have to fix the hatch by 15 January 2027"
    kept, _ = settled(quest, words, [{"type": "milestone", "about": "r1", "sentence": "The hatch is tight.", "target": "2027-01-15", "words": words}])
    assert kept == ("To reach by 2027-01-15: The hatch is tight.",)
    assert [entry["sentence"] for entry in quest.records["r1"]["milestoneEntries"]] == [entry["sentence"] for entry in LADDER] + ["The hatch is tight."]
    assert len(due(quest)) == 1 and f'source: person: "{words}"' in due(quest)[0]


def test_an_old_rule_with_another_solution_goes_or_the_new_one_does_not_stay():
    class Kept(SpecifiedQuest):
        def edit_spec_record(self, record_id, fields, expected_revision, **more):
            return {"refused": True, "code": "FORBIDDEN"} if record_id == "r2" and closed else super().edit_spec_record(record_id, fields, expected_revision, **more)
    for closed in (False, True):
        quest = Kept(locked={"knowledge"})
        quest.create_spec_record("quest", HOME, "solution", {"name": "Paint the house", "approach": "One colour.", "knowledge": "- Paint is green."})
        old = next(ident for ident, row in QuestSpecifications(quest, HOME).read()["knowledge"].items() if "green" in row["claim"])
        kept, asked = settled(quest, "Paint is blue from now on.", [rule("Paint is blue.", "Paint is blue from now on", replaces=old)])
        known = [row["claim"] for row in QuestSpecifications(quest, HOME).read()["knowledge"].values()]
        assert (kept, known) == (((), ["Paint is green."]) if closed else (("Paint is blue. (instead of: Paint is green.)",), ["Paint is blue."]))
    assert "what it replaces could not be taken out" in asked[1]


class Settling(Vendor):
    """``Vendor`` whose reading of what was settled is scripted too."""
    keep = ()

    def answer(self, messages, *, model, system=None):
        if "You keep the specifications" in str(messages[0]["content"]):
            return json.dumps({"keep": list(self.keep)})
        return super().answer(messages, model=model, system=system)


def test_a_chat_keeps_what_was_settled_says_so_and_the_next_chat_is_given_it():
    quest, first = SpecifiedQuest(), Settling(says("Call Ada on Monday."))
    first.keep = [rule("No builder is called on a Sunday.", "Never call a builder on Sundays")]
    response, events, _ = turn("Whom do I call? Never call a builder on Sundays.", first, quest)
    assert of(events, "result")[0]["text"] == response.text == "Call Ada on Monday.\n\nKept for next time: No builder is called on a Sunday."
    later = Settling(says("On Monday."))
    turn("When do I call the builder?", later, quest)
    assert "No builder is called on a Sunday." in later.given[0]


def test_nothing_is_kept_where_others_read_where_changes_wait_or_where_the_plan_changes_nothing():
    for chat in ({"shared": True}, {"changes_wait": True}, {"answers_only": True}, {"quest_ids": ()}, {"only_talk": True}):
        quest, vendor = SpecifiedQuest(), Settling(says("Call Ada."))
        vendor.keep = [rule("No builder is called on a Sunday.", "Never call a builder on Sundays")]
        response, _, _ = turn("Whom do I call? Never call a builder on Sundays.", vendor, quest, **chat)
        assert not quest.made and "Kept for next time" not in response.text, chat


def test_where_changes_wait_what_was_settled_is_one_ask_and_their_yes_keeps_it():
    def means(**more):
        return Means(registry=registry_for(quest), client_factory=lambda: quest, **more)
    quest, vendor, held = SpecifiedQuest(locked={"knowledge"}), Settling(says("Call Ada.")), []
    vendor.keep = [{"type": "solution", "as": "walls", "name": "Insulate the walls", "approach": "Fill the walls from outside.", "purpose": "Keep the warmth in the house.", "measures_of_success": "No cold wall.",
                    "words": "the walls come after the roof"}, {"type": "milestone", "about": "walls", "sentence": "The north wall is filled.", "words": "the walls come after the roof"},
                   {"type": "milestone", "about": "r1", "sentence": "The roof is dry.", "met": "2026-03-05", "words": "The roof is dry"},
                   rule("No builder is called on a Sunday.", "Never call a builder on Sundays")]
    events, words = [], "Whom do I call? The roof is dry, the walls come after the roof. Never call a builder on Sundays."
    response = answer_chat(Chat("u1", words, NOW, quest_ids=(HOME,), changes_wait=True), means(hold=lambda one: held.append(one) or "ask-1"), Models(vendor, lambda tier: tier), events.append)
    ask = of(events, "decision")[0]
    assert not quest.made and ask["decision_id"] == "ask-1" and "- No builder is called on a Sunday." in ask["text"] and ask["data"]["beside"] and response.text == "Call Ada."
    receipt = carry_out_approved(means(), held[0].operation, json.loads(json.dumps(dict(held[0].inputs))), "sam", HOME)
    assert receipt.state == "done" and "No builder is called on a Sunday." in receipt.said, receipt
    new = next(row for row in quest.records.values() if row["fields"]["name"] == "Insulate the walls")
    assert new["milestoneEntries"][0]["sentence"] == "The north wall is filled." and "Sunday" in quest.records["r1"]["fields"]["knowledge"] and quest.records["r1"]["milestoneEntries"][0]["metAt"]


def test_a_yes_that_can_no_longer_be_carried_out_says_why():
    quest = SpecifiedQuest()
    quest.records.clear()
    receipt = keep_after_yes(quest, HOME, {"lines": ["x"], "edits": [{"edit": {"op": "add", "table": "knowledge", "key": "x", "fields": {"claim": "x", "kind": "lesson", "source": "s", "solution_ids": "gone"}}, "made": ""}]})
    assert receipt.state == "failed" and "it has none yet" in receipt.why


def test_a_yes_to_many_things_puts_each_with_its_own_and_names_only_what_was_written():
    quest = SpecifiedQuest()
    edits = [{"edit": {"op": "add", "table": "solutions", "key": f"Way {n}", "fields": {"name": f"Way {n}", "approach": f"Go way {n}."}}, "made": f"drafted-{n}"} for n in range(1, 12)]
    edits += [{"edit": {"op": "add", "table": "knowledge", "key": "k", "fields": {"claim": f"Belongs to {n}.", "kind": "lesson", "source": "s", "solution_ids": f"drafted-{n}"}}, "made": ""} for n in (1, 11, 99)]
    receipt = keep_after_yes(quest, HOME, {"lines": ["Belongs to 1.", "Belongs to 11.", "Belongs to 99."], "edits": edits})
    known = {row["fields"]["name"]: row["fields"].get("knowledge", "") for row in quest.records.values()}
    assert "Belongs to 11." in known["Way 11"] and "Belongs to 1." in known["Way 1"] and "11" not in known["Way 1"]
    kept, lost = receipt.said.split(" This could not be kept: ")
    assert "Belongs to 11." in kept and "Belongs to 99." not in kept and "Belongs to 99." in lost


def test_what_has_a_home_already_is_told_to_be_left_out():
    """A wish for replies in Portuguese was kept with the person and then a second time as a solution of the quest, which others share; one note asked for became a solution, a milestone and a finding too."""
    from quest_ai_runner.body.internal_context.quest.quest_specifications import QuestSpecifications
    about = QuestSpecifications(None, "quest_1", "Learn Portuguese").about()
    assert "“Learn Portuguese”" in about and "kept with the person" in about and "saved there by the request itself" in about
