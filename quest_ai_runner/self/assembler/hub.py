"""QAR is Quest's connector to the hub of hubs: this is the one place QAR meets ``hubofhubs`` at startup.

``hubofhubs`` (the ``hubofhubs`` package of the ai-hub-of-hubs-structure repository) is a required dependency. QAR is a *child*
of the hub: ``child()`` is an ``esoi`` Assembler for scope ``quest_ai_runner`` whose parent is the hub's own. The layers, highest
first: what the caller passes, QAR's own ``selected`` arms (the ``solutions.csv`` files of the records tree in a checkout, ``esoi_selection.json`` in an
installed copy), then the hub's defaults. QAR states only what differs from the hub, and each difference carries the ids of QAR's
own problems, ideals or metrics in ``esoi/overrides.csv`` (rule S35). The differences are the ``store-and-find-cards`` seat and the
``call-a-vendors-model`` seat, whose selected arm is QAR's router (``providers.routed``: the hub's MultiProvider with QAR's prefix table,
limit message and spend tagging); the vendor arms under it are the hub's own, built by ``make_provider`` below.

QAR provides its own router for the ``call-a-vendors-model`` seat and its own search member for ``search-the-web``, so it passes those in
``provided`` (the hub's default arms of both are not used by QAR).
"""
from __future__ import annotations

import dataclasses
import functools
import inspect
import os
from pathlib import Path
from typing import Any, Mapping, Optional

import hubofhubs
from esoi import Assembler, Assembly, AssemblyConfig

from quest_ai_runner.intelligence.subconscious.cards_from_files import context_card_builder
from quest_ai_runner.body.internal_context.card_store.hub_card_store import CardRepositoryStore

SCOPE = "quest_ai_runner"
CARD_STORE = "store-and-find-cards"
CARD_REPOSITORY = "qar-card-repository"  # the name of QAR's arm; QAR's records select it, this only names it for tests and logs
PACKAGE_DIR = Path(__file__).resolve().parents[2]
SELF_DECLARING = ("quest_ai_runner.self.respond",
                  "quest_ai_runner.intelligence.mind.context_intake.attachments",
                  "quest_ai_runner.intelligence.mind.response_writer.interim_policy",
                  "quest_ai_runner.intelligence.mind.planner.message_routing",
                  "quest_ai_runner.intelligence.mind.area_mind",
                  "quest_ai_runner.intelligence.mind.planner.area_take_in_the_world",
                  "quest_ai_runner.consciousness.ways_in",
                  "quest_ai_runner.body.area_body",
                  "quest_ai_runner.intelligence.critical_thinking.area",
                  "quest_ai_runner.intelligence.nervous_system.area",
                  "quest_ai_runner.intelligence.higher_mind.objectives.area",
                  "quest_ai_runner.intelligence.higher_mind.guidance.guidance_card_manager",
                  "quest_ai_runner.self.area_integrity",
                  "quest_ai_runner.world.tools.web_search.area",
                  "quest_ai_runner.intelligence.subconscious.area_context_retriever",
                  "quest_ai_runner.intelligence.subconscious.context_retriever.retrieval_assembler",
                  "quest_ai_runner.intelligence.subconscious.cards_from_files.qar_topic_bootstrap")


def declaring_modules() -> tuple:
    """Every module of QAR that declares a solution: each solution's ``interface.py`` beside its code, and the few modules that declare one in the file that does its work."""
    interfaces = sorted("quest_ai_runner." + ".".join(p.relative_to(PACKAGE_DIR).with_suffix("").parts) for p in PACKAGE_DIR.rglob("interface.py"))
    return (*interfaces, *SELF_DECLARING)


@functools.lru_cache(maxsize=1)
def child() -> Assembler:
    """QAR's Assembler, a child of the hub's. It reads the packaged snapshot (``esoi_selection.json``) everywhere, a checkout included:
    reading the records instead makes the first call in a process evaluate every solution's leaderboard and lock evidence (seconds to
    tens of seconds of CPU on the caller's thread). Evaluation belongs to the ``esoi`` commands and tests that regenerate the snapshot."""
    return Assembler(SCOPE, PACKAGE_DIR, records=None, parent=hubofhubs.assembler(), modules=declaring_modules())


def register_with_hub() -> None:
    """Make QAR's arms known to the hub (importing the adapter, above, declares ``qar-card-repository``). Safe to call twice.

    The Assembler imports the other declaring modules when something first asks it for a solution, not here: they include the request loop's."""
    context_card_builder.set_cards_from_files_factory(cards_from_files)


def seats() -> list:
    """The solution ids the hub declares: the seats QAR assembles through the hub (QAR's other records are not hub seats)."""
    return hubofhubs.assembler().visible()


