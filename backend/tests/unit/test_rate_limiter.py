
from app.security.rate_limiter import InMemoryRateLimiter


def test_allows_requests_within_limit():
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)

    assert limiter.check("session-1") == (True, 0)
    assert limiter.check("session-1") == (True, 0)


def test_blocks_requests_after_limit():
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)

    limiter.check("session-1")
    limiter.check("session-1")

    allowed, retry_after = limiter.check("session-1")

    assert allowed is False
    assert retry_after > 0


def test_limits_sessions_independently():
    limiter = InMemoryRateLimiter(max_requests=1, window_seconds=60)

    assert limiter.check("session-1") == (True, 0)
    assert limiter.check("session-2") == (True, 0)


def test_allows_requests_after_window_expires(monkeypatch):
    import app.security.rate_limiter as rate_module

    current_time = [100.0]
    monkeypatch.setattr(
        rate_module,
        "monotonic",
        lambda: current_time[0],
    )

    limiter = InMemoryRateLimiter(max_requests=1, window_seconds=60)

    assert limiter.check("session-1") == (True, 0)
    assert limiter.check("session-1")[0] is False

    current_time[0] = 161.0

    assert limiter.check("session-1") == (True, 0)
