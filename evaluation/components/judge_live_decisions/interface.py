"""The live-judge function (the model-decided half of ``judge-a-decision``). Every solution is ONE function:

    judge(kind: str, args: dict) -> dict

``quest_rank`` (args ``items``, ``quests``, ``home``) returns ``{"chosen": [quest id or None per message]}``: the quest each message is
clearly about. The cases are hand-labelled on synthetic quests and include the ones the fallback gets right (a message about the home
quest, a message about nothing), so a call has to earn its price on the ones the fallback gets wrong.

Two arms on the same cases: ``no_call_floor`` (offline: the call is dropped, so the quest ranker's own fallback) and ``live_judges`` (the
shipped prompt on a small model through the Claude Code subscription). ``judges`` measures the deterministic halves with a scripted answer.
"""
