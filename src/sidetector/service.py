from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sidetector.config import load_journals, load_notifications, select_journals
from sidetector.digest import write_email_draft, write_email_payload
from sidetector.fetcher import FetchError, Fetcher
from sidetector.manual_review import write_manual_review_queue
from sidetector.models import Finding
from sidetector.parsers import candidate_to_finding, parser_for
from sidetector.reporting import write_run_report_json, write_run_report_markdown
from sidetector.sender import deliver_email, write_delivery_result
from sidetector.storage import append_findings, load_seen, write_seen
from sidetector.utils import normalize_title, utc_now_iso
from sidetector.verification import verify_index


@dataclass(slots=True)
class SourceAttempt:
    url: str
    source_kind: str
    status: str
    findings_count: int
    errors: list[str]

    def to_dict(self) -> dict[str, object]:
        return {
            "url": self.url,
            "source_kind": self.source_kind,
            "status": self.status,
            "findings_count": self.findings_count,
            "errors": self.errors,
        }


@dataclass(slots=True)
class JournalRunResult:
    journal_title: str
    publisher: str
    urls_attempted: int
    findings_count: int
    status: str
    errors: list[str]
    manual_check_urls: list[str]
    alternate_official_channels: list[str]
    attempts: list[SourceAttempt]

    def to_dict(self) -> dict[str, object]:
        return {
            "journal_title": self.journal_title,
            "publisher": self.publisher,
            "urls_attempted": self.urls_attempted,
            "findings_count": self.findings_count,
            "status": self.status,
            "errors": self.errors,
            "manual_check_urls": self.manual_check_urls,
            "alternate_official_channels": self.alternate_official_channels,
            "attempts": [item.to_dict() for item in self.attempts],
        }


@dataclass(slots=True)
class RunSummary:
    run_id: str
    generated_at: str
    scanned_journals: list[str]
    new_findings: list[Finding]
    errors: list[str]
    dry_run: bool
    report_json_path: str
    report_markdown_path: str
    journal_results: list[JournalRunResult]
    manual_review_path: str
    recipient_email: str
    email_payload_path: str
    delivery_result_path: str
    delivery_status: str


