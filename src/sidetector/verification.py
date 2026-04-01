from __future__ import annotations

from sidetector.models import Finding, JournalSeed


def verify_index(finding: Finding, journal: JournalSeed) -> Finding:
    evidence_parts: list[str] = []
    for evidence in journal.index_evidence:
        note = evidence.get("note", "").strip()
        url = evidence.get("url", "").strip()
        if note and url:
            evidence_parts.append(f"{note} ({url})")
        elif note:
            evidence_parts.append(note)
        elif url:
            evidence_parts.append(url)

    status = (journal.index_status or "").strip()
    if status in {"SCIE", "SSCI", "SCIE|SSCI"}:
        finding.index_status = status
    elif status:
        finding.index_status = "needs_review"
    else:
        finding.index_status = "needs_review"

    if evidence_parts:
        finding.index_evidence = "; ".join(evidence_parts)
    elif finding.index_status == "needs_review":
        finding.index_evidence = "No direct index evidence attached; manual review required."
    return finding

