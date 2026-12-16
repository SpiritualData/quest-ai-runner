"""Text helpers for answers and future-context asks: clipping, parsing, normalizing, display.

Split out of ``orchestrator.py`` by definition; ``orchestrator`` re-exports every name here.
"""
from __future__ import annotations

from typing import Any, List, Optional

from hubofhubs.api import clip_head_and_tail, ellipsize, sentence  # noqa: F401  (the hub's)
from hubofhubs.api import DeepResult, FUTURE_CONTEXT_VIA_FIELD, FUTURE_CONTEXT_VIA_OUTPUT
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import FUTURE_CONTEXT_DELIMITER
from quest_ai_runner.world.tools.tools_status import HELD_PHASE


# NOTE (do not reintroduce): there was once a `_confirm_is_redundant` gate here, keyed on a
# `_CONFIRM_FORK_MARKERS` denylist, that auto-executed a planner-originated confirm (skipping the
# human fork) whenever neither the user's request NOR THE PLANNER'S OWN CONFIRM QUESTION contained
# a risky keyword (delete/send/pay/deploy/…). It was removed deliberately. Gating a human-in-the-
# loop safety decision on substring matches against free-form MODEL OUTPUT is exactly the brittle
# pattern QAR must not use: the planner phrases its confirm question arbitrarily, so any fixed
# denylist silently leaks (share/invite/grant/message/gift/transfer/… all slipped through and
# auto-executed), and an allowlist is no better — both make safety depend on the model happening
# to use a word the code anticipated. When the planner decides an act needs confirmation, HONOR
# that decision; do not second-guess it with keyword logic over the planner's text. If the planner
# over-asks for confirmation, fix that in the PLANNER (its prompt/instructions), not with a
# post-hoc keyword filter on its output. See CLAUDE.md ("Do not gate decisions on keywords in AI
# output") and the qar-playbook.


def _answer_describes_unexecuted_work(text: Optional[str]) -> bool:
    """Check if answer contains EXECUTABLE work that should've been done.

    Returns True ONLY if the unexecuted work is something the AI CAN do.
    Returns False if work is user-dependent (needs input, confirmation, etc).

    Executable: "I need to update code", "I should modify X", etc.
    User-dependent: "I need your input", "Please provide", etc. (OK to describe).
    """
    if not text or not text.strip():
        return False
    try:
        import re
        # Patterns for work AI CAN execute (executable patterns)
        # Match "I/we/you need to", "the system needs to", "the code needs to", etc.
        executable = [
            # Explicit inability confession: "I cannot execute this task", "I can't run commands
            # or edit files here" — the answer itself admits the work was not done.
            r"(?:i|we)\s+(?:cannot|can'?t|am\s+not\s+able\s+to|was\s+unable\s+to)\s+"
            r"(?:execute|run|perform|complete|do|apply|write|edit|modify|create)",
            # "The system will need to execute/run/write ..." — deferring the work to
            # an unnamed executor instead of doing it.
            r"the\s+system\s+(?:will\s+)?(?:need|have)s?\s+to\s+"
            r"(?:execute|run|perform|write|update|modify|change|create|apply)",
            r"(?:i|we|the\s+(?:code|system|logic|field|implementation))\s+(?:need|should|must)\s+(?:to\s+)?(?:update|modify|change|fix|add|remove|delete|create|implement|edit)",
            r"(?:i|we)\s+(?:need|should|must)\s+(?:to\s+)?(?:update|edit|modify).{0,30}(?:code|file|logic|field|database|api|endpoint)",
            r"to\s+(?:fix|address|resolve)\s+this,?\s+(?:i|we)\s+(?:need|should|must)",
            r"to\s+resolve\s+this.*(?:i|we)\s+need\s+to\s+ensure",
            # "the fix/solution is to update X" — describing the change instead of applying it.
            r"the\s+(?:fix|solution)\s+is\s+to\s+(?:update|modify|change|fix|add|remove|delete|create|implement|edit)",
            # "this/it needs to be updated", "the code needs updating" — passive describe-not-do.
            r"(?:this|it|the\s+(?:code|logic|field|implementation))\s+(?:needs?|requires?)\s+(?:to\s+be\s+)?(?:updat|modif|chang|fix|add|remov|delet|creat|implement|edit)",
        ]

        # Patterns for work that NEEDS USER INPUT (don't escalate these)
        user_dependent = [
            r"(?:you|your|please)\s+(?:need|should|must|will need|could|would)",
            r"(?:i|we)\s+need\s+(?:your|the user'?s?)\s+(?:input|decision|feedback|confirmation|approval)",
            r"please\s+(?:provide|specify|confirm|decide|clarify|choose)",
            r"requires?\s+(?:your|user|human)\s+(?:input|decision|confirmation|approval)",
        ]

        # Check user-dependent patterns FIRST (higher priority)
        for pattern in user_dependent:
            if re.search(pattern, text, re.IGNORECASE):
                return False  # OK — work needs user input, don't force execution

        # Check executable patterns
        for pattern in executable:
            if re.search(pattern, text, re.IGNORECASE):
                return True  # Should escalate — AI can execute this
    except Exception:  # noqa: BLE001
        pass
    return False


