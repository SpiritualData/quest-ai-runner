"""Life-intent tools: the six operations, the client calls under them, and the no-churn rules.

The stub backend models what the real one does (the user-edit lock, the ask for a user-placed move,
the digest gate, revisions), not just its reply shape, so a tool that printed a refusal as success
would fail here. No network and no model.
"""
import json

import pytest

from quest_ai_runner.body.hands.quest_operations import tools_quest_intents as intents
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
from quest_ai_runner.body.internal_context.quest.client.quest_client_intents import refusal_of
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError

CREDS = {"QUEST_BASE_URL": "https://quest.example", "QUEST_API_KEY": "key"}


class StubIntentsBackend:
    """Same method names as the real client; answers the way the server does."""

    def __init__(self):
        self.intents = [{"intentId": "int_a", "name": "Health", "visionStatement": "I am strong.",
                         "questCount": 1, "quests": [{"questId": "q_placed"}]}]
        self.unsorted = ["q_new"]
        self.placed_by_user = {"q_placed"}
        self.records = {"esr_1": {"recordId": "esr_1", "type": "solution", "revision": 3,
                                  "fields": {"name": "Run weekly", "goals": "Run 3 times"},
                                  "fieldMeta": {"goals": {"by": "user", "editedByUser": True}}}}
        self.digest = "d1"
        self.last_digest_seen = None
        self.writes = 0
        self.model_calls = 0
        self.down = False

    def list_intents(self, **kw):
        self.last_owner = kw
        return None if self.down else {"intents": self.intents, "unsorted": self.unsorted}

    def get_spec(self, subject_type, subject_id):
        return None if self.down else {"records": list(self.records.values()), "digest": self.digest}

    def refresh_spec(self, subject_type, subject_id, *, reason="manual", force=False):
        if self.last_digest_seen == self.digest and not force:
            return {"changed": False, "skipped": "digest_unchanged", "applied": [], "asks": [], "digest": self.digest}
        self.last_digest_seen = self.digest
        self.model_calls += 1
        self.writes += 1
        return {"changed": True, "applied": [{"recordId": "esr_2", "action": "created", "fields": ["name"]}],
                "asks": [{"decisionId": "dec_9", "kind": "intent_rename", "subjectId": "int_a"}],
                "digest": self.digest}

    def edit_spec_record(self, record_id, fields, expected_revision, *, status=None):
        row = self.records[record_id]
        locked = [k for k in fields if (row["fieldMeta"].get(k) or {}).get("editedByUser")]
        if locked:
            return {"refused": True, "status": 409, "code": "FIELD_LOCKED", "message": "locked", "lockedFields": locked}
        if expected_revision != row["revision"]:
            return {"refused": True, "status": 409, "code": "REVISION_CONFLICT", "message": "stale", "lockedFields": []}
        row["fields"].update(fields)
        row["revision"] += 1
        self.writes += 1
        return dict(row)

    def create_sub_intent(self, record_id, name, opportunity, **kw):
        self.sub_calls = getattr(self, "sub_calls", []) + [(record_id, name, opportunity, kw)]
        if getattr(self, "direct", False):
            return {"intent": {"intentId": "int_sub", "name": name}, "wroteChildSide": True,
                    "wroteParentSide": True, "status": "active"}
        return {"pending": True, "decisionId": "dec_sub"}

    def place_quest(self, quest_id, intent_id, **kw):
        if quest_id in self.placed_by_user:
            return {"applied": [], "errors": [],
                    "pending": [{"questId": quest_id, "decisionId": "dec_7"}]}
        if intent_id == "int_missing":
            return {"applied": [], "errors": [{"questId": quest_id, "code": "NOT_FOUND", "message": "no such intent"}],
                    "pending": []}
        self.writes += 1
        return {"applied": [{"questId": quest_id, "intentId": intent_id}], "errors": [], "pending": []}


def invoke(builder, backend, args, quest_id="q_new"):
    spec = builder(CREDS, client_factory=lambda: backend)
    return ToolRegistry([spec]).invoke(spec.name, args, ToolContext(quest_id=quest_id))


# --- reads ---------------------------------------------------------------------------------------

