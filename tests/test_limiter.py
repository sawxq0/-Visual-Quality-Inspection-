
import pytest
from fastapi import HTTPException

from app.limiter import MemoryRateLimiter


def test_limit_exceeded():
    limiter = MemoryRateLimiter(limit=2, window_seconds=60)

    limiter.check("client_1")
    limiter.check("client_1")

    with pytest.raises(HTTPException) as exc:
        limiter.check("client_1")

    assert exc.value.status_code == 429
    assert "Retry-After" in exc.value.headers


def test_clients_have_independent_limits():
    limiter = MemoryRateLimiter(limit=1, window_seconds=60)

    limiter.check("client_1")
    limiter.check("client_2")

    with pytest.raises(HTTPException):
        limiter.check("client_1")


def test_limit_resets_after_window():
    current_time = [0]

    limiter = MemoryRateLimiter(
        limit=1,
        window_seconds=60,
        clock=lambda: current_time[0]
    )

    limiter.check("client_1")

    current_time[0] = 61
    limiter.check("client_1")
