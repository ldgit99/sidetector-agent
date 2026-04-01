from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sidetector.models import Finding


def _journal_result_to_dict(item: Any) -> dict[str, Any]:
    return {
        "journal_title": item.journal_title,
        "publisher": item.publisher,
        "urls_attempted": item.urls_attempted,
        "findings_count": item.findings_count,
        "status": item.status,
        "errors": item.errors,
        "manual_check_urls": item.manual_check_urls,
        "alternate_official_channels": item.alternate_official_channels,
        "attempts": [attempt.to_dict() for attempt in item.attempts],
    }


def write_run_report_json(path: Path, *, run_id: str, generated_at: str, scanned_journals: list[str], findings: list[Finding], errors: list[str], dry_run: bool, journal_results: list[Any]) -> None:
    payload = {
        "run_id": run_id,
        "generated_at": generated_at,
        "scanned_journals": scanned_journals,
        "new_findings": [item.to_dict() for item in findings],
        "errors": errors,
        "dry_run": dry_run,
        "journal_results": [_journal_result_to_dict(item) for item in journal_results],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_run_report_markdown(path: Path, *, run_id: str, generated_at: str, scanned_journals: list[str], findings: list[Finding], errors: list[str], dry_run: bool, journal_results: list[Any]) -> None:
    lines: list[str] = []
    lines.append(f"# Run Report: {run_id}")
    lines.append("")
    lines.append(f"- Generated at: {generated_at}")
    lines.append(f"- Dry run: {'yes' if dry_run else 'no'}")
    lines.append(f"- Scanned journals: {len(scanned_journals)}")
    lines.append(f"- New findings: {len(findings)}")
    lines.append(f"- Errors: {len(errors)}")
    lines.append("")
    lines.append("## Journal Status")
    lines.append("")
    if journal_results:
        for item in journal_results:
            lines.append(f"- {item.journal_title}")
            lines.append(f"  - Publisher: {item.publisher}")
            lines.append(f"  - Status: {item.status}")
            lines.append(f"  - URLs attempted: {item.urls_attempted}")
            lines.append(f"  - Findings: {item.findings_count}")
            if item.attempts:
                lines.append("  - Source attempts:")
                for attempt in item.attempts:
                    lines.append(
                        f"    - [{attempt.source_kind}] {attempt.url} -> {attempt.status} (findings={attempt.findings_count})"
                    )
                    for error in attempt.errors:
                        lines.append(f"      - Error: {error}")
            if item.errors:
                for error in item.errors:
                    lines.append(f"  - Error: {error}")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## New Findings")
    lines.append("")
    if findings:
        for item in findings:
            lines.append(f"- {item.announcement_title}")
            lines.append(f"  - Journal: {item.journal_title}")
            lines.append(f"  - URL: {item.source_url}")
            lines.append(f"  - Index status: {item.index_status}")
            lines.append(f"  - Confidence: {item.confidence}")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Errors")
    lines.append("")
    if errors:
        for error in errors:
            lines.append(f"- {error}")
    else:
        lines.append("- none")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