def test_list_intents_shows_ids_and_counts():
    result = invoke(intents.list_intents_spec, StubIntentsBackend(), {})
    assert result.ok and "int_a" in result.text and "1 unsorted" in result.text


def test_a_failed_read_is_not_reported_as_no_intents():
    backend = StubIntentsBackend()
    backend.down = True
    for builder, args in ((intents.list_intents_spec, {}), (intents.get_spec_spec, {})):
        result = invoke(builder, backend, args)
        assert not result.ok and "Do not assume" in result.text


def test_get_spec_marks_fields_the_person_edited_and_defaults_to_this_quest():
    result = invoke(intents.get_spec_spec, StubIntentsBackend(), {})
    assert result.ok and "esr_1" in result.text and "person edited: goals" in result.text


# --- refresh: the digest gate and the churn rule -------------------------------------------------

def test_refresh_reports_writes_and_the_ask_it_raised():
    result = invoke(intents.refresh_spec_spec, StubIntentsBackend(), {"reason": "autopilot"})
    assert result.ok and "1 records written, 1 asks raised" in result.text and "dec_9" in result.text


def test_unchanged_inputs_write_nothing_and_call_no_model_on_the_second_refresh():
    backend = StubIntentsBackend()
    invoke(intents.refresh_spec_spec, backend, {})
    writes, calls = backend.writes, backend.model_calls
    again = invoke(intents.refresh_spec_spec, backend, {})
    assert again.ok and "Nothing changed" in again.text
    assert (backend.writes, backend.model_calls) == (writes, calls)


def test_five_turns_over_an_unchanged_spec_write_once():
    backend = StubIntentsBackend()
    for _ in range(5):
        invoke(intents.refresh_spec_spec, backend, {"reason": "chat"})
    assert backend.writes == 1


def test_refresh_rejects_an_unknown_reason_without_calling_the_backend():
    backend = StubIntentsBackend()
    assert not invoke(intents.refresh_spec_spec, backend, {"reason": "whenever"}).ok
    assert backend.writes == 0


# --- edits: the user-edit lock and revisions -----------------------------------------------------

def test_a_field_the_person_edited_is_refused_not_reported_as_changed():
    backend = StubIntentsBackend()
    result = invoke(intents.edit_spec_record_spec, backend,
                    {"record_id": "esr_1", "fields": {"goals": "Run daily"}, "expected_revision": 3})
    assert not result.ok and "person edited goals" in result.text and "human_statement" in result.text
    assert backend.records["esr_1"]["fields"]["goals"] == "Run 3 times" and backend.writes == 0


def test_an_edit_reads_the_revision_when_the_subject_is_named():
    backend = StubIntentsBackend()
    result = invoke(intents.edit_spec_record_spec, backend,
                    {"record_id": "esr_1", "fields": {"name": "Run twice weekly"}})
    assert result.ok and backend.records["esr_1"]["revision"] == 4


def test_a_stale_revision_asks_for_a_re_read():
    result = invoke(intents.edit_spec_record_spec, StubIntentsBackend(),
                    {"record_id": "esr_1", "fields": {"name": "x"}, "expected_revision": 1})
    assert not result.ok and "get_spec" in result.text


# --- placement: the ask path ---------------------------------------------------------------------

def test_placing_an_unsorted_quest_lands():
    backend = StubIntentsBackend()
    result = invoke(intents.place_quest_spec, backend, {"intent_id": "int_a"})
    assert result.ok and "placed under intent int_a" in result.text and backend.writes == 1


def test_moving_a_quest_the_person_placed_is_held_as_an_ask_not_done():
    backend = StubIntentsBackend()
    result = invoke(intents.place_quest_spec, backend, {"quest_id": "q_placed", "intent_id": "int_a"})
    assert result.status.value == "held" and "NOT done" in result.text and "dec_7" in result.text and backend.writes == 0


def test_a_per_move_error_is_a_failure():
    result = invoke(intents.place_quest_spec, StubIntentsBackend(), {"intent_id": "int_missing"})
    assert not result.ok and "NOT_FOUND" in result.text


