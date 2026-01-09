"""
Media Processing - Image Utilities

Provides image processing utilities (metadata-focused, no PIL dependency).
"""

from typing import Dict, Tuple, Optional
import base64


class ImageUtils:
    """Utilities for image processing."""

    @staticmethod
    def calculate_aspect_ratio(width: int, height: int) -> float:
        """
        Calculate aspect ratio.

        Args:
            width: Image width
            height: Image height

        Returns:
            Aspect ratio
        """
        return width / height if height > 0 else 0

    @staticmethod
    def calculate_resize_dimensions(
        original_width: int,
        original_height: int,
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
        maintain_aspect: bool = True
    ) -> Tuple[int, int]:
        """
        Calculate resize dimensions.

        Args:
            original_width: Original width
            original_height: Original height
            max_width: Maximum width
            max_height: Maximum height
            maintain_aspect: Maintain aspect ratio

        Returns:
            Tuple of (new_width, new_height)
        """
        if not maintain_aspect:
            return (max_width or original_width, max_height or original_height)

        aspect = original_width / original_height

        if max_width and max_height:
            if original_width / max_width > original_height / max_height:
                new_width = max_width
                new_height = int(max_width / aspect)
            else:
                new_height = max_height
                new_width = int(max_height * aspect)
        elif max_width:
            new_width = max_width
            new_height = int(max_width / aspect)
        elif max_height:
            new_height = max_height
            new_width = int(max_height * aspect)
        else:
            new_width, new_height = original_width, original_height

        return (new_width, new_height)

    @staticmethod
    def image_to_base64_dataurl(
        image_bytes: bytes,
        mime_type: str = 'image/png'
    ) -> str:
        """
        Convert image bytes to base64 data URL.

        Args:
            image_bytes: Image data
            mime_type: MIME type

        Returns:
            Data URL string
        """
        b64 = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:{mime_type};base64,{b64}"

    @staticmethod
    def base64_dataurl_to_bytes(dataurl: str) -> Tuple[bytes, str]:
        """
        Convert base64 data URL to bytes.

        Args:
            dataurl: Data URL string

        Returns:
            Tuple of (image_bytes, mime_type)
        """
        if not dataurl.startswith('data:'):
            raise ValueError("Invalid data URL")

        header, data = dataurl.split(',', 1)
        mime_type = header.split(';')[0].split(':')[1]
        image_bytes = base64.b64decode(data)

        return (image_bytes, mime_type)

    @staticmethod
    def calculate_thumbnail_size(
        width: int,
        height: int,
        thumbnail_size: int = 150
    ) -> Tuple[int, int]:
        """
        Calculate thumbnail dimensions.

        Args:
            width: Original width
            height: Original height
            thumbnail_size: Maximum thumbnail dimension

        Returns:
            Tuple of (thumb_width, thumb_height)
        """
        aspect = width / height

        if width > height:
            thumb_width = thumbnail_size
            thumb_height = int(thumbnail_size / aspect)
        else:
            thumb_height = thumbnail_size
            thumb_width = int(thumbnail_size * aspect)

        return (thumb_width, thumb_height)

    @staticmethod
    def detect_image_format_from_header(data: bytes) -> Optional[str]:
        """
        Detect image format from file header.

        Args:
            data: First few bytes of image file

        Returns:
            Image format ('png', 'jpeg', 'gif', 'webp', etc.)
        """
        if data.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'png'
        elif data.startswith(b'\xff\xd8\xff'):
            return 'jpeg'
        elif data.startswith(b'GIF87a') or data.startswith(b'GIF89a'):
            return 'gif'
        elif data.startswith(b'RIFF') and b'WEBP' in data[:12]:
            return 'webp'
        elif data.startswith(b'BM'):
            return 'bmp'
        return None

    @staticmethod
    def estimate_image_file_size(
        width: int,
        height: int,
        bits_per_pixel: int = 24,
        compression_ratio: float = 0.1
    ) -> int:
        """
        Estimate compressed image file size.

        Args:
            width: Image width
            height: Image height
            bits_per_pixel: Bits per pixel
            compression_ratio: Estimated compression ratio

        Returns:
            Estimated file size in bytes
        """
        uncompressed = width * height * bits_per_pixel / 8
        compressed = uncompressed * compression_ratio
        return int(compressed)


class VideoUtils:
    """Utilities for video processing."""

    @staticmethod
    def calculate_video_duration(
        total_frames: int,
        fps: float
    ) -> float:
        """
        Calculate video duration.

        Args:
            total_frames: Total number of frames
            fps: Frames per second

        Returns:
            Duration in seconds
        """
        return total_frames / fps if fps > 0 else 0

    @staticmethod
    def calculate_total_frames(duration: float, fps: float) -> int:
        """
        Calculate total frames.

        Args:
            duration: Duration in seconds
            fps: Frames per second

        Returns:
            Total number of frames
        """
        return int(duration * fps)

    @staticmethod
    def calculate_bitrate(
        file_size_bytes: int,
        duration_seconds: float
    ) -> float:
        """
        Calculate bitrate.

        Args:
            file_size_bytes: File size in bytes
            duration_seconds: Duration in seconds

        Returns:
            Bitrate in kbps
        """
        if duration_seconds == 0:
            return 0
        bits = file_size_bytes * 8
        bitrate_bps = bits / duration_seconds
        return bitrate_bps / 1000

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """
        Format seconds as timestamp (HH:MM:SS).

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    @staticmethod
    def parse_timestamp(timestamp: str) -> float:
        """
        Parse timestamp to seconds.

        Args:
            timestamp: Timestamp string (HH:MM:SS or MM:SS)

        Returns:
            Seconds
        """
        parts = timestamp.split(':')

        if len(parts) == 3:
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 2:
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        else:
            return float(parts[0])
