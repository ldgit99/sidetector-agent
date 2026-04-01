from __future__ import annotations

import json
import os
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path

from sidetector.models import NotificationSettings


@dataclass(slots=True)
class DeliveryResult:
    status: str
    mode: str
    recipient_email: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {
            "status": self.status,
            "mode": self.mode,
            "recipient_email": self.recipient_email,
            "message": self.message,
        }


def write_delivery_result(path: Path, result: DeliveryResult) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def deliver_email(*, settings: NotificationSettings, subject: str, body_markdown: str) -> DeliveryResult:
    mode = settings.delivery_mode.casefold()
    if mode == "draft_only":
        return DeliveryResult(
            status="skipped",
            mode=settings.delivery_mode,
            recipient_email=settings.recipient_email,
            message="Draft only mode. Email payload generated but not sent.",
        )
    if mode != "smtp_send":
        return DeliveryResult(
            status="skipped",
            mode=settings.delivery_mode,
            recipient_email=settings.recipient_email,
            message=f"Unsupported delivery_mode: {settings.delivery_mode}",
        )

    host = require_env("SIDETECTOR_SMTP_HOST")
    port = int(os.getenv("SIDETECTOR_SMTP_PORT", "587"))
    username = require_env("SIDETECTOR_SMTP_USERNAME")
    password = require_env("SIDETECTOR_SMTP_PASSWORD")
    from_email = os.getenv("SIDETECTOR_SMTP_FROM_EMAIL", username)
    use_tls = parse_bool(os.getenv("SIDETECTOR_SMTP_USE_TLS", "true"))
    use_ssl = parse_bool(os.getenv("SIDETECTOR_SMTP_USE_SSL", "false"))

    message = EmailMessage()
    message["From"] = from_email
    message["To"] = settings.recipient_email
    message["Subject"] = subject
    message.set_content(body_markdown)

    try:
        if use_ssl:
            with smtplib.SMTP_SSL(host, port, timeout=30) as client:
                client.login(username, password)
                client.send_message(message)
        else:
            with smtplib.SMTP(host, port, timeout=30) as client:
                client.ehlo()
                if use_tls:
                    client.starttls()
                    client.ehlo()
                client.login(username, password)
                client.send_message(message)
    except Exception as exc:
        return DeliveryResult(
            status="error",
            mode=settings.delivery_mode,
            recipient_email=settings.recipient_email,
            message=f"SMTP delivery failed: {exc}",
        )

    return DeliveryResult(
        status="sent",
        mode=settings.delivery_mode,
        recipient_email=settings.recipient_email,
        message="Email sent via SMTP.",
    )


def require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def parse_bool(value: str) -> bool:
    return value.strip().casefold() in {"1", "true", "yes", "on"}
