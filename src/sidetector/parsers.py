from __future__ import annotations

import re
import warnings
from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from sidetector.models import Finding, JournalSeed


KEYWORDS = [
    "call for papers",
    "calls for papers",
    "special issue",
    "special section",
    "themed issue",
    "guest editor",
]


DATE_PATTERNS = [
    re.compile(
        r"(?:deadline|submission deadline|submissions due)[:\s]+([A-Z][a-z]+ \d{1,2}, \d{4})",
        re.IGNORECASE,
    ),
    re.compile(r"deadline[:\s]+(\d{4}-\d{2}-\d{2})", re.IGNORECASE),
]


def parser_for(publisher: str, source_url: str, content: str) -> "BaseParser":
    if looks_like_feed(source_url, content):
        return FeedParser()
    normalized = publisher.casefold()
    if "springer" in normalized:
        return SpringerParser()
    if "taylor" in normalized:
        return TaylorFrancisParser()
    if "wiley" in normalized:
        return WileyParser()
    return GenericParser()


@dataclass(slots=True)
class Candidate:
    title: str
    source_url: str
    announcement_type: str
    matched_keywords: list[str]
    notes: str
    deadline: str = ""
    guest_editors: list[str] | None = None
    published_date: str = ""
    confidence: str = "medium"


class BaseParser:
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        raise NotImplementedError

    def _soup(self, html: str, mode: str = "html.parser") -> BeautifulSoup:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
            return BeautifulSoup(html, mode)

    def _match_keywords(self, text: str) -> list[str]:
        normalized = text.casefold()
        return [keyword for keyword in KEYWORDS if keyword in normalized]

    def _extract_deadline(self, text: str) -> str:
        for pattern in DATE_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).strip()
        return ""

    def _extract_guest_editors(self, text: str) -> list[str]:
        match = re.search(r"guest editor[s]?:\s*(.+)", text, re.IGNORECASE)
        if not match:
            return []
        tail = match.group(1).strip()
        tail = re.split(
            r"(?:deadline|submission|apply|call for papers|calls for papers)",
            tail,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0]
        parts = re.split(r",| and ", tail)
        return [part.strip(" .;") for part in parts if part.strip(" .;")]

    def _candidate_from_text(
        self,
        *,
        text: str,
        source_url: str,
        title: str | None = None,
        href: str | None = None,
        confidence: str = "medium",
        published_date: str = "",
    ) -> Candidate | None:
        matched = self._match_keywords(text)
        if not matched:
            return None
        resolved_url = href or source_url
        deadline = self._extract_deadline(text)
        guest_editors = self._extract_guest_editors(text)
        announcement_type = classify_announcement_type(text)
        announcement_title = title or first_nonempty_line(text) or "Untitled announcement"
        return Candidate(
            title=announcement_title,
            source_url=resolved_url,
            announcement_type=announcement_type,
            matched_keywords=matched,
            notes=text.strip()[:500],
            deadline=deadline,
            guest_editors=guest_editors,
            confidence=confidence,
            published_date=published_date,
        )


class SpringerParser(BaseParser):
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        soup = self._soup(html)
        candidates: list[Candidate] = []
        for link in soup.find_all("a", href=True):
            text = " ".join(link.stripped_strings)
            candidate = self._candidate_from_text(
                text=text,
                title=text,
                href=urljoin(source_url, link["href"]),
                source_url=source_url,
                confidence="high" if "call" in text.casefold() else "medium",
            )
            if candidate:
                candidates.append(candidate)
        whole_text = " ".join(soup.stripped_strings)
        if "publishes special issues" in whole_text.casefold():
            candidates.append(
                Candidate(
                    title=f"{journal.journal_title} publishes special issues",
                    source_url=source_url,
                    announcement_type="special_issue",
                    matched_keywords=["special issue"],
                    notes="Journal-level evidence that the title publishes special issues; not necessarily an open CFP.",
                    confidence="low",
                )
            )
        return dedupe_candidates(candidates)


