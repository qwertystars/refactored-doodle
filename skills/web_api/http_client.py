"""
HTTP Client Skills

Provides HTTP client operations and utilities for API interactions.
"""

from typing import Dict, Any, Optional, List
from urllib.parse import urlencode, urlparse, parse_qs
import json


class HTTPClient:
    """Handles HTTP client operations."""

    @staticmethod
    def build_url(base: str, path: str = "", params: Optional[Dict[str, Any]] = None) -> str:
        """
        Build a complete URL with path and query parameters.

        Args:
            base: Base URL
            path: Path to append
            params: Query parameters

        Returns:
            Complete URL
        """
        url = base.rstrip('/') + '/' + path.lstrip('/')

        if params:
            query_string = urlencode(params)
            url += '?' + query_string

        return url

    @staticmethod
    def parse_url(url: str) -> Dict[str, Any]:
        """
        Parse URL into components.

        Args:
            url: URL to parse

        Returns:
            Dictionary with scheme, netloc, path, params, query, fragment
        """
        parsed = urlparse(url)
        return {
            "scheme": parsed.scheme,
            "netloc": parsed.netloc,
            "host": parsed.hostname,
            "port": parsed.port,
            "path": parsed.path,
            "params": parsed.params,
            "query": dict(parse_qs(parsed.query)),
            "fragment": parsed.fragment
        }

    @staticmethod
    def build_headers(
        auth_token: Optional[str] = None,
        content_type: str = "application/json",
        custom_headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, str]:
        """
        Build HTTP headers.

        Args:
            auth_token: Authentication token
            content_type: Content-Type header value
            custom_headers: Additional custom headers

        Returns:
            Dictionary of headers
        """
        headers = {
            "Content-Type": content_type,
            "Accept": content_type
        }

        if auth_token:
            headers["Authorization"] = f"Bearer {auth_token}"

        if custom_headers:
            headers.update(custom_headers)

        return headers

    @staticmethod
    def format_request_body(data: Any, format: str = "json") -> str:
        """
        Format request body.

        Args:
            data: Data to format
            format: Format type ('json', 'form', 'text')

        Returns:
            Formatted request body
        """
        if format == "json":
            return json.dumps(data, indent=2)
        elif format == "form":
            if isinstance(data, dict):
                return urlencode(data)
            raise ValueError("Form data must be a dictionary")
        elif format == "text":
            return str(data)
        else:
            raise ValueError(f"Unknown format: {format}")

    @staticmethod
    def parse_response(response_text: str, content_type: str = "application/json") -> Any:
        """
        Parse HTTP response based on content type.

        Args:
            response_text: Response body text
            content_type: Content type of response

        Returns:
            Parsed response data
        """
        if "json" in content_type:
            return json.loads(response_text)
        elif "form" in content_type:
            return dict(parse_qs(response_text))
        else:
            return response_text

    @staticmethod
    def is_success_status(status_code: int) -> bool:
        """Check if HTTP status code indicates success."""
        return 200 <= status_code < 300

    @staticmethod
    def get_error_message(status_code: int) -> str:
        """
        Get human-readable error message for status code.

        Args:
            status_code: HTTP status code

        Returns:
            Error message
        """
        messages = {
            400: "Bad Request",
            401: "Unauthorized",
            403: "Forbidden",
            404: "Not Found",
            405: "Method Not Allowed",
            408: "Request Timeout",
            429: "Too Many Requests",
            500: "Internal Server Error",
            502: "Bad Gateway",
            503: "Service Unavailable",
            504: "Gateway Timeout"
        }
        return messages.get(status_code, f"HTTP Error {status_code}")
