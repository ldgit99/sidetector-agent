from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sidetector.models import Finding, NotificationSettings


def build_email_subject(*, settings: NotificationSettings, findings: list[Finding], generated_at: str) -> str:
    date_token = generated_at.split("T", 1)[0]
    return f"{settings.subject_prefix} {date_token} ({len(findings)} new)"


def write_email_draft(
    path: Path,
    findings: list[Finding],
    run_id: str,
    generated_at: str,
    journal_results: list[Any],
    errors: list[str],
    settings: NotificationSettings,
) -> str:
    confirmed = [item for item in findings if item.index_status != "needs_review"]
    review = [item for item in findings if item.index_status == "needs_review"]
    subject = build_email_subject(settings=settings, findings=findings, generated_at=generated_at)

    lines: list[str] = []
    lines.append("# Education Special Issue Digest")
    lines.append("")
    lines.append(f"To: {settings.recipient_email}")
    lines.append(f"Subject: {subject}")
    lines.append(f"Delivery mode: {settings.delivery_mode}")
    lines.append(f"Run ID: {run_id}")
    lines.append(f"생성 시각: {generated_at}")
    lines.append("")
    lines.append("## 신규 발견")
    lines.append("")
    if not findings:
        lines.append("- 신규 공고 없음")
    else:
        for item in confirmed:
            lines.extend(_render_item(item))
            lines.append("")
        if not confirmed:
            lines.append("- 확정 가능한 신규 공고 없음")
    lines.append("")
    lines.append("## 검토 필요")
    lines.append("")
    if review:
        for item in review:
            lines.extend(_render_item(item))
            lines.append("")
    else:
        lines.append("- 없음")
    lines.append("")
    lines.append("## 저널 상태")
    lines.append("")
    if journal_results:
        for item in journal_results:
            lines.append(
                f"- {item.journal_title}: {item.status} (findings={item.findings_count}, urls={item.urls_attempted})"
            )
    else:
        lines.append("- 없음")
    lines.append("")
    lines.append("## 운영 메모")
    lines.append("")
    lines.append("- 1차 소스는 공식 저널/출판사 페이지에 한정했다.")
    lines.append("- `needs_review`는 색인 근거나 공고 맥락이 자동으로 충분히 확정되지 않은 항목이다.")
    if errors:
        lines.append("- 일부 저널은 접근 제한 또는 bot protection 때문에 수집되지 않았다.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return subject


def write_email_payload(
    path: Path,
    *,
    settings: NotificationSettings,
    subject: str,
    body_markdown: str,
    run_id: str,
    generated_at: str,
    findings: list[Finding],
) -> None:
    payload = {
        "to": settings.recipient_email,
        "subject": subject,
        "delivery_mode": settings.delivery_mode,
        "run_id": run_id,
        "generated_at": generated_at,
        "new_findings_count": len(findings),
        "body_markdown": body_markdown,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _render_item(item: Finding) -> list[str]:
    guest = ", ".join(item.guest_editors) if item.guest_editors else "-"
    deadline = item.deadline or "-"
    evidence = item.index_evidence or "-"
    return [
        f"- {item.announcement_title}",
        f"  - 저널: {item.journal_title}",
        f"  - 출판사: {item.publisher}",
        f"  - 유형: {item.announcement_type}",
        f"  - 링크: {item.source_url}",
        f"  - 마감일: {deadline}",
        f"  - Guest editors: {guest}",
        f"  - 색인 상태: {item.index_status}",
        f"  - 색인 근거: {evidence}",
        f"  - 신뢰도: {item.confidence}",
    ]
