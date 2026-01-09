"""
Archive Handler Skills

Provides archive creation and extraction utilities.
"""

from typing import List, Optional, Dict
from pathlib import Path
import tarfile
import zipfile
import gzip
import shutil


class ArchiveHandler:
    """Handles archive operations (zip, tar, gzip)."""

    @staticmethod
    def create_zip(
        source_paths: List[str],
        output_path: str,
        compression_level: int = 6
    ) -> Dict[str, any]:
        """
        Create ZIP archive.

        Args:
            source_paths: List of files/directories to archive
            output_path: Output ZIP file path
            compression_level: Compression level (0-9)

        Returns:
            Dictionary with archive information
        """
        with zipfile.ZipFile(
            output_path,
            'w',
            zipfile.ZIP_DEFLATED,
            compresslevel=compression_level
        ) as zipf:
            file_count = 0

            for source in source_paths:
                path = Path(source)

                if path.is_file():
                    zipf.write(path, path.name)
                    file_count += 1
                elif path.is_dir():
                    for file_path in path.rglob('*'):
                        if file_path.is_file():
                            arcname = file_path.relative_to(path.parent)
                            zipf.write(file_path, arcname)
                            file_count += 1

        output = Path(output_path)
        return {
            'archive_path': str(output.absolute()),
            'archive_size': output.stat().st_size,
            'file_count': file_count
        }

    @staticmethod
    def extract_zip(
        archive_path: str,
        output_dir: str,
        members: Optional[List[str]] = None
    ) -> List[str]:
        """
        Extract ZIP archive.

        Args:
            archive_path: Path to ZIP file
            output_dir: Directory to extract to
            members: Specific members to extract (None = all)

        Returns:
            List of extracted file paths
        """
        extracted = []

        with zipfile.ZipFile(archive_path, 'r') as zipf:
            if members:
                for member in members:
                    zipf.extract(member, output_dir)
                    extracted.append(str(Path(output_dir) / member))
            else:
                zipf.extractall(output_dir)
                extracted = [str(Path(output_dir) / name) for name in zipf.namelist()]

        return extracted

    @staticmethod
    def list_zip_contents(archive_path: str) -> List[Dict[str, any]]:
        """
        List contents of ZIP archive.

        Args:
            archive_path: Path to ZIP file

        Returns:
            List of file information dictionaries
        """
        contents = []

        with zipfile.ZipFile(archive_path, 'r') as zipf:
            for info in zipf.filelist:
                contents.append({
                    'filename': info.filename,
                    'size': info.file_size,
                    'compressed_size': info.compress_size,
                    'compression_ratio': 1 - (info.compress_size / info.file_size) if info.file_size > 0 else 0,
                    'is_dir': info.is_dir()
                })

        return contents

    @staticmethod
    def create_tar(
        source_paths: List[str],
        output_path: str,
        compression: Optional[str] = 'gz'
    ) -> Dict[str, any]:
        """
        Create TAR archive with optional compression.

        Args:
            source_paths: List of files/directories to archive
            output_path: Output TAR file path
            compression: Compression type ('gz', 'bz2', 'xz', None)

        Returns:
            Dictionary with archive information
        """
        mode = 'w'
        if compression:
            mode += f':{compression}'

        file_count = 0

        with tarfile.open(output_path, mode) as tar:
            for source in source_paths:
                path = Path(source)
                tar.add(path, arcname=path.name)

                if path.is_file():
                    file_count += 1
                else:
                    file_count += sum(1 for _ in path.rglob('*') if _.is_file())

        output = Path(output_path)
        return {
            'archive_path': str(output.absolute()),
            'archive_size': output.stat().st_size,
            'file_count': file_count
        }

    @staticmethod
    def extract_tar(
        archive_path: str,
        output_dir: str,
        members: Optional[List[str]] = None
    ) -> List[str]:
        """
        Extract TAR archive.

        Args:
            archive_path: Path to TAR file
            output_dir: Directory to extract to
            members: Specific members to extract (None = all)

        Returns:
            List of extracted file paths
        """
        extracted = []

        with tarfile.open(archive_path, 'r:*') as tar:
            if members:
                for member in members:
                    tar.extract(member, output_dir)
                    extracted.append(str(Path(output_dir) / member))
            else:
                tar.extractall(output_dir)
                extracted = [str(Path(output_dir) / m.name) for m in tar.getmembers()]

        return extracted

    @staticmethod
    def compress_file_gzip(input_path: str, output_path: Optional[str] = None) -> str:
        """
        Compress file using gzip.

        Args:
            input_path: File to compress
            output_path: Output path (default: input_path + .gz)

        Returns:
            Path to compressed file
        """
        if output_path is None:
            output_path = input_path + '.gz'

        with open(input_path, 'rb') as f_in:
            with gzip.open(output_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)

        return output_path

    @staticmethod
    def decompress_file_gzip(input_path: str, output_path: Optional[str] = None) -> str:
        """
        Decompress gzip file.

        Args:
            input_path: Gzip file to decompress
            output_path: Output path (default: remove .gz extension)

        Returns:
            Path to decompressed file
        """
        if output_path is None:
            if input_path.endswith('.gz'):
                output_path = input_path[:-3]
            else:
                output_path = input_path + '.decompressed'

        with gzip.open(input_path, 'rb') as f_in:
            with open(output_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)

        return output_path

    @staticmethod
    def get_compression_ratio(original_path: str, compressed_path: str) -> Dict[str, any]:
        """
        Calculate compression ratio.

        Args:
            original_path: Original file path
            compressed_path: Compressed file path

        Returns:
            Compression statistics
        """
        original_size = Path(original_path).stat().st_size
        compressed_size = Path(compressed_path).stat().st_size

        ratio = 1 - (compressed_size / original_size) if original_size > 0 else 0
        space_saved = original_size - compressed_size

        return {
            'original_size': original_size,
            'compressed_size': compressed_size,
            'compression_ratio': ratio,
            'space_saved_bytes': space_saved,
            'space_saved_percent': ratio * 100
        }
