"""The standard Quest tools every QAR user with Quest credentials gets: the quest mailer and
email-draft filer, one tool per quest field, and the tools that add a measurable outcome, goal,
strategy or habit. Each is a ``tools.ToolSpec`` built by a ``*_spec`` function and registered
into ``tools.STANDARD_TOOL_BUILDERS`` when this module is imported.

``core.tools`` re-exports every name here, so existing imports keep working. The registry, the
Quest client factory and the loader are in ``tools``; asks, progress, notes and goals reads are in
``tools_quest_ops`` and experiments in ``tools_quest_experiments``.
"""
from __future__ import annotations

from functools import partial
from typing import Any, Callable, Dict, Mapping, Optional, Tuple

from quest_ai_runner.world.tools.tools import (
    STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env, quest_credentials_present, result_of_write, write_failed)
from quest_ai_runner.world.tools.tools_status import ToolStatus, decision_id_of
from quest_ai_runner.body.hands.quest_operations import goal_links
from quest_ai_runner.intelligence.higher_mind.objectives.quest_field_instructions import field_documentation
from quest_ai_runner.world.tools.readable_guard import refusal as readable_refusal


def send_quest_email_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """The standard quest mailer: ``POST /api/quests/{id}/email`` through QuestClient."""
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        unreadable = readable_refusal("The email was not sent", args.get("subject"), args.get("body"))
        if unreadable:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=unreadable)
        client = factory()
        result = client.send_quest_email(
            args["quest_id"], subject=args["subject"], body=args["body"],
            rep_id=args.get("rep_id"), task_id=args.get("task_id") or ctx.task_id,
            recipients=args.get("to") or None)
        who = ", ".join(args.get("to") or []) or "the quest's configured recipients"
        persona = (result or {}).get("persona") or "Quest AI"
        return ToolResult(ok=True, data=getattr(result, "data", result),
                          text=f"Sent \"{args['subject']}\" to {who} as {persona} "
                               f"(quest {args['quest_id']}).")

    return ToolSpec(
        name="send_quest_email",
        handler=handler,
        description=("Send an email now through Quest's mailer for a quest: it carries the "
                     "quest's Reply-To (answers come back as quest notes), unsubscribe handling, "
                     "a record on the quest, and signs as the persona. Optionally name internal "
                     "teammates (@spiritualdata.org) to email for this send."),
        when_to_use=("The user asks to email or notify themselves, their team, or the quest's own "
                     "people, and the message can go out immediately with no human review."),
        when_not_to_use=("The message needs a person's review before sending (for example mail to "
                         "people outside the team, when a review tool is listed), or no quest is "
                         "known. Never use it to work around email being disabled on a quest."),
        parameters={
            "type": "object",
            "required": ["quest_id", "subject", "body"],
            "properties": {
                "quest_id": {"type": "string",
                             "description": "Quest the mail belongs to (defaults to this chat's quest)."},
                "subject": {"type": "string", "description": "Subject line."},
                "body": {"type": "string",
                         "description": "Full message body, plain text or markdown, final wording."},
                "to": {"type": "array", "items": {"type": "string"},
                       "description": ("Name specific teammates for this one send, who need not be on "
                                       "the quest's recipient list: one message naming all of "
                                       "them, with the quest's Reply-To. Internal addresses "
                                       "only (@spiritualdata.org); outward mail is refused and "
                                       "goes through file_email_draft. Omit to use the quest's "
                                       "own recipients.")},
                "rep_id": {"type": "string",
                           "description": "AI rep id whose name signs the mail (optional)."},
            },
        },
        mutates=True,
        workflow_hidden_params=("to", "rep_id"),  # a step mails only the quest's own people, as the step's persona; outside mail is file_email_draft
        origin="standard",
        keywords=("email", "mail", "send", "notify", "message", "inbox"),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def file_email_draft_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """File an email draft into the user's Quest Approval Queue: ``POST /api/email-drafts``.

    Nothing is sent. A person reviews the draft in the Quest app and approving it is what sends
    it, through Quest's single send path. One draft per recipient: a draft is one message to one
    person, so several outside readers means several calls.
    """
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        recipient = str(args.get("to") or "").strip()
        if not recipient:
            return ToolResult(ok=False, text="No recipient was given, so no draft was filed.")
        unreadable = readable_refusal("The draft was not filed", args.get("subject"), args.get("body"))
        if unreadable:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=unreadable)
        client = factory()
        result = client.create_email_draft(
            recipient=recipient, subject=args["subject"], body=args["body"],
            cc=args.get("cc") or None, task_id=args.get("task_id") or ctx.task_id)
        draft_id = (result or {}).get("id")
        if not draft_id:
            return ToolResult(ok=False, data=getattr(result, "data", result),
                              text="The draft was not filed: Quest did not return a draft id.")
        # The draft is filed, but the email the person asked for is NOT sent: it waits for their approval.
        return ToolResult(ok=False, status=ToolStatus.HELD, data=getattr(result, "data", result),
                          text=(f"Filed a draft \"{args['subject']}\" to {recipient} in the "
                                f"Approval Queue (draft {draft_id}). NOT sent: it goes out only "
                                f"after the person approves it in the Quest app."))

    return ToolSpec(
        name="file_email_draft",
        handler=handler,
        description=("File an email draft into the user's Approval Queue in the Quest app. "
                     "Nothing is sent: the person reviews and edits it there, and approving it "
                     "sends it through Quest's mailer with unsubscribe handling."),
        when_to_use=("The user asks for an email to someone outside their own team (a donor, "
                     "partner, applicant, lead, any one-off contact), or asks for a draft to "
                     "review, or the message is one a person should read before it goes out."),
        when_not_to_use=("An update to the quest's own people that can go out immediately: use "
                         "send_quest_email. Never to bulk-mail a list. Never tell the user the "
                         "email was sent: it is a draft awaiting their approval."),
        parameters={
            "type": "object",
            "required": ["to", "subject", "body"],
            "properties": {
                "to": {"type": "string", "description": "The one recipient email address."},
                "subject": {"type": "string", "description": "Subject line."},
                "body": {"type": "string",
                         "description": "Full message body, plain text, ready to send. No em dashes."},
                "cc": {"type": "array", "items": {"type": "string"},
                       "description": ("Extra CC addresses. The account's standing Always CC is "
                                       "added automatically; do not add it yourself.")},
            },
        },
        mutates=True,
        origin="standard",
        keywords=("email", "draft", "review", "approval", "queue", "outreach", "external"),
        timeout_seconds=45.0,
    )