class MonitorService:
    def __init__(self, root: Path, fetcher: Fetcher) -> None:
        self.root = root
        self.fetcher = fetcher

    def run(
        self,
        *,
        include_review_first: bool = False,
        journal_filter: str | None = None,
        dry_run: bool = False,
    ) -> RunSummary:
        run_id = f"run-{utc_now_iso().replace(':', '').replace('+00:00', 'z')}"
        generated_at = utc_now_iso()
        journals = load_journals(self.root / "config" / "journals.yml")
        notifications = load_notifications(self.root)
        selected = select_journals(
            journals,
            include_review_first=include_review_first,
            journal_filter=journal_filter,
        )
        seen_path = self.root / "data" / "seen_items.json"
        findings_path = self.root / "data" / "findings.jsonl"
        outbox_path = self.root / "outbox" / "email_draft.md"
        email_payload_path = self.root / "outbox" / "email_payload.json"
        delivery_result_path = self.root / "outbox" / "delivery_result.json"
        manual_review_path = self.root / "outbox" / "manual_review.md"
        latest_report_path = self.root / "reports" / "latest_run.json"
        workspace_report_path = self.root / "_workspace" / "runs" / f"{run_id}.md"
        seen = load_seen(seen_path)

        new_findings: list[Finding] = []
        errors: list[str] = []
        journal_results: list[JournalRunResult] = []

        for journal in selected:
            journal_findings: list[Finding] = []
            journal_errors: list[str] = []
            attempts: list[SourceAttempt] = []
            urls_attempted = 0

            primary_findings, primary_errors, primary_attempts = self._collect_from_urls(
                journal=journal,
                urls=journal.monitoring_urls,
                seen=seen,
                generated_at=generated_at,
                run_id=run_id,
                source_kind="primary",
            )
            journal_findings.extend(primary_findings)
            journal_errors.extend(primary_errors)
            errors.extend(primary_errors)
            attempts.extend(primary_attempts)
            urls_attempted += len(primary_attempts)

            should_try_alternates = bool(primary_errors and journal.alternate_official_channels)
            if should_try_alternates:
                alt_findings, alt_errors, alt_attempts = self._collect_from_urls(
                    journal=journal,
                    urls=journal.alternate_official_channels,
                    seen=seen,
                    generated_at=generated_at,
                    run_id=run_id,
                    source_kind="alternate",
                )
                journal_findings.extend(alt_findings)
                journal_errors.extend(alt_errors)
                errors.extend(alt_errors)
                attempts.extend(alt_attempts)
                urls_attempted += len(alt_attempts)

            new_findings.extend(journal_findings)
            status = classify_journal_status(
                findings_count=len(journal_findings),
                urls_attempted=urls_attempted,
                errors=journal_errors,
            )
            journal_results.append(
                JournalRunResult(
                    journal_title=journal.journal_title,
                    publisher=journal.publisher,
                    urls_attempted=urls_attempted,
                    findings_count=len(journal_findings),
                    status=status,
                    errors=journal_errors,
                    manual_check_urls=list(journal.manual_check_urls),
                    alternate_official_channels=list(journal.alternate_official_channels),
                    attempts=attempts,
                )
            )

        delivery_status = "dry_run"
        if not dry_run:
            append_findings(findings_path, new_findings)
            write_seen(seen_path, seen)
            subject = write_email_draft(
                outbox_path,
                new_findings,
                run_id,
                generated_at,
                journal_results,
                errors,
                notifications,
            )
            body_markdown = outbox_path.read_text(encoding="utf-8")
            write_email_payload(
                email_payload_path,
                settings=notifications,
                subject=subject,
                body_markdown=body_markdown,
                run_id=run_id,
                generated_at=generated_at,
                findings=new_findings,
            )
            delivery_result = deliver_email(
                settings=notifications,
                subject=subject,
                body_markdown=body_markdown,
            )
            write_delivery_result(delivery_result_path, delivery_result)
            delivery_status = delivery_result.status
            if delivery_result.status == "error":
                errors.append(delivery_result.message)
            write_manual_review_queue(manual_review_path, generated_at=generated_at, journal_results=journal_results)

        write_run_report_json(
            latest_report_path,
            run_id=run_id,
            generated_at=generated_at,
            scanned_journals=[journal.journal_title for journal in selected],
            findings=new_findings,
            errors=errors,
            dry_run=dry_run,
            journal_results=journal_results,
        )
        write_run_report_markdown(
            workspace_report_path,
            run_id=run_id,
            generated_at=generated_at,
            scanned_journals=[journal.journal_title for journal in selected],
            findings=new_findings,
            errors=errors,
            dry_run=dry_run,
            journal_results=journal_results,
        )

        return RunSummary(
            run_id=run_id,
            generated_at=generated_at,
            scanned_journals=[journal.journal_title for journal in selected],
            new_findings=new_findings,
            errors=errors,
            dry_run=dry_run,
            report_json_path=str(latest_report_path),
            report_markdown_path=str(workspace_report_path),
            journal_results=journal_results,
            manual_review_path=str(manual_review_path),
            recipient_email=notifications.recipient_email,
            email_payload_path=str(email_payload_path),
            delivery_result_path=str(delivery_result_path),
            delivery_status=delivery_status,
        )

    def _collect_from_urls(
        self,
        *,
        journal,
        urls: list[str],
        seen: set[str],
        generated_at: str,
        run_id: str,
        source_kind: str,
    ) -> tuple[list[Finding], list[str], list[SourceAttempt]]:
        findings: list[Finding] = []
        errors: list[str] = []
        attempts: list[SourceAttempt] = []
        for source_url in urls:
            attempt_errors: list[str] = []
            attempt_findings: list[Finding] = []
            try:
                content = self.fetcher.fetch(source_url)
            except FetchError as exc:
                message = str(exc)
                errors.append(message)
                attempt_errors.append(message)
                attempts.append(
                    SourceAttempt(
                        url=source_url,
                        source_kind=source_kind,
                        status="error",
                        findings_count=0,
                        errors=attempt_errors,
                    )
                )
                continue
            parser = parser_for(journal.publisher, source_url, content)
            candidates = parser.extract(content, journal, source_url)
            for candidate in candidates:
                finding = candidate_to_finding(candidate, journal)
                finding = verify_index(finding, journal)
                finding.discovered_at = generated_at
                finding.run_id = run_id
                finding.dedupe_key = build_dedupe_key(finding)
                if finding.dedupe_key in seen:
                    continue
                seen.add(finding.dedupe_key)
                findings.append(finding)
                attempt_findings.append(finding)
            attempts.append(
                SourceAttempt(
                    url=source_url,
                    source_kind=source_kind,
                    status="ok" if attempt_findings else "no_signal",
                    findings_count=len(attempt_findings),
                    errors=attempt_errors,
                )
            )
        return findings, errors, attempts


def classify_journal_status(*, findings_count: int, urls_attempted: int, errors: list[str]) -> str:
    if findings_count > 0 and errors:
        return "partial_error"
    if findings_count > 0:
        return "ok"
    if errors and len(errors) >= urls_attempted and urls_attempted > 0:
        if all("bot protection" in error for error in errors):
            return "bot_protected"
        return "error"
    if errors:
        return "partial_error"
    return "no_signal"


def build_dedupe_key(finding: Finding) -> str:
    notes = finding.notes.casefold()
    doi_marker = "doi:"
    if doi_marker in notes:
        doi_value = notes.split(doi_marker, 1)[1].split()[0].strip(" .;)")
        if doi_value:
            return f"doi:{doi_value}"
    normalized_title = normalize_title(finding.announcement_title)
    return f"url_title:{finding.source_url}::{normalized_title}"
