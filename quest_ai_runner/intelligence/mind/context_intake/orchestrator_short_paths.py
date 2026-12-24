"""The two short turns (the hub's ``short_reply``): a message that asks for nothing, and one answered by reading the person's own data.

A mixin of ``Orchestrator`` (see ``orchestrator.py``). The path call and the read choice start together at the turn's start; this file plugs in what is Quest's: the reads that
exist, who may make them, the context the turn holds and the voice. The judgments and the writing are the hub's. Anything this cannot serve returns None and the full flow runs.
"""
from __future__ import annotations

import contextvars
import time
from concurrent.futures import TimeoutError as FuturesTimeoutError
from datetime import date
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Mapping, Optional

from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import ACCOUNT_READ, ASK_FIRST, DECLINE, STEP_SELECT, acknowledge, answer_from_material, answer_with_reasoning, choose_reads, short_path_of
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

#: Characters of one read shown to the writer; five reads at most are made. A web page is read further: a pasted link is read as a whole.
READ_CHARS = 8000
PAGE_CHARS = 30000
#: Characters of one quest's records appended to a status read: where bans, injuries, spending and what was done are written.
RECORDS_CHARS = 3000
WEB_SEARCH_READ = "web"
WEB_PAGE_READ = "web_page"
TOOL_SUMMARY_CHARS = 200
SEARCH_READ = "search"
VOICE_SEARCH = "brand voice notes, writing preferences, words to avoid and sign-off for messages"
OPEN_GOALS_READ = "open_goals"
QUEST_STATUS_READ = "quest_status"
QUEST_RECORDS_READ = "quest_records"
CHOICE_SYSTEM = "Answer exactly what is asked and nothing else. Never use em dashes."


