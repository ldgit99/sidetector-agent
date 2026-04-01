from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class JournalSeed:
    journal_title: str
    publisher: str
    official_url: str
    monitoring_urls: list[str]
    publisher_patterns: list[str]
    priority: int
    monitoring_mode: str
    index_status: str
    index_evidence: list[dict[str, Any]] = field(default_factory=list)
    notes: str = ""
    manual_check_urls: list[str] = field(default_factory=list)
    alternate_official_channels: list[str] = field(default_factory=list)


@dataclass(slots=True)
class NotificationSettings:
    recipient_email: str
    subject_prefix: str = "[Education Special Issue Monitor]"
    delivery_mode: str = "draft_only"

    def to_dict(self) -> dict[str, Any]:
        return {
            "recipient_email": self.recipient_email,
            "subject_prefix": self.subject_prefix,
            "delivery_mode": self.delivery_mode,
        }


@dataclass(slots=True)
class Finding:
    journal_title: str
    publisher: str
    index_status: str
    source_url: str
    announcement_type: str
    announcement_title: str
    deadline: str
    guest_editors: list[str]
    published_date: str
    matched_keywords: list[str]
    confidence: str
    notes: str
    dedupe_key: str = ""
    index_evidence: str = ""
    discovered_at: str = ""
    run_id: str = ""
    status: str = "new"

    def to_dict(self) -> dict[str, Any]:
        return {
            "journal_title": self.journal_title,
            "publisher": self.publisher,
            "index_status": self.index_status,
            "source_url": self.source_url,
            "announcement_type": self.announcement_type,
            "announcement_title": self.announcement_title,
            "deadline": self.deadline,
            "guest_editors": self.guest_editors,
            "published_date": self.published_date,
            "matched_keywords": self.matched_keywords,
            "confidence": self.confidence,
            "notes": self.notes,
            "dedupe_key": self.dedupe_key,
            "index_evidence": self.index_evidence,
            "discovered_at": self.discovered_at,
            "run_id": self.run_id,
            "status": self.status,
        }