class TaylorFrancisParser(BaseParser):
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        soup = self._soup(html)
        candidates: list[Candidate] = []
        target_headings = {"calls for papers", "news, offers and calls for papers"}
        sections = soup.find_all(["section", "div", "article"])
        for section in sections:
            text = " ".join(section.stripped_strings)
            if not text:
                continue
            normalized = text.casefold()
            if any(heading in normalized for heading in target_headings) or any(
                keyword in normalized for keyword in KEYWORDS
            ):
                for link in section.find_all("a", href=True):
                    link_text = " ".join(link.stripped_strings)
                    merged = f"{link_text} {text}"
                    candidate = self._candidate_from_text(
                        text=merged,
                        title=link_text or None,
                        href=urljoin(source_url, link["href"]),
                        source_url=source_url,
                        confidence="high"
                        if "call for papers" in merged.casefold() or "calls for papers" in merged.casefold()
                        else "medium",
                    )
                    if candidate:
                        candidates.append(candidate)
        return dedupe_candidates(candidates)


class WileyParser(BaseParser):
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        soup = self._soup(html)
        candidates: list[Candidate] = []
        for link in soup.find_all("a", href=True):
            text = " ".join(link.stripped_strings)
            candidate = self._candidate_from_text(
                text=text,
                title=text,
                href=urljoin(source_url, link["href"]),
                source_url=source_url,
                confidence="medium",
            )
            if candidate:
                candidates.append(candidate)
        return dedupe_candidates(candidates)


class FeedParser(BaseParser):
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        soup = self._soup(html)
        candidates: list[Candidate] = []
        entries = soup.find_all(["item", "entry"])
        for entry in entries:
            title_text = entry.title.get_text(" ", strip=True) if entry.title else ""
            link_text = ""
            if entry.link:
                if entry.link.has_attr("href"):
                    link_text = entry.link["href"]
                else:
                    link_text = entry.link.get_text(" ", strip=True)
            description = ""
            for tag_name in ("description", "summary", "content:encoded", "content"):
                tag = entry.find(tag_name)
                if tag and tag.get_text(" ", strip=True):
                    description = tag.get_text(" ", strip=True)
                    break
            published = ""
            for tag_name in ("pubDate", "published", "updated"):
                tag = entry.find(tag_name)
                if tag and tag.get_text(" ", strip=True):
                    published = tag.get_text(" ", strip=True)
                    break
            merged = " ".join(part for part in [title_text, description] if part)
            candidate = self._candidate_from_text(
                text=merged,
                title=title_text or None,
                href=link_text or None,
                source_url=source_url,
                confidence="medium",
                published_date=published,
            )
            if candidate:
                candidates.append(candidate)
        return dedupe_candidates(candidates)


class GenericParser(BaseParser):
    def extract(self, html: str, journal: JournalSeed, source_url: str) -> list[Candidate]:
        soup = self._soup(html)
        text = " ".join(soup.stripped_strings)
        candidate = self._candidate_from_text(text=text, source_url=source_url, confidence="low")
        return [candidate] if candidate else []


def looks_like_feed(source_url: str, content: str) -> bool:
    lowered_url = source_url.casefold()
    stripped = content.lstrip().casefold()
    return (
        "showfeed" in lowered_url
        or lowered_url.endswith(".rss")
        or stripped.startswith("<?xml")
        or stripped.startswith("<rss")
        or stripped.startswith("<feed")
    )


def classify_announcement_type(text: str) -> str:
    normalized = text.casefold()
    if "special section" in normalized:
        return "special_section"
    if "themed issue" in normalized:
        return "themed_issue"
    if "calls for papers" in normalized:
        return "call_for_papers"
    if "call for papers" in normalized:
        return "call_for_papers"
    return "special_issue"


def first_nonempty_line(text: str) -> str:
    for part in re.split(r"[\r\n]+", text):
        stripped = part.strip()
        if stripped:
            return stripped[:180]
    return ""


def dedupe_candidates(candidates: list[Candidate]) -> list[Candidate]:
    deduped: list[Candidate] = []
    seen: set[tuple[str, str]] = set()
    for candidate in candidates:
        key = (candidate.title.casefold(), candidate.source_url)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(candidate)
    return deduped


def candidate_to_finding(candidate: Candidate, journal: JournalSeed) -> Finding:
    return Finding(
        journal_title=journal.journal_title,
        publisher=journal.publisher,
        index_status=journal.index_status or "pending",
        source_url=candidate.source_url,
        announcement_type=candidate.announcement_type,
        announcement_title=candidate.title,
        deadline=candidate.deadline,
        guest_editors=candidate.guest_editors or [],
        published_date=candidate.published_date,
        matched_keywords=candidate.matched_keywords,
        confidence=candidate.confidence,
        notes=candidate.notes,
    )

