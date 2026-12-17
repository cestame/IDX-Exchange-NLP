"""Caching, rate limiting, and logging for the Week 10 API."""

import logging
import time
from collections import OrderedDict, defaultdict, deque
from threading import Lock
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


logger = logging.getLogger("real_estate_nlp_api")


class TTLCache:
    """Small in-memory cache with expiration times."""

    def __init__(
        self,
        max_entries=256,
        ttl_seconds=300,
    ):
        self.max_entries = max_entries
        self.ttl_seconds = ttl_seconds

        self._items = OrderedDict()
        self._lock = Lock()

        self.hits = 0
        self.misses = 0

    def _remove_expired(self):
        """Remove values that have passed their expiration time."""
        current_time = time.monotonic()

        expired_keys = [
            key
            for key, item in self._items.items()
            if item["expires_at"] <= current_time
        ]

        for key in expired_keys:
            self._items.pop(key, None)

    def get(self, key):
        """Return a cached value or None."""
        with self._lock:
            self._remove_expired()

            if key not in self._items:
                self.misses += 1
                return None

            item = self._items.pop(key)

            # Reinsert it at the end to mark it recently used.
            self._items[key] = item

            self.hits += 1

            return item["value"]

    def set(self, key, value):
        """Save a value in the cache."""
        with self._lock:
            self._remove_expired()

            if key in self._items:
                self._items.pop(key)

            self._items[key] = {
                "value": value,
                "expires_at": (
                    time.monotonic()
                    + self.ttl_seconds
                ),
            }

            while len(self._items) > self.max_entries:
                self._items.popitem(last=False)

    def clear(self):
        """Remove all cached responses."""
        with self._lock:
            self._items.clear()
            self.hits = 0
            self.misses = 0

    def stats(self):
        """Return cache statistics."""
        with self._lock:
            self._remove_expired()

            return {
                "entries": len(self._items),
                "hits": self.hits,
                "misses": self.misses,
                "ttl_seconds": self.ttl_seconds,
            }


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Limit each client IP to a number of requests per second."""

    def __init__(
        self,
        app,
        requests_per_second=10,
        window_seconds=1.0,
    ):
        super().__init__(app)

        self.requests_per_second = requests_per_second
        self.window_seconds = window_seconds

        self.request_times = defaultdict(deque)
        self.lock = Lock()

        self.exempt_paths = {
            "/",
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
        }

    async def dispatch(self, request, call_next):
        """Allow or reject a request based on its client IP."""
        if request.url.path in self.exempt_paths:
            return await call_next(request)

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        current_time = time.monotonic()

        with self.lock:
            timestamps = self.request_times[client_ip]

            while (
                timestamps
                and current_time - timestamps[0]
                >= self.window_seconds
            ):
                timestamps.popleft()

            if len(timestamps) >= self.requests_per_second:
                retry_after = max(
                    0.0,
                    self.window_seconds
                    - (
                        current_time
                        - timestamps[0]
                    ),
                )

                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": (
                            "Rate limit exceeded. "
                            "Maximum is 10 requests "
                            "per second per IP."
                        )
                    },
                    headers={
                        "Retry-After": str(
                            round(retry_after, 2)
                        )
                    },
                )

            timestamps.append(current_time)

        return await call_next(request)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Record request method, path, response status, and time."""

    async def dispatch(
        self,
        request: Request,
        call_next,
    ):
        """Log one HTTP request."""
        start_time = time.perf_counter()

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        try:
            response = await call_next(request)

        except Exception:
            duration_ms = (
                time.perf_counter() - start_time
            ) * 1000

            logger.exception(
                "request_failed method=%s path=%s "
                "client=%s duration_ms=%.2f",
                request.method,
                request.url.path,
                client_ip,
                duration_ms,
            )

            raise

        duration_ms = (
            time.perf_counter() - start_time
        ) * 1000

        logger.info(
            "request_complete method=%s path=%s "
            "status=%s client=%s duration_ms=%.2f",
            request.method,
            request.url.path,
            response.status_code,
            client_ip,
            duration_ms,
        )

        response.headers["X-Process-Time-Ms"] = (
            f"{duration_ms:.2f}"
        )

        return response


response_cache = TTLCache(
    max_entries=256,
    ttl_seconds=300,
)
