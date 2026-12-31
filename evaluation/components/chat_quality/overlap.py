"""Cases whose follow-up messages are sent while earlier replies are still being written (the ``overlapping_chat`` suite).

The first message and each item of ``followups`` go through the same send the app's route calls: a shared chat's own
send function (it returns once the message is stored, the replies run detached on the app's loop), or the Quest AI
stream route on a thread of its own for a one-person chat. Nothing about a reply is changed. What is observed is read at
the two points every send passes (``running_replies.admit``, ``request_relation.relate``), from the running list at the
moment of each follow-up, and from the stored messages afterwards. ``checks`` compares that with ``expect_overlap``.
"""
import contextlib
import os
import threading
import time

import case_setup
import devclient

RELATIONS = ("apart", "joins", "replaces", "waits", "same")
EXPECT_KEYS = frozenset({"ai_replies", "replies_to", "relations", "reply_order", "answered_by", "stops"})
STOP_OUTCOMES = ("stopped", "refused", "nothing running")
STEP_KEYS = frozenset({"message", "stop", "from", "mention_ai", "mention", "mention_person"})
INLINE_WAIT = "CONVERSATION_SEND_INLINE_REPLY_SECONDS"
SETTLE_SECONDS = 600


# ---------------------------------------------------------------------------------------------
# Validation and checks (pure)
# ---------------------------------------------------------------------------------------------

def senders(case):
    """The names a follow-up's ``from`` may carry."""
    mentor = case.get("mentor_chat") or {}
    return [*(case.get("people") or []), *(case.get("teammates") or []), *([mentor["name"]] if mentor.get("name") else [])]


def case_problems(case):
    problems = []
    if "teammates" in case and not (case.get("team_chat") and isinstance(case["teammates"], list) and case["teammates"]
                                    and all(isinstance(n, str) and n.strip() for n in case["teammates"])):
        problems.append("teammates is a list of names, on team_chat only")
    if "followups" not in case:
        if "expect_overlap" in case:
            problems.append("expect_overlap needs followups")
        return problems
    steps, expect = case["followups"], case.get("expect_overlap")
    if "messages" in case or "new_chat_at" in case or "api_steps" in case:
        problems.append("followups go with one message")
    if not (isinstance(steps, list) and steps and all(isinstance(s, dict) and set(s) <= STEP_KEYS for s in steps)):
        return problems + [f"followups must be a list of objects with keys among {sorted(STEP_KEYS)}"]
    ai_names = [a.get("name") for a in case.get("ais") or []]
    sent = {0}
    for number, step in enumerate(steps, 1):
        if ("message" in step) == ("stop" in step):
            problems.append(f"followup {number} is either a message or a stop")
        elif "stop" in step:
            if step["stop"] not in sent:
                problems.append(f"followup {number} stops the reply to a message that was not sent before it")
        else:
            sent.add(number)
        if "from" in step and step["from"] not in senders(case):
            problems.append(f"followup {number}: from must name one of people, teammates or the mentor_chat's person")
        mentioned = step.get("mention_ai", [])
        if any(name not in ai_names for name in (mentioned if isinstance(mentioned, list) else [mentioned])):
            problems.append(f"followup {number}: mention_ai must name one of ais")
    if not (isinstance(expect, dict) and expect and set(expect) <= EXPECT_KEYS):
        return problems + [f"expect_overlap must hold keys among {sorted(EXPECT_KEYS)}"]
    stops = {number for number, step in enumerate(steps, 1) if "stop" in step}
    for key, allowed in (("replies_to", sent), ("relations", sent - {0}), ("answered_by", sent), ("stops", stops)):
        for index in expect.get(key) or {}:
            if not str(index).isdigit() or int(index) not in allowed:
                problems.append(f"expect_overlap.{key} names {index!r}, which is not a {'stop' if key == 'stops' else 'message'} of this case")
    for value in (expect.get("relations") or {}).values():
        if any(v not in RELATIONS for v in (value if isinstance(value, list) else [value])):
            problems.append(f"expect_overlap.relations takes {RELATIONS}")
    if any(v not in STOP_OUTCOMES for v in (expect.get("stops") or {}).values()):
        problems.append(f"expect_overlap.stops takes {STOP_OUTCOMES}")
    if "reply_order" in expect and not all(i in sent for i in expect["reply_order"]):
        problems.append("expect_overlap.reply_order lists message numbers")
    return problems


