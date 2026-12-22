"""The hub's tier selector (``hubofhubs.api.RegistryTiers``) under the name QAR's record of ``choose-a-model-for-each-tier`` selects.

Nothing is added: the registry, its tier names and its pick of models are the hub's (``hubofhubs.api.ModelRegistry``), and QAR's table of calls and
tiers is registered with it once (``quest_ai_runner/__init__.py``, ``set_role_source``). The class is declared here only because a selected arm is
declared in the solution's own scope.
"""
from esoi import implementation
from hubofhubs.api import RegistryTiers as HubRegistryTiers


@implementation("choose-a-model-for-each-tier", "model_registry")
class RegistryTiers(HubRegistryTiers):
    """The hub's tier selector, selected by QAR."""
