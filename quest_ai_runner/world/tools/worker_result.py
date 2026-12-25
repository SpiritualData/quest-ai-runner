"""What a worker returned, made uniform before anyone reads it: its notes for later moved off the deliverable, and a run that a ceiling shaped marked unfinished.

Role: the one seam between a deep runner and whatever reads its ``DeepResult``. No model is called."""
from __future__ import annotations

from typing import Any, Optional

from hubofhubs.api import FUTURE_CONTEXT_VIA_FIELD, FUTURE_CONTEXT_VIA_OUTPUT
from hubofhubs.api import DeepResult

from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import FUTURE_CONTEXT_DELIMITER


def parse_future_context(output: Optional[str]) -> str:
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


def cut_future_context(output: Optional[str]) -> str:
    """Remove the worker's FUTURE-CONTEXT section from output destined for the USER.

    An OUTPUT-channel deep brief asks the worker to END its output with the
    ``FUTURE_CONTEXT_DELIMITER`` line plus bullets, which the async card updater learns from. That
    section is internal plumbing for learning, NOT part of the deliverable, so it must never reach
    the user. This cuts from the LAST delimiter occurrence to the end (symmetric with
    ``parse_future_context``, which reads from that same point) and trims trailing whitespace.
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
        parsed = parse_future_context(res.output)
        if not (getattr(res, "future_context", "") or "").strip() and parsed:
            res.future_context = parsed
        if parsed:
            # The delimiter is present in the payload: cut it, whatever the declared channel.
            res.output = cut_future_context(res.output)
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
        return fc or parse_future_context(getattr(result, "output", None))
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