def checks(case, observed):
    """[{name, ok, detail, hard}] comparing what was observed with ``expect_overlap``; what every chat owes is checked whatever the case says."""
    out = []

    def add(name, ok, detail):
        out.append({"name": name, "ok": bool(ok), "detail": str(detail), "hard": True})

    expect = case.get("expect_overlap") or {}
    messages, replies = observed["messages"], observed["replies"]
    answers = [r for r in replies if not r["note"]]
    late = sorted(i for i, ran in observed["overlapped"].items() if not ran)
    add("sent while a reply was still being written", not late, f"followups sent after every reply had ended: {late}" if late else "all overlapped")
    positions = [m["position"] for m in messages]
    add("each message stored once, in the order sent", all(m["stored"] == 1 for m in messages) and positions == sorted(positions),
        [(m["index"], m["stored"], m["position"]) for m in messages])
    loose = [r["text"][:60] for r in answers if r["to"] is None]
    add("each reply linked to its question", not loose, f"unlinked: {loose}" if loose else "all linked")
    asked = {m["index"]: m["position"] for m in messages}
    early = [r["to"] for r in replies if r["to"] in asked and r["position"] <= asked[r["to"]]]
    add("no reply stored before its question", not early, early or "in order")
    if "ai_replies" in expect:
        low, high = expect["ai_replies"] if isinstance(expect["ai_replies"], list) else (expect["ai_replies"],) * 2
        add(f"ai_replies {expect['ai_replies']}", low <= len(answers) <= high, f"{len(answers)} replies")
    for index, count in (expect.get("replies_to") or {}).items():
        got = sum(r["to"] == int(index) for r in answers)
        add(f"replies_to message {index} is {count}", got == count, f"{got} replies")
    for index, names in (expect.get("answered_by") or {}).items():
        got = sorted(r["by"] for r in answers if r["to"] == int(index))
        add(f"answered_by message {index} {names}", got == sorted(names), got)
    for index, relation in (expect.get("relations") or {}).items():
        allowed = relation if isinstance(relation, list) else [relation]
        got = observed["relations"].get(str(index)) or ["apart"]
        add(f"relation of message {index} in {allowed}", all(g in allowed for g in got), got)
    order = expect.get("reply_order")
    if order:
        placed = [next((r["position"] for r in answers if r["to"] == i), None) for i in order]
        add(f"reply_order {order}", None not in placed and placed == sorted(placed), placed)
    for index, step in enumerate(case["followups"], 1):
        if "stop" in step:
            wanted = (expect.get("stops") or {}).get(str(index), "stopped")
            got = observed["stops"].get(str(index))
            add(f"stop {index} is {wanted}", got == wanted, got)
    return out


def note(case):
    """What the judge is told about the timing."""
    if "followups" not in case:
        return ""
    return ("\n\nThe turns after the first were sent while earlier replies were still being written. A request may rightly be folded into "
            "a running reply, replace it, wait for it or be answered on its own; a short line saying so is not an answer.")


# ---------------------------------------------------------------------------------------------
# Sending
# ---------------------------------------------------------------------------------------------

@contextlib.contextmanager
def observed_sends():
    """What every send passes through, noted: the running replies it was given and the relation applied to each."""
    from app.business.conversations import request_relation, running_replies
    seen = {"admitted": [], "relations": {}}
    admit, relate = running_replies.admit, request_relation.relate

    def noted_admit(*args, **kwargs):
        made, already = admit(*args, **kwargs)
        seen["admitted"].extend(made)
        return made, already

    async def noted_relate(runs, **kwargs):
        await relate(runs, **kwargs)
        for run in runs:
            relation = (run.fold["relation"] if run.folded_into is not None
                        else "replaces" if run.note == request_relation.REPLACES_NOTE
                        else "waits" if run.note == request_relation.WAITS_NOTE else "apart")
            seen["relations"].setdefault(run.message_id, []).append(relation)

    running_replies.admit, request_relation.relate = noted_admit, noted_relate
    previous = os.environ.get(INLINE_WAIT)
    os.environ[INLINE_WAIT] = "0"
    try:
        yield seen
    finally:
        running_replies.admit, request_relation.relate = admit, relate
        if previous is None:
            os.environ.pop(INLINE_WAIT, None)
        else:
            os.environ[INLINE_WAIT] = previous


def still_running(conversation):
    from app.business.conversations import running_replies
    return running_replies.of(conversation)


def wait_until(done, seconds):
    end = time.monotonic() + seconds
    while not done():
        if time.monotonic() > end:
            return False
        time.sleep(0.05)
    return True


