"""The interface of RunWatching: Protocols declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

import typing
from esoi import solution
from hubofhubs.api import RiskWatching


@solution("signal-risks-before-risky-steps", kind="event", entry="watch", example="delete the old backup folder")
@typing.runtime_checkable
class RunWatching(RiskWatching, typing.Protocol):
    """The hub's ``signal-risks-before-risky-steps`` interface: a digest of one step of a run in, at most one risk signal out. It never raises."""
