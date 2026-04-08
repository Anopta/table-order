from datetime import UTC, datetime, timedelta

from app.auth.repository import AuthRepository
from app.common.exceptions import RateLimitError
from app.models import LoginAttempt

DELAY_MAP: dict[int, int] = {
    3: 1,
    4: 2,
    5: 5,
    6: 10,
    7: 15,
    8: 30,
    9: 60,
}
LOCKOUT_THRESHOLD = 10
LOCKOUT_DURATION = timedelta(minutes=15)
WINDOW = timedelta(minutes=15)


def _count_consecutive_failures(attempts: list[LoginAttempt]) -> int:
    count = 0
    for attempt in attempts:
        if attempt.success:
            break
        count += 1
    return count


async def check_rate_limit(identifier: str, repo: AuthRepository) -> None:
    since = datetime.now(UTC) - WINDOW
    attempts = await repo.get_recent_failed_attempts(identifier, since)
    consecutive = _count_consecutive_failures(attempts)

    if consecutive >= LOCKOUT_THRESHOLD:
        last_attempt_time = attempts[0].attempted_at
        if last_attempt_time.tzinfo is None:
            last_attempt_time = last_attempt_time.replace(tzinfo=UTC)
        unlock_at = last_attempt_time + LOCKOUT_DURATION
        now = datetime.now(UTC)
        if now < unlock_at:
            retry_after = int((unlock_at - now).total_seconds())
            raise RateLimitError(retry_after=max(retry_after, 1))

    if consecutive in DELAY_MAP:
        required_delay = DELAY_MAP[consecutive]
        last_attempt_time = attempts[0].attempted_at
        if last_attempt_time.tzinfo is None:
            last_attempt_time = last_attempt_time.replace(tzinfo=UTC)
        elapsed = (datetime.now(UTC) - last_attempt_time).total_seconds()
        if elapsed < required_delay:
            retry_after = int(required_delay - elapsed) + 1
            raise RateLimitError(retry_after=retry_after)
