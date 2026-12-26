"""Dev-only Quest REST + in-app chat client shared by world.py, judge.py and runner.py.

Holds the minimal REST and chat helpers (also used by the quest_ops dev arm, evaluation/components/quest_ops/dev_world.py)
so this package has no import-time dependency on a repo .env. Credentials come from the dev lane's
env file, found relative to this checkout (product/setup/sd-dev-runner/.env) or via
QUAL_DEV_ENV_FILE. The module refuses to load unless the base URL is the dev backend.
"""
import json
import time
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PRODUCT = REPO.parents[1]
# The default is the hermetic eval identity's own env file, never the dev lane's (that key is a real person's
# account: a world built, torn down or card-swept there touches their data). The wrapper's variable is honoured too.
DEV_ENV_FILE = Path(os.environ.get("QUAL_DEV_ENV_FILE") or os.environ.get("QAR_EVAL_DEV_ENV_FILE")
                    or PRODUCT / "setup" / "sd-dev-runner" / (f"eval-account-{os.environ['QUAL_EVAL_ACCOUNT']}.env" if os.environ.get("QUAL_EVAL_ACCOUNT") else "eval-account.env"))

DEV_ENV = {}
# No env file is fine for everything that never reaches a backend (the offline validity arm, dataset validation);
# a call that does reach one fails on the empty base URL.
for raw_line in (DEV_ENV_FILE.read_text().splitlines() if DEV_ENV_FILE.is_file() else []):
    raw_line = raw_line.strip()
    if raw_line and not raw_line.startswith("#") and "=" in raw_line:
        key, val = raw_line.split("=", 1)
        DEV_ENV[key.strip()] = val.strip().strip('"').strip("'")

QUEST_BASE = (DEV_ENV.get("QUEST_BASE_URL") or "").rstrip("/")
QUEST_KEY = DEV_ENV.get("QUEST_API_KEY") or ""
QUEST_TEAM = DEV_ENV.get("QUEST_TEAM_ID") or ""
assert not QUEST_BASE or ("batmanhq" in QUEST_BASE and "spiritualdata.org" not in QUEST_BASE), (
    f"REFUSING TO RUN: {QUEST_BASE} is not the dev Quest backend")

#: The hermetic eval identity's team (make_eval_account.py). Every destructive step (setup, reset, teardown,
#: a run's world restore) acts on whatever account the key belongs to, so it must be this one and never a lane's
#: or a person's account (a teardown once ran against another account's cards).
EVAL_NUMBER = os.environ.get("QUAL_EVAL_ACCOUNT", "").strip()  # a further identity of make_eval_account.py, for runs side by side
EVAL_TEAM_ID = os.environ.get("QUAL_EVAL_TEAM_ID") or f"team_qaevalchat{int(EVAL_NUMBER or 1):02d}"
EVAL_ENV_NAME = f"eval-account-{EVAL_NUMBER}.env" if EVAL_NUMBER else "eval-account.env"


def eval_identity_problem(env_file=None, env=None, lane_env_file=None):
    """Why the client must NOT run a destructive step, or None when it acts on the eval identity.

    Checks, from the env the client loaded: the file is the eval identity's own (``eval-account.env``), the
    team is the eval team, and the key is not the dev lane's key. Pure function so a test can feed it."""
    env_file = Path(env_file or DEV_ENV_FILE)
    env = DEV_ENV if env is None else env
    if env_file.name != EVAL_ENV_NAME:
        return f"{env_file} is not the eval identity's env file ({EVAL_ENV_NAME})"
    if (env.get("QUEST_TEAM_ID") or "") != EVAL_TEAM_ID:
        return f"team {env.get('QUEST_TEAM_ID')!r} is not the eval team {EVAL_TEAM_ID!r}"
    if not env.get("QUEST_API_KEY"):
        return "no API key loaded"
    lane = Path(lane_env_file) if lane_env_file else env_file.with_name(".env")
    if lane.is_file():
        for line in lane.read_text().splitlines():
            if line.strip().startswith("QUEST_API_KEY=") and line.split("=", 1)[1].strip().strip('"\'') == env["QUEST_API_KEY"]:
                return "the key is the dev lane's key, not the eval identity's"
    return None


