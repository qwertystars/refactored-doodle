"""
Configuration Management Skills

Provides configuration loading, validation, and management utilities.
"""

from typing import Any, Dict, Optional, List
import os
import json


class ConfigManager:
    """Manages application configuration."""

    def __init__(self):
        """Initialize configuration manager."""
        self.config: Dict[str, Any] = {}
        self.defaults: Dict[str, Any] = {}

    def load_from_dict(self, config: Dict[str, Any]) -> None:
        """
        Load configuration from dictionary.

        Args:
            config: Configuration dictionary
        """
        self.config.update(config)

    def load_from_json(self, json_string: str) -> None:
        """
        Load configuration from JSON string.

        Args:
            json_string: JSON configuration
        """
        config = json.loads(json_string)
        self.config.update(config)

    def load_from_env(self, prefix: str = '', mapping: Optional[Dict[str, str]] = None) -> None:
        """
        Load configuration from environment variables.

        Args:
            prefix: Prefix for environment variables
            mapping: Optional mapping of env vars to config keys
        """
        if mapping:
            for env_var, config_key in mapping.items():
                value = os.environ.get(env_var)
                if value is not None:
                    self.set(config_key, value)
        else:
            # Load all env vars with prefix
            for key, value in os.environ.items():
                if key.startswith(prefix):
                    config_key = key[len(prefix):].lower()
                    self.set(config_key, value)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.

        Args:
            key: Configuration key (supports dot notation)
            default: Default value if not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return self.defaults.get(key, default)

        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value.

        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def has(self, key: str) -> bool:
        """
        Check if configuration key exists.

        Args:
            key: Configuration key

        Returns:
            True if key exists
        """
        return self.get(key, None) is not None

    def set_default(self, key: str, value: Any) -> None:
        """
        Set default value for configuration key.

        Args:
            key: Configuration key
            value: Default value
        """
        self.defaults[key] = value

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values."""
        return self.config.copy()

    def validate(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate configuration against schema.

        Args:
            schema: Validation schema

        Returns:
            Validation results
        """
        errors = []

        for key, rules in schema.items():
            value = self.get(key)

            # Check required
            if rules.get('required', False) and value is None:
                errors.append(f"Required key '{key}' is missing")
                continue

            if value is None:
                continue

            # Check type
            if 'type' in rules:
                expected_type = rules['type']
                type_map = {
                    'string': str,
                    'int': int,
                    'float': float,
                    'bool': bool,
                    'list': list,
                    'dict': dict
                }

                if not isinstance(value, type_map.get(expected_type, object)):
                    errors.append(f"Key '{key}' has wrong type")

            # Check allowed values
            if 'allowed' in rules:
                if value not in rules['allowed']:
                    errors.append(f"Key '{key}' has invalid value")

            # Check min/max
            if 'min' in rules and value < rules['min']:
                errors.append(f"Key '{key}' is below minimum")

            if 'max' in rules and value > rules['max']:
                errors.append(f"Key '{key}' exceeds maximum")

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

    def to_json(self, pretty: bool = False) -> str:
        """
        Export configuration to JSON.

        Args:
            pretty: Pretty print

        Returns:
            JSON string
        """
        if pretty:
            return json.dumps(self.config, indent=2)
        return json.dumps(self.config)


class FeatureFlags:
    """Manages feature flags."""

    def __init__(self):
        """Initialize feature flags manager."""
        self.flags: Dict[str, bool] = {}

    def enable(self, flag: str) -> None:
        """Enable a feature flag."""
        self.flags[flag] = True

    def disable(self, flag: str) -> None:
        """Disable a feature flag."""
        self.flags[flag] = False

    def is_enabled(self, flag: str, default: bool = False) -> bool:
        """
        Check if feature flag is enabled.

        Args:
            flag: Flag name
            default: Default value if flag not set

        Returns:
            True if enabled
        """
        return self.flags.get(flag, default)

    def set_flags(self, flags: Dict[str, bool]) -> None:
        """
        Set multiple flags at once.

        Args:
            flags: Dictionary of flag names to values
        """
        self.flags.update(flags)

    def get_all_flags(self) -> Dict[str, bool]:
        """Get all feature flags."""
        return self.flags.copy()

    def clear(self) -> None:
        """Clear all feature flags."""
        self.flags.clear()
