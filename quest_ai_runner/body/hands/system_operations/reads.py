"""The reads the chat makes outside tools: files, cards, the web, the documentation, a quest's logs, where quests stand and what is next.

Role: each calls the handler that already does the read and states what it gave, with whether everybody in the conversation may see it."""
from __future__ import annotations

from concurrent.futures import wait
from dataclasses import replace
from functools import partial
from typing import Any, Mapping, Sequence, Tuple

from hubofhubs.api import Passage, Receipt, ScopedThreadPoolExecutor

from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import logs_elsewhere
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn, offer
from quest_ai_runner.body.hands.system_operations.which_quest import name_of, states_of
from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import quest_scope_key
from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import affinity_meta


INSIGHTS_AT_ONCE = 20


def failed(name: str, why: str) -> Receipt:
    return Receipt(name, "failed", why=why or "the read gave no answer")


def given(name: str, passages: Sequence[Passage], nothing: str) -> Receipt:
    """A read that ran: its passages, or the sentence that says it found nothing, which is this module's own and so may be said to everybody."""
    return Receipt(name, "done", said="" if passages else nothing, passages=tuple(passages), open_to_all=not passages)


def observed(name: str, found: Any, where: str, public: bool = False) -> Receipt:
    """The receipt of one ``Observation``."""
    if found is None:
        return failed(name, "nothing could be read")
    if found.kind == "error":
        return failed(name, str(found.error or ""))
    text = str(found.text or "").strip()
    if text:
        return given(name, [Passage(text, where=where, open_to_all=public)], "")
    passages = [Passage(str(hit.get("text") or hit.get("line") or hit.get("snippet") or ""), where=str(hit.get("rel_path") or hit.get("title") or where),
                        reference=str(hit.get("url") or hit.get("rel_path") or ""), open_to_all=public) for hit in found.hits]
    return given(name, passages, "Nothing was found.")


# ---- files, the web, the documentation -----------------------------------------------------------------------------------------------------------------------------------

def number(value: Any) -> Any:
    return int(value) if str(value or "").isdigit() else None


def read_file(means: Means, call: Call) -> Receipt:
    args = call.inputs
    found = means.retrieval.read_section(str(args["path"]), start_line=number(args.get("start_line")), end_line=number(args.get("end_line")),
                                         heading=args.get("heading") or None)
    return observed("read_file", found, str(args["path"]))


def search_files(means: Means, call: Call) -> Receipt:
    return observed("search_files", means.retrieval.grep(str(call.inputs["pattern"]), scope=call.inputs.get("scope") or None), "files")


def list_sources(means: Means, call: Call) -> Receipt:
    name = str(call.inputs.get("name") or "")
    found = means.retrieval.describe_source(name, path=call.inputs.get("path") or None) if name else means.retrieval.list_sources()
    return observed("list_sources", found, name or "sources")


def read_account_record(means: Means, call: Call) -> Receipt:
    spec = {"operation": str(call.inputs["operation"]), "args": call.inputs.get("args") or {}}
    return observed("read_account_record", means.retrieval.query(spec), str(call.inputs["operation"]))


#: Seconds a person waits for pages: one they asked about, and those a search is read with. A page that takes longer is left out, since a dead one once held a reply up for twenty.
PAGE_SECONDS, BESIDE_SECONDS = 6.0, 2.5
#: How many of the pages a search finds are opened with it, how many of those are given, and the characters of each: enough to rest a sentence on, so that no further step opens them.
PAGES_OPENED, PAGES_GIVEN, PAGE_CHARS = 3, 2, 1800


def pages_within(means: Means, urls: Sequence[str], focus: Any, seconds: float) -> Mapping[str, Any]:
    """What each address gave, read side by side, without those that gave nothing within ``seconds``."""
    if not urls:
        return {}
    pool = ScopedThreadPoolExecutor(max_workers=len(urls))
    jobs = {pool.submit(means.web.fetch, url, focus=focus): url for url in urls}
    pool.shutdown(wait=False)
    done, _ = wait(jobs, timeout=seconds)
    return {jobs[job]: job.result() for job in done if job.exception() is None}


