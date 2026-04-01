from __future__ import annotations

from pathlib import Path

import yaml

from sidetector.models import JournalSeed, NotificationSettings


REQUIRED_SEED_FIELDS = {
    "journal_title",
    "publisher",
    "official_url",
    "monitoring_urls",
    "publisher_patterns",
    "priority",
    "monitoring_mode",
    "index_status",
}


REQUIRED_NOTIFICATION_FIELDS = {"recipient_email"}


def load_journals(config_path: Path) -> list[JournalSeed]:
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    journals = raw.get("journals", [])
    seeds: list[JournalSeed] = []
    for item in journals:
        missing = REQUIRED_SEED_FIELDS - set(item)
        if missing:
            raise ValueError(f"Missing required journal fields: {sorted(missing)}")
        seeds.append(
            JournalSeed(
                journal_title=item["journal_title"],
                publisher=item["publisher"],
                official_url=item["official_url"],
                monitoring_urls=list(item["monitoring_urls"]),
                publisher_patterns=list(item["publisher_patterns"]),
                priority=int(item["priority"]),
                monitoring_mode=item["monitoring_mode"],
                index_status=item["index_status"],
                index_evidence=list(item.get("index_evidence", [])),
                notes=item.get("notes", ""),
                manual_check_urls=list(item.get("manual_check_urls", [])),
                alternate_official_channels=list(item.get("alternate_official_channels", [])),
            )
        )
    return seeds


def load_notifications(config_path: Path) -> NotificationSettings:
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    missing = REQUIRED_NOTIFICATION_FIELDS - set(raw)
    if missing:
        raise ValueError(f"Missing required notification fields: {sorted(missing)}")
    return NotificationSettings(
        recipient_email=raw["recipient_email"],
        subject_prefix=raw.get("subject_prefix", "[Education Special Issue Monitor]"),
        delivery_mode=raw.get("delivery_mode", "draft_only"),
    )


def select_journals(
    journals: list[JournalSeed],
    *,
    include_review_first: bool = False,
    journal_filter: str | None = None,
) -> list[JournalSeed]:
    selected = []
    for journal in journals:
        if journal_filter and journal_filter.lower() not in journal.journal_title.lower():
            continue
        if journal.monitoring_mode == "active":
            selected.append(journal)
        elif include_review_first and journal.monitoring_mode == "review_first":
            selected.append(journal)
    return sorted(selected, key=lambda item: (item.priority, item.journal_title.lower()))
