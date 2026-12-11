"""Temporary lockout after repeated failed login attempts.

Counts consecutive failed logins per email address. After
MAX_FAILED_ATTEMPTS failures inside FAILURE_WINDOW_SECONDS, further login
attempts for that email are rejected for LOCKOUT_SECONDS. A successful
login clears the count.

State is kept in memory, so it applies to one backend process and resets
when the process restarts.
"""

import threading
import time
from dataclasses import dataclass

MAX_FAILED_ATTEMPTS = 5
FAILURE_WINDOW_SECONDS = 15 * 60
LOCKOUT_SECONDS = 15 * 60


class LoginLockedError(Exception):
    """Raised when an email is temporarily locked out of login."""

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__("Too many failed login attempts. Try again later.")
        self.retry_after_seconds = retry_after_seconds


@dataclass
class _AttemptRecord:
    failures: int = 0
    first_failure_at: float = 0.0
    locked_until: float = 0.0


_records: dict[str, _AttemptRecord] = {}
_lock = threading.Lock()


def _key(email: str) -> str:
    return email.strip().lower()


def _now(current_time: float | None) -> float:
    return time.monotonic() if current_time is None else current_time


def check_login_allowed(email: str, current_time: float | None = None) -> None:
    """Raise LoginLockedError if this email is currently locked out."""
    now = _now(current_time)
    with _lock:
        record = _records.get(_key(email))
        if record is None or record.locked_until <= now:
            return
        retry_after = max(1, int(record.locked_until - now))
    raise LoginLockedError(retry_after)


def record_failed_login(email: str, current_time: float | None = None) -> None:
    """Count a failed login and start a lockout once the limit is reached."""
    now = _now(current_time)
    key = _key(email)
    with _lock:
        record = _records.get(key)
        if record is None or now - record.first_failure_at > FAILURE_WINDOW_SECONDS:
            record = _AttemptRecord(first_failure_at=now)
            _records[key] = record

        record.failures += 1
        if record.failures >= MAX_FAILED_ATTEMPTS:
            record.locked_until = now + LOCKOUT_SECONDS
            record.failures = 0
            record.first_failure_at = now


def record_successful_login(email: str) -> None:
    """Clear failed-attempt history after a successful login."""
    with _lock:
        _records.pop(_key(email), None)


def reset_login_attempts() -> None:
    """Clear all failed-attempt history. Used by tests."""
    with _lock:
        _records.clear()