def _parse_future_context(output: Optional[str]) -> str:
    """Extract the worker's FUTURE-CONTEXT section from a DeepResult.output. Returns "" when absent.

    The deep brief instructs the worker to END its output with the
    ``FUTURE_CONTEXT_DELIMITER`` line followed by bullet lines. This slices from the LAST occurrence
    of the delimiter to the end (the last one wins so a worker that echoes the instruction earlier
    does not confuse the parser), strips a trailing code fence, and returns the bullets verbatim.
    Robust to a missing/garbled section: any miss yields "". Never raises.
    """
    if not output or not isinstance(output, str):
        return ""
    try:
        idx = output.rfind(FUTURE_CONTEXT_DELIMITER)
        if idx < 0:
            return ""
        section = output[idx + len(FUTURE_CONTEXT_DELIMITER):]
        # Drop a trailing markdown fence if the worker wrapped the section.
        section = section.replace("```", "")
        return section.strip()
    except Exception:  # noqa: BLE001
        return ""


def future_context_channel(runner: Any) -> str:
    """Which FUTURE-CONTEXT channel this deep runner declares (see adapters.FUTURE_CONTEXT_VIA_*).

    Read with ``getattr`` so DUCK-TYPED runners (the common case; most consumers never subclass
    ``DeepRunnerBase``) keep working: anything that does not declare a channel is a prose runner and
    gets exactly today's behaviour. Never raises.
    """
    try:
        ch = getattr(runner, "future_context_channel", FUTURE_CONTEXT_VIA_OUTPUT)
        return ch if ch in (FUTURE_CONTEXT_VIA_OUTPUT, FUTURE_CONTEXT_VIA_FIELD) \
            else FUTURE_CONTEXT_VIA_OUTPUT
    except Exception:  # noqa: BLE001 — a weird runner attribute must never break a deep run
        return FUTURE_CONTEXT_VIA_OUTPUT


def normalize_future_context(res: DeepResult) -> DeepResult:
    """ONE seam, applied to EVERY DeepResult the moment a runner returns it: move the worker's
    FUTURE-CONTEXT bullets OUT of ``output`` and into ``future_context``.

    This is what makes payload corruption impossible by construction rather than by each consumer
    remembering to strip:

      * a FIELD-channel runner (code / JSON / patch generator) already put its bullets in
        ``future_context`` and left ``output`` a clean payload, so this is a no-op for it -- except
        that a worker which ignored the instruction and appended the delimiter anyway ALSO gets
        cleaned here, which is the whole point of doing it centrally;
      * an OUTPUT-channel (prose) runner ended its output with the delimited section: it is parsed
        into ``future_context`` and cut from ``output``.

    After this, ``output`` is the deliverable and ``future_context`` is the ONLY carrier of the
    bullets, so every downstream reader (the async card updater, the UI panel, the consumer's
    payload) reads exactly one place. Mutates and returns the same result object. Never raises.
    """
    try:
        if not isinstance(res, DeepResult):
            return res
        parsed = _parse_future_context(res.output)
        if not (getattr(res, "future_context", "") or "").strip() and parsed:
            res.future_context = parsed
        if parsed:
            # The delimiter is present in the payload: cut it, whatever the declared channel.
            res.output = _strip_future_context(res.output)
    except Exception:  # noqa: BLE001 — normalization must never break a deep run
        pass
    return res