def web_search(means: Means, call: Call) -> Receipt:
    """What a search found, with the text of the first pages beside it: a reply rests on a page and not on a line about it, and a step of its own to open one makes the person wait."""
    query = str(call.inputs["query"])
    results = means.web.search(query)
    found = observed("web_search", results, "the web", public=True)
    if found.state != "done" or not hasattr(means.web, "fetch"):
        return found
    urls = list(dict.fromkeys(str(hit["url"]) for hit in results.hits or () if hit.get("url")))[:PAGES_OPENED]
    read = pages_within(means, urls, query, BESIDE_SECONDS)
    pages = [Passage(str(read[url].text)[:PAGE_CHARS], where=url, reference=url, open_to_all=True) for url in urls if url in read and read[url].kind != "error" and read[url].text]
    return replace(found, passages=(*found.passages, *pages[:PAGES_GIVEN]))


def read_web_page(means: Means, call: Call) -> Receipt:
    url = str(call.inputs["url"])
    read = pages_within(means, [url], call.inputs.get("focus") or None, PAGE_SECONDS)
    return observed("read_web_page", read[url], url, public=True) if url in read else failed("read_web_page", "the page did not answer in time")


def quest_guide(means: Means, call: Call) -> Receipt:
    return observed("quest_guide", means.guide(str(call.inputs["question"])), "Quest's documentation", public=True)


def read_guidance(means: Means, call: Call) -> Receipt:
    wanted = str(call.inputs.get("guidance_id") or "")
    if not wanted:
        cards = means.guidance.list() or []
        return given("read_guidance", [Passage(f"{c.id}: {c.title}. Applies when: {c.relevance}", where="guidance") for c in cards], "There is no guidance.")
    card = means.guidance.read(wanted)
    return failed("read_guidance", "there is no guidance with that id") if card is None else given("read_guidance", [Passage(card.body, where=card.title)], "")


# ---- the person's cards and logs -----------------------------------------------------------------------------------------------------------------------------------------

def card_meta(turn: Turn, call: Call) -> Mapping[str, Any]:
    """What a card search is told. In a chat on a quest, a card of another quest stays out of it: others may read the chat, and a figure of one quest is no answer about another."""
    meta = {**turn.meta, "user_id": call.person, "quest_id": call.subject or None}
    if call.subject and not meta.get("scope_tags"):
        meta["scope_tags"] = [quest_scope_key(call.subject)]
    return affinity_meta(meta)


def card_passages(turn: Turn, assembled: Any) -> Sequence[Passage]:
    """One passage for each card, open to all only where the card says everybody may see it."""
    visible = {str(i) for i in turn.meta.get("visible_card_ids") or ()}
    cards = [c for c in getattr(assembled, "card_metadata", None) or () if c.get("rendered_section")]
    if not cards:
        text = str(getattr(assembled, "context_view", "") or "").strip()
        return [Passage(text, where="your cards")] if text else []
    return [Passage(str(c["rendered_section"]), where=str(c.get("name") or c.get("title") or "a card"), reference=str(c.get("id") or ""),
                    open_to_all=c.get("visible_to_all") is True or str(c.get("id")) in visible) for c in cards]


def search_my_records(means: Means, turn: Turn, call: Call) -> Receipt:
    """Search notes and cards. A source that could not be searched is said, and never read as holding nothing."""
    query, found, broken = str(call.inputs["query"]), [], []
    if means.retrieval is not None:
        notes = observed("search_my_records", means.retrieval.query({"text": query}), "your records")
        found += notes.passages
        broken += [f"the records could not be searched ({notes.why})"] if notes.state == "failed" else []
    if means.assembler is not None:
        try:
            found += card_passages(turn, means.assembler.assemble(query, meta=card_meta(turn, call)))
        except Exception as error:      # noqa: BLE001
            broken.append(f"the cards could not be searched ({type(error).__name__})")
    if broken and not found:
        return failed("search_my_records", "; ".join(broken))
    only_here = means.assembler is not None and bool(call.subject)
    receipt = given("search_my_records", found, "Nothing was found here. Cards of other quests were not searched." if only_here else "Nothing was found.")
    receipt = replace(receipt, said="Cards of other quests were not searched.") if only_here and found else receipt
    return replace(receipt, why="; ".join(broken), total=len(found) + 1) if broken else receipt


