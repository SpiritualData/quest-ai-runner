"""FilesAdapter under QAR's settings: the hub's local file tree reader with the skip folders, grep limits and Quest key shape the
environment names (``body/configuration/file_reading_settings.py``). The reader itself is the hub's (``hubofhubs.api.FilesAdapter``)."""
from __future__ import annotations

from typing import Any, Optional

from hubofhubs.api import FileReadingSettings
from hubofhubs.api import FilesAdapter as HubFilesAdapter

from quest_ai_runner.body.configuration.file_reading_settings import file_reading_settings


class FilesAdapter(HubFilesAdapter):
    """The hub's ``FilesAdapter`` whose ``settings`` default to what QAR's environment describes (a caller may pass its own)."""

    def __init__(self, root: str, *, settings: Optional[FileReadingSettings] = None, **kwargs: Any) -> None:
        super().__init__(root, settings=settings or file_reading_settings(), **kwargs)
