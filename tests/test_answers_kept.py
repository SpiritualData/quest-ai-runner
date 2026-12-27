"""The answers a person's solutions rest on, in a chat turn: told before anything is decided, kept in the person's own words, and taken back by the call the result names. Fakes only."""
import pytest

from quest_ai_runner.api import Means, ToolRegistry, ToolSpec
from quest_ai_runner.body.hands.system_operations.cards import back_of_step, done_record, with_its_changes
from quest_ai_runner.body.hands.system_operations.lean import LeanOperations
from quest_ai_runner.body.hands.system_operations.quest_operations import ANSWERS_GUIDE, ANSWERS_SHOWN, QuestOperations, Turn
from quest_ai_runner.body.muscle_memory.practiced_actions import view_of
from quest_ai_runner.world.tools.tools import ToolResult
from quest_ai_runner.world.tools.tools_status import ToolStatus

ME, BIRDS = "person-1", "quest_birds"
SAID = "I can go on Saturdays at seven"
BACK = {"call": "take_back_answer", "arguments": {"question_id": "own|quest_birds|s1", "earlier": "", "earlier_by": "ai"}}


def system(calls, rows=1, broken=False, elsewhere=(), result=None, **turn):
    def read(args, ctx):
        if broken:
            raise RuntimeError("no database")
        listed = [f"- [own|{BIRDS}|s{n}] Birds, Listen weekly: When do you listen? (not answered)" for n in range(1, rows + 1)] + ([] if args.get("quest_id") else list(elsewhere))
        return ToolResult(True, "\n".join(listed) or "Their solutions ask nothing here.", data={"questions": listed})

    def save(args, ctx):
        calls.append(args)
        return ToolResult(True, f"Saved to \u201cListen weekly\u201d on \u201cBirds\u201d: \u201c{args['answer']}\u201d.", data={"quest_id": BIRDS, "take_back": BACK, **(result or {})}, status=ToolStatus.APPLIED)
    text = {"type": "string"}
    registry = ToolRegistry([
        ToolSpec("read_open_questions", "reads", handler=read, parameters={"type": "object", "properties": {"quest_id": text}}, context_args={"quest_id": "quest_id"}),
        ToolSpec("save_answer", "saves", handler=save, mutates=True,
                 parameters={"type": "object", "required": ["question_id", "answer", "human_statement"], "properties": {"question_id": text, "answer": text, "human_statement": text}})])
    return LeanOperations(QuestOperations(Means(registry=registry), Turn(message=SAID, **turn)))


def test_a_turn_is_told_what_the_solutions_ask_before_anything_is_decided():
    about = system([]).about(BIRDS, ME)
    assert ANSWERS_GUIDE in about and "[own|quest_birds|s1]" in about


def test_a_long_list_is_cut_and_says_so():
    about = system([], rows=ANSWERS_SHOWN + 3).about(BIRDS, ME)
    assert about.count("- [own|") == ANSWERS_SHOWN and "(3 more: read_open_questions)" in about


def test_the_message_is_read_again_right_under_the_questions():
    about = system([]).about(BIRDS, ME)
    assert about.index("[own|quest_birds|s1]") < about.index(SAID) and about.rstrip().endswith("how they see it was kept.")


def test_what_their_other_quests_ask_comes_after_this_one():
    about = system([], elsewhere=["- [own|quest_boat|s1] The boat, Repair: Which part first? (not answered)"]).about(BIRDS, ME)
    assert about.index("[own|quest_birds|s1]") < about.index("On their other quests") < about.index("[own|quest_boat|s1]")
    assert about.count("[own|quest_birds|s1]") == 1 and "On their other quests" not in system([]).about(BIRDS, ME)


@pytest.mark.parametrize("given", [{"shared": True}, {"rows": 0}, {"broken": True}])
def test_nothing_is_told_where_others_read_where_nothing_is_asked_and_when_the_read_fails(given):
    assert ANSWERS_GUIDE not in system([], **given).about(BIRDS, ME)


def test_an_answer_is_kept_in_the_persons_words_and_the_receipt_says_what_and_where():
    calls = []
    quest = system(calls)
    receipt = quest.carry_out("save_answer", {"question_id": "own|quest_birds|s1", "question": "When do you listen?", "answer": "Saturdays at seven"}, ME, BIRDS)
    assert receipt.state == "done" and receipt.said == "Saved to \u201cListen weekly\u201d on \u201cBirds\u201d: \u201cSaturdays at seven\u201d."
    assert calls == [{"question_id": "own|quest_birds|s1", "answer": "Saturdays at seven", "human_statement": SAID}]
    assert quest.worked_on == [BIRDS]


