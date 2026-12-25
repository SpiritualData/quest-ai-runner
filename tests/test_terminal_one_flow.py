"""The terminal screens on the hub's request flow: what each shows and keeps. Scripted models, Quest in memory."""
import asyncio

from rich.text import Text

from quest_ai_runner.consciousness.terminal.opencode_terminal import QuestSessionHarness
from quest_ai_runner.consciousness.terminal.textual_ui import QuestAITerminal
from tests.flow_host_support import ADD_NOTE, Runner, brain_with, calls, hand, says
from tests.test_opencode_terminal import Session, owner_with
from tests.test_quest_operations import HOME, restore_factory  # noqa: F401  the fixture puts the client factory back

NOTE = "note that the gutter is fixed"


class FlowSession(Session):
    def __init__(self, brain):
        super().__init__(brain)
        self._records_by_turn, self._turns = {}, []

    def bound_quest_id(self):
        return HOME


def opencode_turn(session, goal):
    owner = owner_with(session)
    said, sent = [], []
    owner.say = lambda lines: said.append(lines)
    return QuestSessionHarness(owner).start(goal, sent.append), said, sent


def test_opencode_shows_the_steps_and_the_reply_and_keeps_the_change():
    brain, _, quest = brain_with(calls(ADD_NOTE))
    session = FlowSession(brain)
    done, said, _ = opencode_turn(session, NOTE)
    assert done.outcome == "met" and done.report and any("note" in str(line).lower() for line in said)
    assert session._session_history == [(NOTE, done.report)] and session._records_by_turn[0][1]["state"] == "done"


def test_opencode_says_a_failed_call_and_saves_no_answer():
    session = FlowSession(brain_with(RuntimeError("out"))[0])
    done, _, _ = opencode_turn(session, "hello")
    assert done.outcome == "failed" and session._session_history == []


def test_opencode_shows_why_nothing_ran_and_the_worker_reply_is_kept():
    brain, _, _ = brain_with(hand("fix the gutter"), says("The gutter is fixed."), runner=Runner())
    session = FlowSession(brain)
    done, _, _ = opencode_turn(session, "fix the gutter")
    assert "The gutter is fixed." in done.report and session._session_history[0][1] == done.report


def textual_turn(brain, message):
    """One turn of the Textual screen; returns (the transcript as text, the session)."""
    async def go():
        app = QuestAITerminal(None, _config=None)
        app._build_session_worker = lambda: None
        async with app.run_test(size=(120, 60)) as pilot:
            await pilot.pause()
            session = FlowSession(brain)
            app.sess = session
            written = []
            write = app._tlog.write
            app._tlog.write = lambda item, *a, **k: (written.append(item), write(item, *a, **k))[1]
            markdown = app._console.markdown
            app._console.markdown = lambda text: (written.append(text), markdown(text))[1]
            app._begin_turn(message, echo=True)
            for _ in range(400):
                await pilot.pause(0.02)
                if not app._turn_active:
                    break
            assert not app._turn_active
            return "\n".join(item.plain if isinstance(item, Text) else str(item) for item in written), session

    return asyncio.run(go())


def test_the_textual_screen_shows_steps_and_the_reply():
    brain, _, _ = brain_with(calls(ADD_NOTE))
    shown, session = textual_turn(brain, NOTE)
    reply = session._session_history[0][1]
    assert reply in shown and "▸" in shown


def test_the_textual_screen_shows_the_reply_after_a_workers_run():
    brain, _, _ = brain_with(hand("fix the gutter"), says("The gutter is fixed now."), runner=Runner())
    shown, session = textual_turn(brain, "fix the gutter")
    assert "The gutter is fixed now." in shown and session._session_history[0][1] == "The gutter is fixed now."


def test_the_textual_screen_gives_the_message_back_when_the_call_fails():
    shown, session = textual_turn(brain_with(RuntimeError("out"))[0], "hello")
    assert "couldn't answer" in shown and session._session_history == []
