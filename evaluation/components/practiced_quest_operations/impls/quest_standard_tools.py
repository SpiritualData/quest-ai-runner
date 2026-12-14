"""CURRENT: the wording arm (the hub's ``DeclaredOperations``, TF-IDF over ``when``/``examples``). Zero model calls, no network."""
from quest_ai_runner.body.muscle_memory.standard_operations import QuestPracticedOperations


def build(meter):  # noqa: ARG001
    arm = QuestPracticedOperations(None, None)

    def recall(request):
        fits = arm.recall(request, 1)
        return fits[0]["name"] if fits else ""

    return recall
