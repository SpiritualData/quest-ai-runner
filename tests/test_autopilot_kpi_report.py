"""The end-of-run KPI report: the brief asks for it, the block parses, and it is posted with the run's task id."""
from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report as kr

OUTPUT = """Did the outreach.

KPI REPORT
{"values": [{"name": "Replies", "value": 3, "blocker": "The inbox login expired."}, {"name": "Security", "value": 80}]}
END KPI REPORT"""


class Client:
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def post_autopilot_kpi_report(self, *args):
        if self.fail:
            raise RuntimeError("503")
        self.calls.append(args)
        return {"recorded": [v["name"] for v in args[3]]}


def test_parse_reads_the_last_valid_block():
    data = kr.parse_report("KPI REPORT\nnot json\nEND KPI REPORT\n" + OUTPUT)
    assert [v["name"] for v in data["values"]] == ["Replies", "Security"]
    assert kr.parse_report("no block here") is None


def test_fenced_json_is_accepted():
    assert kr.parse_report('KPI REPORT\n```json\n{"values": []}\n```\nEND KPI REPORT') == {"values": []}


def test_report_run_posts_values_and_new_kpis():
    client = Client()
    text = 'KPI REPORT\n{"values": [{"name": "Cost", "value": 2, "x": 1}], "new_kpis": [{"name": "Cost", "kind": "count", "definition": "Dollars", "metric_id": ""}]}\nEND KPI REPORT'
    assert kr.report_run(client, "q1", "a1", "t1", text) is True
    assert client.calls == [("q1", "a1", "t1", [{"name": "Cost", "value": 2}], [{"name": "Cost", "kind": "count", "definition": "Dollars"}])]


def test_a_run_without_a_block_or_a_refused_post_reports_false_and_never_raises():
    assert kr.report_run(Client(), "q", "a", "t", "nothing") is False
    assert kr.report_run(Client(fail=True), "q", "a", "t", OUTPUT) is False


def test_brief_names_defined_kpis_or_asks_for_its_own():
    with_kpis = kr.brief_section([{"name": "Replies", "kind": "count", "definition": "Replies received", "metric_id": "esr_1"}])
    assert "Replies (count" in with_kpis and "esr_1" in with_kpis and "new_kpis" not in with_kpis.split("END KPI REPORT")[0].split("KPI REPORT")[-1]
    own = kr.brief_section([])
    assert "no KPI yet" in own and '"new_kpis"' in own and own.rstrip().endswith(kr.END)


def test_output_shows_kpis_as_plain_lines_not_the_json_block():
    shown = kr.with_readable_kpis(OUTPUT, "")
    assert "KPI REPORT" not in shown and "{" not in shown
    assert "- Replies: 3 (blocked: The inbox login expired.)" in shown and "- Security: 80" in shown
    # The final reply may lack the block while the deep output holds it.
    assert "- Replies: 3" in kr.with_readable_kpis("Did the outreach.", OUTPUT)
    assert kr.with_readable_kpis("plain", "") == "plain"


def test_feedback_from_the_sheet_reaches_the_next_run():
    brief = kr.brief_section([{"name": "Replies", "kind": "count", "definition": "Replies received"}],
                             {"last_run": {"task_id": "t1", "reaction": "not_helpful"}, "comments": [{"kpi": "Replies", "author": "Payal", "text": "Count only real replies."}]})
    assert "Not helpful" in brief and 'Payal on the Replies row: "Count only real replies."' in brief
    assert "Feedback" not in kr.brief_section([], None)


def test_the_brief_says_which_output_was_rated_and_carries_the_words():
    brief = kr.brief_section([], {"last_run": {"at": "2026-12-28T09:00:00", "headline": "Sent 3 replies", "reaction": "not_helpful", "note": "Too long."},
                                  "earlier_notes": [{"at": "2026-12-27T09:00:00", "headline": "Cut costs", "reaction": "helpful", "note": "Keep this."}]})
    assert 'marked your output of 2026-12-28 ("Sent 3 replies") Not helpful' in brief and 'They wrote: "Too long."' in brief
    assert 'Earlier, on your output of 2026-12-27 ("Cut costs"), marked Helpful: "Keep this."' in brief


def test_a_value_without_a_number_is_left_out_and_unknown_names_make_it_false():
    client = Client()
    text = 'KPI REPORT\n{"values": [{"name": "Cost", "value": null}, {"name": "Replies", "value": 2}]}\nEND KPI REPORT'
    assert kr.report_run(client, "q", "a", "t", text) is True
    assert client.calls[0][3] == [{"name": "Replies", "value": 2}]

    class Unknown(Client):
        def post_autopilot_kpi_report(self, *args):
            return {"recorded": [], "unknown": ["Ghost"]}
    assert kr.report_run(Unknown(), "q", "a", "t", text) is False


def test_a_write_quest_refused_without_raising_reports_false():
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import ToolStatus

    class Refused(Client):
        def post_autopilot_kpi_report(self, *args):
            return WriteResult({}, ToolStatus.REFUSED, detail="403 not a member")
    assert kr.report_run(Refused(), "q", "a", "t", OUTPUT) is False


def test_an_incomplete_new_kpi_is_left_out_and_the_values_still_post():
    """Quest refuses the whole report (422) when a new KPI lacks its definition, so the runner drops that one definition, not the values."""
    out = ('KPI REPORT\n{"values": [{"name": "Replies", "value": 2, "blocker": ""}], "new_kpis": [{"name": "Replies", "kind": "count", "definition": "Replies sent this run"},'
           ' {"name": "Vague", "kind": "count", "definition": ""}, {"name": "Odd", "kind": "score", "definition": "x"}]}\nEND KPI REPORT')
    client = Client()
    assert kr.report_run(client, "q1", "ap1", "t1", out) is True
    sent_new = client.calls[0][4]
    assert [n["name"] for n in sent_new] == ["Replies"]
    assert [v["name"] for v in client.calls[0][3]] == ["Replies"]
