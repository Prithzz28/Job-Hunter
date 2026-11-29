import csv
import json

from job_hunter import cli, sources
from job_hunter.output import load_tracker, norm_date, save_tracker
from conftest import EXAMPLES


def test_tracker_survives_spreadsheet_edits(tmp_path):
    """Excel/LibreOffice add a BOM and rewrite dates; statuses must survive."""
    f = tmp_path / "t.csv"
    f.write_text("﻿status,score,title,url,first_seen,notes\nApplied,90,Dev,https://a,11-23-26,called\n",
                 encoding="utf-8")
    rows = load_tracker(f)
    assert rows["https://a"]["status"] == "Applied"
    assert rows["https://a"]["first_seen"] == "2026-11-23"
    save_tracker(f, rows.values())
    assert load_tracker(f)["https://a"]["notes"] == "called"


def test_norm_date():
    assert norm_date("2026-11-23") == norm_date("11-23-26") == norm_date("23.11.2026") == "2026-11-23"


def fake_source(profile, cfg):
    mk = sources.job
    return [
        mk("Fake", "Senior Backend Engineer", "Lumen", "Austin, TX", "https://jobs.test/1",
           "Go, PostgreSQL, Kubernetes, Kafka, distributed systems, microservices, AWS, gRPC. <script>x</script>"),
        mk("Fake", "Senior Backend Engineer", "Lumen", "Austin, TX", "https://jobs.test/1-dup", "duplicate"),
        mk("Fake", "Account Executive", "Lumen", "Austin, TX", "https://jobs.test/2", "Sales, CRM, quota"),
        mk("Fake", "Staff Platform Engineer", "Orbit", "Remote - US", "https://jobs.test/3",
           "Kubernetes, Terraform, AWS, Go, observability, CI/CD, Prometheus", remote=True),
    ]


def test_end_to_end_offline(tmp_path, monkeypatch):
    monkeypatch.setattr(sources, "SOURCES", {"fake": fake_source})
    monkeypatch.setattr(cli, "SOURCES", {"fake": fake_source})
    monkeypatch.chdir(tmp_path)                         # no config.json here
    out = tmp_path / "out"
    args = [str(EXAMPLES / "senior_backend_engineer_us.txt"), "-o", str(out)]
    assert cli.main(args) == 0
    rows = list(csv.DictReader((out / "jobs_tracker.csv").open(encoding="utf-8-sig")))
    assert [r["url"] for r in rows] == ["https://jobs.test/1", "https://jobs.test/3"]
    report = (out / "report.html").read_text(encoding="utf-8")
    assert "Senior Backend Engineer" in report and "<script>x" not in report
    data = json.loads((out / "matches.json").read_text(encoding="utf-8"))
    assert data["profile"]["roles"][0] == "backend" and len(data["matches"]) == 2

    # mark one as applied, run again: nothing new, status kept
    rows[0]["status"] = "Applied"
    with (out / "jobs_tracker.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    assert cli.main(args) == 0
    assert "0 new job matches" in (out / "report.html").read_text(encoding="utf-8")
    assert load_tracker(out / "jobs_tracker.csv")["https://jobs.test/1"]["status"] == "Applied"


def test_profile_flag(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert cli.main([str(EXAMPLES / "registered_nurse_us.txt"), "--profile"]) == 0
    assert '"healthcare"' in capsys.readouterr().out


def test_bad_inputs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert cli.main([]) == 2
    assert cli.main([str(tmp_path / "missing.pdf")]) == 2
    assert cli.main([str(EXAMPLES / "cs_student_india.txt"), "--sources", "nope"]) == 2
