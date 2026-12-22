"""``digest-records-for-a-need:digest_by_need``: a need reads a large body of the person's records one group at a time, as sub-analyses, and receives cited findings.

The engine is the hub's (``hubofhubs.api.digest_by_need``: windows, the sub-analysis prompt formed from the record of ``find-what-records-say-about-a-need``, the
id check, the cache, the caps and the reduce in code). What stays with QAR is the declaration that this class is the ``digest_by_need`` arm of its solution; a host
(the Quest backend) turns its own collections, notes and insights into ``SourceGroup`` values (``hubofhubs.api.digest_by_need.SourceGroup``).

The call (``digest_need``) takes the need as ``task_text`` and everything specific in ``meta``; the selected arm answers, so the call names no arm:

    quest_ai_runner.run("digest-records-for-a-need", {"task_text": need, "meta": {"source_groups": [SourceGroup(...)], "background": outcome}})

``meta`` keys: ``source_groups`` (required), ``background``, ``need_key``, ``cache`` and any cap of ``DEFAULTS`` by name. The answer is the hub's
``AssembledContext`` (the reduced text, the cited record ids with their titles, and the coverage of every group).
"""
from __future__ import annotations

from esoi import implementation
from hubofhubs.api import digest_by_need as hub

DEFAULTS = hub.DEFAULTS
windows_of = hub.windows_of


@implementation("digest-records-for-a-need", "digest_by_need", scope="quest_ai_runner")
class DigestByNeed(hub.DigestByNeed):
    """The hub's digest by need (module docstring); the model is a constructor need (the ``call-a-vendors-model`` seat)."""
    REQUIRES = ()
