"""Date parsing and utility functions for the due dates and reminders feature.

Provides functionality for parsing natural language dates, timezone conversion,
and relative time calculations for due date indicators.
"""

from datetime import datetime, timedelta
from typing import Optional
import pytz
from dateutil import parser as dateutil_parser


def parse_date(date_input: str) -> Optional[datetime]:
    """Parse a date string (natural language or formatted) into a datetime object.

    Args:
        date_input: Date string in various formats (natural language, ISO, etc.)

    Returns:
        Parsed datetime object or None if parsing fails
    """
    if not date_input or not date_input.strip():
        return None

    try:
        # Try to parse with dateutil which handles natural language dates
        parsed_date = dateutil_parser.parse(date_input.strip())
        return parsed_date
    except (ValueError, TypeError):
        # If dateutil fails, try common formats manually
        common_formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S",
            "%m/%d/%Y %H:%M",
            "%d/%m/%Y %H:%M",
            "%Y-%m-%d %H:%M",
        ]

        for fmt in common_formats:
            try:
                return datetime.strptime(date_input.strip(), fmt)
            except ValueError:
                continue

        # If all parsing fails, return None
        return None


def convert_to_utc(local_datetime: datetime, local_tz: Optional[str] = None) -> datetime:
    """Convert a local datetime to UTC.

    Args:
        local_datetime: The local datetime to convert
        local_tz: Optional timezone string (e.g., 'US/Eastern'). If None, uses system local timezone.

    Returns:
        Datetime object in UTC timezone
    """
    if local_tz:
        local_tz_obj = pytz.timezone(local_tz)
        local_dt = local_tz_obj.localize(local_datetime)
    else:
        # If no timezone provided, assume it's already in local timezone
        local_dt = local_datetime

    # Convert to UTC
    utc_dt = local_dt.astimezone(pytz.UTC)
    return utc_dt


def convert_from_utc(utc_datetime: datetime, target_tz: Optional[str] = None) -> datetime:
    """Convert a UTC datetime to a target timezone.

    Args:
        utc_datetime: The UTC datetime to convert
        target_tz: Optional target timezone string (e.g., 'US/Eastern').
                   If None, uses system local timezone.

    Returns:
        Datetime object in target timezone
    """
    utc_dt = utc_datetime.replace(tzinfo=pytz.UTC)

    if target_tz:
        target_tz_obj = pytz.timezone(target_tz)
        target_dt = utc_dt.astimezone(target_tz_obj)
    else:
        # If no timezone provided, convert to local timezone
        target_dt = utc_dt.astimezone()

    return target_dt


def format_due_date(due_date: datetime) -> str:
    """Format a due date for display in the UI.

    Args:
        due_date: The due date to format

    Returns:
        Formatted string representation of the due date
    """
    return due_date.strftime("%b %d, %I:%M %p")  # e.g., "Jan 15, 2:00 PM"


def get_relative_time(due_date: datetime) -> str:
    """Get a relative time string for a due date (e.g., 'in 2 hours', '2 days ago').

    Args:
        due_date: The due date to calculate relative time for

    Returns:
        Relative time string
    """
    now = datetime.now(due_date.tzinfo) if due_date.tzinfo else datetime.now()
    time_diff = due_date - now

    # If due date is in the past
    if time_diff.total_seconds() < 0:
        time_diff = abs(time_diff)
        if time_diff.days > 0:
            if time_diff.days == 1:
                return f"overdue by 1 day"
            else:
                return f"overdue by {time_diff.days} days"
        else:
            # Less than a day overdue
            hours = int(time_diff.seconds // 3600)
            if hours > 0:
                return f"overdue by {hours} hour{'s' if hours != 1 else ''}"
            else:
                minutes = int(time_diff.seconds // 60)
                return f"overdue by {minutes} minute{'s' if minutes != 1 else ''}"
    else:
        # Due date is in the future
        if time_diff.days > 0:
            if time_diff.days == 1:
                return f"due in 1 day"
            else:
                return f"due in {time_diff.days} days"
        else:
            # Less than a day until due
            hours = int(time_diff.seconds // 3600)
            if hours > 0:
                return f"due in {hours} hour{'s' if hours != 1 else ''}"
            else:
                minutes = int(time_diff.seconds // 60)
                return f"due in {minutes} minute{'s' if minutes != 1 else ''}"


def is_overdue(due_date: datetime, current_time: Optional[datetime] = None) -> bool:
    """Check if a task is overdue.

    Args:
        due_date: The due date to check
        current_time: Optional current time for testing. If None, uses current time.

    Returns:
        True if the task is overdue, False otherwise
    """
    if current_time is None:
        current_time = datetime.now(due_date.tzinfo) if due_date.tzinfo else datetime.now()

    return due_date < current_time


def is_upcoming(due_date: datetime, hours: int = 24, current_time: Optional[datetime] = None) -> bool:
    """Check if a task is upcoming (due within the specified time window).

    Args:
        due_date: The due date to check
        hours: Number of hours to consider as 'upcoming' (default: 24)
        current_time: Optional current time for testing. If None, uses current time.

    Returns:
        True if the task is upcoming, False otherwise
    """
    if current_time is None:
        current_time = datetime.now(due_date.tzinfo) if due_date.tzinfo else datetime.now()

    time_diff = due_date - current_time
    return timedelta(0) <= time_diff <= timedelta(hours=hours)


def calculate_next_reminder_time(due_date: datetime, minutes_before: int) -> datetime:
    """Calculate the time when a reminder should be sent.

    Args:
        due_date: The task's due date
        minutes_before: Number of minutes before due date to send reminder

    Returns:
        The datetime when the reminder should be sent
    """
    return due_date - timedelta(minutes=minutes_before)


def get_overdue_status_function() -> callable:
    """Return the function for determining overdue status.

    Returns:
        Function that checks if a task is overdue
    """
    return is_overdue


def get_upcoming_status_function() -> callable:
    """Return the function for determining upcoming status.

    Returns:
        Function that checks if a task is upcoming
    """
    return is_upcoming


def parse_date(date_input: str) -> datetime | None:
    """Parse a date string (natural language or formatted) into a datetime object.

    Args:
        date_input: Date string in various formats (natural language, ISO, etc.)

    Returns:
        Parsed datetime object or None if parsing fails
    """
    if not date_input or not date_input.strip():
        return None

    try:
        # Try to parse with dateutil which handles natural language dates
        parsed_date = dateutil_parser.parse(date_input.strip())
        return parsed_date
    except (ValueError, TypeError):
        # If dateutil fails, try common formats manually
        common_formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S",
            "%m/%d/%Y %H:%M",
            "%d/%m/%Y %H:%M",
            "%Y-%m-%d %H:%M",
        ]

        for fmt in common_formats:
            try:
                return datetime.strptime(date_input.strip(), fmt)
            except ValueError:
                continue

        # If all parsing fails, return None
        return None


def get_relative_time_calculation_utilities() -> dict:
    """Return relative time calculation utilities as a dictionary.

    Returns:
        Dictionary containing relative time calculation functions
    """
    return {
        "format_due_date": format_due_date,
        "get_relative_time": get_relative_time,
        "is_overdue": is_overdue,
        "is_upcoming": is_upcoming,
        "calculate_next_reminder_time": calculate_next_reminder_time,
        "parse_date": parse_date
    }


# Remove duplicate function definition
# The parse_date function is already defined at lines 13-48