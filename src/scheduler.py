"""Safe wrapper around pywhatkit's WhatsApp Web scheduling function."""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Callable

PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


def schedule_message(
    phone: str,
    message: str,
    scheduled_at: datetime,
    sender: Callable | None = None,
) -> None:
    """Schedule a message through pywhatkit.

    This function opens/uses WhatsApp Web and may send a real message.
    Callers must explicitly opt in before invoking it.
    """
    if not isinstance(phone, str) or not PHONE_PATTERN.fullmatch(phone):
        raise ValueError("Phone number must be a valid international number (+ followed by 8–15 digits).")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")
    if len(message) > 10_000:
        raise ValueError("Message must be at most 10000 characters.")
    if not isinstance(scheduled_at, datetime) or scheduled_at.tzinfo is not None:
        raise ValueError("Scheduled time must be a local, timezone-naive datetime.")
    if scheduled_at < datetime.now() + timedelta(minutes=2):
        raise ValueError("Scheduled time must be at least 2 minutes in the future.")

    if sender is None:
        try:
            import pywhatkit
        except ImportError as exc:
            raise RuntimeError(
                "pywhatkit is not installed. Run: pip install -r requirements.txt"
            ) from exc
        sender = pywhatkit.sendwhatmsg

    sender(
        phone,
        message,
        scheduled_at.hour,
        scheduled_at.minute,
        wait_time=20,
        tab_close=True,
        close_time=3,
    )
