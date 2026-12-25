"""Quest plugged into the hub's short turns (``ShortTurn``): a message that asks for nothing, one answered by reading, and one whose work lives elsewhere.

The flow is the hub's: what is judged and started, the read catalogue, which turn is taken, running the reads, the writing and the fall back to the full flow. This file
supplies what is Quest's: the reads that exist, who may make them, the data the turn holds, the voice and, through ``EnvironmentPathMixin``, the hand-over.
"""
from __future__ import annotations

import contextvars
import re
from datetime import date
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Mapping, Optional

from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import EVENT_READ, OwnRead, ProgressEvent, ShortReply, ShortTurn, Turn
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import affinity_meta
from quest_ai_runner.intelligence.mind.context_intake import shared_thread
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_events import _grounding_block
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import read_op_timeout_seconds
from quest_ai_runner.intelligence.mind.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import TurnCardCache
from quest_ai_runner.intelligence.mind.response_writer.structure_reply import open_offer_for
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import REPLY_VOICE_SYSTEM
from quest_ai_runner.world.tools import tool_guards
from quest_ai_runner.world.tools.tools import ToolContext

#: Characters of one quest's records appended to a status read: where bans, injuries, spending and what was done are written.
RECORDS_CHARS = 3000
OPEN_GOALS_READ = "open_goals"
QUEST_STATUS_READ = "quest_status"
QUEST_RECORDS_READ = "quest_records"
STATUS_LINE = (f"{QUEST_STATUS_READ}(quest_id): where one quest stands: its counts of open, done and overdue goals, what is active, what comes next and its newest notes. "
               "Read it whenever asked how a quest is going or what to do next on it, even when its facts are already held")
GOALS_LINE = (f"{OPEN_GOALS_READ}(): the open goals of every quest they can reach, soonest due first, with due days, owners, how many are overdue and each quest's "
              "newest notes (where bans, moved dates, rules and money are recorded). Read this one, not one list per quest, for what is due, behind or at risk across their quests, "
              "what to do first, and with any plan of their days or weeks")
RECORDS_LINE = (f"{QUEST_RECORDS_READ}(quest_id): the entries and totals of one quest's logs and trackers (spending, sessions, runs, journals). Read it to add up, count "
                "or list what was logged, and for a time, a best or a result of theirs: leave quest_id out when the message names no quest, and the logs of every quest are read")
#: How the thread is read: a pasted email was taken to be by the teammate who posted it, and the team was told to answer the teammate.
THREAD_READS_AS = ("(The team's thread, oldest first. The name before a colon is the teammate who posted that message. A text they paste is by whoever it says it is from, "
                   "outside the team: a reply to it goes to them.)")
CONNECT_HINT = "To have such work done on the computer itself, that computer has to be connected (by running Quest AI Runner on it)."


WEB_ADDRESS = re.compile(r"https?://[^\s)\]>\"']+")
WEB_HELD_CHARS = 20000


def web_addresses(entry: Mapping[str, Any]) -> List[str]:
    """The pages a web read found or opened; [] for a read of the person's own records."""
    if not entry.get("from_web"):
        return []
    hits = [str(hit.get("url")) for hit in entry.get("hits") or () if isinstance(hit, Mapping) and hit.get("url")]
    return hits or WEB_ADDRESS.findall(f"{entry.get('locator') or ''} {str(entry.get('text') or '')[:WEB_HELD_CHARS]}")


