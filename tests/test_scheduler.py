from datetime import datetime, timedelta, timezone

import pytest

from src.config import normalize_phone, parse_schedule
from src.scheduler import schedule_message


def test_normalize_international_phone():
    assert normalize_phone("+91 98765-43210") == "+919876543210"


def test_normalize_local_phone_with_country_code():
    assert normalize_phone("09876543210", "91") == "+919876543210"


def test_reject_local_number_without_country_code():
    with pytest.raises(ValueError):
        normalize_phone("9876543210")


@pytest.mark.parametrize("value", ["", "+123", "+0123456789", "abc", "+12345678901234567"])
def test_reject_invalid_phone(value):
    with pytest.raises(ValueError):
        normalize_phone(value)


def test_parse_future_schedule():
    now = datetime(2026, 1, 1, 10, 0)
    assert parse_schedule("2026-01-01 10:05", now) == datetime(2026, 1, 1, 10, 5)


def test_reject_schedule_too_soon():
    now = datetime(2026, 1, 1, 10, 0)
    with pytest.raises(ValueError):
        parse_schedule("2026-01-01 10:01", now)


def test_sender_called_with_expected_schedule():
    calls = []
    future = datetime.now() + timedelta(minutes=5)
    schedule_message("+919876543210", "Test", future, sender=lambda *a, **k: calls.append((a, k)))
    assert calls[0][0] == ("+919876543210", "Test", future.hour, future.minute)
    assert calls[0][1]["wait_time"] == 20
    assert calls[0][1]["tab_close"] is True


def test_empty_message_rejected_before_sender():
    called = []
    with pytest.raises(ValueError):
        schedule_message("+919876543210", "  ", datetime.now() + timedelta(minutes=5),
                         sender=lambda *a, **k: called.append(True))
    assert called == []


@pytest.mark.parametrize("bad_phone", ["+123", "919876543210", None])
def test_scheduler_rejects_invalid_phone_before_sender(bad_phone):
    called = []
    with pytest.raises(ValueError, match="Phone number"):
        schedule_message(bad_phone, "Test", datetime.now() + timedelta(minutes=5),
                         sender=lambda *a, **k: called.append(True))
    assert called == []


def test_scheduler_rejects_non_datetime_and_timezone_aware_schedule():
    called = []
    fake_sender = lambda *a, **k: called.append(True)
    with pytest.raises(ValueError, match="timezone-naive"):
        schedule_message("+919876543210", "Test", "tomorrow", sender=fake_sender)
    with pytest.raises(ValueError, match="timezone-naive"):
        schedule_message("+919876543210", "Test",
                         datetime.now(timezone.utc) + timedelta(minutes=5),
                         sender=fake_sender)
    assert called == []



def test_scheduler_rejects_message_over_10000_characters_before_sender():
    called = []
    with pytest.raises(ValueError, match="10000 characters"):
        schedule_message(
            "+919876543210",
            "x" * 10001,
            datetime.now() + timedelta(minutes=5),
            sender=lambda *a, **k: called.append(True),
        )
    assert called == []


def test_scheduler_requires_two_minute_lead_time():
    called = []
    with pytest.raises(ValueError, match="at least 2 minutes"):
        schedule_message(
            "+919876543210",
            "Test",
            datetime.now() + timedelta(seconds=90),
            sender=lambda *a, **k: called.append(True),
        )
    assert called == []


def test_cli_defaults_to_dry_run_without_invoking_sender(monkeypatch, capsys):
    from src import cli

    calls = []
    monkeypatch.setattr(cli, "schedule_message", lambda *args, **kwargs: calls.append(args))
    future = (datetime.now() + timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M")

    result = cli.main(["--to", "+919876543210", "--message", "Preview only", "--at", future])

    output = capsys.readouterr().out
    assert result == 0
    assert "DRY RUN" in output
    assert calls == []


def test_cli_requires_exact_send_confirmation(monkeypatch, capsys):
    from src import cli

    calls = []
    monkeypatch.setattr(cli, "schedule_message", lambda *args, **kwargs: calls.append(args))
    monkeypatch.setattr("builtins.input", lambda _prompt: "yes")
    future = (datetime.now() + timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M")

    result = cli.main(["--to", "+919876543210", "--message", "Test", "--at", future, "--send"])

    assert result == 0
    assert "Cancelled" in capsys.readouterr().out
    assert calls == []


def test_cli_schedules_only_after_exact_send_confirmation(monkeypatch, capsys):
    from src import cli

    calls = []
    monkeypatch.setattr(cli, "schedule_message", lambda *args, **kwargs: calls.append(args))
    monkeypatch.setattr("builtins.input", lambda _prompt: "SEND")
    future = (datetime.now() + timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M")

    result = cli.main(["--to", "+919876543210", "--message", "Authorized test", "--at", future, "--send"])

    assert result == 0
    assert len(calls) == 1
    assert calls[0][0] == "+919876543210"
    assert "not proof of delivery" in capsys.readouterr().out