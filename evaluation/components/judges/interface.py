"""The judges function. Every solution is ONE function with this signature:

    judge(kind: str, args: dict) -> dict

The small judges (quest judge, sufficiency gate) each decide one narrow question; around it sits deterministic code that decides whether
the answer is usable. This component measures that deterministic half, with a SCRIPTED answer standing in for the model, so no model call
is made and the same labelled cases run in CI.

Kinds and the dict a solution returns:
  quest_rank       args {items, quests, home, fallback, raw} -> {"results": [[chosen, ranked], ...]}
  sufficiency      args {cards, executed}     -> {"pending": [labels still to fetch], "notice": bool}

An implementation module in ``impls/`` exposes ``build(meter) -> judge``. No solution here calls a model.
"""
