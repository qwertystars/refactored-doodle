"""
Encryption Skills

Provides basic encryption and hashing utilities.
"""

import hashlib
import hmac
import base64
from typing import Tuple


class Encryption:
    """Handles encryption and hashing operations."""

    @staticmethod
    def hash_password(password: str, salt: str = None) -> Tuple[str, str]:
        """
        Hash password with salt using SHA-256.

        Args:
            password: Password to hash
            salt: Salt value (generated if None)

        Returns:
            Tuple of (hashed_password, salt)
        """
        if salt is None:
            import secrets
            salt = secrets.token_hex(16)

        salted = (password + salt).encode('utf-8')
        hashed = hashlib.sha256(salted).hexdigest()

        return hashed, salt

    @staticmethod
    def verify_password(password: str, hashed: str, salt: str) -> bool:
        """
        Verify password against hash.

        Args:
            password: Password to verify
            hashed: Stored password hash
            salt: Salt used for hashing

        Returns:
            True if password matches
        """
        new_hash, _ = Encryption.hash_password(password, salt)
        return hmac.compare_digest(new_hash, hashed)

    @staticmethod
    def hash_data(data: str, algorithm: str = 'sha256') -> str:
        """
        Hash data using specified algorithm.

        Args:
            data: Data to hash
            algorithm: Hash algorithm ('md5', 'sha1', 'sha256', 'sha512')

        Returns:
            Hexadecimal hash
        """
        hash_func = getattr(hashlib, algorithm)()
        hash_func.update(data.encode('utf-8'))
        return hash_func.hexdigest()

    @staticmethod
    def hmac_sign(data: str, secret: str, algorithm: str = 'sha256') -> str:
        """
        Create HMAC signature.

        Args:
            data: Data to sign
            secret: Secret key
            algorithm: Hash algorithm

        Returns:
            HMAC signature
        """
        mac = hmac.new(
            secret.encode('utf-8'),
            data.encode('utf-8'),
            getattr(hashlib, algorithm)
        )
        return mac.hexdigest()

    @staticmethod
    def hmac_verify(data: str, signature: str, secret: str, algorithm: str = 'sha256') -> bool:
        """
        Verify HMAC signature.

        Args:
            data: Original data
            signature: Signature to verify
            secret: Secret key
            algorithm: Hash algorithm

        Returns:
            True if signature is valid
        """
        expected = Encryption.hmac_sign(data, secret, algorithm)
        return hmac.compare_digest(expected, signature)

    @staticmethod
    def base64_encode(data: str) -> str:
        """
        Base64 encode string.

        Args:
            data: String to encode

        Returns:
            Base64 encoded string
        """
        return base64.b64encode(data.encode('utf-8')).decode('utf-8')

    @staticmethod
    def base64_decode(data: str) -> str:
        """
        Base64 decode string.

        Args:
            data: Base64 encoded string

        Returns:
            Decoded string
        """
        return base64.b64decode(data.encode('utf-8')).decode('utf-8')

    @staticmethod
    def simple_caesar_cipher(text: str, shift: int) -> str:
        """
        Simple Caesar cipher encryption.

        Args:
            text: Text to encrypt
            shift: Shift amount

        Returns:
            Encrypted text
        """
        result = []
        for char in text:
            if char.isalpha():
                base = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - base + shift) % 26 + base
                result.append(chr(shifted))
            else:
                result.append(char)
        return ''.join(result)

    @staticmethod
    def generate_token(length: int = 32) -> str:
        """
        Generate secure random token.

        Args:
            length: Token length in bytes

        Returns:
            Hexadecimal token
        """
        import secrets
        return secrets.token_hex(length)

    @staticmethod
    def constant_time_compare(a: str, b: str) -> bool:
        """
        Constant-time string comparison to prevent timing attacks.

        Args:
            a: First string
            b: Second string

        Returns:
            True if strings are equal
        """
        return hmac.compare_digest(a, b)
