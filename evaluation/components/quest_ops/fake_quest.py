"""In-memory quest behind the real QAR tool catalog. No network, no Quest server, no deep run."""
import copy
import os

import common  # noqa: F401

INITIAL = {
    "current_state": "Runs 10K in 58 minutes, three runs a week.",
    "goals": [],
    "outcomes": [],
    "habits": [],
    "experiments": [{"id": "rq_sleep", "question": "Does stretching before bed improve my sleep?",
                     "status": "experimenting", "conclusion": "", "hypotheses": []}],
}


class FakeQuest:
    quest_id = "quest_eval"

    def __init__(self):
        self.state = copy.deepcopy(INITIAL)
        self.calls = []  # (tool, args) for every handler invoked, in order
        self.registry = self._build_registry()

    def record_text(self):
        """The quest's current record as text: the context the app hands the planner, and what the real ``find_quest`` read returns."""
        s = self.state
        lines = ["Quest record (current):", f"Current state: {s['current_state']}"]
        lines += [f"Goal: {g.get('title')} ({g.get('period')})" for g in s["goals"]]
        lines += [f"Habit: {h.get('name')}" for h in s["habits"]]
        lines += [f"Measurable outcome: {o.get('text')}" for o in s["outcomes"]]
        lines += [f"Experiment {e['id']}: {e['question']} [{e['status']}]" for e in s["experiments"]]
        return "\n".join(lines)

    def reset(self):
        self.state = copy.deepcopy(INITIAL)
        self.calls = []

    def _build_registry(self):
        from quest_ai_runner.world.tools.tools import build_tool_registry
        env = dict(os.environ, QUEST_BASE_URL=common.OFFLINE_QUEST_URL, QUEST_API_KEY="offline-eval")
        registry = build_tool_registry(env)
        self.mutating = {name for name in registry.names() if getattr(registry.get(name), "mutates", False)}   # the catalogue's own word for a write
        for name in registry.names():
            spec = registry.get(name)
            spec.handler = self._handler(name)
        return registry

    def _handler(self, name):
        def handle(args, ctx):  # noqa: ARG001
            args = {k: v for k, v in dict(args).items() if k != "quest_id"}
            self.calls.append((name, args))
            s = self.state
            if name == "create_quest_goal":
                s["goals"].append(args)
            elif name == "update_quest_current_state":
                s["current_state"] = args.get("value", "")
            elif name == "add_quest_measurable_outcome":
                s["outcomes"].append(args)
            elif name == "create_quest_habit":
                s["habits"].append(args)
            elif name == "create_quest_experiment":
                s["experiments"].append(dict(args, id=f"rq_{len(s['experiments']) + 1}", status="open"))
            elif name == "update_quest_experiment":
                for e in s["experiments"]:
                    if e["id"] == args.get("research_question_id"):
                        e.update({k: v for k, v in args.items()
                                  if k not in ("research_question_id", "user_asked_for_this_field")})
            elif name == "delete_quest_experiment":
                if args.get("confirm_delete"):
                    s["experiments"] = [e for e in s["experiments"]
                                        if e["id"] != args.get("research_question_id")]
            elif name == "find_quest":   # a read the real catalogue has: it answers with the record, so a lookup does not dead-end in "not available"
                return self.record_text()
            elif name == "find_quest_experiments":
                q = (args.get("query") or "").lower()
                rows = [e for e in s["experiments"] if not q or any(w in e["question"].lower() for w in q.split())]
                return "\n".join(f"{e['id']}: {e['question']} [{e['status']}] {e.get('conclusion', '')}"
                                 for e in rows) or "no experiments"
            else:
                return f"{name}: not available in this offline world"
            return f"ok: {name}"
        return handle

    def mutations(self):
        """Tool calls that wrote: the tools the catalogue marks as mutating. A read (the experiment finder, a spec read, a list) is never a write."""
        return [(n, a) for n, a in self.calls if n in self.mutating]


WORLD = FakeQuest()
