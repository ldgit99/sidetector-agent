from __future__ import annotations

import json
from pathlib import Path

from sidetector.models import Finding


def load_seen(path: Path) -> set[str]:
    if not path.exists():
        return set()
    raw = json.loads(path.read_text(encoding="utf-8"))
    items = raw.get("items", [])
    return {entry["dedupe_key"] for entry in items if "dedupe_key" in entry}


def write_seen(path: Path, keys: set[str]) -> None:
    payload = {
        "schema_version": 1,
        "description": "Dedupe state for special issue announcements. Prefer DOI; fallback to source_url + normalized_title.",
        "items": [{"dedupe_key": key} for key in sorted(keys)],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def append_findings(path: Path, findings: list[Finding]) -> None:
    if not findings:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        for finding in findings:
            handle.write(json.dumps(finding.to_dict(), ensure_ascii=False) + "\n")


def read_findings(path: Path) -> list[dict]:
    if not path.exists():
        return []
    items: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped:
            items.append(json.loads(stripped))
    return items
