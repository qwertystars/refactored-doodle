"""
Time Series Analysis Skills

Provides time series analysis and forecasting capabilities.
"""

from typing import List, Tuple, Dict, Optional
from datetime import datetime, timedelta


class TimeSeriesAnalyzer:
    """Handles time series analysis tasks."""

    @staticmethod
    def moving_average(data: List[float], window: int) -> List[float]:
        """
        Calculate moving average of time series.

        Args:
            data: Time series data
            window: Window size for moving average

        Returns:
            Moving average series
        """
        if window <= 0:
            raise ValueError("Window must be positive")

        result = []
        for i in range(len(data)):
            start = max(0, i - window + 1)
            window_data = data[start:i + 1]
            result.append(sum(window_data) / len(window_data))
        return result

    @staticmethod
    def exponential_moving_average(data: List[float], alpha: float) -> List[float]:
        """
        Calculate exponential moving average.

        Args:
            data: Time series data
            alpha: Smoothing factor (0 < alpha < 1)

        Returns:
            EMA series
        """
        if not 0 < alpha < 1:
            raise ValueError("Alpha must be between 0 and 1")

        ema = [data[0]]
        for i in range(1, len(data)):
            ema.append(alpha * data[i] + (1 - alpha) * ema[-1])
        return ema

    @staticmethod
    def detect_trend(data: List[float], threshold: float = 0.0) -> str:
        """
        Detect overall trend in time series.

        Args:
            data: Time series data
            threshold: Minimum slope to consider a trend

        Returns:
            Trend type: 'increasing', 'decreasing', or 'stable'
        """
        if len(data) < 2:
            return "stable"

        # Simple linear regression
        n = len(data)
        x = list(range(n))
        mean_x = sum(x) / n
        mean_y = sum(data) / n

        numerator = sum((x[i] - mean_x) * (data[i] - mean_y) for i in range(n))
        denominator = sum((x[i] - mean_x) ** 2 for i in range(n))

        slope = numerator / denominator if denominator != 0 else 0

        if slope > threshold:
            return "increasing"
        elif slope < -threshold:
            return "decreasing"
        return "stable"

    @staticmethod
    def detect_seasonality(data: List[float], period: int) -> bool:
        """
        Detect if time series has seasonality.

        Args:
            data: Time series data
            period: Expected period of seasonality

        Returns:
            True if seasonality detected
        """
        if len(data) < period * 2:
            return False

        # Compare autocorrelation at lag=period
        mean = sum(data) / len(data)
        variance = sum((x - mean) ** 2 for x in data) / len(data)

        if variance == 0:
            return False

        autocorr = 0
        for i in range(len(data) - period):
            autocorr += (data[i] - mean) * (data[i + period] - mean)

        autocorr /= (len(data) - period) * variance

        # Strong autocorrelation indicates seasonality
        return abs(autocorr) > 0.5

    @staticmethod
    def decompose(data: List[float], period: int) -> Dict[str, List[float]]:
        """
        Decompose time series into trend, seasonal, and residual components.

        Args:
            data: Time series data
            period: Period of seasonality

        Returns:
            Dictionary with 'trend', 'seasonal', and 'residual' components
        """
        # Calculate trend using moving average
        trend = TimeSeriesAnalyzer.moving_average(data, period)

        # Calculate detrended series
        detrended = [data[i] - trend[i] for i in range(len(data))]

        # Calculate seasonal component
        seasonal = [0.0] * len(data)
        for i in range(period):
            period_values = [detrended[j] for j in range(i, len(data), period)]
            avg = sum(period_values) / len(period_values)
            for j in range(i, len(data), period):
                seasonal[j] = avg

        # Calculate residual
        residual = [data[i] - trend[i] - seasonal[i] for i in range(len(data))]

        return {
            "trend": trend,
            "seasonal": seasonal,
            "residual": residual
        }

    @staticmethod
    def simple_forecast(data: List[float], periods: int, method: str = "last") -> List[float]:
        """
        Simple forecasting methods.

        Args:
            data: Historical time series data
            periods: Number of periods to forecast
            method: Forecast method ('last', 'average', 'trend')

        Returns:
            Forecasted values
        """
        if method == "last":
            return [data[-1]] * periods

        elif method == "average":
            avg = sum(data) / len(data)
            return [avg] * periods

        elif method == "trend":
            # Simple linear extrapolation
            n = len(data)
            x = list(range(n))
            mean_x = sum(x) / n
            mean_y = sum(data) / n

            numerator = sum((x[i] - mean_x) * (data[i] - mean_y) for i in range(n))
            denominator = sum((x[i] - mean_x) ** 2 for i in range(n))

            slope = numerator / denominator if denominator != 0 else 0
            intercept = mean_y - slope * mean_x

            return [slope * (n + i) + intercept for i in range(periods)]

        raise ValueError(f"Unknown method: {method}")

    @staticmethod
    def detect_change_points(data: List[float], threshold: float = 2.0) -> List[int]:
        """
        Detect change points in time series.

        Args:
            data: Time series data
            threshold: Z-score threshold for change detection

        Returns:
            List of indices where change points occur
        """
        if len(data) < 3:
            return []

        # Calculate differences
        diffs = [data[i + 1] - data[i] for i in range(len(data) - 1)]

        # Calculate z-scores of differences
        mean_diff = sum(diffs) / len(diffs)
        std_diff = (sum((d - mean_diff) ** 2 for d in diffs) / len(diffs)) ** 0.5

        if std_diff == 0:
            return []

        z_scores = [abs((d - mean_diff) / std_diff) for d in diffs]

        # Find change points
        return [i + 1 for i, z in enumerate(z_scores) if z > threshold]
