"""In-process transport: drive quest-backend's own FastAPI app through TestClient in THIS process.

Why: the dev server's models come from its .env at start and are shared by everyone using dev, so a
per-run model comparison cannot change them. With ``QUAL_INPROCESS=1`` every harness call (REST and
the chat stream) goes to the same app code in this process instead of over HTTP, against the same
dev database, with the tier models pinned for this run only:

    QUAL_INPROCESS=1 [QUAL_INPROCESS_MODEL=<model id>, default claude-haiku-5-5] <quest-backend python> runner.py run ...

Every call goes in-process, not just the chat: the dev server's in-memory caches would not see this
process's writes, so mixing transports would make snapshots read stale data.

Requirements and guards: the interpreter must be quest-backend's (it imports ``app``); the backend
checkout is ``QUAL_BACKEND_DIR`` (default: a sibling ``quest-backend``); its ``ENVIRONMENT`` must be
development and its Mongo on this machine, or this module refuses to load. The harness's own dev
API key authenticates exactly as over HTTP. Requests are serialized (one TestClient), so run with
``--workers 1``. The app's startup hooks are NOT run (no schedulers or pollers start here).
"""
import asyncio
import contextlib
import json
import os
import sys
import threading
import time
from pathlib import Path

BACKEND_DIR = Path(os.environ.get("QUAL_BACKEND_DIR")
                   or Path(__file__).resolve().parents[4] / "quest-backend")
TIERS = ("fast", "balanced", "quality", "science", "best")
LOCK = threading.RLock()  # serializes requests; held for a whole chat stream
USAGE_LOCK = threading.Lock()  # never LOCK here: LLM calls run on worker threads mid-stream
STATE = {"client": None, "models": None, "usage": {}}


DEFAULT_MODEL = "claude-haiku-5-5"  # Anthropic's cheap tier serves every tier of a measured run (Joshua, 2026-10-29); Gemini only as a named candidate


def model_pins():
    """{tier: model} from QUAL_INPROCESS_MODEL (one id for every tier), else DEFAULT_MODEL; QUAL_INPROCESS_BALANCED moves the balanced tier alone."""
    model = (os.environ.get("QUAL_INPROCESS_MODEL") or "").strip() or DEFAULT_MODEL
    pins = {tier: model for tier in TIERS} if model else {}
    balanced = (os.environ.get("QUAL_INPROCESS_BALANCED") or "").strip()
    if balanced and pins:
        pins["balanced"] = balanced   # the tier the hub's role table gives the routing planner and every reply: the one run that measures a stronger tier for the decisive roles
    return pins


def done_frame(body):
    """Whether these response bytes hold a chat stream's ``done`` frame."""
    if b'"done"' not in body:
        return False
    for line in body.split(b"\n"):
        if line.startswith(b"data:"):
            try:
                event = json.loads(line[5:])
            except ValueError:
                continue
            if isinstance(event, dict) and (event.get("event") or event.get("type")) == "done":
                return True
    return False


def timed(app):
    """The app, noting in ``STATE["done_at"]`` when it sends a ``done`` frame (TestClient hands the stream over only once it is closed)."""
    async def timed_app(scope, receive, send):
        async def noting(message):
            if message.get("type") == "http.response.body" and done_frame(message.get("body") or b""):
                STATE["done_at"] = time.monotonic()
            await send(message)
        await app(scope, receive, noting)
    return timed_app


def persistent_portal(test_client):
    """Give the TestClient ONE persistent event loop (an anyio blocking portal, lifespan NOT run)
    and register that loop as the app's main loop, as the real server's startup does.

    Without this every request runs on a fresh per-request loop while the sandboxed AI helpers
    dispatch their DB calls onto the registered main loop (``run_on_main_loop``): async resources
    made on one loop were awaited from the other and every sandboxed write hung until its 120s
    timeout. One loop for requests and helpers is what the live server has."""
    import anyio.from_thread
    from app.core.main_loop import set_main_event_loop
    stack = contextlib.ExitStack()
    portal = stack.enter_context(anyio.from_thread.start_blocking_portal("asyncio"))
    STATE["portal_stack"] = stack  # keep the portal (and its loop thread) alive for the process

    async def running_loop():
        return asyncio.get_running_loop()

    set_main_event_loop(portal.call(running_loop))
    test_client.portal = portal
    return test_client


