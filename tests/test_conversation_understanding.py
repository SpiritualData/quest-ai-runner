"""User Input Understanding (Step 1) + SessionFileConversationStore — all offline.

Covers:
  * compact_message: long messages reduce to head + salient middle + tail within budget; short
    messages are unchanged.
  * SessionFileConversationStore.current_slice over a LONG synthetic conversation: the last USER
    turn is ALWAYS present (even at a tiny max_chars), a long AI turn is rendered compacted (not
    full), a relevant USER turn is preferred over a longer less-relevant AI turn, and AI turns are
    NOT auto-included by recency unless relevant.
  * SessionFileConversationStore.related_slices over multiple temp conversations.
  * Orchestrator Step-1 flow with a scripted provider + a fake ConversationStore:
      (a) an ambiguous "ok do it" gets a resolved goal_condition and emits EVENT_UNDERSTANDING,
      (b) a MORE_CONTEXT_NEEDED first reply triggers related_slices then resolves,
      (c) a CLARIFY: reply makes run() return a terminal confirm carrying the question and does
          NOT run the planner.
"""
import json

from hubofhubs.api import compact_message
from quest_ai_runner.intelligence.higher_mind.long_term_memory.session_file_conversation_store import SessionFileConversationStore
from hubofhubs.api import ConversationContext
from hubofhubs.api import ProgressEvent
from hubofhubs.api import EVENT_UNDERSTANDING, Mode
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from hubofhubs.api import ModelRegistry

from .conftest import StubDeepRunner, StubProvider, StubRetrieval


# --- helpers ----------------------------------------------------------------

def _write_conv(sessions_dir, name, messages, **extra):
    conv = {"messages": messages}
    conv.update(extra)
    (sessions_dir / f"{name}.json").write_text(json.dumps(conv))


class _RecordingSink:
    def __init__(self):
        self.events = []

    def update(self, event: ProgressEvent, mode: Mode) -> None:
        self.events.append(event)

    def types(self):
        return [e.type for e in self.events]


class _ScriptedProvider(StubProvider):
    """A provider whose answer() replays a scripted list of replies (for the resolve calls), then
    falls back to the StubProvider echo for the final grounded answer."""

    def __init__(self, *, answers, decisions):
        super().__init__(decisions=decisions)
        self._answers = list(answers)

    def answer(self, messages, *, model, system=None) -> str:
        # The dependence judgment and the goal condition now start together, so the scripted replies are matched to the kind of call, not to the order of the calls.
        asks_dependence = "DEPENDS if the new message needs" in str(messages)
        for index, reply in enumerate(self._answers):
            if (reply.strip().upper() in ("STANDALONE", "DEPENDS")) == asks_dependence:
                return self._answers.pop(index)
        return super().answer(messages, model=model, system=system)


class _FakeStore:
    """A fake ConversationStore recording its calls and returning scripted slices."""

    def __init__(self, *, current_text="USER: earlier message\nASSISTANT: an earlier reply",
                 related_text="=== Related conversation: c2 ===\nUSER: the pricing doc"):
        self._current_text = current_text
        self._related_text = related_text
        self.current_calls = []
        self.related_calls = []

    def current_slice(self, conv_id, query, *, recent_turns=6, max_chars=6000):
        self.current_calls.append((conv_id, query))
        return ConversationContext(text=self._current_text, scanned=2)

    def related_slices(self, query, scope, *, exclude_conv_id=None, max_convs=3, max_chars=6000):
        self.related_calls.append((query, scope, exclude_conv_id))
        return ConversationContext(text=self._related_text, scanned=1)


# --- compact_message --------------------------------------------------------

def test_compact_message_short_is_unchanged():
    short = "Just a short note about pricing."
    assert compact_message(short, max_chars=400) == short


def test_compact_message_long_keeps_head_tail_and_salient_middle():
    # A long multi-sentence message: a distinctive head, a distinctive tail, and a varied middle.
    # The middle holds one sentence whose terms recur (the topic the message keeps returning to)
    # so TF-DF-IDF picks it as representative of the middle's topic.
    head = "First, here is the opening summary of the deployment plan."
    tail = "Finally, this is the closing note about the rollback procedure."
    topics = [
        "We considered the staging environment caching layer behaviour.",
        "Network latency between regions affects the replication window.",
        "The aardvark index rebuild must run before the aardvark cutover.",
        "Memory pressure on the workers grows during peak ingestion.",
        "Disk throughput on the primary node bounds the write path.",
    ]
    # Repeat the aardvark topic so its terms recur across the middle (high cluster_df), while the
    # other topics each appear once.
    middle = " ".join(topics + ["The aardvark cutover depends on the aardvark index being warm."])
    text = f"{head} {middle} {tail}"
    assert len(text) > 400

    out = compact_message(text, max_chars=400)
    assert len(out) <= 400
    # Head and tail are preserved (their distinctive opening/closing words survive).
    assert "opening summary" in out
    assert "rollback procedure" in out
    # The recurring salient middle topic is selected.
    assert "aardvark" in out
    # An elision marker shows content was dropped.
    assert "[...]" in out


def test_compact_message_long_returns_within_budget_even_without_sentences():
    # A long message with no sentence boundaries still compacts to head + tail within budget.
    text = "x" * 1000
    out = compact_message(text, max_chars=200)
    assert len(out) <= 200
    assert out.startswith("x")


# --- SessionFileConversationStore.current_slice -----------------------------

