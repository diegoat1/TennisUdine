"""Simple in-memory rate limiter for FastAPI endpoints."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from threading import Lock
from typing import Callable

from fastapi import HTTPException, Request, status


class RateLimiter:
    """Per-process rate limiter keyed by client and scope."""

    def __init__(self, limit: int, window_seconds: int) -> None:
        self.limit = limit
        self.window = window_seconds
        self.records: defaultdict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _trim(self, key: str, now: float) -> None:
        """Remove timestamps outside the rolling window."""
        timestamps = self.records[key]
        while timestamps and now - timestamps[0] > self.window:
            timestamps.popleft()

    def dependency(self, scope: str) -> Callable[[Request], None]:
        """Return a FastAPI dependency enforcing the limit for a scope."""

        async def limiter(request: Request) -> None:
            client = request.client.host if request.client else "anonymous"
            key = f"{scope}:{client}"
            now = time.monotonic()

            with self._lock:
                self._trim(key, now)
                timestamps = self.records[key]
                if len(timestamps) >= self.limit:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Too many requests, please try again later.",
                    )
                timestamps.append(now)

        return limiter


# Shared limiter instances for auth-heavy endpoints
auth_limiter = RateLimiter(limit=5, window_seconds=60)
refresh_limiter = RateLimiter(limit=10, window_seconds=300)

