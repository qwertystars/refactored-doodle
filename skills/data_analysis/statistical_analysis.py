"""
Statistical Analysis Skills

Provides comprehensive statistical analysis capabilities for AI agents.
"""

from typing import List, Dict, Any, Tuple, Optional
import statistics
from collections import Counter


class StatisticalAnalyzer:
    """Performs various statistical analyses on datasets."""

    @staticmethod
    def descriptive_stats(data: List[float]) -> Dict[str, float]:
        """
        Calculate descriptive statistics for a dataset.

        Args:
            data: List of numerical values

        Returns:
            Dictionary containing mean, median, mode, std_dev, variance, min, max, range
        """
        if not data:
            raise ValueError("Data list cannot be empty")

        return {
            "mean": statistics.mean(data),
            "median": statistics.median(data),
            "mode": statistics.mode(data) if len(set(data)) < len(data) else None,
            "std_dev": statistics.stdev(data) if len(data) > 1 else 0,
            "variance": statistics.variance(data) if len(data) > 1 else 0,
            "min": min(data),
            "max": max(data),
            "range": max(data) - min(data),
            "count": len(data)
        }

    @staticmethod
    def percentile(data: List[float], p: float) -> float:
        """
        Calculate the p-th percentile of data.

        Args:
            data: List of numerical values
            p: Percentile to calculate (0-100)

        Returns:
            The value at the p-th percentile
        """
        if not 0 <= p <= 100:
            raise ValueError("Percentile must be between 0 and 100")

        sorted_data = sorted(data)
        k = (len(sorted_data) - 1) * (p / 100)
        f = int(k)
        c = k - f

        if f + 1 < len(sorted_data):
            return sorted_data[f] + c * (sorted_data[f + 1] - sorted_data[f])
        return sorted_data[f]

    @staticmethod
    def quartiles(data: List[float]) -> Dict[str, float]:
        """Calculate quartiles and IQR."""
        return {
            "q1": StatisticalAnalyzer.percentile(data, 25),
            "q2": StatisticalAnalyzer.percentile(data, 50),
            "q3": StatisticalAnalyzer.percentile(data, 75),
            "iqr": StatisticalAnalyzer.percentile(data, 75) - StatisticalAnalyzer.percentile(data, 25)
        }

    @staticmethod
    def detect_outliers(data: List[float], method: str = "iqr") -> List[float]:
        """
        Detect outliers in the dataset.

        Args:
            data: List of numerical values
            method: Method to use ('iqr' or 'zscore')

        Returns:
            List of outlier values
        """
        if method == "iqr":
            q = StatisticalAnalyzer.quartiles(data)
            lower_bound = q["q1"] - 1.5 * q["iqr"]
            upper_bound = q["q3"] + 1.5 * q["iqr"]
            return [x for x in data if x < lower_bound or x > upper_bound]

        elif method == "zscore":
            mean = statistics.mean(data)
            std_dev = statistics.stdev(data)
            return [x for x in data if abs((x - mean) / std_dev) > 3]

        raise ValueError(f"Unknown method: {method}")

    @staticmethod
    def correlation(x: List[float], y: List[float]) -> float:
        """
        Calculate Pearson correlation coefficient between two variables.

        Args:
            x: First variable
            y: Second variable

        Returns:
            Correlation coefficient (-1 to 1)
        """
        if len(x) != len(y):
            raise ValueError("Lists must have the same length")

        n = len(x)
        mean_x = statistics.mean(x)
        mean_y = statistics.mean(y)

        numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        denominator = (sum((x[i] - mean_x) ** 2 for i in range(n)) *
                      sum((y[i] - mean_y) ** 2 for i in range(n))) ** 0.5

        return numerator / denominator if denominator != 0 else 0

    @staticmethod
    def frequency_distribution(data: List[Any], bins: Optional[int] = None) -> Dict[Any, int]:
        """
        Create frequency distribution of data.

        Args:
            data: List of values
            bins: Number of bins for continuous data (optional)

        Returns:
            Dictionary mapping values/ranges to frequencies
        """
        if bins and all(isinstance(x, (int, float)) for x in data):
            min_val, max_val = min(data), max(data)
            bin_width = (max_val - min_val) / bins
            binned_data = [int((x - min_val) / bin_width) if x != max_val else bins - 1
                          for x in data]
            counter = Counter(binned_data)
            return {f"{min_val + i * bin_width:.2f}-{min_val + (i + 1) * bin_width:.2f}":
                   counter.get(i, 0) for i in range(bins)}

        return dict(Counter(data))
