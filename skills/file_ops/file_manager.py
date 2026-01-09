"""
File Manager Skills

Provides advanced file operations and management utilities.
"""

from typing import List, Optional, Dict, Any, Callable
from pathlib import Path
import os
import shutil
import hashlib
from datetime import datetime


class FileManager:
    """Handles advanced file operations."""

    @staticmethod
    def find_files(
        directory: str,
        pattern: str = "*",
        recursive: bool = True,
        include_hidden: bool = False
    ) -> List[str]:
        """
        Find files matching pattern in directory.

        Args:
            directory: Directory to search
            pattern: File pattern to match
            recursive: Search recursively
            include_hidden: Include hidden files

        Returns:
            List of matching file paths
        """
        path = Path(directory)
        glob_pattern = f"**/{pattern}" if recursive else pattern

        files = []
        for file_path in path.glob(glob_pattern):
            if file_path.is_file():
                if include_hidden or not file_path.name.startswith('.'):
                    files.append(str(file_path))

        return sorted(files)

    @staticmethod
    def get_file_info(file_path: str) -> Dict[str, Any]:
        """
        Get detailed file information.

        Args:
            file_path: Path to file

        Returns:
            Dictionary with file metadata
        """
        path = Path(file_path)
        stat = path.stat()

        return {
            'name': path.name,
            'path': str(path.absolute()),
            'size': stat.st_size,
            'size_mb': stat.st_size / (1024 * 1024),
            'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'accessed': datetime.fromtimestamp(stat.st_atime).isoformat(),
            'is_file': path.is_file(),
            'is_dir': path.is_dir(),
            'extension': path.suffix,
            'parent': str(path.parent)
        }

    @staticmethod
    def calculate_checksum(file_path: str, algorithm: str = 'sha256') -> str:
        """
        Calculate file checksum.

        Args:
            file_path: Path to file
            algorithm: Hash algorithm ('md5', 'sha1', 'sha256')

        Returns:
            Hexadecimal checksum string
        """
        hash_func = getattr(hashlib, algorithm)()

        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_func.update(chunk)

        return hash_func.hexdigest()

    @staticmethod
    def compare_files(file1: str, file2: str) -> Dict[str, Any]:
        """
        Compare two files.

        Args:
            file1: First file path
            file2: Second file path

        Returns:
            Comparison results
        """
        info1 = FileManager.get_file_info(file1)
        info2 = FileManager.get_file_info(file2)

        same_size = info1['size'] == info2['size']
        same_checksum = False

        if same_size:
            checksum1 = FileManager.calculate_checksum(file1)
            checksum2 = FileManager.calculate_checksum(file2)
            same_checksum = checksum1 == checksum2

        return {
            'identical': same_checksum,
            'same_size': same_size,
            'size_diff': info1['size'] - info2['size'],
            'file1_size': info1['size'],
            'file2_size': info2['size']
        }

    @staticmethod
    def batch_rename(
        directory: str,
        pattern: str,
        replacement: str,
        dry_run: bool = True
    ) -> List[Dict[str, str]]:
        """
        Batch rename files in directory.

        Args:
            directory: Directory containing files
            pattern: Pattern to match in filename
            replacement: Replacement string
            dry_run: If True, don't actually rename files

        Returns:
            List of rename operations (old_name, new_name)
        """
        path = Path(directory)
        operations = []

        for file_path in path.iterdir():
            if file_path.is_file() and pattern in file_path.name:
                new_name = file_path.name.replace(pattern, replacement)
                new_path = file_path.parent / new_name

                operations.append({
                    'old': str(file_path),
                    'new': str(new_path),
                    'renamed': False
                })

                if not dry_run:
                    file_path.rename(new_path)
                    operations[-1]['renamed'] = True

        return operations

    @staticmethod
    def organize_by_extension(source_dir: str, target_dir: str, dry_run: bool = True) -> Dict[str, List[str]]:
        """
        Organize files into subdirectories by extension.

        Args:
            source_dir: Source directory
            target_dir: Target directory
            dry_run: If True, don't actually move files

        Returns:
            Dictionary mapping extensions to moved files
        """
        source = Path(source_dir)
        target = Path(target_dir)

        organized = {}

        for file_path in source.iterdir():
            if file_path.is_file():
                ext = file_path.suffix.lstrip('.') or 'no_extension'

                if ext not in organized:
                    organized[ext] = []

                ext_dir = target / ext
                new_path = ext_dir / file_path.name

                organized[ext].append(str(file_path))

                if not dry_run:
                    ext_dir.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(file_path), str(new_path))

        return organized

    @staticmethod
    def find_duplicates(directory: str, by: str = 'checksum') -> Dict[str, List[str]]:
        """
        Find duplicate files in directory.

        Args:
            directory: Directory to search
            by: Comparison method ('checksum', 'size', 'name')

        Returns:
            Dictionary mapping checksums/sizes to duplicate file lists
        """
        path = Path(directory)
        files_by_key = {}

        for file_path in path.rglob('*'):
            if file_path.is_file():
                if by == 'checksum':
                    key = FileManager.calculate_checksum(str(file_path))
                elif by == 'size':
                    key = str(file_path.stat().st_size)
                elif by == 'name':
                    key = file_path.name
                else:
                    raise ValueError(f"Unknown comparison method: {by}")

                if key not in files_by_key:
                    files_by_key[key] = []
                files_by_key[key].append(str(file_path))

        # Filter to only duplicates
        return {k: v for k, v in files_by_key.items() if len(v) > 1}

    @staticmethod
    def safe_delete(file_path: str, backup_dir: Optional[str] = None) -> bool:
        """
        Safely delete file with optional backup.

        Args:
            file_path: File to delete
            backup_dir: Directory to backup file before deletion

        Returns:
            True if deleted successfully
        """
        path = Path(file_path)

        if not path.exists():
            return False

        if backup_dir:
            backup_path = Path(backup_dir)
            backup_path.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(path), str(backup_path / path.name))

        path.unlink()
        return True

    @staticmethod
    def get_directory_size(directory: str) -> Dict[str, Any]:
        """
        Calculate total size of directory and its contents.

        Args:
            directory: Directory path

        Returns:
            Dictionary with size information
        """
        path = Path(directory)
        total_size = 0
        file_count = 0
        dir_count = 0

        for item in path.rglob('*'):
            if item.is_file():
                total_size += item.stat().st_size
                file_count += 1
            elif item.is_dir():
                dir_count += 1

        return {
            'total_bytes': total_size,
            'total_mb': total_size / (1024 * 1024),
            'total_gb': total_size / (1024 * 1024 * 1024),
            'file_count': file_count,
            'directory_count': dir_count
        }
