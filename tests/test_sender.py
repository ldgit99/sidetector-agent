import json
from pathlib import Path

from sidetector.models import NotificationSettings
from sidetector.sender import deliver_email, write_delivery_result


class DummySMTP:
    last_instance = None

    def __init__(self, host: str, port: int, timeout: int) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self.started_tls = False
        self.logged_in = None
        self.sent_to = None
        DummySMTP.last_instance = self

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def ehlo(self) -> None:
        return None

    def starttls(self) -> None:
        self.started_tls = True

    def login(self, username: str, password: str) -> None:
        self.logged_in = (username, password)

    def send_message(self, message) -> None:
        self.sent_to = message["To"]


def test_deliver_email_draft_only() -> None:
    settings = NotificationSettings(
        recipient_email="dongkuklee99@gmail.com",
        subject_prefix="[Education Special Issue Monitor]",
        delivery_mode="draft_only",
    )
    result = deliver_email(settings=settings, subject="test", body_markdown="hello")
    assert result.status == "skipped"
    assert result.mode == "draft_only"


def test_deliver_email_smtp_send(monkeypatch) -> None:
    monkeypatch.setenv("SIDETECTOR_SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SIDETECTOR_SMTP_PORT", "587")
    monkeypatch.setenv("SIDETECTOR_SMTP_USERNAME", "sender@example.com")
    monkeypatch.setenv("SIDETECTOR_SMTP_PASSWORD", "secret")
    monkeypatch.setenv("SIDETECTOR_SMTP_FROM_EMAIL", "sender@example.com")
    monkeypatch.setenv("SIDETECTOR_SMTP_USE_TLS", "true")
    monkeypatch.setattr("sidetector.sender.smtplib.SMTP", DummySMTP)

    settings = NotificationSettings(
        recipient_email="dongkuklee99@gmail.com",
        subject_prefix="[Education Special Issue Monitor]",
        delivery_mode="smtp_send",
    )
    result = deliver_email(settings=settings, subject="test subject", body_markdown="hello body")
    assert result.status == "sent"
    assert DummySMTP.last_instance is not None
    assert DummySMTP.last_instance.host == "smtp.example.com"
    assert DummySMTP.last_instance.started_tls is True
    assert DummySMTP.last_instance.sent_to == "dongkuklee99@gmail.com"


def test_write_delivery_result(tmp_path: Path) -> None:
    path = tmp_path / "delivery_result.json"
    settings = NotificationSettings(recipient_email="dongkuklee99@gmail.com")
    result = deliver_email(settings=settings, subject="test", body_markdown="hello")
    write_delivery_result(path, result)
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["recipient_email"] == "dongkuklee99@gmail.com"
    assert payload["status"] == "skipped"