def read_card(means: Means, turn: Turn, call: Call) -> Receipt:
    text = means.assembler.render_card(str(call.inputs["card_id"]), meta=card_meta(turn, call))
    return given("read_card", [Passage(str(text), where="a card")], "") if text else failed("read_card", "that card could not be read")


def quest_records(means: Means, call: Call) -> Receipt:
    """What the logs and trackers of one quest hold, or of the first few when none is named or open. They are the asker's own."""
    quests = call.quests()
    ids = [call.quest_id] if call.quest_id else [q.quest_id for q in (quests or ())[:status_snapshot.PORTFOLIO_QUESTS]]
    if not ids:
        return failed("quest_records", "their quests could not be listed") if quests is None else given("quest_records", [], "They have no quest yet.")
    passages, unread = [], []
    for quest_id in ids:
        text = means.record_reader(quest_id)
        if text is None:
            unread.append(name_of(quest_id, quests))
        elif str(text).strip():
            passages.append(Passage(str(text).strip(), where=f"the logs of {name_of(quest_id, quests)}"))
    if unread and not passages:
        return failed("quest_records", f"the logs of {', '.join(unread)} could not be read")
    if len(ids) == 1 and passages:
        passages += states_of(ids, quests, call.subject)
    receipt = given("quest_records", passages, "Nothing is logged there.")
    return replace(receipt, why=f"not read: {', '.join(unread)}", total=len(passages) + len(unread)) if unread else receipt


def quest_logs(means: Means, call: Call) -> Receipt:
    """``quest_records`` for a person who asks for their logs: of one quest, with the names of the logs they keep elsewhere, so that a log not linked here is not told as missing."""
    receipt = quest_records(means, call)
    if receipt.state != "done" or not call.quest_id or means.client_factory is None:
        return receipt
    try:
        elsewhere = logs_elsewhere(means.client_factory(), call.quest_id)
    except Exception as error:      # noqa: BLE001
        return replace(receipt, why=f"their other logs could not be listed ({type(error).__name__})")
    return replace(receipt, passages=(*receipt.passages, Passage(elsewhere, where="their other logs"))) if elsewhere else receipt


def quest_insights(means: Means, call: Call) -> Receipt:
    """The insights tagged to one quest, by anyone who can act on it, with whose each is; with no quest, the asker's own."""
    args = {**({"quest_id": call.quest_id} if call.quest_id else {}), "max": number(call.inputs.get("limit")) or INSIGHTS_AT_ONCE}
    where = f"insights tagged to {name_of(call.quest_id, call.quests())}" if call.quest_id else "their insights"
    of_this_quest = bool(call.quest_id) and call.quest_id == call.subject      # tagging put them where everybody on the quest reads; the read itself withholds the sensitive ones
    return observed("quest_insights", means.retrieval.query({"operation": "get_insights", "args": args}), where, public=of_this_quest)


# ---- where quests stand and what is next ---------------------------------------------------------------------------------------------------------------------------------

def standing(name: str, means: Means, turn: Turn, call: Call) -> Receipt:
    """The dated snapshot of one quest, or of every quest when asked for all or none is open. ``recommend_next`` also reads what decides an order."""
    next_step = name == "recommend_next"
    finished = str(call.inputs.get("finished") or "").strip() if next_step else ""
    rows = status_snapshot.reachable_quests(means.registry)
    if not rows:
        return failed(name, "their quests could not be listed") if call.quests() != () else given(name, [], "They have no quest yet.")
    every = str(call.inputs.get("all_quests") or "").lower() == "true" or not call.quest_id
    if every:
        found = status_snapshot.portfolio(means.registry, rows, next_step=True, ask_one=next_step, finished=finished)      # with the newest notes: a date or a limit that answers is often only there
        where, public = "your quests", False
    else:
        row = next((r for r in rows if r["quest_id"] == call.quest_id), None)
        if row is None:
            return failed(name, "that is not a quest they can reach")
        found = status_snapshot.build(means.registry, call.quest_id, question=turn.message, quest_title=row["title"], quest_name=row["name"],
                                      started=row["started"], next_step=next_step, finished=finished, match=means.ask_model if finished else None)
        where, public = f"where {name_of(call.quest_id, call.quests())} stands", call.quest_id == call.subject
    if not found:
        return failed(name, "no status could be read")
    text = "\n".join(str(found.get(key) or "") for key in ("lead", "text")).strip()
    passages = [Passage(text, where=where, open_to_all=public)]
    if not every and row["stands"]:
        passages.append(Passage(row["stands"], where=f"the current state written on {name_of(call.quest_id, call.quests())}", open_to_all=public))
    if not every and means.record_reader is not None:      # what they logged says why a day was missed, or what is not allowed now
        passages += [p for p in quest_records(means, call).passages if p.text != row["stands"]]
    return given(name, passages, "No open goal was found.")