def web_status(reads: List[Dict[str, Any]]) -> str:
    """The status line of a turn that reads the web, in the words the full flow uses for the same reads; "" when it reads none."""
    names = {read["name"].split("(")[0].strip() for read in reads}
    return "Searching the web…" if WEB_SEARCH_READ in names else "Reading a web page…" if WEB_PAGE_READ in names else ""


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
            router = arm(ModelPlumbing(self)) if getattr(arm, "PAID", False) else arm()
        except Exception:  # noqa: BLE001 -- routing only informs; the planner decides when it cannot
            log.warning("route by path skipped", exc_info=True)
            return None
        return lambda: router.route(message, context)

    def start_path_judgments(self, rs: SimpleNamespace) -> None:
        """Start the path call and, for a turn a short path may take, the read choice beside it."""
        rs.path_ahead = rs.reads_ahead = rs.guidance_ahead = None
        rs.chosen_path = ""
        call = self.path_call(rs)
        if call is None:
            return
        rs.path_ahead = self.start_ahead(call)
        if not self.cfg.short_reply_paths or rs.brainstorm_active or (rs.context_meta or {}).get("pre_reads"):
            return
        catalogue, rs.read_runners = self.read_catalogue(rs)
        (message, conversation), context = self.own_words(rs), self.held_context(rs)
        model = self.registry.resolve_tier("fast")
        provider = self.get_provider_for_model(model)

        def choose(wanted: str = "") -> Any:
            return choose_reads(ask, f"{message}\n\nWhat was read so far did not hold this, which the answer needs: {wanted}" if wanted else message, catalogue, context=context,
                                conversation=conversation)

        def ask(prompt: str) -> str:
            return str(answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, step=STEP_SELECT, system=CHOICE_SYSTEM) or "")

        rs.guidance_ahead = self.start_ahead(lambda: self.guidance_text(rs))       # a search of its own: it runs beside the judgments, so the writer never waits for it alone
        rs.reads_ahead = self.start_ahead(choose)
        rs.choose_reads_again = choose

    def reads_for_missing(self, rs: SimpleNamespace, missing: str, made: List[Dict[str, Any]]) -> Optional[List[Dict[str, Any]]]:
        """The reads that could hold what the writer said is missing, once a turn and never one already made. [] says that nothing more can be read, so the writer answers
        from what there is; None leaves the turn to the full flow (a change the person asked for is no read)."""
        choose = getattr(rs, "choose_reads_again", None)
        if choose is None or not missing:
            return None
        chosen = choose(missing)
        return [read for read in chosen.reads if read not in made] if chosen is not None and chosen.only_reads else None

    def collect_started(self, future: Any) -> Any:
        """The result of a call started for this turn, its tokens counted on the turn now that it is used."""
        result = future.result()
        self.bill_ahead(future)
        return result

    def held_context(self, rs: SimpleNamespace) -> str:
        day = str(getattr(rs, "now", None) or date.today().isoformat())
        quest = f"\nThe open quest's id: {rs.quest_id}" if rs.quest_id else ""
        unheld = "\nNot held here: any quest's goals, their counts or due days, or what their logs record." if self.reachable_for_goals() else ""
        if self.tools is not None and self.tools.get("read_account_settings") is not None:
            unheld += "\nNot held here: their saved account settings (their own time zone among them)."
        return f"Today: {day}{quest}{unheld}\n{str(rs.context_view or '').split('## Discovery')[0].strip()}"

    # --- the reads that exist -------------------------------------------------

    def read_catalogue(self, rs: SimpleNamespace) -> Any:
        """``(text, runners)``: one line per read this turn may make, and the function that makes each. Read operations of the retrieval adapters, tools that change nothing
        and the text search; web and research tools are left out (a turn that needs the web takes the full flow)."""
        lines: List[str] = []
        runners: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        if self.reachable_for_goals():      # listed first: each is one read that answers what several lists would
            lines.append(f"- {QUEST_STATUS_READ}(quest_id): where one quest stands: its counts of open, done and overdue goals, what is active, what comes next and its newest notes. "
                         "Read it whenever asked how a quest is going or what to do next on it, even when its facts are already held")
            runners[QUEST_STATUS_READ] = lambda args: self.read_quest_status(rs, args)
            lines.append(f"- {OPEN_GOALS_READ}(): the open goals of every quest they can reach, soonest due first, with due days, owners, how many are overdue and each quest's "
                         "newest notes (where bans, moved dates, rules and money are recorded). Read this one, not one list per quest, for what is due, behind or at risk across their quests, "
                         "what to do first, and with any plan of their days or weeks")
            runners[OPEN_GOALS_READ] = lambda args: self.read_open_goals(rs)
        meta = getattr(rs, "context_meta", None) or {}
        if callable(meta.get("record_reader")) and not shared_thread.is_shared_thread(meta):
            lines.append(f"- {QUEST_RECORDS_READ}(quest_id): the entries and totals of one quest's logs and trackers (spending, sessions, runs, journals). Read it to add up, count "
                         "or list what was logged")
            runners[QUEST_RECORDS_READ] = lambda args: self.read_quest_records(rs, args)
        if self.retrieval is not None:
            lines.append(f"- {SEARCH_READ}(text): search the person's own notes and documents by meaning")
            runners[SEARCH_READ] = lambda args: self.read_by_spec({"query": {"text": str(args.get("text") or rs.user_message)}}, f"search({args.get('text')})")
            for adapter in getattr(self.retrieval, "adapters", None) or [self.retrieval]:
                offered = getattr(adapter, "read_operations_text", None)
                text = str(offered() or "").strip() if offered is not None else ""
                if not text:
                    continue
                lines.append(f"- Operations on their records, each called by its own name: {text}")
        if self.web is not None:
            lines.append(f"- {WEB_SEARCH_READ}(text, fresh): search the public web; fresh true for a figure that changes (a price, a rate, a date of a coming event)")
            runners[WEB_SEARCH_READ] = lambda args: self.read_web(rs, {"web": str(args.get("text") or self.own_words(rs)[0]), "fresh": bool(args.get("fresh"))})
            lines.append(f"- {WEB_PAGE_READ}(url, focus, full): open one web page; full true for a link the person sent, otherwise focus says what to find on it")
            runners[WEB_PAGE_READ] = lambda args: self.read_web(rs, {"web_page": str(args.get("url") or ""), "focus": args.get("focus"), "full": bool(args.get("full"))})
        tools = self.tools
        if tools is not None:
            from quest_ai_runner.intelligence.mind.response_writer import work_trace
            for spec in sorted(tools.offered(), key=lambda s: s.name):
                if spec.mutates or spec.flow_owned or spec.name in tool_guards.RESEARCH_TOOLS or spec.name == work_trace.SCHOLARLY_TOOL:
                    continue
                summary = " ".join(spec.full_description("").strip().split("\n\n")[0].split())[:TOOL_SUMMARY_CHARS]
                lines.append(f"- {spec.name}({', '.join(spec.public_parameters().get('properties') or {})}): {summary}")
                runners[spec.name] = lambda args, name=spec.name: self.read_by_tool(rs, name, args)
        return "\n".join(lines), runners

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
        locator = f"{QUEST_RECORDS_READ}({quest_id})"
        if not self.may_read_records(rs, quest_id):
            return {"kind": "error", "locator": locator, "error": "that is not a quest they can reach, so nothing of it was read"}
        found = (rs.context_meta or {}).get("record_reader")(quest_id)
        if found is None:
            return {"kind": "error", "locator": locator, "error": "the logs of that quest could not be read"}
        return {"kind": "query", "locator": locator, "text": str(found).strip() or "Nothing is logged on this quest."}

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

    def make_read(self, read: Dict[str, Any], runners: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
        """One chosen read. A name that is not a read of this turn is dropped, never guessed at."""
        name, args = read["name"].split("(")[0].strip(), read["args"]
        if name in runners:
            return runners[name](args)
        if self.retrieval_reads(name):
            return self.read_by_spec({"query": {"operation": name, "args": args}}, f"operation({name})")
        log.info("short path: %s is not a read of this turn", name)
        return None

    def make_reads(self, reads: List[Dict[str, Any]], runners: Dict[str, Any], others: List[Callable[[], Any]]) -> Any:
        """The chosen reads (and ``others``) at the same time; ``(gathered, others' results)``."""
        calls = [lambda read=read: self.make_read(read, runners) for read in reads] + list(others)
        if not calls:
            return [], []
        timeout = read_op_timeout_seconds()
        pool = ThreadPoolExecutor(max_workers=len(calls))
        try:
            # Each read runs in a copy of this thread's context: who may read the reply travels with it.
            futures = [pool.submit(contextvars.copy_context().run, call) for call in calls]
            results: List[Any] = []
            for future in futures:
                try:
                    results.append(future.result(timeout=timeout))
                except FuturesTimeoutError:
                    results.append({"kind": "error", "error": f"a read timed out after {timeout:.0f}s"})
                except Exception as error:  # noqa: BLE001 -- a read that fails is reported as unread
                    log.warning("short path read failed", exc_info=True)
                    results.append({"kind": "error", "error": type(error).__name__})
        finally:
            pool.shutdown(wait=False)
        gathered = []
        for entry in results[:len(reads)]:
            if entry:
                # A status read with records is bounded by its parts (the snapshot's own limits and ``RECORDS_CHARS`` a quest).
                limit = PAGE_CHARS if str(entry.get("locator") or "").startswith("http") or entry.get("records_added") else READ_CHARS
                if len(str(entry.get("text") or "")) > limit:
                    entry = dict(entry, text=str(entry["text"])[:limit] + "\n(cut: more was read than is shown)")
                gathered.append(entry)
        return gathered, results[len(reads):]

    # --- the turn -------------------------------------------------------------

    def short_path_blocked(self, rs: SimpleNamespace, path: str) -> str:
        """What waits on this message, so it is read by the full flow (a practiced operation waiting for a value, an offer or a confirm that is open, an attachment, a held
        brainstorm, material the caller read for it), or "" when nothing does. A matched practiced operation that did not take the turn holds back only
        ``no_action``: for a turn that only reads, the read choice has already said nothing is to be done."""
        meta = rs._ctx_meta or {}
        outcome = getattr(rs, "practiced_direct_outcome", None) or {}
        waiting = (("an attachment", rs.attachments), ("a held brainstorm", rs.brainstorm_active), ("a plan already set", rs._forced_plan is not None),
                   ("a matched practiced operation", path == "no_action" and outcome.get("candidate")), ("a practiced operation waiting for a value", meta.get("pending_practiced")),
                   ("a confirm that is open", meta.get("pending_confirm")), ("material the caller read", meta.get("pre_reads")),
                   ("an open offer", open_offer_for(meta, getattr(self.cfg, "structure_records", None), True)))
        return ", ".join(name for name, value in waiting if value)

    def shared_cards(self, rs: SimpleNamespace) -> Any:
        """The cards a normal shared-thread reply is assembled from, as ``(view without the asker's private cards, the private cards)``. A failure is raised: without it the
        private records could not be told apart, so the full flow takes the turn."""
        if self.context_assembler is None:
            return "", []
        meta = affinity_meta(rs._ctx_meta) if rs._ctx_meta else rs._ctx_meta
        assembled = TurnCardCache(self.context_assembler, rs._ctx_meta).assemble_cheap_first(self.context_assembler, rs.user_message, meta)
        private = shared_thread.private_cards(getattr(assembled, "card_metadata", None) or [], rs._ctx_meta)
        return shared_thread.strip_private_sections(getattr(assembled, "context_view", "") or "", private), private

    def short_path_voice(self, rs: SimpleNamespace) -> str:
        return "\n\n".join(p for p in (rs.rep_preamble or "", REPLY_VOICE_SYSTEM) if p)

    def guidance_for(self, rs: SimpleNamespace) -> str:
        """The guidance searched for ahead of this turn, or searched for now when that was not started or failed."""
        ahead = getattr(rs, "guidance_ahead", None)
        if ahead is not None:
            try:
                return self.collect_started(ahead)
            except Exception:  # noqa: BLE001 -- searched for again below, where a failure is seen
                log.debug("guidance not searched ahead", exc_info=True)
        return self.guidance_text(rs)

    def guidance_text(self, rs: SimpleNamespace) -> str:
        """The guidance cards a normal reply gets for this message."""
        if self.guidance is None:
            return ""
        meta = getattr(rs, "_ctx_meta", None) or getattr(rs, "context_meta", None) or {}
        cards = self.guidance.select(rs.user_message, team_id=meta.get("team_id"), org_id=meta.get("org_id"), limit=self.cfg.guidance_topk) or []
        return "\n\n".join(["--- APPLICABLE GUIDANCE ---"] + [f"[{c.id}] {c.title}\n(applies when: {c.relevance})\n{c.body}" for c in cards]) if cards else ""

    def _run_short_path(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """The reply of a ``no_action`` or ``account_read`` turn, or None for the full flow (which keeps whatever was read)."""
        if getattr(rs, "path_ahead", None) is None or not self.cfg.short_reply_paths or not rs.chosen_path:
            return None
        chosen = None
        if rs.chosen_path != "no_action" and rs.reads_ahead is not None:      # a decline or a question reads what was chosen for it, if anything
            try:
                chosen = self.collect_started(rs.reads_ahead)
            except Exception:  # noqa: BLE001 -- no choice of reads leaves the turn to the full flow
                log.warning("reads not chosen", exc_info=True)
        rs.asks = chosen.asks if chosen is not None else ""
        path = short_path_of(rs.chosen_path, chosen.tells(rs.chosen_path) if chosen is not None else None, len(chosen.reads) if chosen is not None else 0)
        if rs.chosen_path == "web_search" and self.web is None:
            path = ""
        # A link or a stored document can be judged as work on a machine; when the read choice found that reading is all it takes and named the reads, it is a read (the writer's
        # "enough" stays the way out, and a page that will not open is said so).
        if rs.chosen_path == "external_environment" and chosen is not None and chosen.only_reads and chosen.reads:
            path = ACCOUNT_READ
        if not path:
            log.info("short path not taken: path %s, only reads %s", rs.chosen_path, chosen.only_reads if chosen is not None else None)
            return None
        blocked = self.short_path_blocked(rs, path)
        if blocked:
            log.info("short path not taken: %s", blocked)
            return None
        try:
            rs.model = self._answer_model(None, hint=rs.model_hint)
            provider = self.get_provider_for_model(rs.model)
            if path == "no_action":
                rs.emit.status("Answering")
                text = acknowledge(provider, message=rs.user_message, rules=self.short_path_voice(rs), model=rs.model, conversation=rs.transcript)
            else:
                # A decline or a question makes the reads chosen for it (they can show there is nothing to act on yet), but no guidance is searched for it.
                short = path in (DECLINE, ASK_FIRST)
                reads = list(chosen.reads) if chosen is not None else []
                if rs.asks == "text" and SEARCH_READ in rs.read_runners:      # a text in their name follows how they said they write, wherever they said it
                    reads.append({"name": SEARCH_READ, "args": {"text": VOICE_SEARCH}})
                rs.emit.status(web_status(reads) or ("Reading your records…" if reads else "Answering"))
                started = time.monotonic()
                shared = shared_thread.is_shared_thread(rs._ctx_meta)
                gathered, others = self.make_reads(reads, rs.read_runners, [lambda: "" if short else self.guidance_for(rs)] + ([lambda: self.shared_cards(rs)] if shared else []))
                log.info("short path %s: %d read(s) %s and the guidance in %.1fs", path, len(reads), [read["name"] for read in reads], time.monotonic() - started)
                rs.gathered.extend(gathered)
                guidance = others[0] if others and isinstance(others[0], str) else ""
                cards = ""
                if shared:
                    if not isinstance(others[1], tuple):
                        log.info("short path not taken: the shared thread's private cards could not be told apart")
                        return None
                    cards, rs.private_cards = others[1]      # the reply's sentences are also held to these when the turn finishes
                offered = str((rs._ctx_meta or {}).get("changes_offered") or "").strip() if short else ""      # a question or a refusal offers only what can be done here
                view = "\n\n".join(p for p in (guidance, cards, rs.context_view, shared_thread.SHARED_THREAD_RULE if shared else "") if p)
                rs.emit.status("Answering")
                def write(all_read: bool = False) -> Any:
                    return answer_from_material(provider, message=rs.user_message, material=_grounding_block(view, rs.gathered, False),
                                                rules="\n\n".join(p for p in (self.short_path_voice(rs), offered) if p), model=rs.model,
                                                today=str(rs.now or date.today().isoformat()), conversation=rs.transcript, path=path, asks=rs.asks, all_read=all_read)

                answer = write()
                if not answer.enough and not short:
                    more = self.reads_for_missing(rs, answer.missing, made=reads)
                    if more is not None:
                        found, _ = self.make_reads(more, rs.read_runners, [])
                        log.info("short path: read %s for what was missing (%s)", [read["name"] for read in more], answer.missing)
                        gathered += found
                        rs.gathered.extend(found)
                        answer = write(all_read=True)
                if not answer.enough:
                    log.info("short path: the material did not answer (%s); the full flow takes the turn with the reads kept", answer.missing)
                    return None
                leads = [str(entry.get("lead") or "").strip() for entry in gathered]      # the snapshot told the writer these were already said
                text = "\n\n".join(p for p in [*leads, answer.text] if p) if answer.text else ""
        except Exception:  # noqa: BLE001 -- the full flow answers when the short one cannot
            log.warning("short path failed, planning normally", exc_info=True)
            return None
        if not text:
            return None
        log.info("short path: %s reply written", path)
        rs.text = text
        rs.card_context = TurnCardCache(self.context_assembler, rs._ctx_meta)
        rs.retrieval_constraints = None
        self._run_define_finish(rs)
        rs.plan = PlanDecision(action="answer", user_intent="inform" if path == "no_action" else "ask", needs_records=False,
                               rationale="A message that asks for nothing." if path == "no_action" else "Answered by reading what it needs.")
        rs.final = "answer"
        rs.written_from_reads = True
        if rs.trace is not None:
            rs.trace.answered()
        return rs.finish(OrchestratorResult(kind="answer", text=rs.text, rationale=rs.plan.rationale, model=rs.model, exit_reason=path))
