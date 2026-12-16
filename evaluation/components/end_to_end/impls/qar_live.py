"""CURRENT, live: the real orchestrator the way production builds it (the claude CLI backend on the cheapest tier, the standard
planner, the real tool catalogue on the world of ``world.json``, the fixture web), and the real ``send`` command with a real
model. PAID in subscription calls: it spends Claude Code subscription time through ``claude -p``, no API dollars. Stay on the
staged ladder of esoi/metric-run-policy.md and always pass ``--max-calls``. ``QAR_EVAL_MODEL`` picks the planner tier (default
haiku). ``QAR_E2E_TRANSCRIPTS=<directory>`` also saves one small JSON transcript per case there (``end_to_end/transcript.py``);
unset (the default), the turn runs exactly as before."""
PAID = True
import os

import offline_orchestrator
import live_arm
from end_to_end import drive, transcript


def build(meter):
    tier = os.environ.get("QAR_EVAL_MODEL", "haiku")
    ack_provider, _model = live_arm.build(meter, "subscription")

    def turn(case):
        if case["kind"] == "terminal":
            return drive.run_terminal(case, lambda: ack_provider)
        world = drive.new_world(case)
        orch = offline_orchestrator.build_offline_orchestrator(meter, registry=world.registry, planner_tier=tier)
        orch.web = world.web
        orch.cfg.route_by_path = os.environ.get("QAR_E2E_ROUTE_BY_PATH", "1") != "0"      # a deployment runs with QAR_ROUTE_BY_PATH=1: the path is asked first and a documentation question reads the documentation
        where = transcript.target_dir()
        if where is None:
            return drive.run_with(case, world, orch)
        return transcript.record_turn(case, world, orch, meter, lambda: drive.run_with(case, world, orch), where)
    return turn
