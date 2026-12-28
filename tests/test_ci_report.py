import runpy
from pathlib import Path

report = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / ".github/scripts/report_pytest_failures.py")
)["main"]


def test_native_summary_includes_truncated_failures_and_preserves_failure(
    tmp_path, monkeypatch, capsys
):
    xml = tmp_path / "report.xml"
    failure = '<testcase><failure message="compute resource definition hash mismatch"/></testcase>'
    error = '<testcase><error message="unrecognized input"/></testcase>'
    xml.write_text("<testsuite>" + failure * 21 + error + "</testsuite>")
    summary = tmp_path / "summary"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    assert report([str(xml)]) == 1
    assert "2 more failures" in capsys.readouterr().out
    content = summary.read_text()
    assert "Compute resource digest | 21" in content
    assert "Other failures and errors | 1" in content
    assert "unrecognized input" not in content
    assert report([str(tmp_path / "absent")]) == 1
