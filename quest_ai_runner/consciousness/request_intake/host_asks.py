"""What waits for the person's yes at a terminal or channel: shown under the reply, and run once when their next message is yes.

Role: the host edge of ``Means.hold``. The person's next message answers it: yes runs exactly the calls that were shown, no drops them, and any other message
leaves them undone, so a later yes to something else never runs them. Only the person's own whole message is read, never anything a model wrote."""
from __future__ import annotations

import threading
import uuid
from typing import Callable, Dict, List, Optional, Tuple

from quest_ai_runner.body.hands.system_operations.entries import Held, Means, Turn
from quest_ai_runner.body.hands.system_operations.quest_operations import carry_out_approved

#: Where a held call is answered, as the flow's words about it say.
ASKED_HERE = "here, by typing yes"
PROMPT = "Type yes to do it now, or no. Any other message leaves it undone."
Key = Tuple[str, str]      # conversation, sender


class PendingAsks:
    """A class because it keeps what each person in each conversation has been asked and not yet answered."""

    def __init__(self):
        self.waiting: Dict[Key, List[Held]] = {}
        self.lock = threading.Lock()

    def take(self, key: Key, words: str) -> Tuple[Optional[bool], List[Held]]:
        """(True for yes, False for no, None otherwise; the calls that were waiting). They stop waiting whatever the message says."""
        with self.lock:
            held = self.waiting.pop(key, [])
        answer = {"yes": True, "no": False}.get(words.strip().strip(".!").casefold())      # standards-waive: no-word-list the person's answer to a yes or no prompt
        return (answer if held else None), held

    def holder(self, new: List[Held]) -> Callable[[Held], str]:
        """``Means.hold`` for one turn, collecting into ``new``."""
        def hold(held: Held) -> str:
            new.append(held)
            return uuid.uuid4().hex
        return hold

    def keep(self, key: Key, new: List[Held], reply: str = "") -> str:
        """Start waiting on ``new`` and give ``reply`` with what the person is shown under it. What the reply already says whole is not said twice."""
        with self.lock:
            self.waiting[key] = list(new)
        said = " ".join(reply.split())
        unsaid = [held.words for held in new if " ".join(held.words.split()) not in said]
        return "\n\n".join(part for part in (reply, *unsaid, PROMPT) if part).strip()


def run_approved(means: Means, held: List[Held], person: str, words: str) -> str:
    """Run the calls the person said yes to, once each, and say what came of each."""
    said = []
    for one in held:
        receipt = carry_out_approved(means, one.operation, dict(one.inputs), person, one.quest_id, Turn(message=words))
        said.append(receipt.said if receipt.state in ("done", "already_so", "handed_on") else f"Not done: {receipt.why}")
    return " ".join(said)
