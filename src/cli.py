"""Command-line interface for the WhatsApp message scheduler."""
from __future__ import annotations

import argparse
import sys
from datetime import datetime

from .config import normalize_phone, parse_schedule
from .scheduler import schedule_message


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Schedule a WhatsApp message using WhatsApp Web."
    )
    parser.add_argument("--to", help="Recipient phone number (international format recommended).")
    parser.add_argument("--country-code", help="Country code for a local number, e.g. 91.")
    parser.add_argument("--message", help="Message text to send.")
    parser.add_argument(
        "--at", dest="scheduled_at",
        help='Local schedule time: "YYYY-MM-DD HH:MM".'
    )
    parser.add_argument(
        "--send", action="store_true",
        help="Actually open WhatsApp Web and schedule the message. Without this flag, only preview."
    )
    return parser


def _ask_if_missing(value: str | None, prompt: str) -> str:
    return value if value is not None else input(prompt).strip()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        phone_input = _ask_if_missing(args.to, "Recipient phone (e.g. +919876543210): ")
        phone = normalize_phone(phone_input, args.country_code)
        message = _ask_if_missing(args.message, "Message: ")
        if not message.strip():
            raise ValueError("Message cannot be empty.")
        schedule_input = _ask_if_missing(
            args.scheduled_at, "Schedule (YYYY-MM-DD HH:MM, local time): "
        )
        scheduled_at = parse_schedule(schedule_input)

        print("\nMessage preview")
        print(f"To: {phone}")
        print(f"Scheduled at (local): {scheduled_at:%Y-%m-%d %H:%M}")
        print(f"Message: {message}")
        if not args.send:
            print("\nDRY RUN: no browser was opened and no message was sent.")
            print("Review the details, then rerun with --send to schedule it.")
            return 0

        confirmation = input("\nType SEND to authorize scheduling this real message: ").strip()
        if confirmation != "SEND":
            print("Cancelled. No message was scheduled.")
            return 0

        schedule_message(phone, message, scheduled_at)
        print(
            "\nWhatsApp Web scheduling was initiated. This is not proof of delivery; "
            "check WhatsApp Web and the recipient chat."
        )
        return 0
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
