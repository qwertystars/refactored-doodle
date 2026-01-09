"""
Retry Logic Skills

Provides retry mechanisms with various backoff strategies.
"""

from typing import Callable, Any, Optional, List
from time import sleep, time
import random


class RetryStrategy:
    """Base class for retry strategies."""

    def get_wait_time(self, attempt: int) -> float:
        """
        Calculate wait time before retry.

        Args:
            attempt: Current attempt number (0-indexed)

        Returns:
            Seconds to wait
        """
        raise NotImplementedError


class ExponentialBackoff(RetryStrategy):
    """Exponential backoff retry strategy."""

    def __init__(self, base_delay: float = 1.0, max_delay: float = 60.0, multiplier: float = 2.0):
        """
        Initialize exponential backoff.

        Args:
            base_delay: Initial delay in seconds
            max_delay: Maximum delay in seconds
            multiplier: Multiplier for each retry
        """
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.multiplier = multiplier

    def get_wait_time(self, attempt: int) -> float:
        """Calculate exponential backoff wait time."""
        wait = self.base_delay * (self.multiplier ** attempt)
        return min(wait, self.max_delay)


class ExponentialBackoffWithJitter(RetryStrategy):
    """Exponential backoff with jitter to avoid thundering herd."""

    def __init__(self, base_delay: float = 1.0, max_delay: float = 60.0, multiplier: float = 2.0):
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.multiplier = multiplier

    def get_wait_time(self, attempt: int) -> float:
        """Calculate exponential backoff with jitter."""
        wait = self.base_delay * (self.multiplier ** attempt)
        wait = min(wait, self.max_delay)
        # Add random jitter (0-100% of wait time)
        return wait * random.random()


class LinearBackoff(RetryStrategy):
    """Linear backoff retry strategy."""

    def __init__(self, base_delay: float = 1.0, increment: float = 1.0, max_delay: float = 60.0):
        """
        Initialize linear backoff.

        Args:
            base_delay: Initial delay in seconds
            increment: Delay increment per retry
            max_delay: Maximum delay in seconds
        """
        self.base_delay = base_delay
        self.increment = increment
        self.max_delay = max_delay

    def get_wait_time(self, attempt: int) -> float:
        """Calculate linear backoff wait time."""
        wait = self.base_delay + (self.increment * attempt)
        return min(wait, self.max_delay)


class FixedBackoff(RetryStrategy):
    """Fixed delay retry strategy."""

    def __init__(self, delay: float = 1.0):
        """
        Initialize fixed backoff.

        Args:
            delay: Fixed delay in seconds
        """
        self.delay = delay

    def get_wait_time(self, attempt: int) -> float:
        """Return fixed wait time."""
        return self.delay


class RetryHandler:
    """Handles retry logic with configurable strategies."""

    def __init__(
        self,
        max_retries: int = 3,
        strategy: Optional[RetryStrategy] = None,
        retry_on: Optional[List[type]] = None
    ):
        """
        Initialize retry handler.

        Args:
            max_retries: Maximum number of retry attempts
            strategy: Retry strategy to use
            retry_on: List of exception types to retry on
        """
        self.max_retries = max_retries
        self.strategy = strategy or ExponentialBackoff()
        self.retry_on = retry_on or [Exception]

    def execute(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function with retry logic.

        Args:
            func: Function to execute
            *args: Positional arguments for function
            **kwargs: Keyword arguments for function

        Returns:
            Function result

        Raises:
            Last exception if all retries exhausted
        """
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except tuple(self.retry_on) as e:
                last_exception = e

                if attempt < self.max_retries:
                    wait_time = self.strategy.get_wait_time(attempt)
                    sleep(wait_time)
                else:
                    raise last_exception

        raise last_exception

    def execute_with_callback(
        self,
        func: Callable,
        on_retry: Optional[Callable[[int, Exception], None]] = None,
        *args,
        **kwargs
    ) -> Any:
        """
        Execute function with retry logic and callback.

        Args:
            func: Function to execute
            on_retry: Callback function called on each retry
            *args: Positional arguments for function
            **kwargs: Keyword arguments for function

        Returns:
            Function result
        """
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except tuple(self.retry_on) as e:
                last_exception = e

                if attempt < self.max_retries:
                    if on_retry:
                        on_retry(attempt, e)

                    wait_time = self.strategy.get_wait_time(attempt)
                    sleep(wait_time)
                else:
                    raise last_exception

        raise last_exception


class CircuitBreaker:
    """Circuit breaker pattern for handling repeated failures."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
        expected_exception: type = Exception
    ):
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds to wait before attempting recovery
            expected_exception: Exception type to count as failure
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half_open

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function through circuit breaker.

        Args:
            func: Function to execute
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Function result

        Raises:
            Exception if circuit is open
        """
        if self.state == "open":
            if time() - self.last_failure_time >= self.recovery_timeout:
                self.state = "half_open"
            else:
                raise Exception("Circuit breaker is OPEN")

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e

    def _on_success(self) -> None:
        """Handle successful call."""
        self.failure_count = 0
        if self.state == "half_open":
            self.state = "closed"

    def _on_failure(self) -> None:
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time()

        if self.failure_count >= self.failure_threshold:
            self.state = "open"

    def get_state(self) -> str:
        """Get current circuit breaker state."""
        return self.state

    def reset(self) -> None:
        """Manually reset circuit breaker."""
        self.failure_count = 0
        self.state = "closed"
        self.last_failure_time = None
