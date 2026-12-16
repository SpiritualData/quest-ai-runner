"""Install a lane as the operating system's own login service: one command, any machine.

``quest-ai-runner lane install --config qar.toml`` writes the service definition and starts it:

* macOS: a LaunchAgent (``~/Library/LaunchAgents/<label>.plist``), loaded into the user's GUI session, so the
  lane starts at login and launchd restarts it when it exits. The lane runs as the user, so it reaches the
  user's own ``claude`` login and browser.
* Linux: a systemd user unit (``~/.config/systemd/user/<name>.service``), enabled and started
  (``Restart=always``, ten seconds apart, like the built-in supervisor).

``lane uninstall`` stops it and removes the file. A service manager does what the built-in supervisor does
(keep one ``poll`` alive) and also survives a reboot with no cron line, so where one exists this is the
recommended way to run a lane; ``lane start``/``ensure`` stay for machines without one.

The service's PATH is the PATH of the shell that ran ``install`` (with the directory of the ``claude`` found on
it), because a login service otherwise starts with a bare system PATH and the deep runner cannot find
``claude``: the most common reason a fresh lane claims a task and then fails it.

Rendering is pure (``render_launch_agent``, ``render_systemd_unit``) so tests check the files without a
service manager; ``install_service``/``uninstall_service`` take an injectable ``run`` for the same reason.
"""
from __future__ import annotations

import os
import plistlib
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence

__all__ = ["service_label", "service_path", "service_path_env", "render_launch_agent", "render_systemd_unit",
           "install_service", "uninstall_service"]

Run = Callable[[Sequence[str]], int]
LABEL_PREFIX = "org.quest-ai-runner"


def _slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", name).strip("-") or "default"


def service_label(name: str) -> str:
    """The launchd label / systemd unit stem for lane ``name``."""
    return f"{LABEL_PREFIX}.{_slug(name)}"


def service_path(name: str, platform: str = sys.platform, home: Optional[Path] = None) -> Path:
    """Where the service definition for lane ``name`` lives on this platform."""
    home = home or Path.home()
    if platform == "darwin":
        return home / "Library" / "LaunchAgents" / f"{service_label(name)}.plist"
    return home / ".config" / "systemd" / "user" / f"quest-ai-runner-{_slug(name)}.service"


def service_path_env(environ: Optional[Dict[str, str]] = None) -> str:
    """PATH for the service: the installing shell's PATH, plus ``claude``'s directory and the usual bins."""
    env = os.environ if environ is None else environ
    parts: List[str] = [p for p in (env.get("PATH") or "").split(os.pathsep) if p]
    claude = env.get("QAR_CLAUDE_PATH") or shutil.which("claude", path=env.get("PATH"))
    extra = [str(Path(claude).parent)] if claude else []
    extra += [str(Path.home() / ".local" / "bin"), "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]
    for p in extra:
        if p not in parts:
            parts.append(p)
    return os.pathsep.join(parts)


def render_launch_agent(name: str, command: Sequence[str], log_path: Path, working_dir: Path,
                        path_env: str) -> bytes:
    """The LaunchAgent plist: run ``command`` at login, keep it alive, log to ``log_path``."""
    return plistlib.dumps({
        "Label": service_label(name),
        "ProgramArguments": list(command),
        "WorkingDirectory": str(working_dir),
        "EnvironmentVariables": {"PATH": path_env, "PYTHONUNBUFFERED": "1"},
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 10,          # launchd's floor between restarts, matching the supervisor's delay
        "ProcessType": "Background",
        "StandardOutPath": str(log_path),
        "StandardErrorPath": str(log_path),
    })


def render_systemd_unit(name: str, command: Sequence[str], working_dir: Path, path_env: str) -> str:
    """The systemd user unit: ``Restart=always`` ten seconds apart, started with the user's session."""
    import shlex
    return (
        "[Unit]\n"
        f"Description=quest-ai-runner lane {name}\n"
        "After=network-online.target\nWants=network-online.target\n\n"
        "[Service]\nType=simple\n"
        f"ExecStart={shlex.join(list(command))}\n"
        f"WorkingDirectory={working_dir}\n"
        "Restart=always\nRestartSec=10\n"
        f"Environment=PATH={path_env}\nEnvironment=PYTHONUNBUFFERED=1\n\n"
        "[Install]\nWantedBy=default.target\n"
    )


def _default_run(argv: Sequence[str]) -> int:
    return subprocess.run(list(argv), check=False).returncode


def _quiet_run(argv: Sequence[str]) -> int:
    """For a call whose failure is expected and harmless (unloading a lane that is not loaded yet)."""
    return subprocess.run(list(argv), check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def install_service(name: str, command: Sequence[str], state_dir: Path, *, platform: str = sys.platform,
                    home: Optional[Path] = None, environ: Optional[Dict[str, str]] = None,
                    run: Run = _default_run) -> Path:
    """Write the service definition for lane ``name`` and (re)start it. Returns the file written.

    Idempotent: installing again replaces the definition and restarts the lane with it."""
    if platform != "darwin" and not platform.startswith("linux"):
        raise RuntimeError(f"lane install supports macOS and Linux, not {platform}; use `lane start` instead")
    state_dir.mkdir(parents=True, exist_ok=True)
    path = service_path(name, platform, home)
    path.parent.mkdir(parents=True, exist_ok=True)
    path_env = service_path_env(environ)
    if platform == "darwin":
        log_path = state_dir / "lane.log"
        path.write_bytes(render_launch_agent(name, command, log_path, state_dir, path_env))
        domain = f"gui/{os.getuid()}"
        unload = _quiet_run if run is _default_run else run                  # not loaded yet is fine, and silent
        unload(["launchctl", "bootout", f"{domain}/{service_label(name)}"])
        if run(["launchctl", "bootstrap", domain, str(path)]) != 0:
            raise RuntimeError(f"launchctl could not load {path}")
        run(["launchctl", "kickstart", "-k", f"{domain}/{service_label(name)}"])
    else:
        path.write_text(render_systemd_unit(name, command, state_dir, path_env))
        run(["systemctl", "--user", "daemon-reload"])
        if run(["systemctl", "--user", "enable", "--now", path.name]) != 0:
            raise RuntimeError(f"systemctl could not enable {path.name}")
        run(["systemctl", "--user", "restart", path.name])
    return path


def uninstall_service(name: str, *, platform: str = sys.platform, home: Optional[Path] = None,
                      run: Run = _default_run) -> bool:
    """Stop lane ``name``'s service and remove its definition. False when none was installed."""
    path = service_path(name, platform, home)
    if not path.exists():
        return False
    if platform == "darwin":
        run(["launchctl", "bootout", f"gui/{os.getuid()}/{service_label(name)}"])
    else:
        run(["systemctl", "--user", "disable", "--now", path.name])
    path.unlink()
    if platform != "darwin":
        run(["systemctl", "--user", "daemon-reload"])
    return True
