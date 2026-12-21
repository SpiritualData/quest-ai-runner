"""The interface of RecordsEditing: Protocols declared with ``@solution``. Importing this module runs nothing."""
from __future__ import annotations

from typing import Protocol
from esoi import solution
from hubofhubs.api import EsoiApplying


@solution("apply-changes-to-esoi-specifications", kind="event", entry="apply", example={"change": {}})
class RecordsEditing(EsoiApplying, Protocol):
    """The hub's ``apply-changes-to-esoi-specifications`` interface: apply a proposed edit to the ESOI records, wherever they live."""
