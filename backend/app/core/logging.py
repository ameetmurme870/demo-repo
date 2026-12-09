"""Structured JSON logging with request ID correlation and PII masking."""

import json
import logging
import re
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")

_PHONE_RE = re.compile(r"(\+?\d[\d\s-]{6,}\d)")


def mask_pii(text: str) -> str:
    """Mask phone numbers in log strings."""
    return _PHONE_RE.sub(lambda m: m.group(0)[:2] + "******" + m.group(0)[-2:], text)


class JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON without PII."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_ctx.get("-"),
            "msg": mask_pii(record.getMessage()),
        }
        if record.exc_info and record.exc_info[0]:
            payload["exc_type"] = record.exc_info[0].__name__
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger with JSON output."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
