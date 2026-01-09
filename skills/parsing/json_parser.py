"""
JSON Parsing and Transformation Skills

Provides JSON parsing, validation, and transformation utilities.
"""

import json
from typing import Any, Dict, List, Optional, Callable


class JSONParser:
    """Handles JSON parsing and manipulation."""

    @staticmethod
    def parse(json_string: str, strict: bool = True) -> Any:
        """
        Parse JSON string.

        Args:
            json_string: JSON string
            strict: Strict parsing mode

        Returns:
            Parsed JSON object
        """
        try:
            return json.loads(json_string, strict=strict)
        except json.JSONDecodeError as e:
            return {'error': str(e), 'position': e.pos}

    @staticmethod
    def stringify(obj: Any, pretty: bool = False, sort_keys: bool = False) -> str:
        """
        Convert object to JSON string.

        Args:
            obj: Object to stringify
            pretty: Pretty print with indentation
            sort_keys: Sort dictionary keys

        Returns:
            JSON string
        """
        if pretty:
            return json.dumps(obj, indent=2, sort_keys=sort_keys)
        return json.dumps(obj, sort_keys=sort_keys)

    @staticmethod
    def merge(json1: Dict, json2: Dict, deep: bool = True) -> Dict:
        """
        Merge two JSON objects.

        Args:
            json1: First JSON object
            json2: Second JSON object
            deep: Perform deep merge

        Returns:
            Merged JSON object
        """
        if not deep:
            return {**json1, **json2}

        result = json1.copy()

        for key, value in json2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = JSONParser.merge(result[key], value, deep=True)
            else:
                result[key] = value

        return result

    @staticmethod
    def diff(json1: Dict, json2: Dict) -> Dict[str, Any]:
        """
        Find differences between two JSON objects.

        Args:
            json1: First JSON object
            json2: Second JSON object

        Returns:
            Dictionary with added, removed, and changed keys
        """
        keys1 = set(json1.keys())
        keys2 = set(json2.keys())

        added = {k: json2[k] for k in keys2 - keys1}
        removed = {k: json1[k] for k in keys1 - keys2}
        changed = {}

        for key in keys1 & keys2:
            if json1[key] != json2[key]:
                changed[key] = {'old': json1[key], 'new': json2[key]}

        return {
            'added': added,
            'removed': removed,
            'changed': changed
        }

    @staticmethod
    def filter_keys(obj: Dict, keys_to_keep: List[str], recursive: bool = False) -> Dict:
        """
        Filter JSON object to keep only specified keys.

        Args:
            obj: JSON object
            keys_to_keep: Keys to retain
            recursive: Apply filter recursively

        Returns:
            Filtered object
        """
        if not isinstance(obj, dict):
            return obj

        result = {k: v for k, v in obj.items() if k in keys_to_keep}

        if recursive:
            for key, value in result.items():
                if isinstance(value, dict):
                    result[key] = JSONParser.filter_keys(value, keys_to_keep, True)
                elif isinstance(value, list):
                    result[key] = [
                        JSONParser.filter_keys(item, keys_to_keep, True)
                        if isinstance(item, dict) else item
                        for item in value
                    ]

        return result

    @staticmethod
    def transform(obj: Any, transformer: Callable[[str, Any], Any]) -> Any:
        """
        Transform JSON object using custom function.

        Args:
            obj: JSON object
            transformer: Function(key, value) -> transformed_value

        Returns:
            Transformed object
        """
        if isinstance(obj, dict):
            return {k: JSONParser.transform(transformer(k, v), transformer) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [JSONParser.transform(item, transformer) for item in obj]
        return obj

    @staticmethod
    def validate_schema(obj: Dict, schema: Dict) -> Dict[str, Any]:
        """
        Validate JSON against simple schema.

        Args:
            obj: JSON object to validate
            schema: Schema definition

        Returns:
            Validation results
        """
        errors = []

        def check_type(value: Any, expected_type: str) -> bool:
            type_map = {
                'string': str,
                'number': (int, float),
                'integer': int,
                'boolean': bool,
                'array': list,
                'object': dict,
                'null': type(None)
            }
            return isinstance(value, type_map.get(expected_type, object))

        def validate_recursive(data: Any, schema_def: Dict, path: str = ''):
            if 'type' in schema_def:
                if not check_type(data, schema_def['type']):
                    errors.append(f"{path}: Expected {schema_def['type']}, got {type(data).__name__}")

            if 'required' in schema_def and isinstance(data, dict):
                for field in schema_def['required']:
                    if field not in data:
                        errors.append(f"{path}.{field}: Required field missing")

            if 'properties' in schema_def and isinstance(data, dict):
                for key, value in data.items():
                    if key in schema_def['properties']:
                        validate_recursive(value, schema_def['properties'][key], f"{path}.{key}")

        validate_recursive(obj, schema)

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

    @staticmethod
    def flatten(obj: Dict, separator: str = '.', prefix: str = '') -> Dict:
        """
        Flatten nested JSON object.

        Args:
            obj: Nested JSON object
            separator: Key separator
            prefix: Key prefix

        Returns:
            Flattened dictionary
        """
        result = {}

        for key, value in obj.items():
            new_key = f"{prefix}{separator}{key}" if prefix else key

            if isinstance(value, dict):
                result.update(JSONParser.flatten(value, separator, new_key))
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        result.update(JSONParser.flatten(item, separator, f"{new_key}{separator}{i}"))
                    else:
                        result[f"{new_key}{separator}{i}"] = item
            else:
                result[new_key] = value

        return result

    @staticmethod
    def unflatten(obj: Dict, separator: str = '.') -> Dict:
        """
        Unflatten a flat dictionary into nested structure.

        Args:
            obj: Flat dictionary
            separator: Key separator

        Returns:
            Nested dictionary
        """
        result = {}

        for key, value in obj.items():
            parts = key.split(separator)
            current = result

            for i, part in enumerate(parts[:-1]):
                if part not in current:
                    # Check if next part is numeric (array index)
                    next_part = parts[i + 1]
                    current[part] = [] if next_part.isdigit() else {}
                current = current[part]

            last_part = parts[-1]
            if isinstance(current, list):
                current.append(value)
            else:
                current[last_part] = value

        return result
