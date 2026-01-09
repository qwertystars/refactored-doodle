"""
Date and Time Utilities

Provides date/time manipulation and formatting utilities.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, List


class DateUtils:
    """Date and time utilities."""

    @staticmethod
    def parse_date(date_string: str, format: str = '%Y-%m-%d') -> Optional[datetime]:
        """
        Parse date string.

        Args:
            date_string: Date string
            format: Date format

        Returns:
            datetime object or None
        """
        try:
            return datetime.strptime(date_string, format)
        except ValueError:
            return None

    @staticmethod
    def format_date(date: datetime, format: str = '%Y-%m-%d') -> str:
        """Format datetime object."""
        return date.strftime(format)

    @staticmethod
    def add_days(date: datetime, days: int) -> datetime:
        """Add days to date."""
        return date + timedelta(days=days)

    @staticmethod
    def add_hours(date: datetime, hours: int) -> datetime:
        """Add hours to date."""
        return date + timedelta(hours=hours)

    @staticmethod
    def date_diff_days(date1: datetime, date2: datetime) -> int:
        """Calculate difference in days."""
        return (date2 - date1).days

    @staticmethod
    def date_diff_seconds(date1: datetime, date2: datetime) -> float:
        """Calculate difference in seconds."""
        return (date2 - date1).total_seconds()

    @staticmethod
    def is_weekend(date: datetime) -> bool:
        """Check if date is weekend (Saturday or Sunday)."""
        return date.weekday() >= 5

    @staticmethod
    def is_business_day(date: datetime) -> bool:
        """Check if date is a business day (Monday-Friday)."""
        return date.weekday() < 5

    @staticmethod
    def get_next_business_day(date: datetime) -> datetime:
        """Get next business day."""
        next_day = date + timedelta(days=1)
        while not DateUtils.is_business_day(next_day):
            next_day += timedelta(days=1)
        return next_day

    @staticmethod
    def get_month_start(date: datetime) -> datetime:
        """Get first day of month."""
        return date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    @staticmethod
    def get_month_end(date: datetime) -> datetime:
        """Get last day of month."""
        if date.month == 12:
            next_month = date.replace(year=date.year + 1, month=1, day=1)
        else:
            next_month = date.replace(month=date.month + 1, day=1)
        return next_month - timedelta(days=1)

    @staticmethod
    def get_quarter(date: datetime) -> int:
        """Get quarter number (1-4)."""
        return (date.month - 1) // 3 + 1

    @staticmethod
    def get_week_number(date: datetime) -> int:
        """Get ISO week number."""
        return date.isocalendar()[1]

    @staticmethod
    def relative_time_string(date: datetime, reference: Optional[datetime] = None) -> str:
        """
        Get relative time string (e.g., '2 hours ago').

        Args:
            date: Date to describe
            reference: Reference date (default: now)

        Returns:
            Relative time string
        """
        if reference is None:
            reference = datetime.now()

        diff = reference - date
        seconds = diff.total_seconds()

        if seconds < 60:
            return f"{int(seconds)} seconds ago"
        elif seconds < 3600:
            return f"{int(seconds / 60)} minutes ago"
        elif seconds < 86400:
            return f"{int(seconds / 3600)} hours ago"
        elif seconds < 604800:
            return f"{int(seconds / 86400)} days ago"
        elif seconds < 2592000:
            return f"{int(seconds / 604800)} weeks ago"
        elif seconds < 31536000:
            return f"{int(seconds / 2592000)} months ago"
        else:
            return f"{int(seconds / 31536000)} years ago"

    @staticmethod
    def age_from_birthdate(birthdate: datetime, reference: Optional[datetime] = None) -> int:
        """
        Calculate age from birthdate.

        Args:
            birthdate: Birth date
            reference: Reference date (default: today)

        Returns:
            Age in years
        """
        if reference is None:
            reference = datetime.now()

        age = reference.year - birthdate.year
        if reference.month < birthdate.month or \
           (reference.month == birthdate.month and reference.day < birthdate.day):
            age -= 1

        return age

    @staticmethod
    def is_leap_year(year: int) -> bool:
        """Check if year is a leap year."""
        return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

    @staticmethod
    def days_in_month(year: int, month: int) -> int:
        """Get number of days in month."""
        if month in [1, 3, 5, 7, 8, 10, 12]:
            return 31
        elif month in [4, 6, 9, 11]:
            return 30
        elif month == 2:
            return 29 if DateUtils.is_leap_year(year) else 28
        return 0

    @staticmethod
    def generate_date_range(
        start: datetime,
        end: datetime,
        step_days: int = 1
    ) -> List[datetime]:
        """
        Generate list of dates in range.

        Args:
            start: Start date
            end: End date
            step_days: Step size in days

        Returns:
            List of dates
        """
        dates = []
        current = start

        while current <= end:
            dates.append(current)
            current += timedelta(days=step_days)

        return dates
