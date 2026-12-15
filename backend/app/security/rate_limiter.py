
from collections import defaultdict, deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import Depends, HTTPException

from app.identity.identity_context import (
    CustomerIdentity,
    get_current_customer,
)


class InMemoryRateLimiter:
    def __init__(self, max_requests: int = 20, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = Lock()

    def check(self, key: str) -> tuple[bool, int]:
        now = monotonic()
        window_start = now - self.window_seconds

        with self.lock:
            timestamps = self.requests[key]

            while timestamps and timestamps[0] <= window_start:
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                retry_after = ceil(
                    self.window_seconds - (now - timestamps[0])
                )
                return False, max(retry_after, 1)

            timestamps.append(now)
            return True, 0


chat_rate_limiter = InMemoryRateLimiter(
    max_requests=20,
    window_seconds=60,
)


def check_chat_rate_limit(
    customer: CustomerIdentity = Depends(get_current_customer),
):
    allowed, retry_after = chat_rate_limiter.check(
        str(customer.session_id)
    )

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many chat requests. Please try again shortly.",
            headers={"Retry-After": str(retry_after)},
        )
