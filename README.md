# WhatsApp Message Scheduler

[![CI](https://github.com/Vanshgupta72/07-whatsapp-message-scheduler/actions/workflows/ci.yml/badge.svg)](https://github.com/Vanshgupta72/07-whatsapp-message-scheduler/actions/workflows/ci.yml)

Schedule a WhatsApp message through **WhatsApp Web** using `pywhatkit`.

> **Safety:** The default mode is a dry-run preview. The browser is opened only
> when you pass `--send` and then type `SEND` at the confirmation prompt.
> Use this only for recipients who have agreed to receive the message. This
> project is not an official WhatsApp API integration and does not guarantee
> delivery.

## Requirements

- Python 3.10+
- WhatsApp account logged in to WhatsApp Web
- A supported desktop browser and a working graphical desktop session
- Internet connection at scheduling time

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Preview first (safe dry run)

```powershell
python main.py --to "+919876543210" --message "Hello! This is a scheduled message." --at "2026-12-25 10:30"
```

The time is interpreted in your computer's local timezone. Use an international
number (`+` followed by country code and subscriber number). If entering a
local number, provide its country code with `--country-code`, for example
`--country-code 91`.

## Actually schedule the message

```powershell
python main.py --to "+919876543210" --message "Hello!" --at "2026-12-25 10:30" --send
```

Review the preview and type `SEND` when prompted. Otherwise, the operation is
cancelled. The scheduled time must be at least two minutes in the future.
`pywhatkit` opens WhatsApp Web and uses browser automation; keep the session
and desktop available. Verify the message in WhatsApp Web. A successful
function return is not a delivery receipt.

## Interactive mode

```powershell
python main.py
```

This also defaults to preview-only mode. Add `--send` to authorize scheduling.

## Tests

```powershell
python -m pip install pytest
python -m pytest -q
```

Tests use a fake sender and do not open WhatsApp Web or send messages.

## Project structure

```text
.
├── src/
│   ├── config.py       # Phone and schedule validation
│   ├── scheduler.py    # pywhatkit integration
│   └── cli.py          # CLI and explicit send confirmation
├── tests/
├── legacy/             # Original uploaded script, unchanged
├── main.py
├── requirements.txt
└── README.md
```

## Limitations and responsible use

- Requires an active WhatsApp Web session and a desktop browser environment.
- Browser automation can break when WhatsApp Web changes.
- WhatsApp may restrict automated or bulk messaging. Do not use this for spam,
  unsolicited outreach, or policy-violating automation.
- No delivery status, retry queue, persistent job database, or background
  scheduler daemon is included. The script relies on `pywhatkit` to manage the
  scheduled browser action.
- For production or business messaging, prefer the official WhatsApp Business
  Platform and its approved opt-in/template workflows.

## GitHub checklist

Review your usage and WhatsApp policy obligations before publishing. Do not
commit personal phone numbers, message contents, browser profiles, or session
data.
