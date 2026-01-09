"""
Input Validation Skills

Provides input validation and sanitization utilities.
"""

import re
from typing import Any, Dict, List, Optional
from html import escape
import unicodedata


class InputValidator:
    """Validates and sanitizes user input."""

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate email address format.

        Args:
            email: Email address to validate

        Returns:
            True if valid email format
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_url(url: str, require_https: bool = False) -> bool:
        """
        Validate URL format.

        Args:
            url: URL to validate
            require_https: Require HTTPS scheme

        Returns:
            True if valid URL
        """
        if require_https:
            pattern = r'^https://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$'
        else:
            pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$'

        return bool(re.match(pattern, url))

    @staticmethod
    def validate_password_strength(password: str) -> Dict[str, Any]:
        """
        Validate password strength.

        Args:
            password: Password to validate

        Returns:
            Dictionary with validation results
        """
        checks = {
            'length': len(password) >= 8,
            'uppercase': bool(re.search(r'[A-Z]', password)),
            'lowercase': bool(re.search(r'[a-z]', password)),
            'digit': bool(re.search(r'\d', password)),
            'special': bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
        }

        score = sum(checks.values())
        strength = 'weak' if score < 3 else 'medium' if score < 5 else 'strong'

        return {
            'valid': score >= 3,
            'strength': strength,
            'score': score,
            'checks': checks
        }

    @staticmethod
    def sanitize_html(text: str) -> str:
        """
        Sanitize HTML to prevent XSS attacks.

        Args:
            text: Text to sanitize

        Returns:
            Sanitized text
        """
        return escape(text)

    @staticmethod
    def sanitize_sql(text: str) -> str:
        """
        Basic SQL injection prevention (better to use parameterized queries).

        Args:
            text: Text to sanitize

        Returns:
            Sanitized text
        """
        # Remove dangerous SQL keywords and characters
        dangerous = ["'", '"', ';', '--', '/*', '*/', 'xp_', 'sp_', 'DROP', 'DELETE', 'UNION', 'INSERT']
        result = text
        for danger in dangerous:
            result = result.replace(danger, '')
        return result

    @staticmethod
    def validate_phone(phone: str, country: str = 'US') -> bool:
        """
        Validate phone number format.

        Args:
            phone: Phone number to validate
            country: Country code for format

        Returns:
            True if valid phone format
        """
        if country == 'US':
            pattern = r'^\+?1?\d{10}$'
        else:
            pattern = r'^\+?[\d\s-]{10,}$'

        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        return bool(re.match(pattern, cleaned))

    @staticmethod
    def validate_credit_card(card_number: str) -> Dict[str, Any]:
        """
        Validate credit card number using Luhn algorithm.

        Args:
            card_number: Credit card number

        Returns:
            Validation results
        """
        # Remove spaces and dashes
        cleaned = re.sub(r'[\s\-]', '', card_number)

        if not cleaned.isdigit() or len(cleaned) < 13 or len(cleaned) > 19:
            return {'valid': False, 'card_type': None}

        # Luhn algorithm
        def luhn_check(num):
            digits = [int(d) for d in num]
            checksum = 0
            for i, digit in enumerate(reversed(digits)):
                if i % 2 == 1:
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                checksum += digit
            return checksum % 10 == 0

        # Determine card type
        card_type = None
        if cleaned.startswith('4'):
            card_type = 'Visa'
        elif cleaned.startswith(('51', '52', '53', '54', '55')):
            card_type = 'MasterCard'
        elif cleaned.startswith(('34', '37')):
            card_type = 'American Express'
        elif cleaned.startswith('6011'):
            card_type = 'Discover'

        return {
            'valid': luhn_check(cleaned),
            'card_type': card_type
        }

    @staticmethod
    def validate_ip_address(ip: str, version: int = 4) -> bool:
        """
        Validate IP address.

        Args:
            ip: IP address to validate
            version: IP version (4 or 6)

        Returns:
            True if valid IP address
        """
        if version == 4:
            pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
            if not re.match(pattern, ip):
                return False
            octets = [int(x) for x in ip.split('.')]
            return all(0 <= octet <= 255 for octet in octets)
        elif version == 6:
            pattern = r'^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'
            return bool(re.match(pattern, ip))
        return False

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitize filename to prevent directory traversal.

        Args:
            filename: Filename to sanitize

        Returns:
            Safe filename
        """
        # Remove path separators
        filename = filename.replace('/', '').replace('\\', '')

        # Remove null bytes
        filename = filename.replace('\x00', '')

        # Normalize unicode
        filename = unicodedata.normalize('NFKD', filename)

        # Remove control characters
        filename = ''.join(c for c in filename if not unicodedata.category(c).startswith('C'))

        # Limit length
        return filename[:255]

    @staticmethod
    def validate_json_structure(data: Any, schema: Dict) -> Dict[str, Any]:
        """
        Simple JSON schema validation.

        Args:
            data: Data to validate
            schema: Expected schema

        Returns:
            Validation results
        """
        errors = []

        def check_type(value, expected_type):
            type_map = {
                'string': str,
                'number': (int, float),
                'boolean': bool,
                'array': list,
                'object': dict
            }
            return isinstance(value, type_map.get(expected_type, type(None)))

        if 'type' in schema:
            if not check_type(data, schema['type']):
                errors.append(f"Expected type {schema['type']}, got {type(data).__name__}")

        if 'required' in schema and isinstance(data, dict):
            for field in schema['required']:
                if field not in data:
                    errors.append(f"Required field '{field}' missing")

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
