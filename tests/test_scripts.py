import json
import os
import subprocess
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


def test_run_monitor_powershell_wrapper_supports_root() -> None:
    root = _build_workspace("ps-wrapper")
    env = dict(os.environ)
    repo_root = Path.cwd()
    result = subprocess.run(
        [
            "powershell",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(repo_root / "scripts" / "run_monitor.ps1"),
            "-Root",
            str(root),
            "-FixtureDir",
            str(repo_root / "tests" / "fixtures"),
            "-IncludeReviewFirst",
            "-Json",
        ],
        cwd=repo_root,
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    json_start = result.stdout.find("{")
    payload = json.loads(result.stdout[json_start:])
    assert payload["scanned_journals"]
    assert payload["recipient_email"] == "dongkuklee99@gmail.com"
    assert payload["delivery_status"] == "skipped"
    assert len(payload["journal_results"]) == 4
    assert (root / "reports" / "latest_run.json").exists()
