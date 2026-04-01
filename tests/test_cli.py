import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4


EMPTY_SEEN = {
    "schema_version": 1,
    "description": "Dedupe state for special issue announcements. Prefer DOI; fallback to source_url + normalized_title.",
    "items": [],
}


NOTIFICATIONS = """recipient_email: dongkuklee99@gmail.com
subject_prefix: \"[Education Special Issue Monitor]\"
delivery_mode: draft_only
"""


def _build_workspace(name: str) -> Path:
    root = Path("tests/.tmp") / f"{name}-{uuid4().hex}"
    for directory in ("config", "data", "outbox", "reports", "_workspace"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    (root / "config" / "journals.yml").write_text(
        Path("config/journals.yml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (root / "config" / "notifications.yml").write_text(NOTIFICATIONS, encoding="utf-8")
    (root / "data" / "seen_items.json").write_text(
        json.dumps(EMPTY_SEEN, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (root / "data" / "findings.jsonl").write_text("", encoding="utf-8")
    (root / "outbox" / "email_draft.md").write_text("", encoding="utf-8")
    return root


def test_cli_json_output_with_fixtures() -> None:
    root = _build_workspace("cli-json")
    env = dict(**os.environ)
    env["PYTHONPATH"] = "src"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sidetector.cli",
            "--root",
            str(root),
            "--include-review-first",
            "--fixture-dir",
            "tests/fixtures",
            "--json",
        ],
        cwd=Path.cwd(),
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    payload = json.loads(result.stdout)
    assert len(payload["scanned_journals"]) == 4
    assert len(payload["journal_results"]) == 4
    assert payload["dry_run"] is False
    assert payload["manual_review_path"].endswith("manual_review.md")
    assert payload["recipient_email"] == "dongkuklee99@gmail.com"
    assert payload["email_payload_path"].endswith("email_payload.json")
    assert payload["delivery_result_path"].endswith("delivery_result.json")
    assert payload["delivery_status"] == "skipped"
    assert payload["journal_results"][0]["attempts"]


def test_cli_journal_filter_limits_scope() -> None:
    root = _build_workspace("cli-filter")
    env = dict(**os.environ)
    env["PYTHONPATH"] = "src"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sidetector.cli",
            "--root",
            str(root),
            "--journal",
            "Technology, Pedagogy and Education",
            "--fixture-dir",
            "tests/fixtures",
            "--json",
        ],
        cwd=Path.cwd(),
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    payload = json.loads(result.stdout)
    assert payload["scanned_journals"] == ["Technology, Pedagogy and Education"]
    assert len(payload["journal_results"]) == 1
    assert payload["recipient_email"] == "dongkuklee99@gmail.com"
    assert payload["journal_results"][0]["attempts"]
