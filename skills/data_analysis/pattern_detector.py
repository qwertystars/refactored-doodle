"""
Pattern Detection Skills

Provides pattern recognition and anomaly detection capabilities.
"""

from typing import List, Dict, Tuple, Any, Optional
from collections import defaultdict


class PatternDetector:
    """Detects patterns and anomalies in data."""

    @staticmethod
    def find_sequences(data: List[Any], min_length: int = 2) -> Dict[Tuple, int]:
        """
        Find repeated sequences in data.

        Args:
            data: List of values
            min_length: Minimum sequence length to detect

        Returns:
            Dictionary mapping sequences to their frequency
        """
        sequences = defaultdict(int)

        for length in range(min_length, len(data) + 1):
            for i in range(len(data) - length + 1):
                seq = tuple(data[i:i + length])
                sequences[seq] += 1

        # Filter to only repeated sequences
        return {seq: count for seq, count in sequences.items() if count > 1}

    @staticmethod
    def find_periodic_pattern(data: List[float], max_period: Optional[int] = None) -> Optional[int]:
        """
        Find the most likely period of a repeating pattern.

        Args:
            data: Numerical time series data
            max_period: Maximum period to check

        Returns:
            Most likely period, or None if no pattern found
        """
        if max_period is None:
            max_period = len(data) // 2

        best_period = None
        best_score = 0

        for period in range(2, min(max_period, len(data) // 2) + 1):
            score = 0
            count = 0

            for i in range(len(data) - period):
                # Compare values separated by period
                diff = abs(data[i] - data[i + period])
                # Inverse of difference (smaller diff = higher score)
                score += 1 / (1 + diff)
                count += 1

            avg_score = score / count if count > 0 else 0

            if avg_score > best_score:
                best_score = avg_score
                best_period = period

        # Return period only if score is significant
        return best_period if best_score > 0.7 else None

    @staticmethod
    def detect_spikes(data: List[float], threshold: float = 3.0) -> List[int]:
        """
        Detect spikes/anomalies in data using z-score method.

        Args:
            data: Numerical data
            threshold: Z-score threshold for spike detection

        Returns:
            List of indices where spikes occur
        """
        if len(data) < 2:
            return []

        mean = sum(data) / len(data)
        std_dev = (sum((x - mean) ** 2 for x in data) / len(data)) ** 0.5

        if std_dev == 0:
            return []

        z_scores = [abs((x - mean) / std_dev) for x in data]
        return [i for i, z in enumerate(z_scores) if z > threshold]

    @staticmethod
    def find_clusters(data: List[float], num_clusters: int = 3) -> Dict[int, List[int]]:
        """
        Simple k-means clustering to find data clusters.

        Args:
            data: Numerical data
            num_clusters: Number of clusters to find

        Returns:
            Dictionary mapping cluster ID to list of indices
        """
        if num_clusters <= 0 or num_clusters > len(data):
            raise ValueError("Invalid number of clusters")

        # Initialize centroids
        step = len(data) // num_clusters
        centroids = [data[i * step] for i in range(num_clusters)]

        # Iterate until convergence (max 100 iterations)
        for _ in range(100):
            # Assign points to nearest centroid
            clusters = defaultdict(list)
            for i, value in enumerate(data):
                distances = [abs(value - centroid) for centroid in centroids]
                nearest = distances.index(min(distances))
                clusters[nearest].append(i)

            # Update centroids
            new_centroids = []
            for cluster_id in range(num_clusters):
                if clusters[cluster_id]:
                    cluster_values = [data[i] for i in clusters[cluster_id]]
                    new_centroids.append(sum(cluster_values) / len(cluster_values))
                else:
                    new_centroids.append(centroids[cluster_id])

            # Check convergence
            if all(abs(new_centroids[i] - centroids[i]) < 1e-6 for i in range(num_clusters)):
                break

            centroids = new_centroids

        return dict(clusters)

    @staticmethod
    def find_correlation_patterns(data: Dict[str, List[float]], threshold: float = 0.7) -> List[Tuple[str, str, float]]:
        """
        Find correlated variables in multi-variate data.

        Args:
            data: Dictionary mapping variable names to their values
            threshold: Minimum correlation to report

        Returns:
            List of tuples (var1, var2, correlation)
        """
        def correlation(x: List[float], y: List[float]) -> float:
            if len(x) != len(y):
                return 0

            n = len(x)
            mean_x = sum(x) / n
            mean_y = sum(y) / n

            numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
            denominator = (sum((x[i] - mean_x) ** 2 for i in range(n)) *
                          sum((y[i] - mean_y) ** 2 for i in range(n))) ** 0.5

            return numerator / denominator if denominator != 0 else 0

        results = []
        variables = list(data.keys())

        for i in range(len(variables)):
            for j in range(i + 1, len(variables)):
                corr = correlation(data[variables[i]], data[variables[j]])
                if abs(corr) >= threshold:
                    results.append((variables[i], variables[j], corr))

        return sorted(results, key=lambda x: abs(x[2]), reverse=True)

    @staticmethod
    def detect_monotonic_segments(data: List[float]) -> List[Dict[str, Any]]:
        """
        Detect monotonic (consistently increasing/decreasing) segments.

        Args:
            data: Numerical data

        Returns:
            List of segment dictionaries with start, end, and direction
        """
        if len(data) < 2:
            return []

        segments = []
        current_direction = None
        segment_start = 0

        for i in range(1, len(data)):
            if data[i] > data[i - 1]:
                direction = "increasing"
            elif data[i] < data[i - 1]:
                direction = "decreasing"
            else:
                direction = "stable"

            if direction != current_direction:
                if current_direction is not None:
                    segments.append({
                        "start": segment_start,
                        "end": i - 1,
                        "direction": current_direction,
                        "length": i - segment_start
                    })
                current_direction = direction
                segment_start = i - 1

        # Add last segment
        if current_direction is not None:
            segments.append({
                "start": segment_start,
                "end": len(data) - 1,
                "direction": current_direction,
                "length": len(data) - segment_start
            })

        return segments
