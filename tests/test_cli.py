import csv
import json
import subprocess
import sys
from pathlib import Path


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "scripts/run_ranking_eval.py", *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def test_cli_writes_ranking_json_and_scorecard_csv(tmp_path):
    ranking = tmp_path / "ranking.json"
    scorecard = tmp_path / "scorecard.csv"
    report = tmp_path / "report.md"

    proc = run_cli(
        "data/fixtures/synthetic/capgemini_ai_paris.json",
        "--out", str(ranking),
        "--scorecard", str(scorecard),
        "--comparison-report", str(report),
        "--sourcing-budget-minutes", "25",
    )

    assert proc.returncode == 0, proc.stderr
    ranking_data = json.loads(ranking.read_text())
    assert ranking_data["job_id"] == "job_capgemini_ai_paris"
    assert ranking_data["selected"]
    assert ranking_data["selected"][0]["evidence_used"]
    assert ranking_data["selected"][0]["evidence_hashes"]
    assert "University recruiter hiring" not in ranking.read_text()

    rows = list(csv.DictReader(scorecard.open()))
    assert rows
    assert rows[0]["scorecard_status"] == "ranking_complete"
    assert rows[0]["rating_batch_id"]
    assert rows[0]["source_label_hidden"] == "true"
    assert rows[0]["sourcing_budget_minutes"] == "25"

    report_text = report.read_text()
    assert "# Field Comparison Report" in report_text
    assert "Manual top contacts" in report_text
    assert "System top contacts" in report_text
    assert "Overlap count" in report_text


def test_cli_missing_fixture_exits_nonzero(tmp_path):
    proc = run_cli(str(tmp_path / "missing.json"), "--out", str(tmp_path / "x.json"), "--scorecard", str(tmp_path / "x.csv"))

    assert proc.returncode != 0
    assert "not found" in proc.stderr
