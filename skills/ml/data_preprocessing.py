"""
Machine Learning Data Preprocessing Skills

Provides ML data preprocessing utilities.
"""

from typing import List, Dict, Tuple, Any
import random


class DataPreprocessor:
    """Handles ML data preprocessing tasks."""

    @staticmethod
    def train_test_split(
        data: List[Any],
        labels: List[Any],
        test_size: float = 0.2,
        random_state: int = None
    ) -> Tuple[List, List, List, List]:
        """
        Split data into training and test sets.

        Args:
            data: Input data
            labels: Labels
            test_size: Proportion of test set (0-1)
            random_state: Random seed

        Returns:
            Tuple of (train_data, test_data, train_labels, test_labels)
        """
        if random_state is not None:
            random.seed(random_state)

        indices = list(range(len(data)))
        random.shuffle(indices)

        split_point = int(len(data) * (1 - test_size))

        train_indices = indices[:split_point]
        test_indices = indices[split_point:]

        train_data = [data[i] for i in train_indices]
        test_data = [data[i] for i in test_indices]
        train_labels = [labels[i] for i in train_indices]
        test_labels = [labels[i] for i in test_indices]

        return train_data, test_data, train_labels, test_labels

    @staticmethod
    def normalize_features(data: List[List[float]], method: str = 'minmax') -> List[List[float]]:
        """
        Normalize feature values.

        Args:
            data: 2D list of features
            method: Normalization method ('minmax', 'zscore')

        Returns:
            Normalized data
        """
        if not data or not data[0]:
            return data

        num_features = len(data[0])
        normalized = [row[:] for row in data]

        for feature_idx in range(num_features):
            feature_values = [row[feature_idx] for row in data]

            if method == 'minmax':
                min_val = min(feature_values)
                max_val = max(feature_values)
                range_val = max_val - min_val

                if range_val == 0:
                    continue

                for row_idx in range(len(normalized)):
                    normalized[row_idx][feature_idx] = (
                        (data[row_idx][feature_idx] - min_val) / range_val
                    )

            elif method == 'zscore':
                mean = sum(feature_values) / len(feature_values)
                variance = sum((x - mean) ** 2 for x in feature_values) / len(feature_values)
                std_dev = variance ** 0.5

                if std_dev == 0:
                    continue

                for row_idx in range(len(normalized)):
                    normalized[row_idx][feature_idx] = (
                        (data[row_idx][feature_idx] - mean) / std_dev
                    )

        return normalized

    @staticmethod
    def one_hot_encode(labels: List[str]) -> Tuple[List[List[int]], Dict[str, int]]:
        """
        One-hot encode categorical labels.

        Args:
            labels: List of categorical labels

        Returns:
            Tuple of (encoded_data, label_mapping)
        """
        unique_labels = sorted(set(labels))
        label_to_idx = {label: idx for idx, label in enumerate(unique_labels)}

        encoded = []
        for label in labels:
            one_hot = [0] * len(unique_labels)
            one_hot[label_to_idx[label]] = 1
            encoded.append(one_hot)

        return encoded, label_to_idx

    @staticmethod
    def handle_missing_values(
        data: List[List[Any]],
        strategy: str = 'mean'
    ) -> List[List[float]]:
        """
        Handle missing values in dataset.

        Args:
            data: 2D list with possible None values
            strategy: Strategy ('mean', 'median', 'mode', 'drop')

        Returns:
            Data with missing values handled
        """
        if strategy == 'drop':
            return [row for row in data if None not in row]

        num_features = len(data[0]) if data else 0
        result = [row[:] for row in data]

        for feature_idx in range(num_features):
            feature_values = [
                row[feature_idx] for row in data
                if row[feature_idx] is not None and isinstance(row[feature_idx], (int, float))
            ]

            if not feature_values:
                continue

            if strategy == 'mean':
                fill_value = sum(feature_values) / len(feature_values)
            elif strategy == 'median':
                sorted_values = sorted(feature_values)
                n = len(sorted_values)
                fill_value = sorted_values[n // 2] if n % 2 == 1 else (
                    sorted_values[n // 2 - 1] + sorted_values[n // 2]
                ) / 2
            elif strategy == 'mode':
                fill_value = max(set(feature_values), key=feature_values.count)
            else:
                continue

            for row_idx in range(len(result)):
                if result[row_idx][feature_idx] is None:
                    result[row_idx][feature_idx] = fill_value

        return result

    @staticmethod
    def create_feature_combinations(data: List[List[float]]) -> List[List[float]]:
        """
        Create polynomial feature combinations.

        Args:
            data: Input features

        Returns:
            Data with additional polynomial features
        """
        result = []

        for row in data:
            new_row = row[:]

            # Add quadratic features
            for value in row:
                new_row.append(value ** 2)

            # Add interaction features
            for i in range(len(row)):
                for j in range(i + 1, len(row)):
                    new_row.append(row[i] * row[j])

            result.append(new_row)

        return result

    @staticmethod
    def calculate_class_weights(labels: List[Any]) -> Dict[Any, float]:
        """
        Calculate class weights for imbalanced datasets.

        Args:
            labels: Class labels

        Returns:
            Dictionary mapping classes to weights
        """
        label_counts = {}
        for label in labels:
            label_counts[label] = label_counts.get(label, 0) + 1

        total = len(labels)
        num_classes = len(label_counts)

        weights = {}
        for label, count in label_counts.items():
            weights[label] = total / (num_classes * count)

        return weights

    @staticmethod
    def shuffle_data(
        data: List[Any],
        labels: List[Any],
        random_state: int = None
    ) -> Tuple[List, List]:
        """
        Shuffle data and labels together.

        Args:
            data: Input data
            labels: Labels
            random_state: Random seed

        Returns:
            Tuple of (shuffled_data, shuffled_labels)
        """
        if random_state is not None:
            random.seed(random_state)

        combined = list(zip(data, labels))
        random.shuffle(combined)

        shuffled_data, shuffled_labels = zip(*combined)
        return list(shuffled_data), list(shuffled_labels)