CEILING_END_REASONS = ("wrapped_up_at_soft_limit", "stopped_at_hard_limit")   # what a runner says when its spend or time ceiling shaped the run


def mark_ceiling_stop(res: DeepResult) -> DeepResult:
    """The seam for a run a spend or time ceiling shaped (the runner's ``end_reason``): it is UNFINISHED, whatever its own ``met`` says.

    A session asked to wrap up at the soft limit reports what is done and left and returns as if it had finished; a run stopped at the hard limit comes back
    ``cancelled``, which the goal loop reads as a person's stop. Neither is a done task and neither is a person's cancel, so here the result is made unmet,
    not cancelled, and flagged ``ceiling_stop`` (the end reason), so the goal loop neither verifies it as done nor retries it past its ceiling, and the report is
    "incomplete" with what was done and how to continue. A run that raised a decision is left alone (the person's answer comes first). Never raises."""
    try:
        end = str(getattr(res, "end_reason", "") or "")
        if not end.startswith(CEILING_END_REASONS) or getattr(res, "decision_id", None) or getattr(res, "paused", False):
            return res
        res.ceiling_stop = end
        res.met = False
        res.cancelled = False
        if end.startswith("wrapped_up") and not res.error:
            res.error = ("The run reached its spend or time limit and wrapped up at a safe stopping point; it is not finished. What is done and what is left "
                         "is in its report; a reply continues the same session.")
    except Exception:  # noqa: BLE001 -- marking must never break a deep run
        pass
    return res


def deep_future_context(result: Any) -> str:
    """The FUTURE-CONTEXT bullets of one deep result, from the structured field with a fallback to
    parsing the output.

    The field is authoritative (``normalize_future_context`` fills it at the runner seam). The
    parse fallback covers a DeepResult built OUTSIDE that seam (e.g. a consumer that constructs one
    directly, or an older runner reflected back through a queue), so the card updater keeps learning
    in those paths too. Never raises.
    """
    try:
        fc = (getattr(result, "future_context", "") or "").strip()
        return fc or _parse_future_context(getattr(result, "output", None))
    except Exception:  # noqa: BLE001
        return ""


def _strip_future_context(output: Optional[str]) -> str:
    """Remove the worker's FUTURE-CONTEXT section from output destined for the USER.

    An OUTPUT-channel deep brief asks the worker to END its output with the
    ``FUTURE_CONTEXT_DELIMITER`` line plus bullets, which the async card updater learns from. That
    section is internal plumbing for learning, NOT part of the deliverable, so it must never reach
    the user. This cuts from the LAST delimiter occurrence to the end (symmetric with
    ``_parse_future_context``, which reads from that same point) and trims trailing whitespace.
    Returns the output unchanged when the delimiter is absent.

    It is applied ONCE, at the runner seam, by ``normalize_future_context`` -- so ``DeepResult.output``
    is already clean everywhere downstream. The remaining calls on the emit paths are a deliberate
    belt-and-braces net for a DeepResult that never passed through that seam. Never raises.
    """
    if not output or not isinstance(output, str):
        return output or ""
    try:
        idx = output.rfind(FUTURE_CONTEXT_DELIMITER)
        if idx < 0:
            return output
        return output[:idx].rstrip()
    except Exception:  # noqa: BLE001
        return output