# ---------------------------------------------------------------------------------------------
# Quest data tools: ONE tool per quest field, plus goals, strategies and habits
# ---------------------------------------------------------------------------------------------
#
# WHY ONE TOOL PER FIELD (2026-10-11). The single ``update_quest_fields`` tool that came before
# took any of seven fields in one ``fields`` object, so its description could only say WHICH fields
# exist, never how to write each one, and AI-written vision statements, current states and
# measurable outcomes read as generic. Each tool below writes exactly one field (or adds one goal,
# strategy or habit) and its description carries that field's own writing standard from
# ``core.quest_field_instructions`` (built from the vendored backend YAML), so the model reads the
# standard at the moment it chooses the write. They remain the ONLY way an AI changes quest data: never generated code, a file edit or a
# coding agent (Joshua, 2026-10-01: "AI generated code should never be used for quest field
# updates, qar has a specific tool for that").
#
# GOVERNANCE IS THE BACKEND'S. Every field write carries ``actor="ai"`` and the structured
# ``userRequested`` verdict, and Quest's AI field-write gate decides: a write the person did not ask
# for becomes an ask for the owner instead of an edit (the quest's autopilot setting does not decide it), which these tools report as NOT applied. Goals and habits are new items rather than the
# person's own words, so the backend does not gate them; these tools refuse to create one the
# person did not ask for and say to suggest it instead.

#: Field name on the quest -> the tool that writes it. Tool names say the field in plain words.
QUEST_FIELD_TOOLS: Dict[str, str] = {
    "outcome": "update_quest_outcome",
    "name": "update_quest_name",
    "purpose": "update_quest_purpose",
    "current_state": "update_quest_current_state",
    "preferences": "update_quest_preferences",
    "acceptance_criteria": "update_quest_acceptance_criteria",
    "scope": "update_quest_scope",
}
# Not tools any more (Quest, 2026-12-13): a quest has no stored goal sentence (``quest_goal`` is retired), and its completion criteria are its FINAL
# measurable outcomes, written with ``add_quest_measurable_outcome`` (``final``); the field route answers FIELD_RETIRED for both names.

#: Fields the backend's AI field-write gate does not cover, so the tool itself holds the line: a
#: write the person did not ask for is not sent at all.
UNGATED_QUEST_FIELDS = frozenset({"scope"})

_NEVER_CODE = ("This tool is the ONLY way this changes: never write code, edit a file, or run a "
               "coding agent to do it.")
_SUGGEST_INSTEAD = ("Do not use it off the back of small work inside the quest (a task, a "
                    "progress note, one new goal): suggest the change in your reply instead.")

