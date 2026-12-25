"""CURRENT: the live loop. A correction is observed in the real ``FeedbackLedger``; the run's receipt
(``record_run_account`` with the real ``guidance_writer_for`` and ``GuidanceCardManager``) turns a standing
one into a guidance card; the next turn's guidance is chosen from the real ``UniversalGuidanceProvider`` and rendered the way a run is given it.
Zero model calls."""
import os
import tempfile

from quest_ai_runner.intelligence.higher_mind.guidance.selection import guidance_block, selected_cards
from quest_ai_runner.intelligence.higher_mind.guidance.guidance_card_manager import GuidanceCardManager, relevance_filter
from hubofhubs.api import UniversalGuidanceProvider
from hubofhubs.api import FeedbackLedger, guidance_writer_for, record_run_account


def build(meter):  # noqa: ARG001
    def replay(steps):
        root = tempfile.mkdtemp(prefix="qar_feedback_loop_")
        cards_dir = os.path.join(root, "cards")
        os.makedirs(cards_dir)
        ledger = FeedbackLedger(os.path.join(root, "ledger.json"))
        writer = guidance_writer_for(GuidanceCardManager(cards_dir=cards_dir))
        provider = UniversalGuidanceProvider(cards_dir=cards_dir, manager_factory=GuidanceCardManager, relevance_filter=relevance_filter)
        turns, count = [], 0
        for step in steps:
            if step["op"] == "correct":
                count += 1
                item_id = f"n{count}"
                ledger.observe(card_id="quest_a", source="note", item_id=item_id, text=step["text"],
                               author="A person", location=step.get("location", ""))
                ref = f"r{count}"
                record_run_account(ledger, card_id="quest_a", offered=[(ref, "note", item_id)],
                                   dispositions={ref: [tuple(d) for d in step["dispositions"]]},
                                   guidance_writer=writer)
            else:
                turns.append(guidance_block(selected_cards(provider, step["message"], {"quest_id": "quest_a"}, 5, 30)))
        return {"turns": turns}
    return replay
