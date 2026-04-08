from datetime import UTC, datetime, timedelta

import pytest

from app.auth.rate_limiter import _count_consecutive_failures, DELAY_MAP, LOCKOUT_THRESHOLD
from app.models import LoginAttempt


def _make_attempt(success: bool, minutes_ago: float = 0) -> LoginAttempt:
    attempt = LoginAttempt(
        identifier="test",
        success=success,
        attempted_at=datetime.now(UTC) - timedelta(minutes=minutes_ago),
    )
    return attempt


def test_count_consecutive_failures_all_failed():
    attempts = [_make_attempt(False, i) for i in range(5)]
    assert _count_consecutive_failures(attempts) == 5


def test_count_consecutive_failures_with_success():
    attempts = [
        _make_attempt(False, 0),
        _make_attempt(False, 1),
        _make_attempt(True, 2),
        _make_attempt(False, 3),
    ]
    assert _count_consecutive_failures(attempts) == 2


def test_count_consecutive_failures_empty():
    assert _count_consecutive_failures([]) == 0


def test_count_consecutive_failures_first_success():
    attempts = [_make_attempt(True, 0)]
    assert _count_consecutive_failures(attempts) == 0


def test_delay_map_values():
    assert DELAY_MAP[3] == 1
    assert DELAY_MAP[5] == 5
    assert DELAY_MAP[9] == 60


def test_lockout_threshold():
    assert LOCKOUT_THRESHOLD == 10