def assert_eval_identity(command=""):
    """Print what the client will act on and refuse (SystemExit) unless it is the eval identity."""
    problem = eval_identity_problem()
    print(f"eval client: {QUEST_BASE} team={QUEST_TEAM} env={DEV_ENV_FILE.name} command={command or '-'}")
    if problem:
        raise SystemExit(f"REFUSING a destructive eval step: {problem}")


def connect_runner():
    """Check in one environment for the eval team, so work that needs a computer (code, files) can be queued: the account the cases describe has a connected
    runner. Nothing executes: the harness lists and deletes what a turn queued. Only ever for the eval identity."""
    if eval_identity_problem() is not None:
        return
    status, body = api("POST", f"/api/teams/{QUEST_TEAM}/environment/heartbeat",
                       {"capabilities": {"code": True, "corpus": True}, "runner_label": "qa-eval runner", "env_id": "qaeval-runner", "minimal": True})
    if status >= 300:
        raise RuntimeError(f"could not connect the eval runner: {status} {str(body)[:200]}")


# QUAL_INPROCESS=1: serve every call from quest-backend's app in this process (see inprocess.py),
# so one run can pin its own models without touching the shared dev server's config.
INPROCESS = os.environ.get("QUAL_INPROCESS") == "1"



def local_timezone():
    """The IANA zone this machine runs in (``QUAL_TIMEZONE`` overrides). The real app sends the
    device's zone with every chat turn, and the ground truth's "Today is ..." line is this
    machine's local date, so the simulated user must send the same zone: without it the backend
    falls back to UTC and, for part of every day, "today" in the reply and in the ground truth
    are different dates."""
    zone = (os.environ.get("QUAL_TIMEZONE") or os.environ.get("TZ") or "").strip().lstrip(":")
    if zone:
        return zone
    try:
        target = os.path.realpath("/etc/localtime")
        if "zoneinfo/" in target:
            return target.split("zoneinfo/", 1)[1]
    except OSError:
        pass
    return None


CLIENT_TIMEZONE = local_timezone()

TAG = "ZZQEVAL"
# QUAL_WORK_DIR keeps a second account's world state (world.json, raw results) apart from the shared one.
WORK_DIR = Path(os.environ.get("QUAL_WORK_DIR") or "/tmp/qualeval")
WORK_DIR.mkdir(parents=True, exist_ok=True)


LOCK_PATH = WORK_DIR / "world.lock"


class WorldLock:
    """Exclusive ownership of the eval world for one command (setup/reset/run/teardown).

    The world lives on one dev ACCOUNT, so two runs always collide: one run's reset tears down the
    other's world mid-case, and every diff picks up the other run's writes (seen 2026-10-06: a
    teardown racing another agent's reset deleted 8 of its 12 collections and invalidated its
    78-case run). An advisory ``fcntl`` lock on ``world.lock``, held for the whole command, refuses
    a second command with the holder's pid, command and start time. The kernel drops it when the
    holder exits, so a crashed run never leaves a stale lock."""

    def __init__(self, command):
        self.command = command
        self.handle = None

    def __enter__(self):
        import datetime
        import fcntl
        assert_eval_identity(self.command)
        self.handle = open(LOCK_PATH, "a+")
        try:
            fcntl.flock(self.handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.handle.seek(0)
            holder = self.handle.read().strip() or "unknown holder"
            self.handle.close()
            raise SystemExit(f"REFUSING: the eval world is in use by another command ({holder}). "
                             "Two runs on one dev account corrupt each other; wait for it to "
                             "finish.")
        self.handle.seek(0)
        self.handle.truncate()
        self.handle.write(json.dumps({
            "pid": os.getpid(), "command": self.command,
            "started": datetime.datetime.now().isoformat(timespec="seconds")}))
        self.handle.flush()
        return self

    def __exit__(self, *exc):
        import fcntl
        try:
            self.handle.seek(0)
            self.handle.truncate()
            fcntl.flock(self.handle, fcntl.LOCK_UN)
        finally:
            self.handle.close()
        return False


def api(method, path, body=None, params=None, timeout=120, retries=6):
    """One REST call. A 429 (the dev API's rate limit, hit by setup's burst of seeding writes) is
    retried with backoff, honoring Retry-After, instead of surfacing as a failed seed write."""
    for attempt in range(retries + 1):
        status, out, wait = api_once(method, path, body, params, timeout)
        if status != 429 or attempt == retries:
            return status, out
        time.sleep(wait or min(30, 2 ** attempt))
    return status, out


def api_once(method, path, body=None, params=None, timeout=120):
    """(status, body, retry_after_seconds or None)."""
    if INPROCESS:
        import inprocess
        return inprocess.api_once(method, path, QUEST_KEY, body, params, timeout)
    url = QUEST_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {QUEST_KEY}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw.strip() else None), None
    except urllib.error.HTTPError as e:
        retry_after = e.headers.get("Retry-After") if e.headers else None
        try:
            retry_after = min(60.0, float(retry_after)) if retry_after else None
        except ValueError:
            retry_after = None
        return e.code, e.read().decode()[:1500], retry_after
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}", None


