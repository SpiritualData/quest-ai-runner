"""The `projects` and `decide` subcommands: local projects under their owner's intents, and choices between designs."""
from __future__ import annotations

import json
from pathlib import Path


def _cmd_projects(args, log) -> int:
    """Show how each project stands with Quest; with ``--link PROJECT=INTENT --write`` send that one project's index. Returns the process exit code."""
    from quest_ai_runner import load_client
    from quest_ai_runner.intelligence.higher_mind.objectives.project_links import project_index, project_links, push
    indexes = [i for i in (project_index(root) for root in args.roots) if i]
    if not indexes:
        log.error("none of these folders holds an ESOI project (an esoi.toml with a top intent)")
        return 1
    client = load_client(args.config)
    overview = client.list_intents()
    if overview is None:
        log.error("Quest could not be read: %s", getattr(client, "last_error", ""))
        return 1
    for row in project_links(indexes, overview.get("intents") or []):
        where = f"{row['intent_name']} ({row['intent_id']})" if row["intent_id"] else "no intent"
        print(f"{row['project_id']}: {row['state']}, {where}; {row['solutions']} solutions; serves {row['serves'] or 'nothing named'}")
    if not args.link:
        return 0
    project, _, intent = args.link.partition("=")
    chosen = next((i for i in indexes if i["projectId"] == project.strip()), None)
    if chosen is None or not intent.strip():
        log.error("--link takes PROJECT=INTENT, for a project among the folders given")
        return 1
    if not args.write:
        print(f"Plan: link {project} to {intent} and send {len(chosen['solutions'])} solutions (version {chosen['version']}). Add --write to do it.")
        return 0
    result = push(client, intent.strip(), chosen)
    print(f"Linked {project} to {intent}." if result else f"Not linked: {getattr(result, 'detail', '')}")
    return 0 if result else 1


def _cmd_decide(args, log) -> int:
    """Choose between the designs in a file, or record how an earlier choice turned out. Returns the process exit code."""
    from quest_ai_runner.intelligence.critical_thinking import kept_decisions
    if args.outcome:
        ident, _, said = args.outcome.partition("=")
        if said not in ("yes", "no"):
            log.error("--outcome takes ID=yes or ID=no")
            return 1
        done = kept_decisions.record_outcome(ident, said == "yes")
        print(f"Recorded: {ident} {said}." if done else f"No decision is kept as {ident}.")
        return 0 if done else 1
    try:
        decision = json.loads(Path(args.file).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        log.error("the decision file could not be read: %s", error)
        return 1
    if not isinstance(decision, dict) or not decision.get("question"):
        log.error("the decision file needs a question")
        return 1
    from quest_ai_runner.body.configuration.cli_config import _config_from_env
    from quest_ai_runner.body.configuration.config import build_orchestrator
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.solution_consideration import ask_for
    cfg = _config_from_env(args.config)
    build_orchestrator(cfg)          # wraps the provider so each tier reaches its own model
    raters = [ask for ask in (ask_for(cfg.model_provider, tier) for tier in kept_decisions.RATER_TIERS) if ask]
    if not raters:
        log.error("this lane has no model provider")
        return 1
    print(kept_decisions.in_words(kept_decisions.decide(decision, raters)))
    return 0