def record_llm_usage():
    """Count every LLM call by model (conceptai's background callback, chained), and write the
    totals to ``<work dir>/inprocess_usage.json`` at exit: proof of which model served the run,
    and its token spend."""
    import atexit
    import conceptai.functions.functions as cff
    from devclient import WORK_DIR
    usage = STATE["usage"] = {}
    previous = getattr(cff, "_llm_background_callback", None)

    def callback(count, record):
        with USAGE_LOCK:
            row = usage.setdefault(str(record.get("model")), {"calls": 0, "prompt_tokens": 0,
                                                              "completion_tokens": 0})
            row["calls"] += 1
            row["prompt_tokens"] += int(record.get("prompt_tokens") or 0)
            row["completion_tokens"] += int(record.get("completion_tokens") or 0)
        if previous:
            previous(count, record)

    cff.set_llm_background_callback(callback)
    atexit.register(lambda: (WORK_DIR / "inprocess_usage.json").write_text(
        json.dumps({"models": STATE["models"], "usage": usage, "paid": STATE.get("paid") or {}, "subscription_sources": subscription_usage().get("sources", {})}, indent=1)))


def record_call_sites():
    """One line per model call in ``<work dir>/calls.jsonl``: the case, the source name, the project frames that asked, whether ``run_prompt``
    (a prompt formed from a solution's records) is among them, the sizes in characters and tokens, and the reply (cut at 3,000 characters). It says which calls a case exercises,
    which are not yet prompt solutions and where the tokens go. Only the eval identity's data passes through this process."""
    import time
    import traceback
    from app.core import llm_subscription as sub
    from devclient import WORK_DIR
    path = WORK_DIR / "calls.jsonl"
    asked = sub.subscription_answer

    def logged(**kwargs):
        frames = [f for f in traceback.extract_stack()[:-1] if "/launch_code/" in f.filename or "/conceptai/" in f.filename]
        sites = [f"{f.filename.split('/launch_code/')[-1].split('/product/')[-1]}:{f.lineno}:{f.name}" for f in frames
                 if "/site-packages/" not in f.filename and not f.filename.endswith("inprocess.py")]
        before = sub.usage()
        started = time.time()
        reply = asked(**kwargs)
        after = sub.usage()
        row = {"at": round(started, 1), "case": STATE.get("case"), "source": kwargs.get("source"), "prompt_solution": any(s.endswith(":run_prompt") for s in sites),
               "sites": sites[-10:], "system_chars": len(kwargs.get("system_prompt") or ""), "prompt_chars": len(kwargs.get("human_prompt") or ""),
               "head": (kwargs.get("human_prompt") or "")[:160], "system_head": (kwargs.get("system_prompt") or "")[:160],
               "tokens_in": after.get("tokens_in", 0) - before.get("tokens_in", 0), "tokens_out": after.get("tokens_out", 0) - before.get("tokens_out", 0),
               "seconds": round(time.time() - started, 1), "reply": str(reply or "")[:3000]}
        with USAGE_LOCK, open(path, "a") as handle:
            handle.write(json.dumps(row) + "\n")
        return reply

    sub.subscription_answer = logged

    counted = getattr(sub, "record_call", None)

    def recorded(model, source, tokens_in, tokens_out, cost_usd=0.0):
        """The one request flow's calls, tool turns among them, go past ``subscription_answer`` and are logged here."""
        counted(model, source, tokens_in, tokens_out, cost_usd)
        if source == "quest_ai_one_request":
            row = {"at": round(time.time(), 1), "case": STATE.get("case"), "source": source, "model": model, "tokens_in": tokens_in, "tokens_out": tokens_out}
            with USAGE_LOCK, open(path, "a") as handle:
                handle.write(json.dumps(row) + "\n")

    if counted is not None:
        sub.record_call = recorded


