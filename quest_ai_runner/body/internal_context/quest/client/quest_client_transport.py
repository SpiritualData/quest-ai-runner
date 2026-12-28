"""The Quest client's transport: one HTTP exchange, the retry policy around it, the typed write path and the
backend capability probe. ``QuestClient`` inherits it; every API-area mixin sends through ``_request`` and every
content write through ``_write``.

Retry policy (bounded, exponential backoff with jitter, ``Retry-After`` honoured):

* A GET is retried on a transport error, a 429 or a 5xx, up to ``read_retries`` times. A 4xx other than 429 is a final
  answer and is never retried. The long-poll channel (``timeout_override``) and the capability probe are never retried.
* A write is retried ONLY when it carries an ``Idempotency-Key`` (one stable key per logical write, reused by every
  attempt) AND write retry is on. Write retry is ``QAR_QUEST_WRITE_RETRY``: ``on`` forces it, ``off`` forbids it, and
  ``auto`` (the default) turns it on only if the backend says it honours the key (``capabilities`` on ``GET
  /api/health`` lists ``idempotency-key``). A backend that ignores the header would create a second record for every
  retry, so with no evidence the retry stays off and the write is attempted once.
* A read has a TOTAL deadline (``QAR_QUEST_READ_DEADLINE_SECONDS``, default 45, under the 60 s a tool call is allowed): no
  retry starts once the time since the first attempt would pass it, and each attempt's own timeout is capped to what is left.
* The capability probe runs once per process per backend (module-level cache under a lock, failures cached for a short
  time), is never retried, waits at most ``PROBE_TIMEOUT_SECONDS`` and logs once, so building a client per tool call costs
  one health request per process, not one per write.
* A ``Retry-After`` longer than ``retry_max_delay`` is reported to the caller (``QuestApiError.retry_after``), not waited out.

Settings (environment, read when the client is built; a constructor argument wins): ``QAR_QUEST_TIMEOUT_SECONDS``
(default 30), ``QAR_QUEST_READ_RETRIES`` (default 2, at most 5), ``QAR_QUEST_WRITE_RETRY`` (``auto``, ``on``, ``off``) and
``QAR_QUEST_RETRY_MAX_DELAY_SECONDS`` (default 30) and ``QAR_QUEST_READ_DEADLINE_SECONDS`` (default 45).
"""
from __future__ import annotations

import errno
import json
import os
import random
import re
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, FrozenSet, Mapping, Optional

from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import refused_write
from quest_ai_runner.body.internal_context.quest.client.quest_client_connection import open_url   # keep-alive; tests patch it here
from quest_ai_runner.body.internal_context.quest.client import quest_client_read_cache as read_cache
from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import (
    QuestApiError, QuestNotConfigured, QuestWriteError, WriteResult, decode_gzip_body, log, parse_retry_after)

QAR_QUEST_TIMEOUT_ENV_VAR = "QAR_QUEST_TIMEOUT_SECONDS"
QAR_QUEST_READ_RETRIES_ENV_VAR = "QAR_QUEST_READ_RETRIES"
QAR_QUEST_WRITE_RETRY_ENV_VAR = "QAR_QUEST_WRITE_RETRY"
QAR_QUEST_RETRY_MAX_DELAY_ENV_VAR = "QAR_QUEST_RETRY_MAX_DELAY_SECONDS"
QAR_QUEST_READ_DEADLINE_ENV_VAR = "QAR_QUEST_READ_DEADLINE_SECONDS"

DEFAULT_TIMEOUT_SECONDS = 30.0
DEFAULT_READ_RETRIES = 2
MAX_RETRIES = 5
DEFAULT_WRITE_RETRIES = 2
DEFAULT_RETRY_MAX_DELAY_SECONDS = 30.0
#: The most time one read (all its attempts and pauses) may take; under the 60 s a tool call is allowed.
DEFAULT_READ_DEADLINE_SECONDS = 45.0
#: The longest the capability probe may block a write, and how long a failed probe is remembered before it is tried again.
PROBE_TIMEOUT_SECONDS = 5.0
PROBE_FAILURE_TTL_SECONDS = 300.0
BACKOFF_BASE_SECONDS = 0.5
WRITE_RETRY_MODES = ("auto", "on", "off")
IDEMPOTENCY_HEADER = "Idempotency-Key"
#: The capability a backend lists on its health route when it honours ``Idempotency-Key`` on creates.
IDEMPOTENCY_CAPABILITY = "idempotency-key"
HEALTH_PATH = "/api/health"
#: The ``code`` in the 409 body Quest sends while a request with the same Idempotency-Key is still running (it also sends
#: ``Retry-After``). Distinct from the 409 for a question the person already answered, which has neither and stays refused.
IDEMPOTENCY_IN_PROGRESS_CODE = "idempotency_in_progress"
#: The response header that says a created goal already existed (the body's ``already_existed`` is read first).
GOAL_ALREADY_EXISTED_HEADER = "x-goal-already-existed"


