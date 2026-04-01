from __future__ import annotations

import argparse
import json
from pathlib import Path

from sidetector.fetcher import FixtureFetcher, RequestsFetcher
from sidetector.service import MonitorService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Educational technology special issue monitor")
    parser.add_argument("--root", default=".", help="Project root")
    parser.add_argument("--include-review-first", action="store_true", help="Include review_first journals")
    parser.add_argument("--journal", help="Only process journals whose title contains this text")
    parser.add_argument("--dry-run", action="store_true", help="Do not write findings/outbox files")
    parser.add_argument("--fixture-dir", help="Use local HTML fixtures instead of network requests")
    parser.add_argument("--json", action="store_true", help="Print summary as JSON")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    root = Path(args.root).resolve()
    fetcher = FixtureFetcher(Path(args.fixture_dir).resolve()) if args.fixture_dir else RequestsFetcher()
    service = MonitorService(root, fetcher)
    summary = service.run(
        include_review_first=args.include_review_first,
        journal_filter=args.journal,
        dry_run=args.dry_run,
    )
    payload = {
        "run_id": summary.run_id,
        "generated_at": summary.generated_at,
        "recipient_email": summary.recipient_email,
        "scanned_journals": summary.scanned_journals,
        "new_findings": [item.to_dict() for item in summary.new_findings],
        "errors": summary.errors,
        "dry_run": summary.dry_run,
        "report_json_path": summary.report_json_path,
        "report_markdown_path": summary.report_markdown_path,
        "manual_review_path": summary.manual_review_path,
        "email_payload_path": summary.email_payload_path,
        "delivery_result_path": summary.delivery_result_path,
        "delivery_status": summary.delivery_status,
        "journal_results": [item.to_dict() for item in summary.journal_results],
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Run ID: {summary.run_id}")
        print(f"Recipient: {summary.recipient_email}")
        print(f"Delivery status: {summary.delivery_status}")
        print(f"Scanned journals: {', '.join(summary.scanned_journals) if summary.scanned_journals else '(none)'}")
        print(f"New findings: {len(summary.new_findings)}")
        print(f"Report JSON: {summary.report_json_path}")
        print(f"Workspace report: {summary.report_markdown_path}")
        print(f"Manual review queue: {summary.manual_review_path}")
        print(f"Email payload: {summary.email_payload_path}")
        print(f"Delivery result: {summary.delivery_result_path}")
        if summary.journal_results:
            print("Journal status:")
            for item in summary.journal_results:
                print(f"- {item.journal_title}: {item.status} (findings={item.findings_count}, urls={item.urls_attempted})")
        if summary.errors:
            print("Errors:")
            for error in summary.errors:
                print(f"- {error}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