#: Opens the part of what stands around a person's days that holds public pages searched for it, which the assistant is told to link.
PAGES_HANDED = "Public pages read for these thoughts beforehand"


def record_handed_pages():
    """Keep what the thoughts about the person's days handed the assistant, so that the judge knows the public pages a reply may rest on without searching."""
    from app.business.quests import opening
    real = opening.noticed_for

    async def noted(*args, **kwargs):
        text = await real(*args, **kwargs)
        STATE.setdefault("handed", []).append(text)
        return text

    opening.noticed_for = noted


def handed_pages():
    """What was handed since the last call, for the judge: a figure or a link from these pages is not an invented one. Empty when there were none."""
    found = [text[text.find(PAGES_HANDED):] for text in STATE.pop("handed", []) if PAGES_HANDED in text]
    return "" if not found else ("\n\nPublic web pages the assistant was handed with this user's days, and told to link where a reply rests on one. A figure or a "
                                 "link that is in them is grounded, though no search shows in the run:\n" + "\n".join(dict.fromkeys(found)))


def block_outbound_email():
    """A case that parks a change creates a decision-request, and the backend mails its assignee
    ("Decision needed: ...") through Resend with the real key its .env carries. An eval must never
    mail anyone: replace the one Resend send call with a recorder (the sends are listed in
    ``STATE["blocked_email"]``). ``QUAL_ALLOW_EMAIL=1`` puts real sending back."""
    if os.environ.get("QUAL_ALLOW_EMAIL"):
        return
    import resend
    STATE["blocked_email"] = blocked = []

    def record_instead_of_sending(params, *args, **kwargs):
        blocked.append({"to": params.get("to"), "subject": params.get("subject")})
        return {"id": "blocked-by-chat-quality-eval"}

    resend.Emails.send = record_instead_of_sending


def hold_queued_tasks():
    """No task a turn queues ever runs: each is stored with a start an hour away, the hold every lane honours. The dev server's own scheduler reads the same database, so without
    it a queued web task would start under the turn that asks about it. The harness deletes the tasks when the case ends."""
    from datetime import datetime, timedelta, timezone

    from app.storage import assistant_task_storage as tasks
    create = tasks.create_assistant_task
    if getattr(create, "holds", False):
        return

    async def held(doc):
        if doc.get("parent_task_id") and doc.get("stage"):      # a later stage of a plan is born held by its stage, which a start time would replace
            return await create(doc)
        return await create({**doc, "start_at": doc.get("start_at") or tasks.format_start_at(datetime.now(timezone.utc) + timedelta(hours=1))})
    held.holds = True
    tasks.create_assistant_task = held


def subscription_only():
    """Whether this run's model calls go to the Claude Code subscription alone (the default; ``QUAL_INPROCESS_API=1`` allows the API key, which spends cash)."""
    return os.environ.get("QUAL_INPROCESS_API") != "1"


API_KEY_VARIABLES = ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENAI_API_KEY", "GOOGLE_GENAI_API_KEY")


def keep_cash_out():
    """Run on the subscription alone: ``LLM_SUBSCRIPTION_FIRST`` and ``LLM_SUBSCRIPTION_ONLY`` on (a call the subscription does not answer raises), and the
    provider API keys removed from this process after the backend's .env was read, so no code path that bypasses the subscription layer can be billed."""
    os.environ["LLM_SUBSCRIPTION_FIRST"] = "1"
    os.environ["LLM_SUBSCRIPTION_ONLY"] = "1"
    for name in API_KEY_VARIABLES:
        os.environ.pop(name, None)