def new_idempotency_key() -> str:
    """A fresh key for one logical write (a UUID per call; every retry of that call reuses it)."""
    return uuid.uuid4().hex


def env_number(env: Mapping[str, str], name: str, default: float, *, minimum: float, maximum: float) -> float:
    """``env[name]`` as a number within ``[minimum, maximum]``; the default when unset, malformed or out of range."""
    raw = str(env.get(name) or "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        log.warning("%s=%r is not a number; using %s", name, raw, default)
        return default
    if not minimum <= value <= maximum:
        log.warning("%s=%r is outside %s..%s; using %s", name, raw, minimum, maximum, default)
        return default
    return value


def never_reached(error: BaseException) -> bool:
    """True when the failure proves the request was not delivered (refused connection, unknown host, no route)."""
    if isinstance(error, urllib.error.URLError):
        error = error.reason if isinstance(error.reason, BaseException) else error
    return isinstance(error, (ConnectionRefusedError, socket.gaierror)) or (
        isinstance(error, OSError) and error.errno in (errno.ECONNREFUSED, errno.ENETUNREACH, errno.EHOSTUNREACH))


def error_code_of(body: str) -> str:
    """The machine ``code`` in a JSON error body (at the top, or inside ``detail``), else an empty string."""
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return ""
    for holder in (payload, payload.get("detail") if isinstance(payload, dict) else None):
        if isinstance(holder, dict) and isinstance(holder.get("code"), str):
            return holder["code"].strip().lower()
    return ""


def parse_capabilities(payload: Any) -> FrozenSet[str]:
    """The capability names a health answer lists (``capabilities`` at the top or inside ``data``), else none."""
    for holder in (payload, (payload or {}).get("data") if isinstance(payload, dict) else None):
        if isinstance(holder, dict) and holder.get("capabilities"):
            raw = holder["capabilities"]
            names = [k for k, v in raw.items() if v] if isinstance(raw, dict) else list(raw)
            return frozenset(str(n).strip().lower() for n in names if str(n).strip())
    return frozenset()



# --- Download accounting -------------------------------------------------------------------------------------------
# A lane restart once pulled ~2.4 MB/s for a minute and nothing in the log said which call it was (2026-11-13, home data
# cap). Every Quest response's size is now counted per endpoint (ids collapsed), and a summary of the biggest endpoints is
# logged at INFO every DOWNLOAD_REPORT_SECONDS, so the next burst names itself. Counting costs one len() per response.
DOWNLOAD_REPORT_SECONDS = 300.0
_ID_SEGMENT = re.compile(r"\b([a-z]+)_[0-9a-f]{8,}\b")
_downloads: Dict[str, list] = {}
_downloads_lock = threading.Lock()
_downloads_since = [time.monotonic()]
#: Everything this process downloaded since start (never reset by the periodic report): a ``tools call`` process is one
#: shell call, too short-lived for the periodic line, so it writes this total once when it exits.
_process_downloads: Dict[str, list] = {}


def endpoint_key(method: str, path: str) -> str:
    """``GET /api/quests/quest_ab12.../goals`` -> ``GET /api/quests/quest_*/goals`` (ids collapsed, query dropped)."""
    return f"{method} {_ID_SEGMENT.sub(lambda m: m.group(1) + '_*', path.split('?')[0])}"


def record_download(method: str, path: str, nbytes: int, now: Optional[float] = None,
                    query_names: Optional[Any] = None) -> Optional[str]:
    """Count one response; return the summary line when a report is due (and reset), else None.

    ``query_names`` (the request's query parameter names, never their values) tells two different questions to one path apart."""
    now = time.monotonic() if now is None else now
    key = endpoint_key(method, path)
    if query_names:
        key += "?" + ",".join(sorted(str(n) for n in query_names if n not in ("due_before", "if_none_match")))
    with _downloads_lock:
        row = _downloads.setdefault(key, [0, 0])
        row[0] += 1
        row[1] += int(nbytes)
        total_row = _process_downloads.setdefault(key, [0, 0])
        total_row[0] += 1
        total_row[1] += int(nbytes)
        if now - _downloads_since[0] < DOWNLOAD_REPORT_SECONDS:
            return None
        total = sum(r[1] for r in _downloads.values())
        top = sorted(_downloads.items(), key=lambda kv: kv[1][1], reverse=True)[:6]
        span = now - _downloads_since[0]
        _downloads.clear()
        _downloads_since[0] = now
    parts = "; ".join(f"{k} x{v[0]} = {v[1] / 1e6:.2f} MB" for k, v in top)
    return f"Quest API downloaded {total / 1e6:.2f} MB in the last {span:.0f}s: {parts}"

def reset_process_downloads() -> None:
    with _downloads_lock:
        _process_downloads.clear()


def process_download_line(label: str, top: int = 5) -> str:
    """One accounting line for everything this process downloaded (wire bytes), or "" when it made no request."""
    with _downloads_lock:
        rows = sorted(_process_downloads.items(), key=lambda kv: kv[1][1], reverse=True)
    if not rows:
        return ""
    total = sum(r[1] for _, r in rows)
    count = sum(r[0] for _, r in rows)
    parts = "; ".join(f"{k} x{v[0]} = {v[1]}" for k, v in rows[:top])
    return f"tools call {label} downloaded {total} bytes in {count} requests: {parts}"


class ProbeCache:
    """What each backend said about itself, once per process. A client is built for every tool call, so the answer lives
    here, not on the client: the first write to a backend probes it (under the lock, so concurrent writes wait for one
    probe), every later one reads the cache. A failed probe is remembered for ``PROBE_FAILURE_TTL_SECONDS`` and then tried
    again, so a backend that was briefly down does not keep write retry off until the process restarts."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.found: Dict[str, "tuple[FrozenSet[str], float]"] = {}    # base_url -> (capabilities, expires_at; 0 = never)
        self.logged: set = set()

    def clear(self) -> None:
        with self.lock:
            self.found.clear()
            self.logged.clear()


#: The process-wide cache (tests clear it with ``PROBE_CACHE.clear()``).
PROBE_CACHE = ProbeCache()


class ExchangeState(threading.local):
    """Per-thread facts about the request in flight: the idempotency key a write is sending, the HTTP status of the
    last answer, and whether the capability probe is running. Thread-local so concurrent tool calls never share a key."""

    def __init__(self) -> None:
        self.write_key: Optional[str] = None
        self.last_status: Optional[int] = None
        self.last_headers: Dict[str, str] = {}
        self.probing = False



#: Path segments that mean a caller passed no id: Python's None, JavaScript's null/undefined, or nothing at all.
EMPTY_ID_SEGMENTS = ("None", "null", "undefined", "")


def missing_id_segment(path: str) -> Optional[str]:
    """The segment of an /api/ path that stands for a missing id, or None when every segment is filled. A trailing slash
    is not a missing id."""
    segments = path.split("?", 1)[0].strip("/").split("/")
    for segment in segments[1:]:
        if segment in EMPTY_ID_SEGMENTS:
            return segment
    return None

class TransportMixin:
    """HTTP exchange, retry, typed writes and the capability probe for ``QuestClient``."""

    def init_transport(self, *, timeout: Optional[float], read_retries: Optional[int],
                       write_retry: Optional[str], retry_max_delay: Optional[float],
                       read_deadline: Optional[float] = None, env: Optional[Mapping[str, str]] = None) -> None:
        env = os.environ if env is None else env
        self.timeout = float(timeout) if timeout else env_number(
            env, QAR_QUEST_TIMEOUT_ENV_VAR, DEFAULT_TIMEOUT_SECONDS, minimum=0.1, maximum=3600)
        self.read_retries = int(read_retries) if read_retries is not None else int(env_number(
            env, QAR_QUEST_READ_RETRIES_ENV_VAR, DEFAULT_READ_RETRIES, minimum=0, maximum=MAX_RETRIES))
        self.write_retries = DEFAULT_WRITE_RETRIES
        self.retry_max_delay = float(retry_max_delay) if retry_max_delay else env_number(
            env, QAR_QUEST_RETRY_MAX_DELAY_ENV_VAR, DEFAULT_RETRY_MAX_DELAY_SECONDS, minimum=0.0, maximum=3600)
        self.read_deadline = float(read_deadline) if read_deadline else env_number(
            env, QAR_QUEST_READ_DEADLINE_ENV_VAR, DEFAULT_READ_DEADLINE_SECONDS, minimum=1.0, maximum=3600)
        mode = str(write_retry or env.get(QAR_QUEST_WRITE_RETRY_ENV_VAR) or "auto").strip().lower()
        if mode not in WRITE_RETRY_MODES:
            log.warning("%s=%r is not one of %s; using auto", QAR_QUEST_WRITE_RETRY_ENV_VAR, mode,
                        "/".join(WRITE_RETRY_MODES))
            mode = "auto"
        self.write_retry = mode
        self.capabilities: Optional[FrozenSet[str]] = None
        # Seams for tests: the pause between attempts, and the jitter source.
        self.sleep = time.sleep
        self.jitter = random.uniform
        self.clock = time.monotonic

    @property
    def exchange_state(self) -> ExchangeState:
        """The per-thread exchange facts, created on first use (a client built without ``__init__`` still works)."""
        holder = self.__dict__.get("exchange_holder")
        if holder is None:
            holder = self.__dict__["exchange_holder"] = ExchangeState()
        return holder

    # --- capability probe ---------------------------------------------------------------------

    def backend_capabilities(self) -> FrozenSet[str]:
        """What the backend says it supports, read from ``GET /api/health`` once per process and cached per base URL.

        Quest's health route is public and read-only. A backend that lists no ``capabilities``, answers with an error or
        does not answer at all is treated as supporting nothing optional: that is logged once per process and write retry
        stays off. The probe waits at most ``PROBE_TIMEOUT_SECONDS`` and is never an error, so an older or newer backend
        keeps working."""
        if self.__dict__.get("capabilities") is not None:
            return self.capabilities
        cache = PROBE_CACHE
        with cache.lock:
            hit = cache.found.get(self.base_url)
            if hit is not None and (hit[1] == 0 or self.clock() < hit[1]):
                self.capabilities = hit[0]
                return hit[0]
            found, reason = self.probe_health()
            cache.found[self.base_url] = (found, 0.0 if found else self.clock() + PROBE_FAILURE_TTL_SECONDS)
            first = self.base_url not in cache.logged
            cache.logged.add(self.base_url)
        self.capabilities = found
        if IDEMPOTENCY_CAPABILITY not in found and first:
            log.info("Quest backend does not advertise idempotent writes%s; write retry is off, so a failed write is "
                     "attempted once. Set %s=on to retry anyway.", reason, QAR_QUEST_WRITE_RETRY_ENV_VAR)
        return found

    def probe_health(self) -> "tuple[FrozenSet[str], str]":
        """One health read with a short timeout; never raises. Returns the capabilities and, on failure, why."""
        state = self.exchange_state
        saved = (state.write_key, state.last_status, state.last_headers, state.probing)
        state.write_key, state.probing = None, True
        try:
            payload = self._request("GET", HEALTH_PATH, timeout_override=min(self.timeout, PROBE_TIMEOUT_SECONDS))
            return parse_capabilities(payload), ""
        except (QuestApiError, QuestNotConfigured) as e:
            return frozenset(), f" (the health check failed: {e})"
        finally:
            state.write_key, state.last_status, state.last_headers, state.probing = saved

    def write_retry_enabled(self) -> bool:
        """Whether a write that carries an Idempotency-Key may be retried (see the module doc)."""
        if self.write_retry == "on":
            return True
        if self.write_retry == "off" or self.exchange_state.probing:
            return False
        return IDEMPOTENCY_CAPABILITY in self.backend_capabilities()

    # --- one exchange, with retry ---------------------------------------------------------------

    def attempt(self, method: str, path: str, *, params: Optional[Dict[str, Any]], body: Optional[Dict[str, Any]],
                timeout: float, key: Optional[str]) -> "tuple[int, Any]":
        from quest_ai_runner.world.tools import dry_run_writes   # QAR_DRY_RUN_WRITES: a write that is not allowed is recorded and refused, never sent
        dry_run_writes.quest_exchange(method, path, body)   # raises for a write that is not allowed
        refusal = refused_write(method, path)      # a child process of a run over attached files changes nothing by itself
        if refusal:
            raise QuestApiError(f"Quest API {method} {path} was not sent: {refusal}", status=403)
        url = f"{self.base_url}{path}"
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                url += "?" + urllib.parse.urlencode(clean)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", f"Bearer {self.api_key}")
        req.add_header("Content-Type", "application/json")
        # Ask for a compressed reply: urllib sends no Accept-Encoding, so every list read came down plain (an 11 MB task list, a 1.5 MB
        # openapi file) while the server compresses JSON to a few percent. The download counter below counts the bytes on the wire.
        req.add_header("Accept-Encoding", "gzip")
        if key:
            req.add_header(IDEMPOTENCY_HEADER, key)
        try:
            with open_url(req, timeout=timeout) as resp:
                raw = resp.read()
                line = record_download(method, path, len(raw), query_names=params.keys() if params else None)
                if str((getattr(resp, "headers", None) or {}).get("Content-Encoding", "")).lower() == "gzip" and raw:
                    import gzip
                    raw = gzip.decompress(raw)
                if line:
                    log.info("%s", line)
                try:
                    payload = json.loads(raw) if raw else None
                except ValueError:
                    payload = None  # a 2xx whose body is not JSON: the request itself was answered
                self.exchange_state.last_headers = {str(k).lower(): str(v) for k, v in dict(getattr(resp, "headers", None) or {}).items()}
                return int(getattr(resp, "status", 200) or 200), payload
        except urllib.error.HTTPError as e:
            err_raw = e.read()
            err_raw = decode_gzip_body(err_raw, e.headers)
            detail = err_raw.decode(errors="replace")
            retry_after = parse_retry_after((e.headers or {}).get("Retry-After") if e.headers is not None else None)
            code = error_code_of(detail)
            # A 409 coded idempotency_in_progress (it carries Retry-After too) is Quest saying a request with this
            # Idempotency-Key is still running: retry later with the same key.
            busy = e.code == 409 and (code == IDEMPOTENCY_IN_PROGRESS_CODE or retry_after is not None)
            raise QuestApiError(f"Quest API {method} {path} -> {e.code}: {detail}", status=e.code, retry_after=retry_after,
                                transient=e.code == 429 or e.code >= 500 or busy, code=code) from e
        except urllib.error.URLError as e:
            raise QuestApiError(f"Quest API {method} {path} unreachable: {e.reason}", transient=True,
                                outcome_unknown=not never_reached(e)) from e
        except (TimeoutError, OSError) as e:
            # A socket-level timeout/reset during the read escapes urlopen as a raw TimeoutError/OSError, NOT a
            # URLError. Wrapped here so every "never raises" caller contract holds. The request was sent, so a
            # write that ends this way may have been applied.
            raise QuestApiError(f"Quest API {method} {path} transport error: {e}", transient=True,
                                outcome_unknown=not never_reached(e)) from e

    def get_bytes(self, path: str, *, timeout: float = 120.0) -> bytes:
        """One authenticated GET whose reply is not JSON (a stored file), with the read retries."""
        if missing_id_segment(path) is not None:
            raise QuestApiError(f"Quest API GET {path}: the path has no id; the caller passed an empty id", status=400)
        self._require()
        attempt = 0
        while True:
            req = urllib.request.Request(f"{self.base_url}{path}", method="GET")
            req.add_header("Authorization", f"Bearer {self.api_key}")
            try:
                with open_url(req, timeout=timeout) as resp:
                    raw = resp.read()
                    line = record_download("GET", path, len(raw))
                    if line:
                        log.info("%s", line)
                    return decode_gzip_body(raw, getattr(resp, "headers", None))
            except urllib.error.HTTPError as e:
                error = QuestApiError(f"Quest API GET {path} -> {e.code}", status=e.code, transient=e.code == 429 or e.code >= 500)
            except (urllib.error.URLError, OSError) as e:
                error = QuestApiError(f"Quest API GET {path} transport error: {e}", transient=True)
            wait = self.backoff(attempt, error) if (error.transient and attempt < self.read_retries) else None
            if wait is None:
                raise error
            self.sleep(wait)
            attempt += 1

    def retries_for(self, method: str, key: Optional[str], timeout_override: Optional[float]) -> int:
        if timeout_override or self.exchange_state.probing:
            return 0
        if method == "GET":
            return self.read_retries
        if key and self.write_retry_enabled():
            return self.write_retries
        return 0

    def backoff(self, attempt: int, error: QuestApiError) -> Optional[float]:
        """Seconds to wait before retry number ``attempt + 1``, or None to stop (a Retry-After beyond the cap)."""
        if error.retry_after is not None:
            return error.retry_after if error.retry_after <= self.retry_max_delay else None
        ceiling = min(self.retry_max_delay, BACKOFF_BASE_SECONDS * (2 ** attempt))
        return ceiling / 2 + self.jitter(0, ceiling / 2)

    def send_request(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None,
                     body: Optional[Dict[str, Any]] = None, timeout_override: Optional[float] = None) -> Any:
        """One authenticated call to Quest with the client's retries; the public entry the evaluation harness and tools use."""
        return self._request(method, path, params=params, body=body, timeout_override=timeout_override)

    def _request(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None,
                 body: Optional[Dict[str, Any]] = None, timeout_override: Optional[float] = None) -> Any:
        """One call to Quest. A repeat of a quest-scoped read is answered from the per-process read cache while it is still valid, and a
        write by this process drops what it may have changed first (``quest_client_read_cache``)."""
        if method != "GET":
            read_cache.drop_my_quests(path)
        if not read_cache.enabled() or timeout_override:
            return self.request_over_wire(method, path, params=params, body=body, timeout_override=timeout_override)
        cache = read_cache.READ_CACHE
        if method != "GET":
            cache.note_write(method, path, body)
            try:
                return self.request_over_wire(method, path, params=params, body=body, timeout_override=timeout_override)
            finally:
                cache.note_write(method, path, body)     # a write that failed after being applied must not leave a stale read behind
                read_cache.drop_my_quests(path)
        if path == read_cache.MY_QUESTS_PATH and not params:
            rows = read_cache.load_my_quests(self)
            if rows is None:
                rows = self.request_over_wire(method, path, timeout_override=timeout_override)
                read_cache.save_my_quests(self, rows)
            return rows
        kind = cache.classify(path, params)
        if kind is None or missing_id_segment(path) is not None:
            return self.request_over_wire(method, path, params=params, body=body, timeout_override=timeout_override)
        self._require()
        key = (cache.scope_of(self), path, read_cache._clean(params))
        hit, payload, token = cache.lookup(self, key, kind[0], kind[1])
        if hit:
            return payload
        payload = self.request_over_wire(method, path, params=params, body=body, timeout_override=timeout_override)
        if payload is not None:
            cache.store(key, kind[0], frozenset({kind[1]}), payload, token)
        return payload

    def request_over_wire(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None,
                          body: Optional[Dict[str, Any]] = None, timeout_override: Optional[float] = None) -> Any:
        missing = missing_id_segment(path)
        if missing is not None:     # "" (an empty segment) is a missing id too
            # A caller passed no id (Python formats None as "None"): refuse here, naming the path, rather than ask Quest for
            # a resource called "None" (prod logged GET /api/quests/None/state 54 times, 2026-11-11).
            log.warning("Quest API %s %s not sent: the path has no id (%r); the caller passed an empty id", method, path, missing,
                        stack_info=True)     # the stack names the caller to fix
            raise QuestApiError(f"Quest API {method} {path}: the path has no id ({missing!r}); the caller passed an empty id", status=400)
        self._require()
        state = self.exchange_state
        key = state.write_key
        retries = self.retries_for(method, key, timeout_override)
        deadline = self.clock() + self.read_deadline if (method == "GET" and not timeout_override) else None
        attempt = 0
        while True:
            timeout = timeout_override or self.timeout
            if deadline is not None:
                timeout = max(0.5, min(timeout, deadline - self.clock()))     # an attempt never outlives the deadline
            try:
                status, payload = self.attempt(method, path, params=params, body=body, timeout=timeout, key=key)
            except QuestApiError as e:
                wait = self.backoff(attempt, e) if (e.transient and attempt < retries) else None
                if wait is not None and deadline is not None and self.clock() + wait >= deadline:
                    log.info("Quest API %s %s: the %.0fs read deadline would pass before retry %d; giving up", method, path,
                             self.read_deadline, attempt + 1)
                    wait = None
                if wait is None:
                    raise
                log.info("Quest API %s %s failed (%s); retry %d of %d in %.1fs", method, path,
                         e.status or "transport", attempt + 1, retries, wait)
                self.sleep(wait)
                attempt += 1
                continue
            state.last_status = status
            return payload

    # --- the typed write path -------------------------------------------------------------------

    def write_error(self, label: str, error: QuestApiError, *, not_done: bool = False) -> QuestWriteError:
        """Classify a failed write: 4xx (except 429, and a 409 that carries Retry-After, which is a request still in
        progress) is ``refused``; 429 and 503 are ``failed`` (the request was not
        processed); any other 5xx (a 500, 502 or 504 may follow a commit) and a request that was sent and never answered are
        ``unknown``; one that never left is ``failed``."""
        status = error.status
        detail = self.error_detail(error)
        busy = status == 409 and (error.code == IDEMPOTENCY_IN_PROGRESS_CODE or error.retry_after is not None)
        if busy:
            # Another request with this Idempotency-Key is still running (a retry that overlapped its first attempt). Quest
            # has not said no: try again shortly, which returns the first request's result.
            kind = ToolStatus.FAILED
            wait = f" Try again in {error.retry_after:.0f}s." if error.retry_after else ""
            message = f"{label} did not finish: Quest is still handling an earlier request with the same key ({detail}).{wait}"
        elif status is not None and 400 <= status < 500 and status != 429:
            kind = ToolStatus.REFUSED
            message = f"Not done: {detail}" if not_done else f"{label} was refused by Quest ({status}): {detail}"
        elif status is not None and status >= 500 and status != 503:
            # A write the server (or a gateway in front of it) answered 500, 502 or 504 to may have been applied before the
            # error: a proxy times out while the backend commits, a handler fails after its insert. Only 503 (unavailable)
            # says the request was not processed. A write is never a GET, so this is the write path's reading of a 5xx.
            kind = ToolStatus.UNKNOWN
            message = (f"{label}: OUTCOME UNKNOWN. Quest answered {status} ({detail}), which can come back after the write was "
                       f"applied, so it may or may not have happened. Look before trying again.")
            return QuestWriteError(message, write_status=kind, status=status, retry_after=error.retry_after,
                                   outcome_unknown=True, detail=detail)
        elif status is not None:
            kind = ToolStatus.FAILED
            wait = f" Quest asked to wait {error.retry_after:.0f}s before trying again." if error.retry_after else ""
            message = f"{label} did not happen: Quest answered {status} ({detail}).{wait}"
        elif error.outcome_unknown:
            kind = ToolStatus.UNKNOWN
            message = (f"{label}: OUTCOME UNKNOWN. The request was sent but Quest did not answer ({detail}), so it "
                       f"may or may not have been applied. Look before trying again.")
        else:
            kind = ToolStatus.FAILED
            message = f"{label} did not happen: Quest could not be reached ({detail})."
        return QuestWriteError(message, write_status=kind, status=status, retry_after=error.retry_after,
                               outcome_unknown=error.outcome_unknown, detail=detail)

    def _write(self, method: str, path: str, *, label: str, body: Optional[Dict[str, Any]] = None,
               params: Optional[Dict[str, Any]] = None, idempotency_key: Optional[str] = None,
               not_done: bool = False) -> WriteResult:
        """One content write: a ``WriteResult`` (applied, held or noop) or a raised ``QuestWriteError``; never an empty
        value. ``idempotency_key`` is sent as the ``Idempotency-Key`` header (and is what makes a retry safe)."""
        state = self.exchange_state
        state.write_key, state.last_status, state.last_headers = idempotency_key or None, None, {}
        try:
            payload = self._request(method, path, params=params, body=body)
        except QuestApiError as e:
            if isinstance(e, QuestWriteError) or getattr(e, "write_status", None) is not None:
                raise
            raise self.write_error(label, e, not_done=not_done) from e
        finally:
            state.write_key = None
        result = WriteResult.from_payload({} if payload is None else payload, state.last_status)
        header = state.last_headers.get(GOAL_ALREADY_EXISTED_HEADER)
        body_says = isinstance(payload, dict) and "already_existed" in payload
        if header is not None and not body_says and result.status is ToolStatus.APPLIED and header.strip().lower() == "true":
            # The body is read first (classify_payload); a backend that signals a repeat only in the header is read here.
            result.status = ToolStatus.NOOP
        return result