# ---- the list ------------------------------------------------------------------------------------------------------------------------------------------------------------

def closed_unless(connected: Any, why: str) -> str:
    return "" if connected else why


def reading_entries(means: Means) -> Sequence[Entry]:
    """Files, the web, the documentation and guidance."""
    files = closed_unless(means.retrieval is not None, "no files or record search are connected here")
    web = closed_unless(means.web is not None, "web search is not set up here")
    account = offer("read_account_record", "One of the person's own collections or records is read by a named read operation.",
                    "A read that list_sources names and no other operation makes.", "Entries of a log or habit: read_collection.",
                    partial(read_account_record, means), properties={"operation": "The name of the read.", "args": "Its arguments."},
                    required=("operation",), closed=files)
    schema = dict(account.operation.inputs)
    schema["properties"] = {**schema["properties"], "args": {"type": "object"}}
    return (
        offer("read_file", "Part of one file or document is read.", "A file or document whose path is known.", "Finding where something is: search_files.",
              partial(read_file, means), properties={"path": "Its path.", "start_line": "First line.", "end_line": "Last line.", "heading": "A heading."},
              required=("path",), closed=files),
        offer("search_files", "Files are searched for a pattern.", "Finding which file says something.", "Their notes and cards: search_my_records.",
              partial(search_files, means), properties={"pattern": "What to look for.", "scope": "Where to look."}, required=("pattern",), closed=files),
        offer("list_sources", "What can be read is listed, or one source is described.", "Learning what exists before reading it.",
              "Reading the content: read_file or search_my_records.", partial(list_sources, means),
              properties={"name": "One source to describe.", "path": "A field inside it."}, closed=files),
        replace(account, operation=replace(account.operation, inputs=schema)),
        offer("quest_insights", "The insights people saved and tagged to a quest are read, with whose each is.", "Which insights a quest has, and who added them.",
              "What research found: find_earlier_quest_investigations.", partial(quest_insights, means), properties={"limit": "At most how many."}, quest="may", closed=files,
              keywords=("insight", "insights", "tagged")),
        offer("web_search", "The public web is searched.", "Public facts that are current or not held here.", "Anything about the person's own records.",
              partial(web_search, means), properties={"query": "What to search for."}, required=("query",), closed=web, keywords=("internet", "online")),
        offer("read_web_page", "One public web page is read.", "A page whose address is known.", "Finding a page: web_search.",
              partial(read_web_page, means), properties={"url": "Its address.", "focus": "What to look for on it."}, required=("url",), closed=web),
        offer("quest_guide", "Quest's public documentation is read for a question.", "How to do something in Quest and what Quest can do.",
              "Doing it for them: the operation that does it.", partial(quest_guide, means), properties={"question": "The question."},
              required=("question",), closed=closed_unless(means.guide, "the documentation guide is not connected here"), keywords=("how", "help", "quest")),
        offer("read_guidance", "The assistant's own guidance is listed or read.", "Instructions that apply to this kind of request.",
              "Quest's documentation for the person: quest_guide.", partial(read_guidance, means), properties={"guidance_id": "Left out: they are listed."},
              closed=closed_unless(means.guidance is not None, "no guidance is set up here")),
    )


