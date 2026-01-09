"""
Data Cleaning Skills

Provides data cleaning and normalization capabilities.
"""

from typing import List, Dict, Any, Optional, Callable
import re


class DataCleaner:
    """Handles data cleaning and normalization tasks."""

    @staticmethod
    def remove_nulls(data: List[Any], replacement: Any = None) -> List[Any]:
        """
        Remove or replace null values in data.

        Args:
            data: List of values
            replacement: Value to replace nulls with (removes if None)

        Returns:
            Cleaned list
        """
        if replacement is None:
            return [x for x in data if x is not None]
        return [replacement if x is None else x for x in data]

    @staticmethod
    def normalize_numeric(data: List[float], method: str = "minmax") -> List[float]:
        """
        Normalize numerical data.

        Args:
            data: List of numerical values
            method: Normalization method ('minmax', 'zscore')

        Returns:
            Normalized data
        """
        if method == "minmax":
            min_val, max_val = min(data), max(data)
            if min_val == max_val:
                return [0.5] * len(data)
            return [(x - min_val) / (max_val - min_val) for x in data]

        elif method == "zscore":
            mean = sum(data) / len(data)
            std_dev = (sum((x - mean) ** 2 for x in data) / len(data)) ** 0.5
            if std_dev == 0:
                return [0] * len(data)
            return [(x - mean) / std_dev for x in data]

        raise ValueError(f"Unknown method: {method}")

    @staticmethod
    def remove_duplicates(data: List[Any], keep: str = "first") -> List[Any]:
        """
        Remove duplicate values from list.

        Args:
            data: List of values
            keep: Which occurrence to keep ('first', 'last', 'none')

        Returns:
            List without duplicates
        """
        if keep == "first":
            seen = set()
            result = []
            for item in data:
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            return result

        elif keep == "last":
            seen = set()
            result = []
            for item in reversed(data):
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            return list(reversed(result))

        elif keep == "none":
            counts = {}
            for item in data:
                counts[item] = counts.get(item, 0) + 1
            return [item for item in data if counts[item] == 1]

        raise ValueError(f"Unknown keep parameter: {keep}")

    @staticmethod
    def standardize_text(text: str, lowercase: bool = True,
                        remove_punctuation: bool = True,
                        remove_extra_spaces: bool = True) -> str:
        """
        Standardize text data.

        Args:
            text: Input text
            lowercase: Convert to lowercase
            remove_punctuation: Remove punctuation
            remove_extra_spaces: Remove extra whitespace

        Returns:
            Standardized text
        """
        result = text

        if lowercase:
            result = result.lower()

        if remove_punctuation:
            result = re.sub(r'[^\w\s]', '', result)

        if remove_extra_spaces:
            result = ' '.join(result.split())

        return result

    @staticmethod
    def fill_missing(data: List[Optional[float]], strategy: str = "mean") -> List[float]:
        """
        Fill missing values in numerical data.

        Args:
            data: List with possible None values
            strategy: Strategy to use ('mean', 'median', 'forward', 'backward')

        Returns:
            List with filled values
        """
        clean_data = [x for x in data if x is not None]

        if not clean_data:
            return [0] * len(data)

        if strategy == "mean":
            fill_value = sum(clean_data) / len(clean_data)
            return [fill_value if x is None else x for x in data]

        elif strategy == "median":
            sorted_data = sorted(clean_data)
            n = len(sorted_data)
            fill_value = sorted_data[n // 2] if n % 2 == 1 else (sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2
            return [fill_value if x is None else x for x in data]

        elif strategy == "forward":
            result = []
            last_valid = clean_data[0] if clean_data else 0
            for x in data:
                if x is not None:
                    last_valid = x
                    result.append(x)
                else:
                    result.append(last_valid)
            return result

        elif strategy == "backward":
            result = []
            next_valid = None
            for x in reversed(data):
                if x is not None:
                    next_valid = x
                    result.append(x)
                else:
                    if next_valid is None:
                        next_valid = clean_data[-1] if clean_data else 0
                    result.append(next_valid)
            return list(reversed(result))

        raise ValueError(f"Unknown strategy: {strategy}")

    @staticmethod
    def detect_and_fix_encoding(text: str) -> str:
        """
        Attempt to fix common encoding issues in text.

        Args:
            text: Input text with potential encoding issues

        Returns:
            Fixed text
        """
        # Common encoding fixes
        replacements = {
            'â€™': "'",
            'â€œ': '"',
            'â€': '"',
            'â€"': '—',
            'â€"': '–',
            'Ã©': 'é',
            'Ã¨': 'è',
            'Ã ': 'à',
        }

        result = text
        for wrong, right in replacements.items():
            result = result.replace(wrong, right)

        return result
