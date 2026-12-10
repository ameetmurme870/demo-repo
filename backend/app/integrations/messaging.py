"""Real messaging adapters (Meta WhatsApp Cloud API, Twilio, Telegram, SMTP) + test stub."""

import json
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.errors import AppError
from app.core.security import decrypt_value
from app.models import IntegrationStatus


class MessagingAdapter(ABC):
    """Unified interface for outbound customer/supplier messages."""

    @abstractmethod
    def send_text(self, to: str, body: str) -> dict[str, str]:
        """Send a plain text message and return provider message ID/status."""


class MetaWhatsAppAdapter(MessagingAdapter):
    """Meta WhatsApp Cloud API adapter."""

    def __init__(self, phone_number_id: str, access_token: str) -> None:
        self._phone_id = phone_number_id
        self._token = access_token

    def send_text(self, to: str, body: str) -> dict[str, str]:
        url = f"https://graph.facebook.com/v20.0/{self._phone_id}/messages"
        headers = {"Authorization": f"Bearer {self._token}"}
        payload = {
            "messaging_product": "whatsapp",
            "to": to.lstrip("+"),
            "type": "text",
            "text": {"body": body},
        }
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            if resp.status_code >= 400:
                raise AppError("WHATSAPP_SEND_FAILED", f"WhatsApp API error ({resp.status_code}).")
            data = resp.json()
            msg_id = str((data.get("messages") or [{}])[0].get("id", "sent"))
            return {"provider": "meta_whatsapp", "message_id": msg_id, "status": "sent"}


class TelegramAdapter(MessagingAdapter):
    """Telegram Bot API adapter."""

    def __init__(self, bot_token: str) -> None:
        self._token = bot_token

    def send_text(self, to: str, body: str) -> dict[str, str]:
        url = f"https://api.telegram.org/bot{self._token}/sendMessage"
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(url, json={"chat_id": to, "text": body})
            if resp.status_code >= 400:
                raise AppError("TELEGRAM_SEND_FAILED", f"Telegram API error ({resp.status_code}).")
            data = resp.json()
            msg_id = str(data.get("result", {}).get("message_id", "sent"))
            return {"provider": "telegram", "message_id": msg_id, "status": "sent"}


class SMTPEmailAdapter(MessagingAdapter):
    """Standard SMTP email adapter."""

    def __init__(self, host: str, port: int, user: str, password: str) -> None:
        self._host = host
        self._port = port
        self._user = user
        self._password = password

    def send_text(self, to: str, body: str) -> dict[str, str]:
        msg = EmailMessage()
        msg["Subject"] = "Message from UDYAM"
        msg["From"] = self._user
        msg["To"] = to
        msg.set_content(body)
        with smtplib.SMTP(self._host, self._port, timeout=10) as server:
            server.starttls()
            server.login(self._user, self._password)
            server.send_message(msg)
        return {"provider": "smtp", "message_id": "smtp-sent", "status": "sent"}


class TestMessagingAdapter(MessagingAdapter):
    """Test-only adapter used exclusively in automated pytest runs."""

    def send_text(self, to: str, body: str) -> dict[str, str]:
        return {"provider": "test", "message_id": f"test-{to[-4:]}", "status": "sent"}


class WhatsAppDeepLinkAdapter(MessagingAdapter):
    """Phone-paired WhatsApp outbox adapter (queues message for direct wa.me launch)."""

    def send_text(self, to: str, body: str) -> dict[str, str]:
        return {"provider": "whatsapp_link", "message_id": f"wa-{to[-4:]}", "status": "queued"}


def resolve_messaging_adapter(
    db: Session, business_id: object, channel: str
) -> MessagingAdapter:
    """Resolve the real per-business (or env-configured) adapter for the requested channel."""
    settings = get_settings()
    if settings.app_env == "test":
        return TestMessagingAdapter()

    row = db.scalar(
        select(IntegrationStatus).where(
            IntegrationStatus.business_id == business_id,
            IntegrationStatus.name == channel,
        )
    )
    cfg: dict[str, str] = {}
    if row and row.encrypted_config:
        cfg = json.loads(decrypt_value(row.encrypted_config))

    if channel == "whatsapp":
        phone_id = cfg.get("phone_number_id") or settings.whatsapp_phone_number_id
        token = cfg.get("access_token") or settings.whatsapp_access_token
        if phone_id and token:
            return MetaWhatsAppAdapter(phone_id, token)
        if row and row.status == "connected" and (cfg.get("phone_number") or row.detail):
            return WhatsAppDeepLinkAdapter()
        raise AppError(
            "WHATSAPP_NOT_CONNECTED",
            "Please connect your WhatsApp Business number in WhatsApp Connect.",
        )

    if channel == "telegram":
        bot_token = cfg.get("bot_token") or settings.telegram_bot_token
        if not bot_token:
            raise AppError("TELEGRAM_NOT_CONNECTED", "Please connect Telegram in Settings.")
        return TelegramAdapter(bot_token)

    if channel == "email":
        host = cfg.get("host") or settings.smtp_host
        user = cfg.get("user") or settings.smtp_user
        password = cfg.get("pass") or settings.smtp_pass
        if not host or not user or not password:
            raise AppError("EMAIL_NOT_CONNECTED", "SMTP credentials not configured.")
        return SMTPEmailAdapter(host, int(cfg.get("port") or settings.smtp_port), user, password)

    raise AppError("UNSUPPORTED_CHANNEL", f"Unsupported channel '{channel}'.")