#: The operation by which a request that the person's plan leaves closed is noticed: what is closed is no tool that could be called and refused.
SUBSCRIPTION = "offer_subscription"
OFFERED_THERE = ("A Subscribe button stands under your reply. Say in one sentence, linking the page, that on their plan this chat answers questions about how Quest works, and that a subscription opens what "
                 "they asked for, with no word about the button and nothing more about plans. Then only how they do it themselves in the app, and where in the app, in at most five short steps as the documentation "
                 "has them, with the link to its page, where it has them.")
#: What the plan gives, with the page that says so: without it a reply that only says this rests on no page, and is sent back for one.
PLAN_PAGE = Passage("On the Free plan, Quest AI chat answers questions about how Quest works, from Quest's documentation. It does not read or change what is theirs, search the web, or help with writing, "
                    "research, coaching or other general questions. A subscription opens all of that.", where="The Free plan and paid plans",
                    reference="https://quest-docs.spiritualdata.org/guide/quest-ai#the-free-plan-and-paid-plans", open_to_all=True)


def offer_subscription(call: Call) -> Receipt:
    """Nothing is read or changed: the turn's end sees this receipt and puts the button up."""
    return Receipt(SUBSCRIPTION, "done", said=OFFERED_THERE, passages=(PLAN_PAGE,), open_to_all=True)


def plan_entries(turn: Turn) -> Sequence[Entry]:
    """What a person is offered whose plan leaves something out."""
    if not (turn.docs_only or turn.answers_only):
        return ()
    return (offer(SUBSCRIPTION, "The Subscribe button is put under your reply. Call it whenever they ask for something their plan leaves closed: to add, change, plan, look up or work on something of theirs, or to write or "
                  "work out something that is not about Quest.", "A request their plan leaves closed.", "Questions about how Quest works or what it costs.",
                  offer_subscription, properties={"what": "What they ask for, in a few words."}, required=("what",)),)


def own_entries(means: Means, turn: Turn) -> Sequence[Entry]:
    """The person's own cards, logs and where their quests stand."""
    listing = means.registry is not None and all(means.registry.get(n) is not None for n in ("find_quest", "list_quest_goals"))
    unlisted = closed_unless(listing, "their quests and goals are not connected here")
    logs = closed_unless(means.record_reader, "the reader of their logs is not connected here")
    logs = logs or ("others read this conversation, and logs are the asker's own" if turn.shared else "")
    just_done = {"finished": "What their latest message says they have finished or done, in their words. Always give it when they say so: the records may still list it as open."}
    standing_inputs = {"all_quests": "true for every quest, not only the open one."}
    return (
        offer("search_my_records", "Their notes and context cards are searched.", "Something they said, wrote or saved earlier.",
              "The newest notes of one quest: list_quest_notes. Public facts: web_search.", partial(search_my_records, means, turn),
              properties={"query": "What to look for."}, required=("query",),
              closed=closed_unless(means.retrieval is not None or means.assembler is not None, "no notes or cards are connected here"),
              keywords=("remember", "said", "notes", "cards", "earlier")),
        offer("read_card", "One context card is read whole.", "A card a search named.", "Finding cards: search_my_records.",
              partial(read_card, means, turn), properties={"card_id": "The card's id."}, required=("card_id",),
              closed=closed_unless(means.assembler is not None, "no cards are connected here")),
        offer("quest_records", "The entries and totals of a quest's logs and trackers are read.",
              "Adding up, counting or listing what was logged, and a time or a best result of theirs.", "One named collection: read_collection.",
              partial(quest_logs, means), quest="may", closed=logs, keywords=("log", "logged", "spent", "total", "journal")),
        offer("quest_status", "Where one quest stands, or all of them, is read: open, done and overdue goals, newest notes and, for one quest, what was logged.",
              "How a quest is going and what is due or at risk.", "Choosing what to do first: recommend_next.",
              partial(standing, "quest_status", means, turn), properties=standing_inputs, quest="may", closed=unlisted,
              keywords=("status", "going", "due", "overdue", "progress")),
        offer("recommend_next", "What to do next is worked out from open goals, due days and newest notes.",
              "What to focus on, start with or do next.", "A plain account of progress: quest_status.",
              partial(standing, "recommend_next", means, turn), properties={**standing_inputs, **just_done}, quest="may", closed=unlisted,
              keywords=("next", "focus", "priority", "first", "today")),
    )
