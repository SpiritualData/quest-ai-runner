"""CURRENT, live: the real orchestrator the way production builds it (the claude CLI backend on the cheapest tier, the standard
planner, the real tool catalogue on the world of ``world.json``, the fixture web), and the real ``send`` command with a real
model. PAID in subscription calls: it spends Claude Code subscription time through ``claude -p``, no API dollars. Stay on the
staged ladder of esoi/metric-run-policy.md and always pass ``--max-calls``. ``QAR_EVAL_MODEL`` picks the planner tier (default
haiku). ``QAR_E2E_TRANSCRIPTS=<directory>`` also saves one small JSON transcript per case there (``end_to_end/transcript.py``);
unset (the default), the turn runs exactly as before."""
PAID = True
import contextlib
import os

import esoi

import offline_orchestrator
import live_arm
from end_to_end import drive, transcript


def build(meter, route_arm=""):
    """``route_arm`` (a variant of this arm: ``qar_live@route_arm=examples_classifier``) selects that implementation of Route a Request for every turn of the run through ESOI's
    ``override``, the same cascade a deployment's choice goes through; unset, the selection cascade decides (the harness default pins ``planner_derived``)."""
    tier = os.environ.get("QAR_EVAL_MODEL", "haiku")
    ack_provider, _model = live_arm.build(meter, "subscription")

    def turn(case):
        if case["kind"] == "terminal":
            return drive.run_terminal(case, lambda: ack_provider)
        world = drive.new_world(case)
        orch = offline_orchestrator.build_offline_orchestrator(meter, registry=world.registry, planner_tier=tier)
        orch.web = world.web
        where = transcript.target_dir()
        with (esoi.override("route-a-request", str(route_arm), scope="quest_ai_runner") if route_arm else contextlib.nullcontext()):
            if where is None:
                return drive.run_with(case, world, orch)
            return transcript.record_turn(case, world, orch, meter, lambda: drive.run_with(case, world, orch), where)
    return turn