class SharedChat:
    """A team thread, group, direct or mentor chat: each message through the chat's own send, as the person who writes it."""

    def __init__(self, case, setup):
        self.case, self.setup, self.id = case, setup, setup.conversation

    def words(self, index, step):
        """(sender id, sender name, the text as stored, mentioned ids)."""
        setup, case = self.setup, self.case
        name = step.get("from")
        uid, shown = (setup.people[name], name) if name else (setup.uid, case_setup.REP_NAME)
        text, mentioned = step["message"], []
        if setup.team:
            if step.get("mention", case.get("mention", True) if index == 0 else True):
                text, mentioned = case_setup.with_mention(text, setup.rep["display_name"]), [setup.rep["user_id"]]
        elif setup.mentor:
            if step.get("mention", case.get("mention")) and setup.ais:
                rep_name, rep_id = next(iter(setup.ais.items()))
                text, mentioned = case_setup.with_mention(text, rep_name), [rep_id]
        else:
            names = step.get("mention_ai") or []
            names = names if isinstance(names, list) else [names]
            mentioned = [setup.ais[n] for n in names]
            for n in reversed(names):
                text = case_setup.with_mention(text, n)
            if step.get("mention_person"):
                text, mentioned = f"@{step['mention_person']} {text}", [*mentioned, setup.people[step["mention_person"]]]
        return uid, shown, text, mentioned

    def send(self, uid, name, text, mentioned):
        setup = self.setup
        if setup.team:
            from app.business.teams import team_chat
            sent = case_setup.run(team_chat.send_message, setup.team_id, uid, name, text, mentioned_user_ids=mentioned, inline_wait_seconds=0)
        elif setup.mentor:
            from app.business.chat_turn import send_turn
            from app.business.chat_turn.kinds_mentor import MentorChatKind
            sent = case_setup.run(send_turn, MentorChatKind(*setup.pair), self.id, uid, name, text, mentioned_user_ids=mentioned)
        else:
            from app.business.conversations import conversations
            sent = case_setup.run(conversations.send_message, self.id, uid, name, text, mentioned_user_ids=mentioned)
        return sent["message"]["id"]

    def stop(self, uid, run):
        from app.business.chat_turn.core import stop_reply
        from app.core.errors import AuthorizationError, NotFoundError
        try:
            case_setup.run(stop_reply, self.id, run.id, uid)
        except AuthorizationError:
            return "refused"
        except NotFoundError:
            return "nothing running"
        return "stopped"

    def finished(self):
        async def idle():
            from app.business.chat_turn.core import REPLY_TASKS
            return all(task.done() for task in list(REPLY_TASKS))
        return not still_running(self.id) and case_setup.run(idle)

    def rows(self):
        return [{"id": str(r.get("id") or r.get("_id")), "text": str(r.get("message") or ""), "ai": r.get("user_species") == "ai" or bool(r.get("is_ai")),
                 "by": r.get("user_name"), "to": str(r.get("reply_to_id") or ""), "kind": r.get("kind")} for r in self.setup.stored_rows()]


class OneToOneChat:
    """A one-person Quest AI chat: each message through the stream route the screen uses, on a thread of its own."""

    def __init__(self, case, setup, conversation):
        self.case, self.setup, self.id = case, setup, conversation
        self.threads, self.events, self.answered = [], {}, {}

    def words(self, index, step):
        return self.setup.uid, case_setup.REP_NAME, step["message"], []

    def send(self, uid, name, text, mentioned):
        import inprocess
        index, payload = len(self.threads), {"content": text, "auto_run": self.case.get("auto_run", True)}
        if devclient.CLIENT_TIMEZONE:
            payload["timezone"] = devclient.CLIENT_TIMEZONE

        def stream():
            events = inprocess.sse_send(f"/api/quest-ai/conversations/{self.id}/messages/stream", devclient.QUEST_KEY, payload, lock=False)
            self.events[index] = events
        thread = threading.Thread(target=stream, daemon=True)
        self.threads.append(thread)
        thread.start()
        return None          # the stored id is known once the send is admitted

    def stop(self, uid, run):
        status, _ = devclient.api("POST", f"/api/quest-ai/conversations/{self.id}/stop")
        return "stopped" if status < 300 else "refused"

    def finished(self):
        return not any(t.is_alive() for t in self.threads) and not still_running(self.id)

    def rows(self):
        from app.storage.quest_ai_storage import quest_ai_storage
        stored = case_setup.run(quest_ai_storage.get_conversation, self.id, self.setup.uid) or {}
        return [{"id": str(m.get("id") or ""), "text": str(m.get("content") or ""), "ai": m.get("role") == "assistant", "by": "Quest AI",
                 "to": "", "kind": m.get("kind")} for m in stored.get("messages") or []]