_HUMAN_STATEMENT_PARAM = {
    "type": "string",
    "description": ("The person's own words asking for exactly this change, copied verbatim from their message. Give it whenever they asked for this field to "
                    "change: Quest applies the write only with their words, and without them it is held as an ask for the owner and NOT done. "
                    "Omit it only when they did not ask for this field."),
}


def _statement_kwargs(args: Dict[str, Any]) -> Dict[str, Any]:
    statement = str(args.get("human_statement") or "").strip()
    return {"human_statement": statement} if statement else {}


_ASKED_PARAM = {
    "type": "boolean",
    "description": ("True ONLY when the user's own message explicitly asked for THIS change. It "
                    "is a verdict you already hold from what they said, never something to read "
                    "out of your own wording. False means it is offered for the owner to approve "
                    "(or, for an item, not created) instead of applied."),
}
# Appended to every "no quest" refusal: a cheap planner that left quest_id out is told how to fix the call, not only that it failed.
NO_QUEST_HINT = (" No quest is open in this chat, so call again with quest_id set to the id of the quest the request is "
                 "about, taken from the quests listed in context.")
_QUEST_ID_PARAM = {"type": "string", "description": ("Quest to change. Defaults to this chat's quest; when the chat has none, "
                                                    "pass the id of the quest the request is about, taken from the quests "
                                                    "listed in context. Never omit it then.")}


def _not_applied_text(what: str, quest_id: str, result: Mapping[str, Any]) -> str:
    reason = result.get("reason") or result.get("message") or "it needs the owner's approval"
    if not decision_id_of(result):
        # Nothing was queued for anyone: Quest said no, so there is no approval to wait for.
        return (f"NOT applied: {what} on quest {quest_id} was not changed ({reason}). No ask was raised for the owner, "
                f"so nothing is waiting: the quest reads exactly as it did. Suggest it to the person instead.")
    return (f"NOT applied: {what} on quest {quest_id} was not changed ({reason}). It is now an ask "
            f"for the owner to approve, so the quest reads exactly as it did.")


NO_ID_WORDS = frozenset({"none", "null", "nil", "undefined", "n/a", "unknown"})


def _quest_id(args: Mapping[str, Any], ctx: ToolContext) -> Optional[str]:
    """The quest a write goes to: the argument, else the turn's own quest; None when both are blank or say "none" (a model's way of leaving it empty)."""
    given = str(args.get("quest_id") or "").strip()
    chosen = given if given and given.lower() not in NO_ID_WORDS else str(ctx.quest_id or "").strip()
    return chosen or None


def field_text(value: Any) -> str:
    """The text a field write carries. A quest is READ with some fields as an object (``preferences`` holds its text under ``beliefs`` beside settings that
    are not text), so a caller gives that shape back: the one text in it is the value. A list of texts is its lines. Anything else is no text."""
    if isinstance(value, Mapping):
        texts = [v for v in value.values() if isinstance(v, (str, list)) and field_text(v)]
        return field_text(texts[0]) if len(texts) == 1 else ""
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        value = "\n".join(item.strip() for item in value if item.strip())
    return value.strip() if isinstance(value, str) else ""


def no_text_refusal(field_name: str, value: Any) -> str:
    """Why nothing was written, saying what was received and what to send, so the caller can call again instead of asking the person."""
    got = f"an object with the keys {', '.join(map(str, value)) or 'none'}" if isinstance(value, Mapping) else (
        "an empty value" if value in (None, "", []) else f"a value of type {type(value).__name__}")
    return (f"Nothing was written to {field_name}: it takes one plain text and was given {got}. Call again with the full new text of {field_name} as a string. "
            "Do not ask the person for wording their message or the records already give.")


