import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from review_agent import build_report, build_review_prompt, parse_diff, run_checks
from review_agent.mcp_server import call_tool, handle

SAMPLE = (Path(__file__).resolve().parents[1] / "examples" / "sample.diff").read_text()


def test_diff_parser_tracks_files_and_lines():
    files = parse_diff(SAMPLE)
    assert [f.path for f in files] == ["src/payments.py", "tests/test_payments.py"]
    assert files[0].additions == 4
    assert files[1].additions == 2


def test_secret_in_added_line_is_a_blocker():
    findings = run_checks(parse_diff(SAMPLE))
    blockers = [f for f in findings if f.severity == "blocker"]
    assert blockers and blockers[0].file == "src/payments.py"


def test_missing_tests_warns_only_without_test_changes():
    code_only = SAMPLE.split("diff --git a/tests/")[0]
    findings = run_checks(parse_diff(code_only))
    assert any("without any test changes" in f.message for f in findings)
    findings_with_tests = run_checks(parse_diff(SAMPLE))
    assert not any("without any test changes" in f.message for f in findings_with_tests)


def test_report_and_prompt_are_grounded_in_diff():
    files = parse_diff(SAMPLE)
    findings = run_checks(files)
    report = build_report(files, findings, "Add refunds")
    assert "Add refunds" in report and "src/payments.py" in report
    prompt = build_review_prompt(files, findings, "Add refunds")
    assert "senior engineer reviewing" in prompt
    assert "src/payments.py" in prompt


def test_mcp_tools_list_and_call():
    listed = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = {tool["name"] for tool in listed["result"]["tools"]}
    assert names == {"review_diff", "scan_secrets", "build_review_prompt"}
    assert "payments.py" in call_tool("scan_secrets", {"diff": SAMPLE})
