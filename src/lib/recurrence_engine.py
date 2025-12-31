"""Recurrence calculation engine for computing next task occurrence dates.

This module provides date calculation functionality for recurring tasks,
supporting daily, weekly, monthly, and yearly recurrence patterns with
comprehensive edge case handling.
"""

import datetime
import calendar
from dateutil.relativedelta import relativedelta
from typing import Optional

from src.models.task import RecurrencePattern


def _calc_daily(current_date: datetime.date, interval: int) -> datetime.date:
    """Calculate next occurrence for daily recurrence.

    Args:
        current_date: The reference date to calculate from
        interval: Number of days between occurrences

    Returns:
        Next occurrence date (current_date + interval days)

    Examples:
        >>> _calc_daily(datetime.date(2025, 1, 1), 1)
        datetime.date(2025, 1, 2)
        >>> _calc_daily(datetime.date(2025, 1, 1), 3)
        datetime.date(2025, 1, 4)
    """
    return current_date + datetime.timedelta(days=interval)


def _calc_weekly(
    current_date: datetime.date, interval: int, weekdays: list[int]
) -> datetime.date:
    """Calculate next occurrence for weekly recurrence.

    Args:
        current_date: The reference date to calculate from
        interval: Number of weeks between occurrences
        weekdays: List of target weekdays (0=Monday through 6=Sunday)

    Returns:
        Next occurrence date (next target weekday + interval weeks)

    Examples:
        >>> # If today is Monday (2025-01-06), next Monday
        >>> _calc_weekly(datetime.date(2025, 1, 6), 1, [0])
        datetime.date(2025, 1, 13)
        >>> # If today is Monday, next occurrence from Mon/Wed/Fri is Wednesday
        >>> _calc_weekly(datetime.date(2025, 1, 6), 1, [0, 2, 4])
        datetime.date(2025, 1, 8)
    """
    # Sort weekdays to find next occurrence
    sorted_weekdays = sorted(weekdays)
    current_weekday = current_date.weekday()

    # Find next weekday in the current week
    next_weekdays = [wd for wd in sorted_weekdays if wd > current_weekday]

    if next_weekdays:
        # Next occurrence is in the same week
        days_ahead = next_weekdays[0] - current_weekday
        return current_date + datetime.timedelta(days=days_ahead)
    else:
        # Next occurrence is in the next cycle (interval weeks ahead)
        days_to_next_week = 7 * interval
        target_weekday = sorted_weekdays[0]
        days_ahead = (target_weekday - current_weekday) % 7
        if days_ahead == 0:
            days_ahead = 7 * interval
        else:
            days_ahead += 7 * (interval - 1)
        return current_date + datetime.timedelta(days=days_ahead)


def _calc_monthly(
    current_date: datetime.date, interval: int, day_of_month: int
) -> datetime.date:
    """Calculate next occurrence for monthly recurrence.

    Args:
        current_date: The reference date to calculate from
        interval: Number of months between occurrences
        day_of_month: Target day of month (1-31, or -1 for last day)

    Returns:
        Next occurrence date (interval months ahead on target day)

    Examples:
        >>> _calc_monthly(datetime.date(2025, 1, 15), 1, 15)
        datetime.date(2025, 2, 15)
        >>> # Jan 31 + 1 month with day=31 -> Feb 28 (month-end adjustment)
        >>> _calc_monthly(datetime.date(2025, 1, 31), 1, 31)
        datetime.date(2025, 2, 28)
        >>> # Last day of month (-1)
        >>> _calc_monthly(datetime.date(2025, 1, 15), 1, -1)
        datetime.date(2025, 2, 28)
    """
    # Calculate target month using relativedelta
    next_date = current_date + relativedelta(months=interval)

    # Handle day_of_month
    if day_of_month == -1:
        # Last day of target month
        last_day = calendar.monthrange(next_date.year, next_date.month)[1]
        return next_date.replace(day=last_day)
    else:
        # Specific day - adjust if target day doesn't exist in month
        last_day = calendar.monthrange(next_date.year, next_date.month)[1]
        actual_day = min(day_of_month, last_day)
        return next_date.replace(day=actual_day)


def _calc_yearly(
    current_date: datetime.date, interval: int, month: int, day: int
) -> datetime.date:
    """Calculate next occurrence for yearly recurrence.

    Args:
        current_date: The reference date to calculate from
        interval: Number of years between occurrences
        month: Target month (1-12)
        day: Target day within the month (1-31)

    Returns:
        Next occurrence date (interval years ahead on target month/day)

    Examples:
        >>> _calc_yearly(datetime.date(2025, 1, 1), 1, 1, 1)
        datetime.date(2026, 1, 1)
        >>> # Leap year handling: Feb 29 -> Feb 28 in non-leap year
        >>> _calc_yearly(datetime.date(2024, 2, 29), 1, 2, 29)
        datetime.date(2025, 2, 28)
    """
    # Calculate target year using relativedelta
    next_date = current_date + relativedelta(years=interval)

    # Set target month and day with leap year handling
    target_year = next_date.year
    last_day = calendar.monthrange(target_year, month)[1]
    actual_day = min(day, last_day)

    return datetime.date(target_year, month, actual_day)


def calculate_next_occurrence(
    current_date: datetime.date, recurrence_pattern: RecurrencePattern
) -> Optional[datetime.date]:
    """Calculate the next occurrence date for a recurring task.

    Args:
        current_date: The reference date to calculate from (usually today or completion date)
        recurrence_pattern: The recurrence configuration

    Returns:
        Next occurrence date, or None if pattern type is "none"

    Raises:
        ValueError: If recurrence pattern is invalid or missing required fields

    Examples:
        >>> pattern = RecurrencePattern(type="daily", interval=1)
        >>> calculate_next_occurrence(datetime.date(2025, 1, 1), pattern)
        datetime.date(2025, 1, 2)
        >>> pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0])
        >>> calculate_next_occurrence(datetime.date(2025, 1, 6), pattern)
        datetime.date(2025, 1, 13)
    """
    if recurrence_pattern.type == "none":
        return None

    if recurrence_pattern.type == "daily":
        return _calc_daily(current_date, recurrence_pattern.interval)

    if recurrence_pattern.type == "weekly":
        if not recurrence_pattern.weekdays:
            raise ValueError("Weekly recurrence requires weekdays field")
        return _calc_weekly(
            current_date, recurrence_pattern.interval, recurrence_pattern.weekdays
        )

    if recurrence_pattern.type == "monthly":
        if recurrence_pattern.day_of_month is None:
            raise ValueError("Monthly recurrence requires day_of_month field")
        return _calc_monthly(
            current_date, recurrence_pattern.interval, recurrence_pattern.day_of_month
        )

    if recurrence_pattern.type == "yearly":
        if recurrence_pattern.month is None or recurrence_pattern.day_of_year is None:
            raise ValueError("Yearly recurrence requires month and day_of_year fields")
        return _calc_yearly(
            current_date,
            recurrence_pattern.interval,
            recurrence_pattern.month,
            recurrence_pattern.day_of_year,
        )

    raise ValueError(f"Unknown recurrence type: {recurrence_pattern.type}")
