"""
String Utilities

Provides various string manipulation utilities.
"""

import re
from typing import List, Optional


class StringUtils:
    """String manipulation utilities."""

    @staticmethod
    def camel_to_snake(text: str) -> str:
        """Convert camelCase to snake_case."""
        return re.sub(r'(?<!^)(?=[A-Z])', '_', text).lower()

    @staticmethod
    def snake_to_camel(text: str, capitalize_first: bool = False) -> str:
        """Convert snake_case to camelCase."""
        components = text.split('_')
        if capitalize_first:
            return ''.join(x.title() for x in components)
        return components[0] + ''.join(x.title() for x in components[1:])

    @staticmethod
    def kebab_to_snake(text: str) -> str:
        """Convert kebab-case to snake_case."""
        return text.replace('-', '_')

    @staticmethod
    def snake_to_kebab(text: str) -> str:
        """Convert snake_case to kebab-case."""
        return text.replace('_', '-')

    @staticmethod
    def truncate(
        text: str,
        max_length: int,
        suffix: str = '...'
    ) -> str:
        """
        Truncate string to maximum length.

        Args:
            text: Input text
            max_length: Maximum length
            suffix: Suffix for truncated text

        Returns:
            Truncated string
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    @staticmethod
    def wrap_text(text: str, width: int = 80) -> List[str]:
        """
        Wrap text to specified width.

        Args:
            text: Input text
            width: Line width

        Returns:
            List of wrapped lines
        """
        words = text.split()
        lines = []
        current_line = []
        current_length = 0

        for word in words:
            if current_length + len(word) + len(current_line) > width:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
            else:
                current_line.append(word)
                current_length += len(word)

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    @staticmethod
    def remove_accents(text: str) -> str:
        """
        Remove accents from text (simplified).

        Args:
            text: Input text

        Returns:
            Text without accents
        """
        replacements = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'à': 'a', 'è': 'e', 'ì': 'i', 'ò': 'o', 'ù': 'u',
            'â': 'a', 'ê': 'e', 'î': 'i', 'ô': 'o', 'û': 'u',
            'ä': 'a', 'ë': 'e', 'ï': 'i', 'ö': 'o', 'ü': 'u',
            'ã': 'a', 'õ': 'o', 'ñ': 'n', 'ç': 'c'
        }

        result = text
        for accented, plain in replacements.items():
            result = result.replace(accented, plain)
            result = result.replace(accented.upper(), plain.upper())

        return result

    @staticmethod
    def slug_ify(text: str, separator: str = '-') -> str:
        """
        Convert text to URL-friendly slug.

        Args:
            text: Input text
            separator: Word separator

        Returns:
            Slug string
        """
        text = StringUtils.remove_accents(text.lower())
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[\s_]+', separator, text)
        text = text.strip(separator)
        return text

    @staticmethod
    def count_words(text: str) -> int:
        """Count words in text."""
        return len(re.findall(r'\b\w+\b', text))

    @staticmethod
    def reverse_words(text: str) -> str:
        """Reverse word order in text."""
        return ' '.join(text.split()[::-1])

    @staticmethod
    def is_palindrome(text: str, ignore_case: bool = True) -> bool:
        """
        Check if text is a palindrome.

        Args:
            text: Input text
            ignore_case: Ignore case differences

        Returns:
            True if palindrome
        """
        cleaned = re.sub(r'[^\w]', '', text)
        if ignore_case:
            cleaned = cleaned.lower()
        return cleaned == cleaned[::-1]

    @staticmethod
    def levenshtein_distance(s1: str, s2: str) -> int:
        """
        Calculate Levenshtein distance between two strings.

        Args:
            s1: First string
            s2: Second string

        Returns:
            Edit distance
        """
        if len(s1) < len(s2):
            return StringUtils.levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """Extract all numbers from text."""
        return [float(n) for n in re.findall(r'-?\d+\.?\d*', text)]

    @staticmethod
    def mask_sensitive(
        text: str,
        visible_chars: int = 4,
        mask_char: str = '*'
    ) -> str:
        """
        Mask sensitive information.

        Args:
            text: Input text
            visible_chars: Number of visible characters at end
            mask_char: Character to use for masking

        Returns:
            Masked string
        """
        if len(text) <= visible_chars:
            return mask_char * len(text)
        return mask_char * (len(text) - visible_chars) + text[-visible_chars:]
