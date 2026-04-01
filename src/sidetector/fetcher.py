from __future__ import annotations

from pathlib import Path

import requests

from sidetector.utils import slugify


class FetchError(RuntimeError):
    """Raised when a page cannot be fetched."""


class Fetcher:
    def fetch(self, url: str) -> str:
        raise NotImplementedError


class RequestsFetcher(Fetcher):
    def __init__(self, timeout: int = 20) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/135.0.0.0 Safari/537.36"
                ),
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            }
        )

    def fetch(self, url: str) -> str:
        try:
            response = self.session.get(url, timeout=self.timeout)
        except requests.RequestException as exc:
            raise FetchError(f"Failed to fetch {url}: {exc}") from exc

        if response.status_code >= 400:
            title_hint = ""
            if "Just a moment" in response.text:
                title_hint = " (bot protection challenge detected)"
            raise FetchError(f"Failed to fetch {url}: HTTP {response.status_code}{title_hint}")

        return response.text


class FixtureFetcher(Fetcher):
    def __init__(self, fixture_dir: Path) -> None:
        self.fixture_dir = fixture_dir

    def fetch(self, url: str) -> str:
        filename = slugify(url) + ".html"
        path = self.fixture_dir / filename
        if not path.exists():
            raise FetchError(f"Missing fixture for {url}: {path}")
        return path.read_text(encoding="utf-8")
