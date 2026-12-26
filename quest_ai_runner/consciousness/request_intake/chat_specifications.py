"""What is specified for the quest a chat is on, handed to the hub's request flow so that nobody has to say a thing twice or ask for it to be kept.

Role: it binds the hub's Specify what work settles to Quest. The hub decides what bears on the request and what is worth keeping; Quest's own rules decide what may be written. A chat others read, one
on no quest, and a plan that opens no records go without it, and a plan that changes nothing only reads. Where their changes wait for a yes, and after a queued task, what is worth keeping is put up for one."""
from __future__ import annotations

from typing import Any, Callable, Mapping, Optional

from hubofhubs.api import OneReadingThenTheWriter, Specified, ViaVendor

from quest_ai_runner.body.internal_context.quest.quest_specification_draft import QuestSpecificationDraft
from quest_ai_runner.body.internal_context.quest.quest_specifications import QuestSpecifications

#: How long a finished reply waits to know whether there is anything to keep. The reading runs beside the reply and is mostly done before it; when there is something, the hub waits until it is written.
WAIT_SECONDS = 12.0


def specified_for(quest_id: str, client: Any, vendor: Any, tiers: Mapping[str, str], name: str = "", vision: str = "", reads_only: bool = False, wait_seconds: float = WAIT_SECONDS,
                  hold: Optional[Callable[[Any], str]] = None, told: Callable[[str, str], None] = lambda reference, words: None, found: bool = False) -> Optional[Specified]:
    """The specification of the quest, or None where there is no quest or this deployment can't open its specification. ``tiers`` gives the model of each tier
    the hub reads with. ``hold`` files a call for the person's yes, and ``told`` is given the id of the ask and its words; ``found`` says that it was found by work done for them."""
    if not quest_id or not all(callable(getattr(client, need, None)) for need in ("get_spec", "create_spec_record", "edit_spec_record")):
        return None
    asking = ViaVendor(vendor, chooser=None, tiers=tiers)
    return Specified(OneReadingThenTheWriter(ask=lambda prompt, tier: str(asking.ask(prompt, tier))), QuestSpecifications(client, quest_id, name, vision), reads_only=reads_only, wait_seconds=wait_seconds,
                     draft=(lambda: QuestSpecificationDraft(client, quest_id, name, vision, hold, told, found)) if hold is not None else None)