def test_a_202_ask_from_the_server_is_surfaced():
    class Asking(StubIntentsBackend):
        def refresh_spec(self, *a, **kw):
            return {"pending": True, "decisionId": "dec_3"}

    result = invoke(intents.refresh_spec_spec, Asking(), {})
    assert result.status.value == "held" and "NOT done" in result.text and "dec_3" in result.text


# --- sub-intents ---------------------------------------------------------------------------------

def test_list_intents_names_the_parent_of_a_sub_intent():
    backend = StubIntentsBackend()
    backend.intents.append({"intentId": "int_s", "name": "Running", "visionStatement": "I run.", "questCount": 0,
                            "arisesFrom": {"intentId": "int_a", "recordId": "esr_9", "reveal": "private"}})
    result = invoke(intents.list_intents_spec, backend, {})
    assert "1 top intents and 1 sub-intents" in result.text
    assert "int_s Running [sub-intent of Health, record esr_9]" in result.text


def test_a_quest_can_be_placed_under_a_sub_intent():
    backend = StubIntentsBackend()
    result = invoke(intents.place_quest_spec, backend, {"intent_id": "int_s"})
    assert result.ok and "placed under intent int_s" in result.text
    assert "sub-intent" in intents.place_quest_spec(CREDS).description


def test_create_sub_intent_is_held_as_an_ask_not_done():
    backend = StubIntentsBackend()
    result = invoke(intents.create_sub_intent_spec, backend,
                    {"record_id": "esr_9", "name": "Running", "opportunity": "Its own races and community."})
    assert result.status.value == "held" and "NOT done" in result.text and "dec_sub" in result.text
    assert backend.sub_calls[0][:3] == ("esr_9", "Running", "Its own races and community.")


def test_create_sub_intent_reports_a_direct_creation():
    backend = StubIntentsBackend()
    backend.direct = True
    result = invoke(intents.create_sub_intent_spec, backend,
                    {"record_id": "esr_9", "name": "Running", "opportunity": "x"})
    assert result.ok and "int_sub" in result.text


def test_create_sub_intent_description_says_it_is_created_at_once():
    description = intents.create_sub_intent_spec(CREDS).description
    assert "at once" in description and "Ask for" not in description


def test_create_sub_intent_needs_the_opportunity_and_a_short_one():
    backend = StubIntentsBackend()
    assert not invoke(intents.create_sub_intent_spec, backend, {"record_id": "esr_9", "name": "Running"}).ok
    long = invoke(intents.create_sub_intent_spec, backend,
                  {"record_id": "esr_9", "name": "Running", "opportunity": "x" * 401})
    assert not long.ok and not hasattr(backend, "sub_calls")


def test_create_sub_intent_refusal_is_not_success():
    class Refusing(StubIntentsBackend):
        def create_sub_intent(self, *a, **kw):
            return {"refused": True, "status": 400, "code": "INVALID", "message": "name taken", "lockedFields": []}

    result = invoke(intents.create_sub_intent_spec, Refusing(), {"record_id": "r", "name": "n", "opportunity": "o"})
    assert not result.ok and "name taken" in result.text


# --- the client: paths, wire shape and refusals --------------------------------------------------

class Recorder(QuestClient):
    def __init__(self, reply=None, error=None):
        super().__init__("https://quest.example", "key")
        self.sent = []
        self.reply, self.error = reply, error

    def _request(self, method, path, *, params=None, body=None, timeout_override=None):
        self.sent.append((method, path, params, body))
        if self.error:
            raise self.error
        return self.reply


def test_client_calls_the_contract_paths_in_camel_case_and_never_sends_an_actor():
    client = Recorder(reply={})
    client.list_intents(owner_type="team", owner_id="t1")
    client.get_spec("quest", "q1")
    client.refresh_spec("intent", "int_a", reason="autopilot", force=True)
    client.edit_spec_record("esr_1", {"name": "x"}, 2)
    client.place_quest("q1", None, owner_type="user")
    assert [(m, p) for m, p, _, _ in client.sent] == [
        ("GET", "/api/intents/overview"), ("GET", "/api/intents/specs/quest/q1"),
        ("POST", "/api/intents/specs/intent/int_a/refresh"), ("PATCH", "/api/intents/records/esr_1"),
        ("PUT", "/api/intents/placements")]
    assert client.sent[0][2] == {"ownerType": "team", "ownerId": "t1", "includeArchived": None}
    assert client.sent[2][3] == {"reason": "autopilot", "force": True}
    assert client.sent[3][3] == {"expectedRevision": 2, "fields": {"name": "x"}}
    assert client.sent[4][3] == {"ownerType": "user", "moves": [{"questId": "q1", "intentId": None}]}
    assert all("actor" not in json.dumps(body or {}).lower() for _, _, _, body in client.sent)


