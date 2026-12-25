"""With the request flow on, the package and a chat turn, a queued task and a terminal turn load nothing of the old request loop."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def test_the_request_flow_loads_no_module_of_the_old_loop(tmp_path):
    env = {**os.environ, "QAR_ONE_REQUEST_FLOW": "1", "QAR_TOOL_LEDGER_DIR": str(tmp_path / "ledger"), "QAR_TRAIL_DIR": str(tmp_path / "trails"),
           "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}
    run = subprocess.run([sys.executable, "-m", "tests.mind_free_probe"], cwd=Path(__file__).resolve().parents[1], env=env, capture_output=True, text=True,
                         timeout=120, check=False)
    assert run.returncode == 0, run.stderr[-3000:]
    found = json.loads(run.stdout.strip().splitlines()[-1])
    assert found["ran"] == {"imported": "ok", "chat": "answered", "task": "done", "terminal": "deep"}
    assert not found["loaded"], found["loaded"]