def assemble(card_repository, *, provided=None, config=None) -> Assembly:
    """QAR's whole hub assembly: every hub seat built from QAR's choice, else the hub's default. ``card_repository`` is the option
    of QAR's ``store-and-find-cards`` arm. ``system.pending`` lists the seats nothing could build alone (QAR provides the model call itself).
    ``config`` adds a caller's selections, which beat QAR's own."""
    base = config or AssemblyConfig()
    options = {CARD_STORE: {"repository": card_repository}, **dict(base.options)}
    base = dataclasses.replace(base, options=options, selections={CARD_STORE: CARD_REPOSITORY, **dict(base.selections)})
    given = dict(provided or {})
    assembler = child()
    pending = {sid: line for sid, line in assembler.pending_needs(base, given).items() if sid in seats()}
    wanted = tuple(sid for sid in seats() if sid not in pending)
    built = assembler.assemble(dataclasses.replace(base, solutions=wanted), given)
    return Assembly(assembler, built.config, {sid: (built.objects[sid], built.reason_by_solution[sid], built.choices.get(sid),
                                                    built.implementations.get(sid)) for sid in built.objects}, pending)


def card_repository_of(card_repository):
    """The repository QAR's ``store-and-find-cards`` seat holds, obtained through the hub assembly. The same object comes back for QAR's own
    arm; an arm swapped in that keeps cards elsewhere has no repository, so the one passed in stands."""
    store = child().assemble(AssemblyConfig(solutions=(CARD_STORE,), selections={CARD_STORE: CARD_REPOSITORY},
                                                options={CARD_STORE: {"repository": card_repository}}))[CARD_STORE]
    return getattr(store, "repository", card_repository)


CARDS_FROM_FILES = "propose-cards-from-files"


def cards_from_files(provider, model=None):
    """The ``propose-cards-from-files`` arm QAR's records select (else the hub's default), built for ``provider`` and ``model``. The model is
    the caller's per call (a lane's own provider, which need not be a full hub ``ModelCalling``), so the arm is resolved through the
    Assembler and given the model it declares a need of, not assembled from a seat."""
    arm = child().resolve(CARDS_FROM_FILES)
    parameters = inspect.signature(arm).parameters
    kwargs = {name: provider for name, solution_id in child().needs_of(arm).items() if solution_id == CALL_A_MODEL}
    if "model" in parameters:
        kwargs["model"] = model
    return arm(**kwargs)


CALL_A_MODEL = "call-a-vendors-model"
VENDOR_KEY_VARIABLES = {"anthropic": "ANTHROPIC_API_KEY", "gemini": "GOOGLE_API_KEY", "openai": "OPENAI_API_KEY", "deepseek": "DEEPSEEK_API_KEY"}
THINKING_FLAGS = {"anthropic": "QAR_ANTHROPIC_THINKING", "deepseek": "DEEPSEEK_THINKING"}


def flag(environ: Mapping[str, str], variable: str) -> bool:
    return (environ.get(variable) or "").strip().lower() in ("on", "1", "true", "yes")


def make_provider(name: str, environ: Optional[Mapping[str, str]] = None) -> Any:
    """The hub's ``call-a-vendors-model`` arm ``name`` (anthropic, gemini, openai or deepseek), built by the hub assembly from ``environ``
    (default: the process environment): the arm's own ``ENVIRON`` fills the key and endpoint, so QAR states only what is its own:
    the thinking flags, and ``env_name``, which makes a missing key name its variable. A vendor whose key is not set is refused by
    the assembly with the remedy (``AssemblyError``): a caller that names one vendor lets that reach the person, and a caller that
    wants every vendor that can run uses ``providers_that_can_run``."""
    if name not in VENDOR_KEY_VARIABLES:
        raise ValueError(f"unknown model vendor {name!r}; choose one of {', '.join(VENDOR_KEY_VARIABLES)}")
    environ = os.environ if environ is None else environ
    options: dict = {"env_name": VENDOR_KEY_VARIABLES[name]}
    if name in THINKING_FLAGS:
        options["thinking"] = flag(environ, THINKING_FLAGS[name])
    config = AssemblyConfig(solutions=(CALL_A_MODEL,), selections={CALL_A_MODEL: name}, options={CALL_A_MODEL: options},
                            consumer_environ=dict(environ))
    return child().assemble(config)[CALL_A_MODEL]


def providers_that_can_run(names: Any, environ: Optional[Mapping[str, str]] = None) -> dict:
    """``{name: provider}`` for each vendor of ``names`` whose requirement of the environment is met. A vendor with no key is left
    out (its remedy is logged once at debug), so an assistant with one vendor's key is still built and a model of a vendor that is
    not there is simply not routable."""
    import logging
    from esoi import AssemblyError
    built: dict = {}
    for name in names:
        try:
            built[name] = make_provider(name, environ)
        except AssemblyError as unmet:
            logging.getLogger("quest_ai_runner.assembler").debug("model vendor %s is not available: %s", name, unmet)
    return built