def test_human_statement_is_sent_as_camel_case_only_when_non_blank():
    client = Recorder(reply={})
    client.edit_spec_record("esr_1", {"goals": "x"}, 2, human_statement="  change the goals to x ")
    client.edit_spec_record("esr_1", {"goals": "x"}, 2, human_statement="   ")
    client.edit_spec_record("esr_1", {"goals": "x"}, 2)
    client.archive_spec_record("esr_1", human_statement="archive it")
    client.archive_spec_record("esr_1")
    assert client.sent[0][3]["humanStatement"] == "  change the goals to x "
    assert all("humanStatement" not in body for _, _, _, body in client.sent[1:3])
    assert client.sent[3][:2] == ("DELETE", "/api/intents/records/esr_1?humanStatement=archive+it") and client.sent[3][3] is None   # a DELETE has no body: the words ride in the query string
    assert client.sent[4][3] is None


def test_human_statement_reaches_place_and_sub_intent_bodies():
    client = Recorder(reply={})
    client.place_quest("q1", "int_a", human_statement="put it there")
    client.create_sub_intent("esr_9", "Running", "Own races", human_statement="split it")
    assert client.sent[0][3]["humanStatement"] == "put it there"
    assert client.sent[1][3]["humanStatement"] == "split it"


def test_update_intent_sends_the_intents_own_spec_text_and_reorder_solutions_the_order():
    client = Recorder(reply={})
    client.update_intent("int_a", 3, opportunity="Others reuse it", solution_coherence="Food feeds training.", solution_diagram="flowchart TD\n  A --> B")
    client.update_intent("int_a", 4, name="Vitality", solution_coherence="", human_statement="clear the coherence")
    client.reorder_solutions("quest", "q1", ("esr_b", "esr_a"))
    client.reorder_solutions("intent", "int_a", ["esr_c"], human_statement="put this first")
    assert [(m, p) for m, p, _, _ in client.sent] == [
        ("PATCH", "/api/intents/int_a"), ("PATCH", "/api/intents/int_a"),
        ("PUT", "/api/intents/specs/quest/q1/solutions/order"), ("PUT", "/api/intents/specs/intent/int_a/solutions/order")]
    assert client.sent[0][3] == {"expectedRevision": 3, "opportunity": "Others reuse it", "solutionCoherence": "Food feeds training.",
                                 "solutionDiagram": "flowchart TD\n  A --> B"}
    assert client.sent[1][3] == {"expectedRevision": 4, "name": "Vitality", "solutionCoherence": "", "humanStatement": "clear the coherence"}   # empty clears: it is sent
    assert client.sent[2][3] == {"recordIds": ["esr_b", "esr_a"]}
    assert client.sent[3][3] == {"recordIds": ["esr_c"], "humanStatement": "put this first"}


def test_edit_spec_record_tool_passes_human_statement_only_when_given_and_describes_it():
    seen = []

    class Backend(StubIntentsBackend):
        def edit_spec_record(self, record_id, fields, expected_revision, **kw):
            seen.append(kw)
            return {"recordId": record_id, "revision": expected_revision + 1}

    invoke(intents.edit_spec_record_spec, Backend(), {"record_id": "esr_1", "fields": {"goals": "x"}, "expected_revision": 3})
    invoke(intents.edit_spec_record_spec, Backend(), {"record_id": "esr_1", "fields": {"goals": "x"}, "expected_revision": 3,
                                                      "human_statement": "please change goals"})
    assert seen == [{}, {"human_statement": "please change goals"}]
    spec = intents.edit_spec_record_spec(CREDS)
    assert spec.parameters["properties"]["human_statement"]["description"] == (
        "The person's own words asking for exactly this change, verbatim. Omit unless they asked for it; "
        "a field the person edited can only be changed with their words.")
    assert "refused" not in spec.description and "human_statement" in spec.description