def count_api_calls():
    """Count the tokens of every call made with Anthropic's library, by model, so a paid run's cost is known: several callers report to no counter of the app's."""
    from anthropic.resources.messages import AsyncMessages, Messages
    paid = STATE.setdefault("paid", {})

    def add(model, response):
        used = getattr(response, "usage", None)
        with USAGE_LOCK:
            row = paid.setdefault(str(model), {"calls": 0, "input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "uncounted": 0})
            row["calls"] += 1
            if used is None:      # a stream: its tokens come later and are not seen here
                row["uncounted"] += 1
                return
            for name, field in (("input", "input_tokens"), ("cache_read", "cache_read_input_tokens"), ("cache_write", "cache_creation_input_tokens"), ("output", "output_tokens")):
                row[name] += int(getattr(used, field, 0) or 0)

    create, create_async = Messages.create, AsyncMessages.create

    def counted(self, *args, **kwargs):
        response = create(self, *args, **kwargs)
        add(kwargs.get("model"), response)
        return response

    async def counted_async(self, *args, **kwargs):
        response = await create_async(self, *args, **kwargs)
        add(kwargs.get("model"), response)
        return response

    Messages.create, AsyncMessages.create = counted, counted_async


def use_the_api():
    """Answer on the paid API, as the live app does: the backend's .env asks for the subscription first and was read over this process's own settings."""
    os.environ["LLM_SUBSCRIPTION_FIRST"] = "0"
    os.environ["LLM_SUBSCRIPTION_ONLY"] = "0"


def subscription_usage():
    """What the Claude Code subscription answered so far (``calls``, ``tokens_in``, ``tokens_out``, ``cost_usd`` as the CLI's list-price equivalent, ``models``)."""
    try:
        from app.core import llm_subscription
        return llm_subscription.usage()
    except Exception:  # noqa: BLE001 - before the app is importable there is nothing to count
        return {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0, "models": []}


def usage_totals():
    """``(calls, prompt_tokens, completion_tokens)`` of every LLM call this process has made so far, API calls and subscription calls."""
    with USAGE_LOCK:
        rows = list(STATE["usage"].values())
    sub = subscription_usage()
    return (sum(r["calls"] for r in rows) + sub["calls"], sum(r["prompt_tokens"] for r in rows) + sub["tokens_in"],
            sum(r["completion_tokens"] for r in rows) + sub["tokens_out"])


def served_models():
    """The model ids that actually served the run, from the usage counters (proof of the pin)."""
    with USAGE_LOCK:
        api = sorted(STATE["usage"])
    return api + [m for m in subscription_usage()["models"] if m not in api]


def client():
    with LOCK:
        if STATE["client"] is not None:
            return STATE["client"]
        if not (BACKEND_DIR / "app").is_dir():
            raise SystemExit(f"QUAL_INPROCESS: {BACKEND_DIR} is not a quest-backend checkout")
        guide = os.environ.get("QUEST_DOCS_PATH")      # the guide this run was told to read; the backend's .env names its own pinned copy, an older one between releases
        os.chdir(BACKEND_DIR)
        sys.path.insert(0, str(BACKEND_DIR))
        from dotenv import load_dotenv
        load_dotenv(BACKEND_DIR / ".env", override=True)
        if subscription_only():
            keep_cash_out()   # after the .env, which carries the dev API keys and would otherwise put them back
        else:
            use_the_api()
            count_api_calls()
        # Cases must not see each other. QAR keeps a file-backed "recent turns" memory of the cards
        # earlier turns selected (quest and global scopes cross conversations), so EXPT-014's reply
        # ("I added the 90-minute experiment") was quoted back as fact in EXPT-019 and EXPT-023.
        # Off for the whole in-process run; QUAL_KEEP_RECENT_CONTEXT=1 puts it back.
        # The anticipation engine keeps the same kind of memory per quest (quest_ai_anticipation,
        # scope quest:<id>): it held the eval cases' own wording ("thank-you card", "handwritten").
        if not os.environ.get("QUAL_KEEP_RECENT_CONTEXT"):
            os.environ["QUEST_AI_RECENT_CONTEXT_DISABLED"] = "1"
            os.environ["QUEST_AI_ANTICIPATION"] = "off"
        if (os.environ.get("ENVIRONMENT") or "").strip().lower() not in ("development", "dev"):
            raise SystemExit("QUAL_INPROCESS: backend ENVIRONMENT is not development; refusing")
        mongo = os.environ.get("MONGODB_URL") or os.environ.get("MONGODB_URI") or ""
        if not mongo.split("@")[-1].split("/")[0].startswith(("localhost", "127.0.0.1")):
            raise SystemExit("QUAL_INPROCESS: backend Mongo is not on this machine; refusing")
        from scripts.checks import routing_eval_core as core
        pins = model_pins()
        core.apply_model_env(pins)  # before the app imports, so config reads see the pins
        from fastapi.testclient import TestClient
        from app.main import app
        # The backend's own .env (QAR_MODEL_*) is read again while the app imports and wins over the pins above, so the one tier a run moves on purpose is set here.
        if guide:
            os.environ["QUEST_DOCS_PATH"] = guide
        if subscription_only():
            keep_cash_out()
        else:
            use_the_api()
        moved = (os.environ.get("QUAL_INPROCESS_BALANCED") or "").strip()
        if moved:
            os.environ["QAR_MODEL_BALANCED"] = moved
        talks = (os.environ.get("QUAL_TALK_MODEL") or "").strip()      # who writes the replies, fixed for this run: the shared .env can change while a run goes on
        if talks:
            os.environ["QUEST_AI_TALK_MODEL"] = talks
        try:
            from app.core.llm_config import llm_config
            core.enforce_llm_config(llm_config, pins)  # a later .env load can re-read over them
            STATE["models"] = core.effective_models(llm_config)
        except Exception as e:  # noqa: BLE001
            STATE["models"] = {"error": str(e)}
        record_llm_usage()
        record_call_sites()
        record_handed_pages()
        block_outbound_email()
        import faulthandler
        import logging
        import signal
        logging.getLogger("quest-ai-runner.chat").setLevel(logging.DEBUG)       # why a reply was written again, with its text: these are test accounts
        faulthandler.register(signal.SIGUSR1, all_threads=True)  # kill -USR1 <pid>: dump stacks
        hold_queued_tasks()
        from app.business.quests.quest_ai_warmup import warm_quest_ai
        warm_quest_ai()        # what the server does at startup (its hooks are not run here), so the first case is timed like the rest
        STATE["client"] = persistent_portal(TestClient(timed(app), raise_server_exceptions=False))
        print(f"IN-PROCESS backend {BACKEND_DIR.name}, models: {json.dumps(STATE['models'])}, who talks: {os.environ.get('QUEST_AI_TALK_MODEL') or 'the fast tier'}, guide: {'as named for this run' if guide else 'the backend pin'}")
        return STATE["client"]


def api_once(method, path, key, body=None, params=None, timeout=120):
    """(status, body, retry_after) like devclient.api_once, served by the in-process app."""
    with LOCK:
        resp = client().request(method, path, json=body, params=params,
                                headers={"Authorization": f"Bearer {key}"}, timeout=timeout)
    text = resp.text
    if resp.status_code >= 400:
        return resp.status_code, text[:1500], None
    try:
        return resp.status_code, (json.loads(text) if text.strip() else None), None
    except json.JSONDecodeError:
        return resp.status_code, text[:1500], None


def sse_send(path, key, payload, timeout=600, lock=True):
    """POST one chat turn and collect every SSE ``data:`` event, as devclient.sse_send does. ``lock=False`` lets turns overlap (overlap.py)."""
    events = []
    with LOCK if lock else contextlib.nullcontext():
        client()      # built before the clock starts
        STATE["done_at"], started = None, time.monotonic()
        with client().stream("POST", path, json=payload, timeout=timeout,
                             headers={"Authorization": f"Bearer {key}",
                                      "Accept": "text/event-stream"}) as resp:
            if resp.status_code >= 400:
                resp.read()
                return [{"type": "_http_error", "text": f"{resp.status_code}: {resp.text[:400]}"}]
            for line in resp.iter_lines():
                line = (line or "").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if not data or data == "[DONE]":
                    continue
                try:
                    events.append(json.loads(data))
                except json.JSONDecodeError:
                    events.append({"type": "_unparsed", "text": data[:200]})
        if STATE["done_at"] is not None:
            for event in events:
                if (event.get("event") or event.get("type")) == "done":
                    event["_seconds"] = STATE["done_at"] - started
    return events
