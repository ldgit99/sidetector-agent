import json
from pathlib import Path
from uuid import uuid4

from sidetector.fetcher import FixtureFetcher
from sidetector.service import MonitorService


EMPTY_SEEN = {
    "schema_version": 1,
    "description": "Dedupe state for special issue announcements. Prefer DOI; fallback to source_url + normalized_title.",
    "items": [],
}


NOTIFICATIONS = """recipient_email: dongkuklee99@gmail.com
subject_prefix: \"[Education Special Issue Monitor]\"
delivery_mode: draft_only
"""


def _build_workspace(name: str) -> Path:
    root = Path("tests/.tmp") / f"{name}-{uuid4().hex}"
    for directory in ("config", "data", "outbox", "reports", "_workspace"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    (root / "config" / "journals.yml").write_text(
        Path("config/journals.yml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (root / "config" / "notifications.yml").write_text(NOTIFICATIONS, encoding="utf-8")
    (root / "data" / "seen_items.json").write_text(
        json.dumps(EMPTY_SEEN, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (root / "data" / "findings.jsonl").write_text("", encoding="utf-8")
    (root / "outbox" / "email_draft.md").write_text("", encoding="utf-8")
    return root


def test_service_run_creates_outputs() -> None:
    tmp_path = _build_workspace("service-run")
    service = MonitorService(tmp_path, FixtureFetcher(Path("tests/fixtures")))
    summary = service.run(include_review_first=True)

    assert len(summary.scanned_journals) == 4
    assert len(summary.new_findings) >= 2
    assert not summary.errors
    assert len(summary.journal_results) == 4
    assert any(item.status == "ok" for item in summary.journal_results)
    assert all(item.attempts for item in summary.journal_results)
    assert summary.recipient_email == "dongkuklee99@gmail.com"
    assert summary.delivery_status == "skipped"

    findings_lines = (tmp_path / "data" / "findings.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(findings_lines) == len(summary.new_findings)

    email_draft = (tmp_path / "outbox" / "email_draft.md").read_text(encoding="utf-8")
    assert "AI Literacies in Teacher Education" in email_draft
    assert "To: dongkuklee99@gmail.com" in email_draft
    assert "## 저널 상태" in email_draft

    email_payload = json.loads((tmp_path / "outbox" / "email_payload.json").read_text(encoding="utf-8"))
    assert email_payload["to"] == "dongkuklee99@gmail.com"
    assert email_payload["new_findings_count"] == len(summary.new_findings)

    delivery_result = json.loads((tmp_path / "outbox" / "delivery_result.json").read_text(encoding="utf-8"))
    assert delivery_result["status"] == "skipped"
    assert delivery_result["mode"] == "draft_only"

    manual_review = Path(summary.manual_review_path)
    assert manual_review.exists()
    manual_review_text = manual_review.read_text(encoding="utf-8")
    assert "Manual Review Queue" in manual_review_text
    if any(item.status in {"bot_protected", "error", "partial_error"} for item in summary.journal_results):
        assert "시도 경로" in manual_review_text
    else:
        assert "- 없음" in manual_review_text

    seen = json.loads((tmp_path / "data" / "seen_items.json").read_text(encoding="utf-8"))
    assert len(seen["items"]) == len(summary.new_findings)

    latest_report = json.loads((tmp_path / "reports" / "latest_run.json").read_text(encoding="utf-8"))
    assert latest_report["run_id"] == summary.run_id
    assert len(latest_report["new_findings"]) == len(summary.new_findings)
    assert len(latest_report["journal_results"]) == 4
    assert "attempts" in latest_report["journal_results"][0]
    assert latest_report["journal_results"][0]["attempts"]

    workspace_report = Path(summary.report_markdown_path)
    assert workspace_report.exists()
    report_text = workspace_report.read_text(encoding="utf-8")
    assert summary.run_id in report_text
    assert "## Journal Status" in report_text
    assert "Source attempts" in report_text


def test_service_dedupe_prevents_duplicate_second_run() -> None:
    tmp_path = _build_workspace("service-dedupe")
    service = MonitorService(tmp_path, FixtureFetcher(Path("tests/fixtures")))
    first = service.run(include_review_first=True)
    second = service.run(include_review_first=True)

    assert len(first.new_findings) >= 2
    assert second.new_findings == []
    assert any(item.status == "no_signal" for item in second.journal_results)


def test_dry_run_still_writes_reports_only() -> None:
    tmp_path = _build_workspace("service-dry-run")
    service = MonitorService(tmp_path, FixtureFetcher(Path("tests/fixtures")))
    summary = service.run(include_review_first=True, dry_run=True)

    assert summary.dry_run is True
    assert summary.recipient_email == "dongkuklee99@gmail.com"
    assert summary.delivery_status == "dry_run"
    assert len(summary.new_findings) >= 2
    assert (tmp_path / "reports" / "latest_run.json").exists()
    assert Path(summary.report_markdown_path).exists()
    assert (tmp_path / "data" / "findings.jsonl").read_text(encoding="utf-8") == ""
    assert not Path(summary.manual_review_path).exists()
    assert not Path(summary.email_payload_path).exists()
    assert not Path(summary.delivery_result_path).exists()
