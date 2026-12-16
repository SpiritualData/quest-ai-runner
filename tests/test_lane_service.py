"""lane install / uninstall: the service files it writes and the service-manager calls it makes."""
import plistlib
from pathlib import Path

from quest_ai_runner.consciousness.request_intake.lane_service import (
    install_service, render_launch_agent, render_systemd_unit, service_label, service_path, service_path_env,
    uninstall_service)

CMD = ["/venv/bin/python", "-m", "quest_ai_runner.consciousness.terminal.cli", "poll", "--config", "/x/qar.toml"]


def test_launch_agent_keeps_the_lane_alive_with_the_installing_path(tmp_path):
    data = plistlib.loads(render_launch_agent("x-qar", CMD, tmp_path / "lane.log", tmp_path, "/a:/b"))
    assert data["Label"] == service_label("x-qar") == "org.quest-ai-runner.x-qar"
    assert data["ProgramArguments"] == CMD and data["KeepAlive"] and data["RunAtLoad"]
    assert data["EnvironmentVariables"]["PATH"] == "/a:/b"
    assert data["StandardOutPath"] == str(tmp_path / "lane.log")


def test_systemd_unit_restarts_always(tmp_path):
    unit = render_systemd_unit("x-qar", CMD, tmp_path, "/a:/b")
    assert "Restart=always" in unit and "Environment=PATH=/a:/b" in unit
    assert "ExecStart=/venv/bin/python -m quest_ai_runner.consciousness.terminal.cli poll --config /x/qar.toml" in unit


def test_service_path_finds_claude(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    claude = bin_dir / "claude"
    claude.write_text("#!/bin/sh\n")
    claude.chmod(0o755)
    path = service_path_env({"PATH": "/usr/bin", "QAR_CLAUDE_PATH": str(claude)})
    assert path.split(":")[0] == "/usr/bin" and str(bin_dir) in path.split(":")


def test_install_and_uninstall_on_macos(tmp_path):
    calls = []
    run = lambda argv: calls.append(list(argv)) or 0
    path = install_service("x-qar", CMD, tmp_path / "state", platform="darwin", home=tmp_path,
                           environ={"PATH": "/usr/bin"}, run=run)
    assert path == service_path("x-qar", "darwin", tmp_path) and path.exists()
    assert any(c[:2] == ["launchctl", "bootstrap"] for c in calls)
    assert uninstall_service("x-qar", platform="darwin", home=tmp_path, run=run)
    assert not path.exists()
    assert not uninstall_service("x-qar", platform="darwin", home=tmp_path, run=run)


def test_install_on_linux_enables_the_unit(tmp_path):
    calls = []
    run = lambda argv: calls.append(list(argv)) or 0
    path = install_service("x-qar", CMD, tmp_path / "state", platform="linux", home=tmp_path,
                           environ={"PATH": "/usr/bin"}, run=run)
    assert path.name == "quest-ai-runner-x-qar.service"
    assert ["systemctl", "--user", "enable", "--now", path.name] in calls
