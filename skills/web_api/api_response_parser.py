"""
API Response Parser Skills

Provides utilities for parsing and extracting data from API responses.
"""

from typing import Any, Dict, List, Optional, Union
import json
import re


class ResponseParser:
    """Parses and extracts data from API responses."""

    @staticmethod
    def extract_json_path(data: Dict[str, Any], path: str) -> Any:
        """
        Extract value from nested JSON using dot notation path.

        Args:
            data: JSON data as dictionary
            path: Dot-separated path (e.g., 'user.profile.name')

        Returns:
            Value at path, or None if not found
        """
        keys = path.split('.')
        current = data

        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list):
                try:
                    index = int(key)
                    current = current[index]
                except (ValueError, IndexError):
                    return None
            else:
                return None

        return current

    @staticmethod
    def extract_all_matching(data: Any, key: str) -> List[Any]:
        """
        Recursively extract all values with matching key.

        Args:
            data: JSON data structure
            key: Key to search for

        Returns:
            List of all matching values
        """
        results = []

        def recurse(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == key:
                        results.append(v)
                    recurse(v)
            elif isinstance(obj, list):
                for item in obj:
                    recurse(item)

        recurse(data)
        return results

    @staticmethod
    def flatten_json(data: Dict[str, Any], separator: str = '.') -> Dict[str, Any]:
        """
        Flatten nested JSON structure.

        Args:
            data: Nested JSON data
            separator: Separator for flattened keys

        Returns:
            Flattened dictionary
        """
        def flatten(obj, parent_key=''):
            items = []
            if isinstance(obj, dict):
                for k, v in obj.items():
                    new_key = f"{parent_key}{separator}{k}" if parent_key else k
                    items.extend(flatten(v, new_key).items())
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    new_key = f"{parent_key}{separator}{i}" if parent_key else str(i)
                    items.extend(flatten(v, new_key).items())
            else:
                items.append((parent_key, obj))
            return dict(items)

        return flatten(data)

    @staticmethod
    def paginate_response(
        response: Dict[str, Any],
        data_key: str = 'data',
        next_key: str = 'next',
        page_key: str = 'page'
    ) -> Dict[str, Any]:
        """
        Extract pagination information from API response.

        Args:
            response: API response dictionary
            data_key: Key containing data items
            next_key: Key containing next page indicator
            page_key: Key containing current page number

        Returns:
            Dictionary with data, next_page, and current_page
        """
        return {
            'data': response.get(data_key, []),
            'next_page': response.get(next_key),
            'current_page': response.get(page_key),
            'has_more': response.get(next_key) is not None
        }

    @staticmethod
    def extract_errors(response: Dict[str, Any]) -> List[str]:
        """
        Extract error messages from API response.

        Args:
            response: API response dictionary

        Returns:
            List of error messages
        """
        errors = []

        # Common error key patterns
        error_keys = ['error', 'errors', 'message', 'error_message', 'detail']

        for key in error_keys:
            if key in response:
                error_data = response[key]
                if isinstance(error_data, str):
                    errors.append(error_data)
                elif isinstance(error_data, list):
                    errors.extend(str(e) for e in error_data)
                elif isinstance(error_data, dict):
                    errors.append(json.dumps(error_data))

        return errors

    @staticmethod
    def transform_keys(data: Dict[str, Any], transformer: str = 'snake_to_camel') -> Dict[str, Any]:
        """
        Transform dictionary keys.

        Args:
            data: Dictionary to transform
            transformer: Transformation type ('snake_to_camel', 'camel_to_snake')

        Returns:
            Dictionary with transformed keys
        """
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(x.title() for x in components[1:])

        def camel_to_snake(camel_str: str) -> str:
            return re.sub(r'(?<!^)(?=[A-Z])', '_', camel_str).lower()

        transform_func = snake_to_camel if transformer == 'snake_to_camel' else camel_to_snake

        def transform_recursive(obj):
            if isinstance(obj, dict):
                return {transform_func(k): transform_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [transform_recursive(item) for item in obj]
            return obj

        return transform_recursive(data)

    @staticmethod
    def filter_fields(data: Union[Dict, List], include: Optional[List[str]] = None,
                     exclude: Optional[List[str]] = None) -> Union[Dict, List]:
        """
        Filter dictionary fields.

        Args:
            data: Data to filter
            include: Fields to include (None means all)
            exclude: Fields to exclude

        Returns:
            Filtered data
        """
        def filter_dict(d: Dict) -> Dict:
            result = {}
            for k, v in d.items():
                if exclude and k in exclude:
                    continue
                if include and k not in include:
                    continue
                result[k] = filter_recursive(v)
            return result

        def filter_recursive(obj):
            if isinstance(obj, dict):
                return filter_dict(obj)
            elif isinstance(obj, list):
                return [filter_recursive(item) for item in obj]
            return obj

        return filter_recursive(data)

    @staticmethod
    def merge_responses(responses: List[Dict[str, Any]], merge_key: str = 'data') -> Dict[str, Any]:
        """
        Merge multiple paginated API responses.

        Args:
            responses: List of API responses
            merge_key: Key containing data to merge

        Returns:
            Merged response
        """
        if not responses:
            return {}

        merged = responses[0].copy()
        merged_data = []

        for response in responses:
            data = response.get(merge_key, [])
            if isinstance(data, list):
                merged_data.extend(data)
            else:
                merged_data.append(data)

        merged[merge_key] = merged_data
        return merged

    @staticmethod
    def validate_schema(data: Dict[str, Any], required_fields: List[str]) -> tuple[bool, List[str]]:
        """
        Validate that response contains required fields.

        Args:
            data: Response data
            required_fields: List of required field paths (dot notation)

        Returns:
            Tuple of (is_valid, list_of_missing_fields)
        """
        missing = []

        for field in required_fields:
            value = ResponseParser.extract_json_path(data, field)
            if value is None:
                missing.append(field)

        return len(missing) == 0, missing