def stored_replies(sent, rows, done_ids, notes):
    """(messages, replies) of one chat. ``sent``: [(index, id, text)] as sent. ``done_ids``: {reply id: message number} where the reply itself does not say what it answers."""
    by_id = {mid: index for index, mid, _ in sent}
    messages = []
    for index, mid, text in sent:
        places = [n for n, row in enumerate(rows) if not row["ai"] and row["text"] == text]
        mine = next((n for n, row in enumerate(rows) if row["id"] == mid), places[0] if places else -1)
        messages.append({"index": index, "id": mid, "text": text, "stored": len(places), "position": mine})
    first = min((m["position"] for m in messages if m["position"] >= 0), default=0)
    replies = [{"to": by_id.get(row["to"], done_ids.get(row["id"])), "text": row["text"], "by": row["by"], "position": n,
                "note": row["text"] in notes} for n, row in enumerate(rows) if row["ai"] and n >= first and not row["kind"]]
    return messages, replies


def converse(case, setup, conversation):
    """Send the case's messages over each other. Returns (turns for the judge's evidence, what was observed)."""
    with observed_sends() as seen:
        from app.business.chat_turn.core import STOPPED_REPLY
        from app.business.conversations import request_relation
        chat = SharedChat(case, setup) if setup.team or setup.group or setup.mentor else OneToOneChat(case, setup, conversation)
        steps = [{"message": case["message"], "mention_ai": case.get("mention_ai"), "mention_person": case.get("mention_person")}, *case["followups"]]
        sent, overlapped, stops, ids = [], {}, {}, {}
        for index, step in enumerate(steps):
            if index:
                overlapped[str(index)] = any(not run.ended.is_set() for run in seen["admitted"])
            if "stop" in step:
                run = next((r for r in still_running(chat.id) if r.message_id == ids.get(step["stop"])), None)
                uid = setup.people[step["from"]] if step.get("from") else setup.uid
                stops[str(index)] = chat.stop(uid, run) if run else "nothing running"
                continue
            uid, name, text, mentioned = chat.words(index, step)
            before = len(seen["admitted"])
            mid = chat.send(uid, name, text, mentioned)
            if mid is None:
                wait_until(lambda: len(seen["admitted"]) > before or not chat.threads[-1].is_alive(), 60)
                mid = next((r.message_id for r in seen["admitted"][before:]), "")
            ids[index] = str(mid)
            sent.append((index, str(mid), text))
        if not wait_until(chat.finished, SETTLE_SECONDS):
            raise RuntimeError(f"replies were still running after {SETTLE_SECONDS}s")
        done_ids = {}
        for number, events in getattr(chat, "events", {}).items():          # the n-th thread is the n-th message sent
            for event in events:
                if devclient.event_name(event) == "done" and event.get("message_id"):
                    done_ids[str(event["message_id"])] = sent[number][0]
        notes = {request_relation.JOINED_NOTE, request_relation.SAME_NOTE, request_relation.REPLACES_NOTE, request_relation.WAITS_NOTE, STOPPED_REPLY}
        if any("stop" in step for step in steps):      # they pressed stop: the reply saying so is what they got, and the judge reads it
            notes.discard(STOPPED_REPLY)
        messages, replies = stored_replies(sent, chat.rows(), done_ids, notes)
    index_of = {mid: index for index, mid, _ in sent}
    observed = {"messages": messages, "replies": replies, "overlapped": overlapped, "stops": stops,
                "relations": {str(index_of[mid]): values for mid, values in seen["relations"].items() if mid in index_of}}
    return turns_of(case, steps, observed, getattr(chat, "events", {}), sent), observed


def turns_of(case, steps, observed, events, sent):
    """The turns the judge reads: each message with the replies stored for it (a one-person chat also keeps its stream frames)."""
    turns, number = [], {index: n for n, (index, _, _) in enumerate(sent)}
    for index, step in enumerate(steps):
        who = step.get("from") or "the asker"
        if "stop" in step:
            turns.append({"message": f"[{who} presses Stop on the reply to message {step['stop']}]", "events": [], "owed_no_reply": True})
            continue
        said = " ".join(r["text"] for r in observed["replies"] if r["to"] == index)
        frames = [e for e in events.get(number.get(index), []) if devclient.event_name(e) != "done"]
        label = f"[{who}, sent while a reply was still being written] " if index else ""
        relation = observed.get("relations", {}).get(str(index)) or []
        turns.append({"message": f"{label}{step['message']}", "events": [*frames, {"type": "done", "content": said}],
                      # another reply answers it, or the case says nobody does (people talking among themselves)
                      "owed_no_reply": not said and (bool({"joins", "same"} & set(relation)) or (case.get("expect_overlap") or {}).get("replies_to", {}).get(str(index)) == 0)})
    return turns