class QuestTurnSystem:
    """What Quest plugs into the hub's short turns (``TurnSystem``) for one turn."""

    def __init__(self, orchestrator: Any, rs: SimpleNamespace):
        self.orchestrator, self.rs = orchestrator, rs
        self.short: Optional[ShortTurn] = None

    def start_ahead(self, call: Callable[[], Any]) -> Any:
        return self.orchestrator.start_ahead(call)

    def collect(self, future: Any) -> Any:
        return self.orchestrator.collect_started(future)

    def status(self, text: str) -> None:
        self.rs.emit.status(text)

    def chooser(self) -> Any:
        model = self.orchestrator.registry.resolve_tier("fast")
        return self.orchestrator.get_provider_for_model(model), model

    def writer(self) -> Any:
        self.rs.model = self.orchestrator._answer_model(None, hint=self.rs.model_hint)
        return self.orchestrator.get_provider_for_model(self.rs.model), self.rs.model

    def voice(self) -> str:
        return "\n\n".join(p for p in (self.rs.rep_preamble or "", REPLY_VOICE_SYSTEM) if p)

    def held_facts(self) -> List[str]:
        rs, tools = self.rs, self.orchestrator.tools
        facts = [f"The open quest's id: {rs.quest_id}"] if rs.quest_id else []
        if self.orchestrator.reachable_for_goals():
            facts.append("Not held here: any quest's goals, their counts or due days, or what their logs record.")
        if tools is not None and tools.get("read_account_settings") is not None:
            facts.append("Not held here: their saved account settings (their own time zone among them).")
        if not rs.attachments:
            facts.append("No file or picture came with this message.")
        if (getattr(rs, "context_meta", None) or {}).get("thread"):
            facts.append("Not held here, and no read below gets it: what the assistant itself is working on in this thread. A message that asks that is not answered by reading alone.")
        return facts

    def own_reads(self) -> List[OwnRead]:
        """Listed first: each is one read that answers what several lists would."""
        rs, orchestrator = self.rs, self.orchestrator
        reads: List[OwnRead] = []
        if orchestrator.reachable_for_goals():
            def open_goals(args: Dict[str, Any]) -> Dict[str, Any]:
                rs.asks = self.short.turn.asks if self.short is not None else ""
                return orchestrator.read_open_goals(rs)

            reads.append(OwnRead(QUEST_STATUS_READ, STATUS_LINE, lambda args: orchestrator.read_quest_status(rs, args)))
            reads.append(OwnRead(OPEN_GOALS_READ, GOALS_LINE, open_goals))
        meta = getattr(rs, "context_meta", None) or {}
        if callable(meta.get("record_reader")) and not shared_thread.is_shared_thread(meta):
            reads.append(OwnRead(QUEST_RECORDS_READ, RECORDS_LINE, lambda args: orchestrator.read_quest_records(rs, args)))
        return reads

    def adapters(self) -> List[Any]:
        retrieval = self.orchestrator.retrieval
        return [] if retrieval is None else list(getattr(retrieval, "adapters", None) or [retrieval])

    def record_operations(self) -> List[str]:
        offered = [getattr(adapter, "read_operations_text", None) for adapter in self.adapters()]
        return [text for text in (str(offer() or "").strip() for offer in offered if offer is not None) if text]

    def run_record_operation(self, name: str, args: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self.orchestrator.retrieval_reads(name):
            return None
        return self.orchestrator.read_by_spec({"query": {"operation": name, "args": args}}, f"operation({name})")

    def search(self) -> Optional[Callable[[str], Dict[str, Any]]]:
        if self.orchestrator.retrieval is None:
            return None
        return lambda text: self.orchestrator.read_by_spec({"query": {"text": text}}, f"search({text})")

    def web(self) -> Optional[Callable[[Dict[str, Any]], Dict[str, Any]]]:
        if self.orchestrator.web is None:
            return None
        return lambda spec: self.orchestrator.read_web(self.rs, spec)

    def tools(self) -> List[Any]:
        """Web and research tools are left out: a turn that needs the web reads it through ``web``."""
        if self.orchestrator.tools is None:
            return []
        from quest_ai_runner.intelligence.mind.response_writer import work_trace
        left_out = {"find_quest"} if callable((getattr(self.rs, "context_meta", None) or {}).get("record_reader")) and self.orchestrator.few_quests() else set()
        return [spec for spec in self.orchestrator.tools.offered() if spec.name not in tool_guards.RESEARCH_TOOLS and spec.name != work_trace.SCHOLARLY_TOOL and spec.name not in left_out]

    def run_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        return self.orchestrator.read_by_tool(self.rs, name, args)

    def read_timeout(self) -> float:
        return read_op_timeout_seconds()

    def guidance(self) -> str:
        return self.orchestrator.guidance_text(self.rs)

    def shared_cards(self) -> Any:
        return self.orchestrator.shared_cards(self.rs)

    def shared_rule(self) -> str:
        return shared_thread.SHARED_THREAD_RULE

    def changes_offered(self) -> str:
        return str((self.rs._ctx_meta or {}).get("changes_offered") or "").strip()

    def material(self, view: str, gathered: List[Dict[str, Any]]) -> str:
        return _grounding_block(view, gathered, False)

    def waiting(self) -> Mapping[str, Any]:
        rs = self.rs
        meta = getattr(rs, "_ctx_meta", None) or {}
        return {"attachments": rs.attachments, "held_brainstorm": rs.brainstorm_active, "plan_set": rs._forced_plan is not None,
                "matched_operation": (getattr(rs, "practiced_direct_outcome", None) or {}).get("candidate"),
                "operation_unsure": (getattr(rs, "practiced_direct_outcome", None) or {}).get("unsure"), "awaiting_value": meta.get("pending_practiced"),
                "open_confirm": meta.get("pending_confirm"), "caller_read": meta.get("pre_reads"),
                "open_offer": open_offer_for(meta, getattr(self.orchestrator.cfg, "structure_records", None), True)}

    def reach(self) -> Optional[Mapping[str, Any]]:
        return self.orchestrator.reach_verdict(self.rs.user_message)

    def connect_hint(self) -> str:
        return CONNECT_HINT

    def can_hand_over(self) -> bool:
        return self.orchestrator.deferred_runner() is not None

    def goal_to_hand_over(self) -> Optional[str]:
        return self.orchestrator.goal_to_hand_over(self.rs)

    def hand_over(self, goal: str, brief: str) -> Any:
        return self.orchestrator.hand_over(self.rs, goal, brief)

    def say_queued(self, receipt: str) -> Any:
        return self.orchestrator.say_queued(self.rs, receipt)


class ShortPathsMixin:
    """The short turns: started at the turn's start, taken before understanding and planning."""

    # --- started beside the other opening judgments --------------------------

    @staticmethod
    def own_words(rs: SimpleNamespace) -> Any:
        """``(the person's own newest message, what came before it)``. In a team thread the message arrives wrapped in the thread (``context_meta["latest_message"]`` holds the
        person's words): the judgments read those words, with the wrapping as what came before."""
        message, before = str(rs.user_message or ""), str(getattr(rs, "transcript", "") or "").strip()
        own = str((getattr(rs, "context_meta", None) or {}).get("latest_message") or "").strip()
        if not own or own == message.strip():
            return message, before
        thread = str(rs.context_meta.get("thread") or "").strip()      # the thread alone: the instructions around it name tools these turns do not have
        if thread:
            return own, "\n\n".join(p for p in (before, THREAD_READS_AS, thread) if p)
        return own, "\n\n".join(p for p in (before, message.replace(own, "").strip()) if p)

    def path_call(self, rs: SimpleNamespace) -> Optional[Callable[[], Any]]:
        """The one-call path judgment for this turn, when the selected Route a Request arm decides the path in one call (``DECIDES_PATH``)."""
        try:
            from quest_ai_runner.self.assembler.resolve import resolve
            from quest_ai_runner.intelligence.mind.request_router.examples_path import ModelPlumbing
            arm = resolve("route-a-request")
            if not getattr(getattr(arm, "func", arm), "DECIDES_PATH", False):      # a variant comes back as a partial over the class
                return None
            message, before = self.own_words(rs)
            context = {"before": before[-250:]}
            if rs.quest_id:
                context["facts"] = ("one of their quests is open on their screen, so which quest a message is about is never what is missing; "
                                    "what they want done with it, or what they mean, still can be")
            router = arm(ModelPlumbing(self)) if getattr(arm, "PAID", False) else arm()
        except Exception:  # noqa: BLE001 -- routing only informs; the planner decides when it cannot
            log.warning("route by path skipped", exc_info=True)
            return None
        return lambda: router.route(message, context)

    def turn_values(self, rs: SimpleNamespace) -> Dict[str, Any]:
        """What the hub's ``Turn`` holds of this turn now."""
        own, before = self.own_words(rs)
        threaded = bool((getattr(rs, "context_meta", None) or {}).get("thread"))
        return {"message": own if threaded else rs.user_message, "own": own, "before": before, "conversation": before if threaded else str(getattr(rs, "transcript", "") or ""),
                "context_view": str(rs.context_view or ""), "today": str(getattr(rs, "now", None) or date.today().isoformat())}

    def start_path_judgments(self, rs: SimpleNamespace) -> None:
        """Start the path call and, for a turn a short path may take, the read choice beside it."""
        rs.short_turn = rs.path_ahead = None
        rs.chosen_path = ""
        call = self.path_call(rs)
        if call is None:
            return
        system = QuestTurnSystem(self, rs)
        short = ShortTurn(system, Turn(**self.turn_values(rs)), enabled=self.cfg.short_reply_paths)
        system.short = short
        short.start(lambda own, context: call(), read=not (rs.brainstorm_active or (rs.context_meta or {}).get("pre_reads")))
        rs.short_turn, rs.path_ahead = short, short.path_ahead

    def collect_started(self, future: Any) -> Any:
        """The result of a call started for this turn, its tokens counted on the turn now that it is used."""
        result = future.result()
        self.bill_ahead(future)
        return result

    # --- what Quest reads -------------------------------------------------------

    def reachable_for_goals(self) -> bool:
        return self.tools is not None and all(self.tools.get(name) is not None for name in ("find_quest", "list_quest_goals"))

    def read_by_spec(self, spec: Dict[str, Any], locator: str) -> Dict[str, Any]:
        found = self._exec_one_read(spec)
        if found is None:
            return {"kind": "error", "locator": locator, "error": "nothing could be read"}
        entry = found.to_dict()
        entry.setdefault("locator", locator)
        return entry

    def read_web(self, rs: SimpleNamespace, spec: Dict[str, Any]) -> Dict[str, Any]:
        """The web read a planner step would make, shown in the turn's trace."""
        cards = TurnCardCache(self.context_assembler, rs._ctx_meta)
        cards.trace = rs.trace
        rs.web_read_ran = True
        address = str(spec.get("web_page") or spec.get("web"))
        found = self._exec_one_read(spec, card_context=cards)
        entry = found.to_dict() if found is not None else {"kind": "error", "error": "nothing could be read"}
        entry.setdefault("locator", address)
        entry["from_web"] = True
        return entry

    def read_by_tool(self, rs: SimpleNamespace, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        meta = dict(rs._ctx_meta)
        ctx = ToolContext(quest_id=rs.quest_id, user_id=meta.get("user_id"), task_id=meta.get("task_id"), meta=meta)
        evidence = "\n".join((rs.user_message, rs.transcript or "", rs.context_view or ""))
        checked = tool_guards.check_quest_ids(self.tools.get(name), args, evidence, ctx.quest_id, not_quest_ids=self.tools.names())
        if checked.refusal:
            return {"kind": "error", "locator": f"read:{name}", "error": checked.refusal}
        result = self.tools.invoke(name, checked.args, ctx)
        return {"kind": "query", "locator": f"read:{name}", "text": result.text} if result.ok else {"kind": "error", "locator": f"read:{name}", "error": result.text}

    def read_open_goals(self, rs: SimpleNamespace) -> Dict[str, Any]:
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
        quests = status_snapshot.reachable_quests(self.tools)
        if not quests:
            listed = self.tools.invoke("find_quest", {"name": ""}, ToolContext())
            if not listed.ok or listed.data:      # an empty list from a lookup that failed is not a person with no quest
                return {"kind": "error", "locator": OPEN_GOALS_READ, "error": "their quests could not be listed"}
            return {"kind": "query", "locator": OPEN_GOALS_READ, "text": "They have no quest yet, so there are no goals either. The first step is a first quest: they say here "
                                                                         "what they want to reach, and it is set up from that."}
        found = status_snapshot.portfolio(self.tools, quests, next_step=True, ask_one=getattr(rs, "asks", "") == "next")
        return self.with_records(rs, found, quests[:status_snapshot.PORTFOLIO_QUESTS]) if found else {"kind": "query", "locator": OPEN_GOALS_READ,
                                                                                                    "text": "No open goal was found on their quests."}

    def with_records(self, rs: SimpleNamespace, entry: Dict[str, Any], quests: List[Dict[str, str]]) -> Dict[str, Any]:
        """``entry`` with what each quest's logs and trackers hold, where the consumer offers that reader (``context_meta["record_reader"]``, quest id to text). Not in a
        shared thread: records are the asker's own."""
        reader = (rs._ctx_meta or {}).get("record_reader")
        if not callable(reader) or shared_thread.is_shared_thread(rs._ctx_meta) or not quests:
            return entry

        def read(quest: Dict[str, str]) -> str:
            text = str(reader(str(quest.get("quest_id"))) or "").strip()
            return f"Quest: {quest.get('title')}\n{text[:RECORDS_CHARS]}" if text else ""

        with ThreadPoolExecutor(max_workers=len(quests)) as pool:
            found = [future.result() for future in [pool.submit(contextvars.copy_context().run, read, quest) for quest in quests]]
        held = "\n\n".join(f for f in found if f)
        return dict(entry, text=f"{entry.get('text')}\n\nWHAT THEIR LOGS AND TRACKERS HOLD (newest first; a limit written here, such as an injury, a ban or a budget, binds any plan or advice):\n\n{held}",
                    records_added=True) if held else entry

    def read_quest_status(self, rs: SimpleNamespace, args: Dict[str, Any]) -> Dict[str, Any]:
        """The dated snapshot a status reply is written from. Its counts sentence (``lead``) is written by code and opens the reply."""
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
        quest_id = str(args.get("quest_id") or rs.quest_id or "")
        row = next((q for q in status_snapshot.reachable_quests(self.tools) if str(q.get("quest_id")) == quest_id), None)
        found = row and status_snapshot.build(self.tools, quest_id, question=rs.user_message, quest_title=str(row.get("title") or ""), quest_name=str(row.get("name") or ""),
                                              quest_outcome="", started=str(row.get("started") or ""))
        return self.with_records(rs, found, [row]) if found else {"kind": "error", "locator": QUEST_STATUS_READ, "error": "no status could be read for that quest"}

    def read_quest_records(self, rs: SimpleNamespace, args: Dict[str, Any]) -> Dict[str, Any]:
        """What one quest's logs and trackers hold, from the consumer's reader (``context_meta["record_reader"]``)."""
        quest_id = str(args.get("quest_id") or rs.quest_id or "")
        if not quest_id:
            return self.read_all_records(rs)
        locator = f"{QUEST_RECORDS_READ}({quest_id})"
        if not self.may_read_records(rs, quest_id):
            return {"kind": "error", "locator": locator, "error": "that is not a quest they can reach, so nothing of it was read"}
        found = (rs.context_meta or {}).get("record_reader")(quest_id)
        if found is None:
            return {"kind": "error", "locator": locator, "error": "the logs of that quest could not be read"}
        return {"kind": "query", "locator": locator, "text": str(found).strip() or "Nothing is logged on this quest."}

    def read_all_records(self, rs: SimpleNamespace) -> Dict[str, Any]:
        """What the logs of every quest they can reach hold: a time or a total asked for with no quest named is in one of them."""
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
        quests = status_snapshot.reachable_quests(self.tools)[:status_snapshot.PORTFOLIO_QUESTS]
        found = self.with_records(rs, {"kind": "query", "locator": f"{QUEST_RECORDS_READ}()", "text": "Quests read: " + "; ".join(str(q.get("title")) for q in quests)}, quests)
        return found if found.get("records_added") else {"kind": "error", "locator": f"{QUEST_RECORDS_READ}()", "error": "no log of their quests could be read"}

    def few_quests(self) -> bool:
        """They have so few quests that every one is listed for the turn already: finding one by its name would tell nothing more."""
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
        return 0 < len(status_snapshot.reachable_quests(self.tools)) <= status_snapshot.PORTFOLIO_QUESTS

    def may_read_records(self, rs: SimpleNamespace, quest_id: str) -> bool:
        """Whether the asker can reach ``quest_id``, which the model chose: a quest the consumer put in this turn's scope, or one ``find_quest`` returns for that id. No
        way to check means no."""
        from quest_ai_runner.world.tools.tools import ToolContext
        if not quest_id:
            return False
        if quest_id in {str(q) for q in (rs.quest_id, *((rs.context_meta or {}).get("quest_ids") or ())) if q}:
            return True
        finder = self.tools.get("find_quest") if self.tools is not None else None
        if finder is None:
            return False
        try:
            # The handler, not ``invoke``: ``quest_id`` is no argument a model is offered, and the registry drops those from a read.
            result = finder.handler({"name": "", "quest_id": quest_id}, ToolContext())
        except Exception as error:  # noqa: BLE001 -- a check that fails lets nothing through
            log.info("quest not checked: %s: %s", type(error).__name__, error)
            return False
        return bool(result.ok) and any(str(row.get("quest_id") or row.get("id")) == quest_id for row in result.data or () if isinstance(row, Mapping))

    # --- the turn -------------------------------------------------------------

    def shared_cards(self, rs: SimpleNamespace) -> Any:
        """The cards a normal shared-thread reply is assembled from, as ``(view without the asker's private cards, the private cards)``. A failure is raised: without it the
        private records could not be told apart, so the full flow takes the turn."""
        if self.context_assembler is None:
            return "", []
        meta = affinity_meta(rs._ctx_meta) if rs._ctx_meta else rs._ctx_meta
        assembled = TurnCardCache(self.context_assembler, rs._ctx_meta).assemble_cheap_first(self.context_assembler, rs.user_message, meta)
        private = shared_thread.private_cards(getattr(assembled, "card_metadata", None) or [], rs._ctx_meta)
        return shared_thread.strip_private_sections(getattr(assembled, "context_view", "") or "", private), private

    def guidance_text(self, rs: SimpleNamespace) -> str:
        """The guidance cards a normal reply gets for this message."""
        if self.guidance is None:
            return ""
        meta = getattr(rs, "_ctx_meta", None) or getattr(rs, "context_meta", None) or {}
        cards = self.guidance.select(rs.user_message, team_id=meta.get("team_id"), org_id=meta.get("org_id"), limit=self.cfg.guidance_topk) or []
        return "\n\n".join(["--- APPLICABLE GUIDANCE ---"] + [f"[{c.id}] {c.title}\n(applies when: {c.relevance})\n{c.body}" for c in cards]) if cards else ""

    def _run_short_path(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """The reply of a turn that needs no plan, or None for the full flow (which keeps whatever was read)."""
        short = getattr(rs, "short_turn", None)
        if short is None or not rs.chosen_path:
            return None
        for name, value in self.turn_values(rs).items():      # what the turn holds by now
            setattr(short.turn, name, value)
        short.turn.gathered, short.turn.shared = rs.gathered, shared_thread.is_shared_thread(rs._ctx_meta)
        held = len(rs.gathered)
        reply = short.take()
        self.show_reads(rs, rs.gathered[held:])
        if short.turn.private is not None:
            rs.private_cards = short.turn.private      # the reply's sentences are also held to these when the turn finishes
        return self.finish_short_turn(rs, reply) if reply is not None else None

    @staticmethod
    def show_reads(rs: SimpleNamespace, made: List[Dict[str, Any]]) -> None:
        """The reads this turn made, shown on its progress stream like those of a planned step."""
        if made:
            named = [str(entry.get("locator") or entry.get("kind") or "read") for entry in made]
            pages = [url for entry in made for url in web_addresses(entry)]
            rs.emit.emit(ProgressEvent(type=EVENT_READ, step=0, data={"reads": len(made), "sources": list(dict.fromkeys(pages))[:8], "locators": named[:12]}))

    def finish_short_turn(self, rs: SimpleNamespace, reply: ShortReply) -> OrchestratorResult:
        rs.text, rs.model = reply.text, reply.model
        rs.card_context = TurnCardCache(self.context_assembler, rs._ctx_meta)
        rs.retrieval_constraints = None
        self._run_define_finish(rs)
        rs.plan = PlanDecision(action="answer", user_intent=reply.intent, needs_records=False, rationale=reply.rationale)
        rs.final = "answer"
        if reply.from_reads:
            rs.written_from_reads = True
        if rs.trace is not None:
            rs.trace.answered()
        return rs.finish(OrchestratorResult(kind="answer", text=reply.text, rationale=reply.rationale, model=reply.model, exit_reason=reply.exit_reason,
                                            decision_id=reply.decision_id))