def test_current_slice_always_includes_last_user_turn_even_tiny_budget(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    messages = [
        {"role": "user", "text": "Tell me about kangaroo migration patterns in detail"},
    ]
    for i in range(8):
        messages.append({"role": "assistant", "text": f"filler unrelated weather note number {i}"})
        messages.append({"role": "user", "text": f"administrative remark {i}"})
    # The LAST user turn carries a unique anchor token.
    messages.append({"role": "user", "text": "ANCHORUSERTURN please proceed"})
    messages.append({"role": "assistant", "text": "an assistant acknowledgement"})
    _write_conv(sessions, "conv1", messages)

    store = SessionFileConversationStore(sessions_dir=str(sessions))
    # Even at an absurdly tiny budget the last USER turn is guaranteed present.
    ctx = store.current_slice("conv1", "kangaroo migration", recent_turns=4, max_chars=20)
    assert ctx.scanned == len(messages)
    assert "ANCHORUSERTURN" in ctx.text


def test_current_slice_compacts_long_ai_message(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    long_ai = " ".join(
        f"Sentence {i} about the kangaroo migration index and rebuild details." for i in range(60)
    )
    messages = [
        {"role": "user", "text": "Explain the kangaroo migration index design"},
        {"role": "assistant", "text": long_ai},
        {"role": "user", "text": "thanks, go on"},
    ]
    _write_conv(sessions, "conv1", messages)

    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.current_slice("conv1", "kangaroo migration index", recent_turns=4)
    # If the long AI turn is included at all, it must be COMPACTED, never rendered in full.
    assert long_ai not in ctx.text
    if "Sentence" in ctx.text:
        assert "[...]" in ctx.text


def test_current_slice_prefers_relevant_user_over_longer_irrelevant_ai(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    # A SHORT, highly relevant USER turn vs a LONG, irrelevant AI turn.
    relevant_user = "How do I configure the kangaroo migration index?"
    long_irrelevant_ai = " ".join(
        f"Unrelated weather digression number {i} about clouds and rainfall and humidity." for i in range(60)
    )
    messages = [
        {"role": "user", "text": relevant_user},          # relevant USER (older)
        {"role": "assistant", "text": long_irrelevant_ai},  # long but off-topic AI
        {"role": "user", "text": "ok continue"},            # anchor (last user turn)
    ]
    _write_conv(sessions, "conv1", messages)

    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.current_slice("conv1", "kangaroo migration index", recent_turns=4)
    # The relevant USER turn is preferred and present, verbatim.
    assert "kangaroo migration index" in ctx.text.lower()


def test_current_slice_ai_not_auto_included_by_recency(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    # Enough turns that relevance selection actually prunes. The query is about billing; the LAST AI
    # turn is recent but totally off-topic, so it must NOT be auto-included by recency. The last USER
    # turn (anchor) is the only guaranteed turn.
    messages = [
        {"role": "user", "text": "How does the billing pipeline charge monthly subscriptions?"},
        {"role": "assistant", "text": "The billing pipeline charges customers via the subscription billing service each month."},
        {"role": "user", "text": "And how does billing handle refunds and proration?"},
        {"role": "assistant", "text": "Billing computes proration on the subscription and issues refunds through the billing ledger."},
    ]
    for i in range(6):
        messages.append({"role": "user", "text": f"unrelated administrative remark {i} about scheduling"})
        messages.append({"role": "assistant", "text": f"acknowledged scheduling note {i}"})
    messages.append({"role": "user", "text": "ok do it"})  # anchor (last user turn)
    messages.append({"role": "assistant", "text": "ZEBRAFILLER completely unrelated note about office snacks and coffee"})
    _write_conv(sessions, "conv1", messages)

    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.current_slice("conv1", "billing pipeline subscriptions refunds", recent_turns=4)
    # The anchor (last user turn) is present.
    assert "ok do it" in ctx.text.lower()
    # The recent but irrelevant AI turn was not pulled in just because it is the latest message.
    assert "ZEBRAFILLER" not in ctx.text
    # The relevant billing turns surfaced.
    assert "billing" in ctx.text.lower()


def test_current_slice_missing_conversation_returns_empty(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.current_slice("nope", "anything")
    assert ctx.text == ""
    assert ctx.scanned == 0


# --- SessionFileConversationStore.related_slices ----------------------------

def test_related_slices_over_multiple_conversations(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    _write_conv(sessions, "current", [
        {"role": "user", "text": "current chat about quarterly billing pipeline"},
        {"role": "assistant", "text": "ok"},
    ])
    _write_conv(sessions, "older_billing", [
        {"role": "user", "text": "how does the billing pipeline charge customers monthly"},
        {"role": "assistant", "text": "via the billing service"},
    ])
    _write_conv(sessions, "older_unrelated", [
        {"role": "user", "text": "what is the office coffee order policy"},
        {"role": "assistant", "text": "two pots a day"},
    ])

    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.related_slices("billing pipeline", {}, exclude_conv_id="current", max_convs=2)

    # The current conversation is excluded; only OTHER conversations are candidates.
    assert "current chat about quarterly" not in ctx.text
    assert ctx.scanned == 2
    # At least the billing-related conversation surfaces with a header.
    assert "older_billing" in ctx.text or "billing pipeline" in ctx.text.lower()


def test_related_slices_no_candidates_returns_empty(tmp_path):
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    _write_conv(sessions, "only", [{"role": "user", "text": "hi"}])
    store = SessionFileConversationStore(sessions_dir=str(sessions))
    ctx = store.related_slices("anything", {}, exclude_conv_id="only")
    assert ctx.text == ""
    assert ctx.scanned == 0


# --- Step 1 flow: ambiguous "ok do it" resolves + emits EVENT_UNDERSTANDING --
