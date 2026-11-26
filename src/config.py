"""Configuration and validation for the WhatsApp scheduler."""
from __future__ import annotations

import re
from datetime import datetime, timedelta


PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone(value: str, default_country_code: str | None = None) -> str:
    """Normalize a phone number to E.164-like +<country><number> form.

    Spaces, parentheses, and hyphens are accepted. A country code can be
    supplied for local numbers; no country is silently assumed.
    """
    if not isinstance(value, str):
        raise ValueError("Phone number must be text.")
    raw = value.strip()
    if not raw:
        raise ValueError("Phone number cannot be empty.")

    cleaned = re.sub(r"[\s()\-]", "", raw)
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]
    elif not cleaned.startswith("+"):
        if not default_country_code:
            raise ValueError(
                "Use an international number such as +919876543210, "
                "or provide --country-code."
            )
        country = re.sub(r"\D", "", default_country_code)
        local = re.sub(r"\D", "", cleaned)
        if not country or not local:
            raise ValueError("Country code and local phone number must contain digits.")
        cleaned = "+" + country + local.lstrip("0")

    if not PHONE_PATTERN.fullmatch(cleaned):
        raise ValueError(
            "Phone number must contain 8–15 digits in international format, "
            "including a leading + and a non-zero country code."
        )
    return cleaned


def parse_schedule(value: str, now: datetime | None = None) -> datetime:
    """Parse local date/time in YYYY-MM-DD HH:MM format and require a future time."""
    try:
        scheduled = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M")
    except (AttributeError, ValueError) as exc:
        raise ValueError("Schedule must use YYYY-MM-DD HH:MM (local time).") from exc

    current = now or datetime.now()
    if scheduled < current + timedelta(minutes=2):
        raise ValueError("Choose a time at least 2 minutes in the future.")
    return scheduled
