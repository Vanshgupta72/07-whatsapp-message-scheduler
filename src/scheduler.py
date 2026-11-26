"""Safe wrapper around pywhatkit's WhatsApp Web scheduling function."""
from __future__ import annotations

from datetime import datetime
from typing import Callable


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
    if not phone.startswith("+"):
        raise ValueError("Phone number must be in international format.")
    if not message or not message.strip():
        raise ValueError("Message cannot be empty.")
    if scheduled_at <= datetime.now():
        raise ValueError("Scheduled time must be in the future.")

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