# The lead line for a deep result the verifier did NOT confirm, whose own receipts say it changed
# nothing. Written by CODE, never by a model, and placed BEFORE the runner's own text so a reader
# cannot take that text as a record of completed work. Two real failures made this necessary (a
# chat eval, 2026-10-07): a generated program whose write matched no document, and one that wrote
# nothing at all, each ran, each verified not met for exactly that reason, and the turn still told
# the person the change was done. No em dash (brand voice of the first consumer, harmless here).
UNCONFIRMED_NO_CHANGE_LEAD = "Not confirmed as done, and nothing was changed."


def tool_landed_account(exec_record: Any) -> str:
    """The turn's own record of the changes its tool calls made, written by code from the execution facts.

    One line per acting tool call that succeeded (``ExecutionFact.succeeded``, set from the tool's own status), taken from the
    receipt the tool returned. Empty when no tool change landed. It is what ``keep_landed_work_reported`` holds a reply to, so a
    planner-tool turn gets the same guard a deferred run has: the reply may not deny a change this record shows was made. It reads
    no prose of the model. Never raises."""
    try:
        facts = getattr(exec_record, "facts", None) or []
        lines = [str(f.goal).strip() for f in facts if getattr(f, "succeeded", False) and str(getattr(f, "goal", "")).startswith("tool ")]
        if not lines:
            return ""
        # A write raised for a person's approval is not landed work, and a reply that says it is still waiting is telling the truth: the account lists it apart, so a check
        # of the reply against the account never reads that sentence as a denial of what landed, and a reply written from the account alone still says it.
        held = [str(f.goal).strip() for f in facts if HELD_PHASE in (getattr(f, "phases", None) or []) and str(getattr(f, "goal", "")).startswith("tool ")]
        waiting = ("\n\nAlso asked for, raised for the person's approval and NOT done yet (a reply that says these are waiting is correct):\n"
                   + "\n".join(f"- {line}" for line in held)) if held else ""
        return "Changes made this turn:\n" + "\n".join(f"- {line}" for line in lines) + waiting
    except Exception:  # noqa: BLE001 -- the account is a guard's input and must never break the reply
        return ""


#: The heading lines of the account ``tool_landed_account`` writes. The account is a note for the reply writer and its checks, never words for a person.
ACCOUNT_DONE_HEAD = "Changes made this turn:"
ACCOUNT_WAITING_HEAD = "Also asked for, raised for the person's approval and NOT done yet"


def is_landed_account(text: str) -> bool:
    """Whether ``text`` is the internal account ``tool_landed_account`` writes (its heading), which no person may be shown. Reads the fixed heading code wrote, not a model's words."""
    return str(text or "").lstrip().startswith(ACCOUNT_DONE_HEAD)


def plain_name(tool: str) -> str:
    """A tool's name as words a person reads: ``create_quest_goal`` as ``create quest goal``."""
    return " ".join(str(tool or "").replace("_", " ").split())


def plain_landed_reply(account: str) -> str:
    """The internal account as a plain reply in the person's terms: what was done, then what is waiting for their approval and is not done. Written by code from the
    account's own lines (a tool's name as words, no status text, no ids). An account that is not the internal one is returned as it is. Never raises."""
    import re
    try:
        if not is_landed_account(account):
            return account
        done, waiting = [], []
        into = done
        for line in str(account).splitlines():
            if line.startswith(ACCOUNT_WAITING_HEAD):
                into = waiting
                continue
            found = re.match(r"^\s*-\s*tool\s+([A-Za-z0-9_]+)", line)
            if found and plain_name(found.group(1)) not in into:
                into.append(plain_name(found.group(1)))
        done = [name for name in done if name not in waiting]
        parts = []
        if done:
            parts.append("Done: " + ", ".join(done) + ".")
        if waiting:
            parts.append("Waiting for your approval, not done yet: " + ", ".join(waiting) + ".")
        return " ".join(parts) or "Nothing was changed this turn."
    except Exception:  # noqa: BLE001 -- a fallback reply must never break the turn
        return "Nothing was changed this turn."


