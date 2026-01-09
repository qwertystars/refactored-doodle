"""
Monitoring and Logging Skills

Provides logging and monitoring utilities.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import deque, defaultdict


class Logger:
    """Handles application logging."""

    LEVELS = {
        'DEBUG': 10,
        'INFO': 20,
        'WARNING': 30,
        'ERROR': 40,
        'CRITICAL': 50
    }

    def __init__(self, name: str = 'default', level: str = 'INFO'):
        """
        Initialize logger.

        Args:
            name: Logger name
            level: Minimum log level
        """
        self.name = name
        self.level = self.LEVELS.get(level, 20)
        self.logs: deque = deque(maxlen=10000)
        self.handlers: List[callable] = []

    def _log(self, level: str, message: str, context: Optional[Dict] = None) -> None:
        """Internal logging method."""
        if self.LEVELS.get(level, 0) < self.level:
            return

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'logger': self.name,
            'message': message,
            'context': context or {}
        }

        self.logs.append(log_entry)

        # Call handlers
        for handler in self.handlers:
            handler(log_entry)

    def debug(self, message: str, context: Optional[Dict] = None) -> None:
        """Log debug message."""
        self._log('DEBUG', message, context)

    def info(self, message: str, context: Optional[Dict] = None) -> None:
        """Log info message."""
        self._log('INFO', message, context)

    def warning(self, message: str, context: Optional[Dict] = None) -> None:
        """Log warning message."""
        self._log('WARNING', message, context)

    def error(self, message: str, context: Optional[Dict] = None) -> None:
        """Log error message."""
        self._log('ERROR', message, context)

    def critical(self, message: str, context: Optional[Dict] = None) -> None:
        """Log critical message."""
        self._log('CRITICAL', message, context)

    def add_handler(self, handler: callable) -> None:
        """Add log handler function."""
        self.handlers.append(handler)

    def get_logs(
        self,
        level: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get recent logs.

        Args:
            level: Filter by level
            limit: Maximum number of logs

        Returns:
            List of log entries
        """
        logs = list(self.logs)

        if level:
            min_level = self.LEVELS.get(level, 0)
            logs = [log for log in logs if self.LEVELS.get(log['level'], 0) >= min_level]

        return logs[-limit:]

    def clear_logs(self) -> None:
        """Clear all logs."""
        self.logs.clear()

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get logging statistics.

        Returns:
            Statistics dictionary
        """
        level_counts = defaultdict(int)
        for log in self.logs:
            level_counts[log['level']] += 1

        return {
            'total_logs': len(self.logs),
            'by_level': dict(level_counts)
        }


class MetricsCollector:
    """Collects and aggregates metrics."""

    def __init__(self):
        """Initialize metrics collector."""
        self.metrics: Dict[str, List[Dict]] = defaultdict(list)

    def record_metric(
        self,
        name: str,
        value: float,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Record a metric value.

        Args:
            name: Metric name
            value: Metric value
            tags: Optional tags for filtering
        """
        self.metrics[name].append({
            'timestamp': datetime.now(),
            'value': value,
            'tags': tags or {}
        })

    def get_metric_summary(
        self,
        name: str,
        time_window: Optional[int] = None
    ) -> Dict[str, float]:
        """
        Get metric summary statistics.

        Args:
            name: Metric name
            time_window: Time window in seconds (None = all time)

        Returns:
            Summary statistics
        """
        if name not in self.metrics:
            return {}

        values = self.metrics[name]

        if time_window:
            cutoff = datetime.now().timestamp() - time_window
            values = [v for v in values if v['timestamp'].timestamp() > cutoff]

        if not values:
            return {}

        nums = [v['value'] for v in values]

        return {
            'count': len(nums),
            'sum': sum(nums),
            'avg': sum(nums) / len(nums),
            'min': min(nums),
            'max': max(nums)
        }

    def get_all_metrics(self) -> List[str]:
        """Get list of all metric names."""
        return list(self.metrics.keys())


class PerformanceProfiler:
    """Profiles code performance."""

    def __init__(self):
        """Initialize profiler."""
        self.profiles: Dict[str, List[float]] = defaultdict(list)
        self.active_timers: Dict[str, datetime] = {}

    def start(self, name: str) -> None:
        """
        Start timing an operation.

        Args:
            name: Operation name
        """
        self.active_timers[name] = datetime.now()

    def stop(self, name: str) -> Optional[float]:
        """
        Stop timing an operation.

        Args:
            name: Operation name

        Returns:
            Duration in seconds
        """
        if name not in self.active_timers:
            return None

        start_time = self.active_timers[name]
        duration = (datetime.now() - start_time).total_seconds()

        self.profiles[name].append(duration)
        del self.active_timers[name]

        return duration

    def get_profile(self, name: str) -> Dict[str, float]:
        """
        Get performance profile for operation.

        Args:
            name: Operation name

        Returns:
            Profile statistics
        """
        if name not in self.profiles:
            return {}

        durations = self.profiles[name]

        return {
            'count': len(durations),
            'total': sum(durations),
            'avg': sum(durations) / len(durations),
            'min': min(durations),
            'max': max(durations)
        }

    def get_all_profiles(self) -> Dict[str, Dict[str, float]]:
        """Get all performance profiles."""
        return {name: self.get_profile(name) for name in self.profiles}

    def reset(self, name: Optional[str] = None) -> None:
        """
        Reset profiling data.

        Args:
            name: Operation name (None = reset all)
        """
        if name:
            if name in self.profiles:
                del self.profiles[name]
            if name in self.active_timers:
                del self.active_timers[name]
        else:
            self.profiles.clear()
            self.active_timers.clear()
