"""QAR's way to build the hub's MCP write adapter (``hubofhubs.api.MCPWriteAdapter``): the adapter reads no environment, so the executable search
path of the lane's process (``PATH``) is handed over here, once, for every place QAR builds one."""
from __future__ import annotations

from typing import Any

from hubofhubs.api import MCPWriteAdapter

from quest_ai_runner.body.configuration.runtime_settings import process_environment


def write_adapter_for(spec: Any) -> MCPWriteAdapter:
    """The write adapter of one connected server: its alias, its connection spec and its write allowlist, run on the lane's ``PATH``."""
    return MCPWriteAdapter(alias=spec.alias, spec=spec, writable_tools=spec.writable_tools, search_path=process_environment().get("PATH"))