def test_a_409_becomes_an_explicit_refusal_with_the_locked_fields():
    detail = json.dumps({"detail": {"code": "FIELD_LOCKED", "message": "edited", "lockedFields": ["goals"]}})
    client = Recorder(error=QuestApiError(f"Quest API PATCH /x -> 409: {detail}", status=409))
    result = client.edit_spec_record("esr_1", {"goals": "x"}, 1)
    assert result["refused"] and result["code"] == "FIELD_LOCKED" and result["lockedFields"] == ["goals"]


def test_a_failed_write_is_never_an_empty_dict_and_a_failed_read_is_none():
    client = Recorder(error=QuestApiError("unreachable"))
    assert client.refresh_spec("quest", "q1")["refused"] is True
    assert client.get_spec("quest", "q1") is None and client.list_intents() is None
    assert refusal_of(QuestApiError("plain", status=500))["message"] == "plain"


def test_client_posts_a_sub_intent_in_camel_case_and_returns_the_202_unchanged():
    client = Recorder(reply={"pending": True, "decisionId": "dec_1"})
    out = client.create_sub_intent("esr_9", "Running", "Own races", vision_statement="I run.")
    assert out == {"pending": True, "decisionId": "dec_1"}
    assert client.sent[0][:2] == ("POST", "/api/intents/records/esr_9/sub-intents")
    assert client.sent[0][3] == {"name": "Running", "visionStatement": "I run.", "opportunity": "Own races"}


def test_the_client_returns_a_202_body_unchanged():
    client = Recorder(reply={"pending": True, "decisionId": "dec_1"})
    assert client.place_quest("q1", "int_a") == {"pending": True, "decisionId": "dec_1"}


# --- registration --------------------------------------------------------------------------------

def test_writes_are_on_request_only_and_reads_are_not():
    specs = {n: b(CREDS) for n, b in intents.QUEST_INTENT_BUILDERS.items()}
    assert {n for n, s in specs.items() if s.on_request_only} == {"refresh_spec", "edit_spec_record", "place_quest", "create_sub_intent"}
    assert not specs["list_intents"].mutates and not specs["get_spec"].mutates
    assert not hasattr(intents, "SPEC_KEEPING_PINS")   # no intents tool is pinned to an autopilot pass


def test_no_credentials_means_no_intent_tools():
    assert all(build({}) is None for build in intents.QUEST_INTENT_BUILDERS.values())


def test_create_sub_intent_passes_reveal_and_rejects_unknown_levels():
    seen = {}

    class Backend:
        def create_sub_intent(self, record_id, name, opportunity, **kw):
            seen.update(kw)
            return {"pending": True, "decisionId": "teamdec_1"}

    ok = invoke(intents.create_sub_intent_spec, Backend(),
                {"record_id": "esr_9", "name": "Running", "opportunity": "Its own needs.", "reveal": "name"})
    assert ok.status.value == "held" and seen["reveal"] == "name"
    seen.clear()
    assert invoke(intents.create_sub_intent_spec, Backend(),
                  {"record_id": "esr_9", "name": "Running", "opportunity": "x", "reveal": "everyone"}).ok is False
    assert not seen
    invoke(intents.create_sub_intent_spec, Backend(), {"record_id": "esr_9", "name": "Running", "opportunity": "x"})
    assert seen["reveal"] is None


def test_apply_spec_edit_says_solutions_are_kept_in_priority_order():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_intents import apply_spec_edit_spec
    text = apply_spec_edit_spec({}).description
    assert "priority order for the intent" in text and "sub-intent" in text and "fields.before" in text and "—" not in text


# --- the newer server's shape: subject block, findings, field standards, catalog, quest intent ---

