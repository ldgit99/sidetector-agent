from __future__ import annotations

import os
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


def load_notifications(root: Path) -> NotificationSettings:
    config_dir = root / "config"
    local_path = config_dir / "notifications.yml"
    example_path = config_dir / "notifications.example.yml"

    payload: dict[str, str] = {}
    if example_path.exists():
        payload.update(yaml.safe_load(example_path.read_text(encoding="utf-8")) or {})
    if local_path.exists():
        payload.update(yaml.safe_load(local_path.read_text(encoding="utf-8")) or {})

    env_overrides = {
        "recipient_email": os.getenv("SIDETECTOR_RECIPIENT_EMAIL"),
        "subject_prefix": os.getenv("SIDETECTOR_SUBJECT_PREFIX"),
        "delivery_mode": os.getenv("SIDETECTOR_DELIVERY_MODE"),
    }
    payload.update({key: value for key, value in env_overrides.items() if value})

    recipient_email = str(payload.get("recipient_email", "")).strip()
    if not recipient_email or recipient_email.startswith("YOUR_"):
        raise ValueError(
            "Notification recipient is not configured. Set config/notifications.yml or SIDETECTOR_RECIPIENT_EMAIL."
        )

    return NotificationSettings(
        recipient_email=recipient_email,
        subject_prefix=str(payload.get("subject_prefix") or "[Education Special Issue Monitor]"),
        delivery_mode=str(payload.get("delivery_mode") or "draft_only"),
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
