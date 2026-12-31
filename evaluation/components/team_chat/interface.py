"""The shared-chat function: every chat that is not one person with one AI (team thread, group, direct, mentor, several AIs).

    converse(case: dict) -> dict

The case and the record are those of ``chat_quality`` (``../chat_quality/interface.py``); the cases are its ``team_chat`` suite
(``../chat_quality/datasets/team_chat.json``), so one person with one AI and shared chats are measured apart on one harness."""
