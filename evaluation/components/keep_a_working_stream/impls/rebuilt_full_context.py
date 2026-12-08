"""ALTERNATIVE: the same per-step planner with the reference note switched off (``planner_abbreviate_repeat_context`` false), so
every step re-sends the transcript and context block. The comparison arm of ``mind``; real model calls."""
from keep_a_working_stream.impls import mind


def build(meter):
    return mind.build(meter, abbreviate=False)
