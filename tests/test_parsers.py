from pathlib import Path

from sidetector.config import load_journals
from sidetector.parsers import parser_for


FIXTURE_DIR = Path("tests/fixtures")


def test_springer_parser_finds_call_links() -> None:
    journal = load_journals(Path("config/journals.yml"))[0]
    html = (FIXTURE_DIR / "https-link-springer-com-journal-11423-aims-and-scope.html").read_text(
        encoding="utf-8"
    )
    parser = parser_for(journal.publisher, journal.official_url, html)
    findings = parser.extract(html, journal, journal.official_url)
    titles = [item.title for item in findings]
    assert "Calls for papers" in titles
    assert any(item.announcement_type == "call_for_papers" for item in findings)


def test_taylor_parser_extracts_deadline_and_guest_editors() -> None:
    journal = load_journals(Path("config/journals.yml"))[1]
    html = (FIXTURE_DIR / "https-www-tandfonline-com-journals-rtpe20-about-this-journal.html").read_text(
        encoding="utf-8"
    )
    parser = parser_for(journal.publisher, journal.official_url, html)
    findings = parser.extract(html, journal, journal.official_url)
    assert len(findings) == 1
    finding = findings[0]
    assert finding.title == "Call for papers: AI Literacies in Teacher Education"
    assert finding.deadline == "November 15, 2026"
    assert finding.guest_editors == ["Mina Park", "J. Smith"]


def test_feed_parser_extracts_special_issue_from_wiley_feed() -> None:
    journal = load_journals(Path("config/journals.yml"))[2]
    source_url = "https://bera-journals.onlinelibrary.wiley.com/action/showFeed?type=etoc&jc=14678535"
    html = (FIXTURE_DIR / "https-bera-journals-onlinelibrary-wiley-com-action-showfeed-type-etoc-jc-14678535.html").read_text(
        encoding="utf-8"
    )
    parser = parser_for(journal.publisher, source_url, html)
    findings = parser.extract(html, journal, source_url)
    assert len(findings) == 1
    finding = findings[0]
    assert finding.title == "Call for Papers: Special Issue on AI Assessment"
    assert finding.deadline == "December 15, 2026"
    assert finding.guest_editors == ["Alex Kim", "Dana Lee"]
