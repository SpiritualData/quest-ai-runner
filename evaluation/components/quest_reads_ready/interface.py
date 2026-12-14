"""The scripted-turn check for a Neural Pathways arm. Every arm is ONE function with this signature:

    run_case(kind) -> (ok: bool, note: str)

``kind`` names one scripted scenario (see ``build_cases.py``); the function drives a real ``Orchestrator.run()`` with a scripted planner and tool
registry and returns whether the scenario's structural proof holds. An implementation module in ``impls/`` exposes ``build(meter) -> run_case``.
"""
