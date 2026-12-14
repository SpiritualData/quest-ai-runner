"""The practiced-operations recall function. Every arm is ONE function with this signature:

    recall(request) -> the name of the operation recalled first, or "" when nothing is recalled

An implementation module in ``impls/`` exposes ``build(meter) -> recall``, over Quest's declared operations
(``quest_ai_runner.body.muscle_memory.standard_operations.STANDARD_OPERATIONS``), with no registry filter (every tool is assumed wired).
"""
