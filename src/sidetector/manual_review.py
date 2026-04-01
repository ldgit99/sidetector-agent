from __future__ import annotations

from pathlib import Path
from typing import Any


def write_manual_review_queue(path: Path, *, generated_at: str, journal_results: list[Any]) -> None:
    blocked = [item for item in journal_results if item.status in {"bot_protected", "error", "partial_error"}]

    lines: list[str] = []
    lines.append("# Manual Review Queue")
    lines.append("")
    lines.append(f"생성 시각: {generated_at}")
    lines.append("")
    lines.append("## 검토 대상")
    lines.append("")
    if not blocked:
        lines.append("- 없음")
    else:
        for item in blocked:
            lines.append(f"- {item.journal_title}")
            lines.append(f"  - 출판사: {item.publisher}")
            lines.append(f"  - 상태: {item.status}")
            lines.append(f"  - URL 시도 수: {item.urls_attempted}")
            lines.append(f"  - 신규 발견 수: {item.findings_count}")
            lines.append(f"  - 다음 액션: {suggest_next_action(item)}")
            if item.attempts:
                lines.append("  - 시도 경로:")
                for attempt in item.attempts:
                    lines.append(
                        f"    - [{attempt.source_kind}] {attempt.url} -> {attempt.status} (findings={attempt.findings_count})"
                    )
                    for error in attempt.errors:
                        lines.append(f"      - 에러: {error}")
            if item.manual_check_urls:
                lines.append("  - 수동 확인 URL:")
                for url in item.manual_check_urls:
                    lines.append(f"    - {url}")
            if item.alternate_official_channels:
                lines.append("  - 대체 공식 채널:")
                for url in item.alternate_official_channels:
                    lines.append(f"    - {url}")
            if item.errors:
                for error in item.errors:
                    lines.append(f"  - 에러: {error}")
            lines.append("")

    lines.append("## 운영 지침")
    lines.append("")
    lines.append("- `bot_protected`면 브라우저 수동 확인 또는 공식 대체 채널 탐색이 우선이다.")
    lines.append("- `error`면 URL 변경, 네트워크 문제, 파서 미지원 여부를 점검한다.")
    lines.append("- `partial_error`면 일부 URL은 막혔지만 다른 URL이나 결과가 있으므로 seed fallback 확대를 검토한다.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def suggest_next_action(item: Any) -> str:
    if item.status == "bot_protected":
        return "브라우저 수동 확인, 공식 RSS/feed/alerts 대체 경로 탐색, 또는 publisher-specific fallback 추가"
    if item.status == "partial_error":
        return "성공한 URL은 유지하고 추가 monitoring URL 또는 parser fallback을 보강"
    if item.status == "error":
        return "공식 URL 변경 여부와 파서 호환성을 점검"
    return "추가 조치 필요 없음"
