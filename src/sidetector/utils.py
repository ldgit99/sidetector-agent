from __future__ import annotations

import re
from datetime import datetime, timezone


NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
WHITESPACE_RE = re.compile(r"\s+")


def normalize_title(value: str) -> str:
    lowered = value.casefold()
    collapsed = NON_ALNUM_RE.sub(" ", lowered)
    return WHITESPACE_RE.sub(" ", collapsed).strip()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slugify(value: str) -> str:
    return normalize_title(value).replace(" ", "-")