def test_the_receipt_is_undone_by_the_call_the_result_names():
    quest = system([])
    quest.carry_out("save_answer", {"question_id": "own|quest_birds|s1", "question": "When?", "answer": "Saturdays"}, ME, BIRDS)
    record = done_record(quest.turn.made, SAID, quest.means.registry.get, BIRDS)
    assert back_of_step(record["steps"][0]) == [BACK] and record["declared"]["undo"]["steps"] == [BACK]


def test_an_answer_in_their_words_does_not_wait_where_changes_wait_for_a_yes():
    calls = []
    quest = system(calls, cards=True)
    receipt = quest.hold("save_answer", {"question_id": "own|quest_birds|s1", "question": "When?", "answer": "Saturdays"}, ME, BIRDS)
    assert receipt.state == "done" and len(calls) == 1 and not quest.waiting


def test_taking_an_answer_back_is_not_offered_to_the_model():
    assert "take_back_answer" not in [operation.name for operation in system([]).offered()]


def test_the_screen_is_told_the_value_kept_and_where_until_it_is_taken_back():
    quest = system([])
    kept = {"id": "own|quest_birds|s1", "name": "Listen weekly", "question": "When?", "value": "Saturdays", "quest": "Birds", "quest_id": BIRDS}
    made = [("save_answer", {"question_id": "a1", "answer": "Saturdays"}, {"message": "Saved.", "kept": kept, "take_back": BACK}, "", {}, "Saved.")]
    record = done_record(made, SAID, quest.means.registry.get, BIRDS)
    assert view_of(record)["said"] == "Saved." and view_of(record)["kept"] == [kept] and view_of({**record, "state": "undone"})["kept"] == [kept]
    assert view_of({**record, "state": "undone"})["said"] == "Undone.", "the text an undo leaves, so the screen knows the receipt says it already"
    assert "kept" not in view_of({**record, "steps": []})


def test_a_receipt_the_screen_draws_is_marked_so_the_reply_does_not_repeat_it():
    given = {"question_id": "own|quest_birds|s1", "question": "When do you listen?", "answer": "Saturdays at seven"}
    assert system([], cards=True).carry_out("save_answer", given, ME, BIRDS).shown
    assert not system([]).carry_out("save_answer", given, ME, BIRDS).shown


def test_a_changed_answer_raises_what_was_planned_from_the_earlier_one():
    given = {"question_id": "own|quest_birds|s1", "question": "When do you listen?", "answer": "Saturdays"}
    kept = {"kept": {"before": "Sundays"}, "plans": ["\u201cGo on Sunday\u201d"]}
    moved = system([], result=kept, cards=True, waits=("\u201cBuy boots by Sunday\u201d (waits for their yes)",)).carry_out("save_answer", given, ME, BIRDS)
    assert "Go on Sunday" in moved.raises and "Buy boots" in moved.raises
    assert not system([], result={"kept": {"before": ""}, "plans": []}, waits=("x",)).carry_out("save_answer", given, ME, BIRDS).raises, "a first answer moves nothing"


def test_a_save_repeated_after_a_reply_was_cut_off_gives_its_receipt_again():
    calls, given = [], {"question_id": "own|quest_birds|s1", "answer": "Saturdays"}
    quest = system(calls, cards=True)
    again = LeanOperations(quest.quest, (("save_answer", {**given, "human_statement": SAID}),))
    assert again.carry_out("save_answer", {**given, "question": "When do you listen?"}, ME, BIRDS).shown and len(calls) == 1


def test_an_answer_changed_on_its_card_since_is_not_told_beside_the_one_kept_now():
    data = {"question_id": "a1", "kept": {"value": "Sundays"}}
    entry = {"by": "assistant", "text": "Saved: Sundays.", "record": {"state": "done", "steps": [{"call": "save_answer", "arguments": {}, "data": data, "said": "Saved: Sundays."}]}}
    assert "Sundays" not in with_its_changes(entry, "- [a1] Birds: When? (theirs: Tuesdays)")["text"]
    assert "Sundays" in with_its_changes(entry, "- [a1] Birds: When? (theirs: Sundays)")["text"] and "Sundays" in with_its_changes(entry)["text"]


def test_the_worker_is_told_which_computers_are_connected_and_what_they_hold():
    from types import SimpleNamespace

    office = SimpleNamespace(computers=lambda: [{"name": "office laptop", "holds": "Spreadsheets and invoices; no code"}, {"name": "dev server", "holds": ""}])
    about = QuestOperations(Means(environment=office)).about("", ME)
    assert "- office laptop: Spreadsheets and invoices; no code\n- dev server" in about
    assert "dev server" not in QuestOperations(Means(environment=office), Turn(shared=True)).about("", ME)
    assert QuestOperations(Means(environment=SimpleNamespace(computers=lambda: []))).about("", ME) == ""