def receipts_reply(exec_record: Any) -> str:
    """The reply written by code from this turn's receipts, for a reply the verifier found claiming an action the record does not show. One line per tool call that succeeded
    (its receipt's first sentence, no ids), then plainly that nothing else was done. Never raises."""
    import re
    try:
        lines = []
        for fact in (getattr(exec_record, "facts", None) or []):
            goal = str(getattr(fact, "goal", "") or "")
            if getattr(fact, "succeeded", False) and goal.startswith("tool "):
                receipt = goal.split(":", 1)[1] if ":" in goal else goal[5:]
                first = re.split(r"(?<=[.!?])\s", receipt.strip(), maxsplit=1)[0]
                first = " ".join(re.sub(r"\b[a-z]+_[0-9a-f]{6,}\b", "", first).split())
                if first and first not in lines:
                    lines.append(first)
        done = ("Done this turn: " + " ".join(lines)) if lines else "Nothing was changed this turn."
        return f"{done}\n\nThe rest of what you asked for was not carried out, so I have not claimed it. Tell me to go ahead and I will do it."
    except Exception:  # noqa: BLE001 -- a fallback reply must never break the turn
        return "Part of what you asked for was not carried out, so I have not claimed it."


def unconfirmed_no_change_text(result: Any) -> str:
    """One deep result's text for the user, with the honesty gate for an unconfirmed no-change run.

    The verdict is STRUCTURED (``DeepResult.met``, written by the goal loop from the verifier's own
    verdict, false also when verification could not run) and so is the receipt
    (``DeepResult.changed_nothing``, set by the runner from its own bookkeeping). When a run both
    failed to verify and reports changing nothing, its output may not stand alone as the turn's
    result: the lead line above goes first. Nothing here reads the WORDS of the output (hard rule
    #3); it is the pair of structured facts that decides. A run whose own text already states that
    nothing changed (``DeepResult.states_no_change``, again a structured field) gets no second
    statement of the same fact. Never raises.
    """
    text = _strip_future_context(getattr(result, "output", None))
    try:
        if text and not getattr(result, "met", False) and \
                getattr(result, "changed_nothing", False) and \
                not getattr(result, "states_no_change", False):
            return f"{UNCONFIRMED_NO_CHANGE_LEAD}\n\n{text}"
    except Exception:  # noqa: BLE001 — the honesty note must never break the reply
        return text
    return text


def _future_context_for_display(results: Any) -> str:
    """Collect the FUTURE-CONTEXT bullets across deep results into ONE display string for the user.

    This is the same section the async card updater learns from (see ``_parse_future_context``),
    surfaced so a consumer can show it as an expandable "what I'll remember for next time" panel on
    a deep-output message. Drops the worker's "(none)" placeholder so an empty section yields "" (the
    UI then shows nothing). Returns "" when there is nothing worth showing. Never raises.
    """
    try:
        parts: List[str] = []
        for d in (results or []):
            section = deep_future_context(d)
            if not section:
                continue
            # Drop pure "(none)" placeholders; keep real bullets verbatim.
            kept = [ln for ln in section.splitlines()
                    if ln.strip().lower().lstrip("- ").strip() not in ("(none)", "none", "")]
            if kept:
                parts.append("\n".join(kept))
        return "\n".join(parts).strip()
    except Exception:  # noqa: BLE001
        return ""


def card_update_store(assembler: Any) -> Optional[Any]:
    """Return the underlying card store that exposes the card-update API, or None. Never raises.

    GENERIC capability detection (no hardcoded ``FileContextStore`` type check): an object is
    card-update-capable when it exposes callable ``update_card`` AND ``add_content``. The wired
    ``context_assembler`` may BE such a store, or may be a composite/hybrid that wraps one, so this
    unwraps the known wrapper shapes (a ``CompositeContextAssembler``'s ``_assemblers`` list, a
    ``HybridContextAssembler``'s ``_keyword``/``_vector`` arms) and returns the first capable inner
    store it finds. Returns None when nothing card-update-capable is reachable.
    """
    from hubofhubs.api import find_assembler

    def _is_capable(obj: Any) -> bool:
        return bool(obj is not None
                    and callable(getattr(obj, "update_card", None))
                    and callable(getattr(obj, "add_content", None)))

    return find_assembler(assembler, _is_capable)
