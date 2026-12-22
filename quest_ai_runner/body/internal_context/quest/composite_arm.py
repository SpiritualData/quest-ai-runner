"""The measured Quest stack of quest-context: the hub's parallel multi-source composite over the Quest context's own member adapters.

The composite itself is the hub's (``read-from-a-connected-source:composite``); this declaration only names it as the arm of ``quest-context`` that the metric selects
(``evaluation/components/retrieval/impls/composite.py`` measures it), so the selected default is a class that can be loaded."""
from esoi import implementation

from hubofhubs.api import CompositeRetrievalAdapter


@implementation("quest-context", "composite")
class QuestComposite(CompositeRetrievalAdapter):
    """The hub's composite, built over the members the Quest context supplies (files and the cached database rows)."""
