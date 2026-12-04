"""PrivateLinkWebResearch: a live-web adapter that falls back to a PRIVATE link reader.

``WebResearchAdapter.fetch`` can only open what the public internet can: a Google Doc, Sheet,
Slides or Drive file that is not shared with "anyone with the link" fails with ``not_shared``. A
consumer that has somewhere able to open it AS THE REQUESTING PERSON (the ``link`` operation of a
``serve-files`` server, see ``google_link_reader``) wraps its web adapter in this class, per turn,
with a ``private_link_reader`` closure bound to that person.

The fallback is structural: after a Google link fails publicly, the reader is asked, whatever the
planner chose, so the model needs no extra read key and cannot forget to use it. The model sees one
ordinary ``web_page`` read that worked, or the reader's own ``LINK NOT READ [reason]`` sentence
(for example "not shared with your account"). A private result is never written to the shared web
cache: it belongs to one person.

Everything else (search, backend name, describe, ...) is the wrapped adapter's own.
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Optional, Sequence

from quest_ai_runner.body.internal_context.adapters_values import Observation
from quest_ai_runner.world.tools.web_search.google_link_reader import parse_google_link

log = logging.getLogger("quest-ai-runner.private-link-web")

#: ``(url, *, full, part, focus) -> Observation | None``. ``None`` means "I cannot read links here",
#: so the next reader (or the public error) stands.
PrivateLinkReader = Callable[..., Optional[Observation]]


class PrivateLinkWebResearch:
    """Wrap a web adapter so a Google link that cannot be read publicly is read privately."""

    def __init__(self, web: Any, readers: Sequence[PrivateLinkReader]) -> None:
        self.web = web
        self.readers = list(readers)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.web, name)

    def fetch(self, url: str, *, focus: Optional[str] = None, fresh: bool = False,
              full: bool = False, part: Optional[int] = None) -> Observation:
        public = self.web.fetch(url, focus=focus, fresh=fresh, full=full, part=part)
        if public.kind != "error" or not self.readers or parse_google_link(url) is None:
            return public
        for reader in self.readers:
            try:
                private = reader(url, full=full, part=part, focus=focus)
            except Exception as exc:  # noqa: BLE001 - a reader must never break the loop
                log.warning("private link reader failed: %s", type(exc).__name__)
                continue
            if private is not None:
                return private
        return public


def local_link_reader(reader: Any, *, as_user: Optional[str] = None) -> PrivateLinkReader:
    """A ``PrivateLinkReader`` that runs ``reader`` (a ``GoogleLinkReader``) in this process, for a lane whose own machine holds the Google
    credential (``QAR_FILES_GOOGLE_CREDENTIALS``) instead of a ``serve-files`` server. ``as_user`` is the lane owner's verified address, never
    taken from chat text; with none, the reader's own service account fallback setting decides."""
    from quest_ai_runner.world.tools.file_reading.remote_files_adapter import link_observation

    def read(url: str, *, full: bool = False, part: Optional[int] = None, focus: Optional[str] = None) -> Optional[Observation]:
        answer = reader.read(url, as_user=as_user, full=bool(full), part=part, focus=focus)
        return link_observation(url, answer, focus, "google link")
    return read


def wrap_with_local_google_reader(web: Any, env: Any, *, as_user: Optional[str] = None) -> Any:
    """``web`` wrapped so a Google link it cannot open publicly is read with the credential this machine holds; ``web`` itself when none is
    configured (``QAR_FILES_GOOGLE_CREDENTIALS`` unset) or the reader cannot be built. Never raises."""
    if web is None or isinstance(web, PrivateLinkWebResearch):
        return web
    try:
        from quest_ai_runner.world.tools.web_search.google_link_reader import build_link_reader_from_env
        reader = build_link_reader_from_env(env)
    except Exception as exc:  # noqa: BLE001 - Google reading is optional; the web adapter alone still works
        log.warning("local Google link reader not built: %s", type(exc).__name__)
        return web
    return PrivateLinkWebResearch(web, [local_link_reader(reader, as_user=as_user)]) if reader is not None else web
