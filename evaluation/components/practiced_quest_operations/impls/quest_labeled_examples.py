"""The labeled-examples arm (the hub's ``LabeledExamples``), run against the embedded local Qdrant with QAR's default local embedder (fastembed, an
ONNX model that runs with no network once its weights are cached). No model call."""
from quest_ai_runner.body.muscle_memory.labeled_examples_store import QuestLabeledExamples


def build(meter):  # noqa: ARG001
    arm = QuestLabeledExamples(None, None, collection="eval_practiced_operation_examples")

    def recall(request):
        fits = arm.recall(request, 1, leave_out=[request])      # leave-one-out: a request that is also an example (declared, grown or learned) never answers for itself
        return fits[0]["name"] if fits else ""

    return recall