def quest_field_tool_spec(field_name: str, env: Mapping[str, str],
                          client_factory=None) -> ToolSpec:
    """The tool that writes ONE quest field through ``PATCH /api/quests/{id}/field``."""
    from quest_ai_runner.intelligence.higher_mind.objectives.quest_field_instructions import QUEST_FIELD_INSTRUCTIONS
    factory = client_factory or (lambda: quest_client_from_env(env))
    spec_text = QUEST_FIELD_INSTRUCTIONS[field_name]

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = _quest_id(args, ctx)
        if not quest_id:
            return ToolResult(ok=False, text="No quest was named, so there is nothing to update." + NO_QUEST_HINT)
        value = field_text(args.get("value"))
        if not value:
            return ToolResult(ok=False, text=no_text_refusal(field_name, args.get("value")))
        requested = bool(args.get("user_asked_for_this_field"))
        if field_name in UNGATED_QUEST_FIELDS and not requested:
            return ToolResult(ok=False, text=(f"Not written: the user did not ask to change the "
                                              f"{spec_text.label}. Suggest it in your reply instead."))
        try:
            result = factory().edit_quest_field(quest_id, {field_name: value},
                                                actor="ai", user_requested=requested,
                                                **_statement_kwargs(args))
        except Exception as e:  # QuestWriteError: refused, failed, or sent and not answered
            return write_failed(e, f"Nothing was written: the update of {field_name} on quest {quest_id} failed")
        return result_of_write(
            result, f"Updated {field_name} on quest {quest_id}.",
            held=_not_applied_text(field_name, quest_id, getattr(result, "data", result) or {}),
            empty=f"Nothing was written: the update of {field_name} on quest {quest_id} failed.")

    return ToolSpec(
        name=QUEST_FIELD_TOOLS[field_name],
        handler=handler,
        description=
            f"Write a quest's {spec_text.label} through Quest's governed field-update route.",
        documentation=field_documentation(field_name),
        when_to_use=(f"The user asked to set or change their quest's {spec_text.label.lower()}. "
                     + _NEVER_CODE),
        when_not_to_use=("The user did not ask for THIS field to change in this message. "
                         + _SUGGEST_INSTEAD + " Not for code or file changes of any kind."),
        parameters={
            "type": "object",
            "required": ["value"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "value": {"type": "string",
                          "description": (f"The FULL new {spec_text.label}, written to the "
                                          f"standard in this tool's description. Merge new "
                                          f"information into the current value rather than "
                                          f"replacing it with a fragment.")},
                "user_asked_for_this_field": _ASKED_PARAM,
                "human_statement": _HUMAN_STATEMENT_PARAM,
            },
        },
        mutates=True,
        workflow_hidden_params=("user_asked_for_this_field", "human_statement"),  # a step cannot assert the user asked; Quest's field-write gate decides
        origin="standard",
        keywords=("quest", "field", "update", "change", "set", field_name.replace("_", " "),
                  *spec_text.label.lower().replace("(", " ").replace(")", " ").split()),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def add_measurable_outcome_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """Add ONE item to a quest's measurable outcomes, keeping every existing item untouched.

    The field is a whole list on the API, so the tool reads the current list and writes it back
    with the new item appended (the backend keeps every progress field and id the request carries
    or leaves out). The write passes the same AI field-write gate as any other quest field.
    """
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = _quest_id(args, ctx)
        if not quest_id:
            return ToolResult(ok=False, text="No quest was named, so there is nothing to update." + NO_QUEST_HINT)
        text = str(args.get("text") or "").strip()
        if not text:
            return ToolResult(ok=False, text="No measurable outcome text was given, so nothing "
                                             "was written.")
        client = factory()
        state = client.get_my_quest(quest_id)
        quest = (state.get("state") if isinstance(state, dict) else None) or state or {}
        if not quest:
            return ToolResult(ok=False, text=f"Nothing was written: quest {quest_id} could not be "
                                             f"read, so its current outcomes are unknown.")
        current = [o for o in (quest.get("measurable_outcomes") or quest.get("measurableOutcomes")
                               or []) if isinstance(o, dict)]
        if any(str(o.get("text") or "").strip().lower() == text.lower() for o in current):
            return ToolResult(ok=True, status=ToolStatus.NOOP,
                              text=f"Not added: quest {quest_id} already has the measurable outcome {text!r}.")
        item: Dict[str, Any] = {"text": text, "completed": False}
        for key in ("target_value", "target_unit", "start_value"):
            if args.get(key) not in (None, ""):
                item[key] = args[key]
        if args.get("final") is True:
            item["final"] = True        # a completion criterion; a server that does not know the key ignores it
        try:
            result = client.edit_quest_field(quest_id, {"measurable_outcomes": current + [item]},
                                             actor="ai",
                                             user_requested=bool(args.get("user_asked_for_this_field")),
                                             **_statement_kwargs(args))
        except Exception as e:  # QuestWriteError: refused, failed, or sent and not answered
            return write_failed(e, f"Nothing was written: adding the measurable outcome to quest {quest_id} failed")
        return result_of_write(
            result, f"Added the measurable outcome {text!r} to quest {quest_id}.",
            held=_not_applied_text("measurable_outcomes", quest_id, getattr(result, "data", result) or {}),
            empty=f"Nothing was written: adding the measurable outcome to quest {quest_id} failed.")

    return ToolSpec(
        name="add_quest_measurable_outcome",
        handler=handler,
        description=("Add one measurable outcome to a quest's checklist, leaving the existing items as "
             "they are. A quest's completion criteria are its final measurable outcomes: pass final=true for one that marks the whole "
             "quest done when it is met (one to three of them)."),
        documentation=field_documentation("measurable_outcomes"),
        when_to_use=("The user asked to add a measurable outcome (a success metric) to their "
                     "quest, or the quest is being specified for the first time. " + _NEVER_CODE),
        when_not_to_use=("A new goal or task: give THAT goal its own criteria instead. Rewording "
                         "or deleting existing outcomes. " + _SUGGEST_INSTEAD),
        parameters={
            "type": "object",
            "required": ["text"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "text": {"type": "string",
                         "description": "The outcome, one countable metric with its target."},
                "final": {"type": "boolean",
                          "description": "True when meeting it completes the quest (a completion criterion). Default false."},
                "target_value": {"type": "number", "description": "The target number, e.g. 1000."},
                "target_unit": {"type": "string", "description": "Its unit, e.g. 'subscribers'."},
                "start_value": {"type": "number", "description": "Baseline, when known."},
                "user_asked_for_this_field": _ASKED_PARAM,
                "human_statement": _HUMAN_STATEMENT_PARAM,
            },
        },
        mutates=True,
        workflow_hidden_params=("user_asked_for_this_field", "human_statement"),  # a step cannot assert the user asked; Quest's field-write gate decides
        origin="standard",
        keywords=("quest", "measurable", "outcome", "metric", "success", "target", "kpi", "add"),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def create_quest_goal_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """Create one Goal on a quest's plan, scoped to a day, week, month, quarter or year."""
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = _quest_id(args, ctx)
        title = str(args.get("title") or "").strip()
        period = str(args.get("period") or "").strip()
        of_no_quest = args.get("of_no_quest") is True      # their own life beside the quests: an evening with a friend belongs to none of them
        if of_no_quest:
            quest_id = ""
        if not (quest_id or of_no_quest) or not title or not period:
            return ToolResult(ok=False, text="A goal needs a quest, a title and a period; nothing "
                                             "was created." + NO_QUEST_HINT)
        from quest_ai_runner.world.tools.placeholder_guard import placeholder_reason
        placeholder = next((r for r in (placeholder_reason(title), placeholder_reason(str(args.get("description") or "x"))) if r), None)
        if placeholder:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=f"The goal was not created: {placeholder}. Write the goal itself.")
        unreadable = readable_refusal("The goal was not created", title, args.get("description"))
        if unreadable:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=unreadable)
        if not args.get("user_asked_for_this_field"):
            return ToolResult(ok=False, text=(f"Not created: the user did not ask for the goal "
                                              f"{title!r}. Suggest it in your reply instead."))
        placed, why_not = goal_links.placement(args, goal_links.normalize_period(period))
        if not placed and not why_not:
            period, why_not = goal_links.planned_period(period)
        if why_not:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=f"The goal was not created: {why_not}.")
        if placed:
            period = placed["period"]      # a goal at a time is a day goal on that day
        kwargs = {k: args[k] for k in ("description", "criteria", "target_value", "target_unit",
                                       "parent_goal_id") if args.get(k) not in (None, "")}
        if placed:
            kwargs.update({k: v for k, v in placed.items() if k != "period"})
        elif args.get("due_date"):
            kwargs["scheduled_date"] = str(args["due_date"]).strip()
        kwargs.update({k: args[k] for k in goal_links.LINK_KEYS if args.get(k) not in (None, "")})
        try:
            client = factory()
            if args.get("assignee") and quest_id:
                kwargs["assigned_to_user_id"], why = goal_links.resolve_assignee(client, quest_id, args["assignee"])
                if why:
                    return ToolResult(ok=False, text=f"Nothing was created: {why}")
            goal = client.create_goal(title, period=period, quest_id=quest_id or None, **kwargs)
        except Exception as e:  # QuestWriteError / QuestNotConfigured: report, never raise
            return write_failed(e, "Nothing was created")
        where = f"quest {quest_id}" if quest_id else "no quest"
        return result_of_write(
            goal, f"Created the {period} goal {title!r} on {where}.",
            noop=f"Not created: {where} already has the {period} goal {title!r}.",
            held=f"Not created yet: the {period} goal {title!r} is waiting for a person to approve it.",
            empty=f"Nothing was created: the goal {title!r} was refused.")

    return ToolSpec(
        name="create_quest_goal",
        handler=handler,
        description=("Create one goal on a quest's plan for one period (day, week, month, quarter or "
             "year). Follow the nuance for the goal's period. Optionally name its owner (assignee) and the "
             "strategy and metric it serves (spec_solution_id, spec_metric_id, metric_target_value). This "
             "tool always makes a new goal: list the goals first when one with that title may exist."),
        documentation=field_documentation("goal"),
        when_to_use=("The user asked to add a goal (or a day's, week's, month's, quarter's or "
                     "year's goal) to their quest. " + _NEVER_CODE),
        when_not_to_use=("Background AI work for later (that is a task, not a goal). A goal the "
                         "user did not ask for: suggest it instead. Changing the quest's own "
                         "fields or measurable outcomes."),
        parameters={
            "type": "object",
            "required": ["title", "period"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "title": {"type": "string", "description": "Verb-first goal title."},
                "period": {"type": "string",
                           "description": ("The goal's period: YYYY-MM-DD (day), YYYY_W## (week), "
                                           "YYYY_MM (month), YYYY_Q# (quarter) or YYYY (year).")},
                "description": {"type": "string", "description": "Optional detail."},
                "criteria": {"type": "string",
                             "description": "How anyone can check it is done at period end."},
                "target_value": {"type": "number", "description": "Target number, when it has one."},
                "target_unit": {"type": "string", "description": "Unit of the target."},
                "parent_goal_id": {"type": "string",
                                   "description": "The longer-period goal this one serves."},
                "of_no_quest": {"type": "boolean", "description": "It belongs to none of their quests, as an evening with a friend does. It then stands on its day on its own."},
                **goal_links.LINK_PARAMS,
                "user_asked_for_this_field": _ASKED_PARAM,
            },
        },
        mutates=True,
        workflow_step=False,  # needs the user's own say-so (user_asked_for_this_field); a scheduled step cannot assert it
        origin="standard",
        keywords=("goal", "plan", "day", "week", "month", "quarter", "year", "add", "create",
                  "today", "this week"),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def add_quest_strategy_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """Add one strategy to a quest through ``POST /api/quests/{id}/strategies/add`` as the AI."""
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = _quest_id(args, ctx)
        title = str(args.get("title") or "").strip()
        if not quest_id or not title:
            return ToolResult(ok=False, text="A strategy needs a quest and a title; nothing was "
                                             "added." + NO_QUEST_HINT)
        raw_ids = args.get("problem_ids")
        problem_ids = [str(i).strip() for i in raw_ids if str(i).strip()] \
            if isinstance(raw_ids, (list, tuple)) else []
        try:
            result = factory().add_quest_strategy(
                quest_id, title, str(args.get("approach") or "").strip(),
                actor="ai", user_requested=bool(args.get("user_asked_for_this_field")),
                problem_ids=problem_ids or None, purpose=str(args.get("purpose") or "").strip(),
                description=str(args.get("description") or "").strip())
        except Exception as e:  # QuestWriteError: refused, failed, or sent and not answered
            return write_failed(e, f"Nothing was added: the strategy {title!r} on quest {quest_id} failed")
        return result_of_write(
            result, f"Added the strategy {title!r} to quest {quest_id}.",
            held=_not_applied_text(f"the strategy {title!r}", quest_id, getattr(result, "data", result) or {}),
            empty=f"Nothing was added: the strategy {title!r} on quest {quest_id} failed.")

    return ToolSpec(
        name="add_quest_strategy",
        handler=handler,
        description="Add one strategy (a candidate solution) to a quest.",
        documentation=field_documentation("strategy"),
        when_to_use="The user asked to add a strategy or approach to their quest. " + _NEVER_CODE,
        when_not_to_use=("A single goal or task (use create_quest_goal). A strategy the user did "
                         "not ask for: suggest it instead."),
        parameters={
            "type": "object",
            "required": ["title"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "title": {"type": "string", "description": "3 to 8 words naming the approach."},
                "approach": {"type": "string",
                             "description": "The strategy statement: one sentence on how it solves "
                                            "problems, true of every implementation. Starts with a "
                                            "verb and names no actor."},
                "purpose": {"type": "string",
                            "description": "Optional. The niche of utility it serves, one sentence "
                                           "starting with a verb."},
                "description": {"type": "string",
                                "description": "Optional. Its unique value proposition, apart from "
                                               "the approach."},
                "problem_ids": {"type": "array", "items": {"type": "string"},
                                "description": "Ids of the quest's Problems this strategy "
                                               "addresses. A strategy with none addresses nothing, "
                                               "so pass them when the Problems are known."},
                "user_asked_for_this_field": _ASKED_PARAM,
            },
        },
        mutates=True,
        workflow_step=False,  # needs the user's own say-so (user_asked_for_this_field); a scheduled step cannot assert it
        origin="standard",
        keywords=("strategy", "approach", "method", "quest", "add"),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def create_quest_habit_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """Create one habit under a quest strategy through ``POST /api/planning/habits``."""
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = _quest_id(args, ctx)
        name = str(args.get("name") or "").strip()
        if not quest_id or not name:
            return ToolResult(ok=False, text="A habit needs a quest and a name; nothing was "
                                             "created." + NO_QUEST_HINT)
        if not args.get("user_asked_for_this_field"):
            return ToolResult(ok=False, text=(f"Not created: the user did not ask for the habit "
                                              f"{name!r}. Suggest it in your reply instead."))
        from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import Unfit
        from quest_ai_runner.body.hands.quest_operations.tools_quest_records import habit_days, habit_time
        fields = {k: args[k] for k in ("description", "days", "time", "duration", "start_date",
                                       "linked_goal_id", "assigned_to_user_ids")
                  if args.get(k) not in (None, "", [], 0)}
        try:
            if "days" in fields:
                fields["days"] = habit_days(fields["days"], args.get("frequency") or "daily")
            if "time" in fields:
                fields["time"] = habit_time(fields["time"])
        except Unfit as why:
            return ToolResult(ok=False, status=ToolStatus.REFUSED, text=f"Nothing was created. {why}")
        client = factory()
        strategy_id = str(args.get("strategy_id") or "").strip()
        if not strategy_id:
            state = client.get_my_quest(quest_id)
            quest = (state.get("state") if isinstance(state, dict) else None) or state or {}
            strategies = [s for s in (quest.get("strategies") or []) if isinstance(s, dict)]
            accepted = [s for s in strategies if s.get("accepted") is True] or strategies
            strategy_id = str((accepted[0] if accepted else {}).get("id") or "")
        try:
            # A quest with no strategies still takes a habit: with no strategy id Quest lists it as uncategorized.
            create = partial(client.create_habit, quest_id, name=name, frequency=str(args.get("frequency") or "daily"), **fields)
            try:
                habit = create(strategy_id=strategy_id or None)
            except Exception as e:  # noqa: BLE001 - a strategy removed since it was read: a habit needs none, so it is made without
                if not (strategy_id and f"Strategy {strategy_id} not found" in str(e)):
                    raise
                habit = create(strategy_id=None)
        except Exception as e:  # QuestWriteError / QuestNotConfigured: report, never raise
            return write_failed(e, "Nothing was created")
        return result_of_write(
            habit, f"Created the habit {name!r} on quest {quest_id}.",
            noop=f"Not created: quest {quest_id} already has the habit {name!r}.",
            held=f"Not created yet: the habit {name!r} is waiting for a person to approve it.",
            empty=f"Nothing was created: the habit {name!r} was refused.")

    return ToolSpec(
        name="create_quest_habit",
        handler=handler,
        description="Create one recurring habit on a quest, under one of its "
                                   "strategies when it has any.",
        documentation=field_documentation("habit"),
        when_to_use="The user asked to add a habit or routine to their quest. " + _NEVER_CODE,
        when_not_to_use=("Logging or ticking that a habit was done or skipped (add_collection_entry, not a new "
                         "habit). A one-off action (use create_quest_goal). A habit the user did "
                         "not ask for: suggest it instead."),
        parameters={
            "type": "object",
            "required": ["name"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "name": {"type": "string", "description": "Verb-first name with the minimum dose."},
                "frequency": {"type": "string",
                              "enum": ["daily", "weekly", "monthly", "quarterly", "yearly"],
                              "description": "How often (default daily). Weekdays in `days` always limit the habit to those weekdays, whatever this says."},
                "days": {"type": "array", "items": {"type": "string"},
                         "description": "Weekday names like ['Mon','Wed','Fri']: the habit is on exactly those weekdays (daily with weekdays is stored as weekly on them). Leave out for every day."},
                "time": {"type": "string", "description": "Time of day, HH:MM."},
                "duration": {"type": "integer", "description": "Minutes per session."},
                "description": {"type": "string", "description": "Optional detail."},
                "strategy_id": {"type": "string",
                                "description": "Strategy it serves (defaults to the quest's first "
                                               "accepted strategy; a quest with none still takes the habit)."},
                "linked_goal_id": {"type": "string",
                                   "description": "Goal its entries count toward."},
                "start_date": {"type": "string", "description": "YYYY-MM-DD (default today)."},
                "assigned_to_user_ids": {"type": "array", "items": {"type": "string"},
                                         "description": "Quest member user ids to assign the habit to (optional)."},
                "user_asked_for_this_field": _ASKED_PARAM,
            },
        },
        mutates=True,
        workflow_step=False,  # needs the user's own say-so (user_asked_for_this_field); a scheduled step cannot assert it
        origin="standard",
        keywords=("habit", "routine", "recurring", "daily", "weekly", "quest", "add", "create"),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def quest_fields_tool(client_factory: Callable[[], Any]) -> ToolSpec:
    """The one operation a chat host offers for a quest's own fields, ``update_quest_fields``: the name Quest's API, grants and code helpers give this write. Each
    field named is written by that field's own tool, so the gate and the receipts are the same; each field's writing standard is a document picked for the request."""
    from quest_ai_runner.intelligence.higher_mind.objectives.quest_field_instructions import QUEST_FIELD_INSTRUCTIONS, field_documentation
    singles = {name: quest_field_tool_spec(name, {}, client_factory) for name in QUEST_FIELD_TOOLS}
    documents: list = []
    for name in QUEST_FIELD_TOOLS:
        about, standard = field_documentation(name)[:2]
        documents += ([about] if not documents else []) + [{**standard, "always": False, "cues": [name.replace("_", " "), QUEST_FIELD_INSTRUCTIONS[name].label]}]

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        fields = args.get("fields")
        unknown = sorted(set(fields) - set(singles)) if isinstance(fields, dict) else []
        if not isinstance(fields, dict) or not fields or unknown:
            return ToolResult(ok=False, text=f"Nothing was written: give \"fields\" as an object with keys from {', '.join(singles)}.")
        shared = {k: v for k, v in args.items() if k != "fields"}
        results = [singles[name].handler({**shared, "value": value}, ctx) for name, value in fields.items()]
        worst = next((r for r in results if not r.ok), results[0])
        return ToolResult(ok=worst.ok, status=worst.status, data=worst.data, text="\n".join(r.text for r in results))

    return ToolSpec(
        name="update_quest_fields",
        handler=handler,
        description="Write a quest's own fields (" + ", ".join(QUEST_FIELD_TOOLS) + ") through Quest's governed field-update route.",
        documentation=documents,
        documentation_limit=3,
        when_to_use="The user asked to set, add to or change one of these fields of a quest. " + _NEVER_CODE,
        when_not_to_use="The user did not ask for this field to change in this message. " + _SUGGEST_INSTEAD,
        parameters={
            "type": "object",
            "required": ["fields"],
            "properties": {
                "quest_id": _QUEST_ID_PARAM,
                "fields": {"type": "object", "description": ("Field name to its FULL new value, always one plain text, also for a field that reads as an object. Keep what the current value says and add to it. Fields: "
                                                              + ", ".join(QUEST_FIELD_TOOLS) + ".")},
                "user_asked_for_this_field": _ASKED_PARAM,
                "human_statement": _HUMAN_STATEMENT_PARAM,
            },
        },
        mutates=True,
        origin="standard",
        keywords=("quest", "field", "update", *QUEST_FIELD_TOOLS),
        context_args={"quest_id": "quest_id"},
        timeout_seconds=45.0,
    )


def _with_credentials(build: Callable[[Mapping[str, str]], ToolSpec]):
    return lambda env: build(env) if quest_credentials_present(env) else None


STANDARD_TOOL_BUILDERS.update({
    "send_quest_email": _with_credentials(send_quest_email_spec),
    "file_email_draft": _with_credentials(file_email_draft_spec),
    **{tool: _with_credentials(lambda env, f=field_name: quest_field_tool_spec(f, env))
       for field_name, tool in QUEST_FIELD_TOOLS.items()},
    "add_quest_measurable_outcome": _with_credentials(add_measurable_outcome_spec),
    "create_quest_goal": _with_credentials(create_quest_goal_spec),
    "add_quest_strategy": _with_credentials(add_quest_strategy_spec),
    "create_quest_habit": _with_credentials(create_quest_habit_spec),
})

#: Every standard tool that writes quest data, for guards and briefs that must name them.
QUEST_DATA_TOOLS: Tuple[str, ...] = (*QUEST_FIELD_TOOLS.values(), "add_quest_measurable_outcome",
                                     "create_quest_goal", "create_or_update_quest_goal", "add_quest_strategy",
                                     "create_quest_habit", "create_quest_experiment",
                                     "update_quest_experiment", "delete_quest_experiment")
