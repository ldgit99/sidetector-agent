from __future__ import annotations

from pathlib import Path
from typing import Any

from sidetector.models import Finding


def write_email_draft(path: Path, findings: list[Finding], run_id: str, generated_at: str, journal_results: list[Any], errors: list[str]) -> None:
    confirmed = [item for item in findings if item.index_status != "needs_review"]
    review = [item for item in findings if item.index_status == "needs_review"]

    lines: list[str] = []
    lines.append("# Education Special Issue Digest")
    lines.append("")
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
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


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