NEW_SPEC = {"subjectType": "intent", "subjectId": "int_q", "digest": "d1", "subject": {
    "subjectType": "intent", "subjectId": "int_q", "questId": "q1", "name": "Launch the course", "visionStatement": "The course is live.",
    "opportunity": "A first cohort.", "owner": "The founder", "revision": 4,
    "arisesFrom": {"subjectType": "intent", "subjectId": "int_a", "name": "Health", "recordId": "esr_i", "solutionId": "esr_s"},
    "questValues": {"purpose": "Get paid.", "currentState": "No signups yet.", "acceptanceCriteria": "", "preferencesText": ""}},
    "records": [{"recordId": "esr_p", "type": "problem", "revision": 2, "fields": {"description": "Nobody has paid."},
                 "findings": [{"rule": "required", "severity": "incomplete", "field": "who_has_it", "message": "Empty."}]},
                {"recordId": "derived:q1:implementation:placed", "type": "implementation", "revision": 1, "derived": True, "fields": {"name": "Placed quest"}}]}


def test_get_spec_shows_the_subject_the_quests_context_apart_and_the_gaps():
    class Backend(StubIntentsBackend):
        def get_spec(self, subject_type, subject_id):
            return NEW_SPEC

        def get_spec_columns(self):
            return {"types": {"problem": {"fields": [{"key": "description", "required": True, "prompt": "What is the problem?"},
                                                    {"key": "solution_ids", "readOnly": True}]}}}
    result = invoke(intents.get_spec_spec, Backend(), {})
    assert "Subject int_q (rev 4): Launch the course" in result.text and "Arises from: implementation esr_i of solution esr_s in Health" in result.text
    assert "not specification records" in result.text and "Purpose: Get paid." in result.text and "Current state: No signups yet." in result.text
    assert "[1 to fix: who_has_it]" in result.text and "problem fields: description [required]" in result.text
    assert "placed, read only" not in result.text or "computed from a quest's placement" in result.text


def test_a_field_standards_refusal_names_the_fields_and_is_a_refusal():
    findings = [{"rule": "one-liner", "severity": "error", "field": "description", "message": "Keep it to one line."}]

    class Backend(StubIntentsBackend):
        def edit_spec_record(self, record_id, fields, expected_revision, **kw):
            return {"refused": True, "status": 422, "code": "FIELD_STANDARDS", "message": "x", "lockedFields": [], "findings": findings}
    result = invoke(intents.edit_spec_record_spec, Backend(), {"record_id": "esr_1", "fields": {"description": "a\nb"}, "expected_revision": 3})
    assert result.status.value == "refused" and "description" in result.text and "Keep it to one line." in result.text and "do not loop" in result.text


def test_refusal_of_keeps_the_findings_and_new_client_calls_use_the_contract_paths():
    detail = json.dumps({"detail": {"code": "FIELD_STANDARDS", "message": "no", "findings": [{"rule": "R4", "severity": "error", "field": "description", "message": "A task."}]}})
    refusal = refusal_of(QuestApiError(f"Quest API POST /x -> 422: {detail}", status=422))
    assert refusal["code"] == "FIELD_STANDARDS" and refusal["findings"][0]["rule"] == "R4"
    client = Recorder(reply={})
    client.get_spec_columns()
    client.export_spec("quest", "q1")
    client.update_spec_subject("quest", "q1", 4, vision_statement="v", quest_values={"current_state": "s"}, purpose="p")
    client.create_spec_record("quest", "q1", "problem", {"description": "d"}, repo_id="prob-a")
    assert [(m, p) for m, p, _, _ in client.sent] == [("GET", "/api/intents/specs/columns"), ("GET", "/api/intents/specs/quest/q1/export"),
                                                     ("PATCH", "/api/intents/specs/quest/q1/subject"), ("POST", "/api/intents/specs/quest/q1/records")]
    assert client.sent[2][3] == {"expectedRevision": 4, "visionStatement": "v", "purpose": "p", "questValues": {"current_state": "s"}}
    assert client.sent[3][3]["repoId"] == "prob-a"


def test_an_older_server_without_the_catalog_gives_none_not_an_error():
    client = Recorder(error=QuestApiError("not found", status=404))
    assert client.get_spec_columns() is None and client.export_spec("quest", "q1") is None
