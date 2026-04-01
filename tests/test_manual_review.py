from dataclasses import dataclass
from pathlib import Path

from sidetector.manual_review import write_manual_review_queue


@dataclass
class DummyAttempt:
    url: str
    source_kind: str
    status: str
    findings_count: int
    errors: list[str]


@dataclass
class DummyResult:
    journal_title: str
    publisher: str
    urls_attempted: int
    findings_count: int
    status: str
    errors: list[str]
    manual_check_urls: list[str]
    alternate_official_channels: list[str]
    attempts: list[DummyAttempt]


def test_manual_review_queue_includes_links() -> None:
    path = Path("tests/.tmp/manual-review-queue.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    result = DummyResult(
        journal_title="Technology, Pedagogy and Education",
        publisher="Taylor & Francis",
        urls_attempted=1,
        findings_count=0,
        status="bot_protected",
        errors=["HTTP 403 (bot protection challenge detected)"],
        manual_check_urls=["https://www.tandfonline.com/journals/rtpe20/about-this-journal"],
        alternate_official_channels=["https://www.tandfonline.com/toc/rtpe20/current"],
        attempts=[
            DummyAttempt(
                url="https://www.tandfonline.com/journals/rtpe20/about-this-journal",
                source_kind="primary",
                status="error",
                findings_count=0,
                errors=["HTTP 403 (bot protection challenge detected)"],
            )
        ],
    )
    write_manual_review_queue(path, generated_at="2026-04-01T00:00:00+00:00", journal_results=[result])
    text = path.read_text(encoding="utf-8")
    assert "수동 확인 URL" in text
    assert "대체 공식 채널" in text
    assert "시도 경로" in text
    assert "[primary]" in text
    assert "rtpe20/about-this-journal" in text
    assert "rtpe20/current" in text