def unwrap_list(body, *keys):
    if isinstance(body, list):
        return body
    if isinstance(body, dict):
        if isinstance(body.get("data"), (dict, list)):
            return unwrap_list(body["data"], *keys)
        for key in keys:
            if body.get(key):
                return body[key]
    return []


def entries_of(collection_id):
    status, body = api("GET", f"/api/data/collections/{collection_id}/entries")
    return unwrap_list(body, "items", "entries") if status == 200 else []


def goals_of(quest_id):
    """Every goal on a quest (the only list route is team-scoped)."""
    status, body = api("GET", f"/api/teams/{QUEST_TEAM}/quests/{quest_id}/goals")
    out = []
    if status == 200 and isinstance(body, dict):
        for group in body.get("period_groups") or []:
            out.extend(group.get("goals") or [])
    if not out:
        # A quest kept off the team (world_spec.PRIVATE_QUEST_KEYS) has no team listing: read ALL of
        # its goals from its plan (every period, not just the current one), in the listing's shape.
        status, body = api("GET", f"/api/planning/quests/{quest_id}/plan")
        if status == 200 and isinstance(body, dict):
            out = [{"id": g.get("id"), "name": g.get("title"), "period": g.get("period"),
                    "completed": g.get("completed"), "criteria": g.get("criteria"),
                    "description": g.get("description"), "scheduled_date": g.get("scheduledDate"),
                    "deadline": g.get("deadline")} for g in body.get("goals") or []]
    return out


def quest_state(quest_id):
    status, body = api("GET", f"/api/quests/{quest_id}/state")
    if status != 200 or not isinstance(body, dict):
        return {}
    return body.get("state") or body


def measurable_outcomes_of(quest_id):
    status, body = api("GET", f"/api/quests/{quest_id}/measurable-outcomes")
    if status != 200:
        return []
    return unwrap_list(body, "outcomes", "items")


def must_get(path, attempts=3):
    """GET for a SNAPSHOT read: retry, then raise. Reading an error as an empty list made a slow
    dev backend look like every quest was created during the case (EX-READ-1, 2026-10-06)."""
    status, body = 0, None
    for attempt in range(attempts):
        status, body = api("GET", path)
        if status == 200:
            return body
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"snapshot read {path} failed after {attempts} tries: {status} {str(body)[:200]}")


def pagination_of(body):
    """The ``pagination`` block of a paged list response, or {} when the response is not paged."""
    if isinstance(body, dict):
        if isinstance(body.get("pagination"), dict):
            return body["pagination"]
        if isinstance(body.get("data"), dict):
            return pagination_of(body["data"])
    return {}


def list_collections(max_pages=50):
    """Every collection on the account, across all pages. The endpoint pages at 20 (0-based
    ``page``); reading only page 0 left tagged collections on later pages undeleted, so teardown
    reported CLEANUP INCOMPLETE and every reset aborted (2026-11-12)."""
    found, seen = [], set()
    for page in range(max_pages):
        body = must_get(f"/api/data/collections?page={page}" if page else "/api/data/collections")
        items = unwrap_list(body, "collections", "items")
        fresh = [c for c in items if not isinstance(c, dict) or c.get("id") not in seen]
        found += fresh
        seen.update(c.get("id") for c in fresh if isinstance(c, dict))
        if not fresh or not pagination_of(body).get("has_next"):
            break
    return found


def notes_of(quest_id):
    """A quest's notes, each with ``id`` set. The API names the key ``note_id``; reading ``id``
    collapsed every note into one ``None`` key in snapshots and left teardown/revert unable to
    delete any note (reset then aborted on "still has N notes")."""
    status, body = api("GET", f"/api/quests/{quest_id}/notes")
    notes = unwrap_list(body, "notes", "items") if status == 200 else []
    return [dict(n, id=n.get("id") or n.get("note_id")) for n in notes if isinstance(n, dict)]


