"""
Rate Limiting Skills

Provides rate limiting and throttling capabilities for API requests.
"""

from typing import Dict, Optional, List
from time import time
from collections import deque


class RateLimiter:
    """Handles rate limiting for API requests."""

    def __init__(self, max_requests: int, time_window: float):
        """
        Initialize rate limiter.

        Args:
            max_requests: Maximum number of requests allowed
            time_window: Time window in seconds
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests: deque = deque()

    def is_allowed(self) -> bool:
        """
        Check if a new request is allowed.

        Returns:
            True if request is allowed, False otherwise
        """
        now = time()
        # Remove old requests outside time window
        while self.requests and self.requests[0] < now - self.time_window:
            self.requests.popleft()

        return len(self.requests) < self.max_requests

    def record_request(self) -> None:
        """Record a new request timestamp."""
        self.requests.append(time())

    def time_until_allowed(self) -> float:
        """
        Calculate time until next request is allowed.

        Returns:
            Seconds until next request allowed, or 0 if allowed now
        """
        if self.is_allowed():
            return 0

        now = time()
        oldest = self.requests[0]
        return max(0, self.time_window - (now - oldest))

    def get_remaining_requests(self) -> int:
        """
        Get number of remaining requests in current window.

        Returns:
            Number of requests remaining
        """
        now = time()
        # Remove old requests
        while self.requests and self.requests[0] < now - self.time_window:
            self.requests.popleft()

        return max(0, self.max_requests - len(self.requests))

    def reset(self) -> None:
        """Reset the rate limiter."""
        self.requests.clear()


class TokenBucketRateLimiter:
    """Token bucket algorithm for rate limiting."""

    def __init__(self, capacity: int, refill_rate: float):
        """
        Initialize token bucket rate limiter.

        Args:
            capacity: Maximum number of tokens in bucket
            refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill = time()

    def _refill(self) -> None:
        """Refill tokens based on time elapsed."""
        now = time()
        elapsed = now - self.last_refill
        tokens_to_add = elapsed * self.refill_rate
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = now

    def consume(self, tokens: int = 1) -> bool:
        """
        Attempt to consume tokens.

        Args:
            tokens: Number of tokens to consume

        Returns:
            True if tokens consumed successfully, False otherwise
        """
        self._refill()

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False

    def peek(self) -> float:
        """
        Get current number of available tokens without consuming.

        Returns:
            Current token count
        """
        self._refill()
        return self.tokens

    def wait_time(self, tokens: int = 1) -> float:
        """
        Calculate wait time for tokens to be available.

        Args:
            tokens: Number of tokens needed

        Returns:
            Seconds to wait for tokens
        """
        self._refill()

        if self.tokens >= tokens:
            return 0

        tokens_needed = tokens - self.tokens
        return tokens_needed / self.refill_rate


class AdaptiveRateLimiter:
    """Adaptive rate limiter that adjusts based on responses."""

    def __init__(self, initial_rate: float, min_rate: float = 0.1, max_rate: float = 100.0):
        """
        Initialize adaptive rate limiter.

        Args:
            initial_rate: Initial requests per second
            min_rate: Minimum requests per second
            max_rate: Maximum requests per second
        """
        self.rate = initial_rate
        self.min_rate = min_rate
        self.max_rate = max_rate
        self.last_request = 0.0
        self.success_count = 0
        self.failure_count = 0

    def wait_time(self) -> float:
        """
        Calculate wait time until next request.

        Returns:
            Seconds to wait
        """
        now = time()
        time_since_last = now - self.last_request
        required_interval = 1.0 / self.rate

        return max(0, required_interval - time_since_last)

    def record_success(self) -> None:
        """Record a successful request and adjust rate."""
        self.last_request = time()
        self.success_count += 1
        self.failure_count = 0

        # Gradually increase rate after consecutive successes
        if self.success_count >= 10:
            self.rate = min(self.max_rate, self.rate * 1.1)
            self.success_count = 0

    def record_failure(self, status_code: int) -> None:
        """
        Record a failed request and adjust rate.

        Args:
            status_code: HTTP status code of failure
        """
        self.last_request = time()
        self.failure_count += 1
        self.success_count = 0

        # Reduce rate on rate limit errors
        if status_code == 429:
            self.rate = max(self.min_rate, self.rate * 0.5)
        elif status_code >= 500:
            self.rate = max(self.min_rate, self.rate * 0.8)

    def get_current_rate(self) -> float:
        """Get current rate limit."""
        return self.rate
