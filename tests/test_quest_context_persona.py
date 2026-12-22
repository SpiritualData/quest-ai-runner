"""Working inside a quest's folder means working on that quest.

A small piece that makes an ATTENDED session line up with the autonomous one: resolving which quest a filesystem path belongs to.
(The roster day rule, ``personas_on_duty``, was removed with the named autopilots on 2026-11-15, and its tests with it.)
"""
from quest_ai_runner.intelligence.higher_mind.objectives.quest_folder_sync import quest_for_path

def test_a_path_inside_a_mapped_folder_resolves_to_its_quest(tmp_path):
    folder = tmp_path / "stories" / "phd"
    (folder / "method").mkdir(parents=True)
    mapping = {"quest_phd": str(folder)}
    assert quest_for_path(mapping, folder / "method") == ("quest_phd", str(folder))
    assert quest_for_path(mapping, folder) == ("quest_phd", str(folder))


def test_the_deepest_mapped_folder_wins(tmp_path):
    """Quest folders nest: a story folder holding a sub-project folder. The enclosing quest would
    otherwise shadow the specific one, which is exactly backwards."""
    outer = tmp_path / "stories"
    inner = outer / "phd"
    inner.mkdir(parents=True)
    mapping = {"quest_outer": str(outer), "quest_inner": str(inner)}
    assert quest_for_path(mapping, inner)[0] == "quest_inner"
    assert quest_for_path(mapping, outer)[0] == "quest_outer"


def test_a_path_outside_every_mapped_folder_resolves_to_nothing(tmp_path):
    (tmp_path / "mapped").mkdir()
    (tmp_path / "elsewhere").mkdir()
    mapping = {"q": str(tmp_path / "mapped")}
    assert quest_for_path(mapping, tmp_path / "elsewhere") is None


def test_an_empty_map_and_a_bad_path_are_answers_not_crashes(tmp_path):
    """This runs at chat startup, where a deleted cwd or an unreadable symlink must mean "no quest
    here" rather than a traceback in front of the user."""
    assert quest_for_path({}, tmp_path) is None
    assert quest_for_path({"q": str(tmp_path / "does-not-exist")}, tmp_path) is None
    assert quest_for_path({"q": ""}, tmp_path) is None