def list_quests():
    body = must_get("/api/quests/me")
    if not isinstance(body, list):
        raise RuntimeError(f"/api/quests/me returned {type(body).__name__}, not a list")
    return body


def sse_send(conv_id, content, *, auto_run=True, timeout=600, attachment_ids=None):
    """POST one chat turn to the in-app streaming route and collect every SSE event."""
    payload = {"content": content, "auto_run": auto_run}
    if attachment_ids:
        payload["attachment_ids"] = list(attachment_ids)
    if CLIENT_TIMEZONE:
        payload["timezone"] = CLIENT_TIMEZONE
    return sse_post(f"/api/quest-ai/conversations/{conv_id}/messages/stream", payload, timeout)


def sse_post(path, payload, timeout=600):
    """POST to a streaming chat route and collect every SSE event. The ``done`` event carries ``_seconds``: from sending to that frame."""
    if INPROCESS:
        import inprocess
        return inprocess.sse_send(path, QUEST_KEY, payload, timeout)
    url = QUEST_BASE + path
    started = time.monotonic()
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {QUEST_KEY}")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "text/event-stream")
    events = []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if not payload or payload == "[DONE]":
                    continue
                try:
                    events.append(json.loads(payload))
                    if event_name(events[-1]) == "done":
                        events[-1]["_seconds"] = time.monotonic() - started
                except json.JSONDecodeError:
                    events.append({"type": "_unparsed", "text": payload[:200]})
    except urllib.error.HTTPError as e:
        events.append({"type": "_http_error", "text": f"{e.code}: {e.read().decode()[:400]}"})
    except Exception as e:  # noqa: BLE001
        events.append({"type": "_error", "text": f"{type(e).__name__}: {e}"})
    return events


def event_name(event):
    return event.get("event") or event.get("type") or ""


def create_conversation(quest_ids):
    status, body = api("POST", "/api/quest-ai/conversations", {"quest_ids": list(quest_ids)})
    if status != 201:
        raise RuntimeError(f"create conversation failed: {status} {body}")
    return body.get("conversation_id") or body.get("id") or (body.get("data") or {}).get("id")


def conversation_proposals(conv_id):
    """The open approval cards this conversation raised (decision-requests carrying the parked
    change). With auto-run on, a change the product decides to ask about first (for example a
    quest-field write on an autopilot-off quest) is parked on such a card instead of executed, and
    nothing about it appears in the exec frames, so without this the evidence shows no write and
    no proposal. Read-only; the cards are left open (resolving one runs or teaches)."""
    status, body = api("GET", "/api/teams/decisions/for-user")
    if status != 200:
        return []
    rows = body if isinstance(body, list) else (body or {}).get("decisions") or []
    out = []
    for row in rows:
        if not isinstance(row, dict) or row.get("conv_id") != conv_id:
            continue
        executable = row.get("executable") or {}
        is_exec = isinstance(executable, dict)
        out.append({"decision_id": row.get("decision_id"), "kind": row.get("kind"),
                    "capability": row.get("capability"), "summary": row.get("summary"),
                    "parked_code": executable.get("code") if is_exec else None,
                    # The field_edit / quest_command / machine_quest_creation discriminator (see
                    # quest-backend's decision_execution.py KIND_* constants). Not used for
                    # judging; the per-case cleanup in runner.py reads it to refuse touching a
                    # machine_quest_creation ask (world.py's own setup/teardown lifecycle).
                    "executable_kind": executable.get("kind") if is_exec else None})
    return out


def forget_earlier_chats():
    """Delete every chat the eval identity still has, before a case starts: a new chat is told how the person's latest ones ended, so one that an earlier or stopped run left
    behind is answered from ("as I said on Thursday"). Only ever for the eval identity, whose chats are all a run's own. Returns how many went."""
    if eval_identity_problem() is not None:
        return 0
    status, rows = api("GET", "/api/quest-ai/conversations", params={"limit": 100})
    ids = [row.get("id") or row.get("conversation_id") for row in rows if isinstance(row, dict)] if status == 200 and isinstance(rows, list) else []
    return sum(delete_conversation(conv_id) in (200, 204) for conv_id in ids if conv_id)


def delete_conversation(conv_id):
    return api("DELETE", f"/api/quest-ai/conversations/{conv_id}")[0]
