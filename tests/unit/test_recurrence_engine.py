"""Unit tests for recurrence calculation engine."""

import datetime
import pytest

from src.lib.recurrence_engine import (
    _calc_daily,
    _calc_weekly,
    _calc_monthly,
    _calc_yearly,
    calculate_next_occurrence,
)
from src.models.task import RecurrencePattern


class TestCalcDaily:
    """Test cases for daily recurrence calculations."""

    def test_calc_daily_one_day(self):
        """Test daily recurrence with interval of 1 day."""
        current = datetime.date(2025, 1, 1)
        result = _calc_daily(current, 1)
        assert result == datetime.date(2025, 1, 2)

    def test_calc_daily_three_days(self):
        """Test daily recurrence with interval of 3 days."""
        current = datetime.date(2025, 1, 1)
        result = _calc_daily(current, 3)
        assert result == datetime.date(2025, 1, 4)

    def test_calc_daily_crosses_month_boundary(self):
        """Test daily recurrence crossing month boundary."""
        current = datetime.date(2025, 1, 30)
        result = _calc_daily(current, 3)
        assert result == datetime.date(2025, 2, 2)

    def test_calc_daily_crosses_year_boundary(self):
        """Test daily recurrence crossing year boundary."""
        current = datetime.date(2025, 12, 30)
        result = _calc_daily(current, 5)
        assert result == datetime.date(2026, 1, 4)

    def test_calc_daily_leap_year(self):
        """Test daily recurrence on Feb 28 in leap year."""
        current = datetime.date(2024, 2, 28)
        result = _calc_daily(current, 1)
        assert result == datetime.date(2024, 2, 29)


class TestCalculateNextOccurrenceDaily:
    """Test cases for calculate_next_occurrence with daily patterns."""

    def test_daily_pattern_interval_one(self):
        """Test calculating next occurrence for daily pattern with interval 1."""
        pattern = RecurrencePattern(type="daily", interval=1)
        current = datetime.date(2025, 1, 15)
        result = calculate_next_occurrence(current, pattern)
        assert result == datetime.date(2025, 1, 16)

    def test_daily_pattern_interval_seven(self):
        """Test calculating next occurrence for daily pattern with interval 7."""
        pattern = RecurrencePattern(type="daily", interval=7)
        current = datetime.date(2025, 1, 15)
        result = calculate_next_occurrence(current, pattern)
        assert result == datetime.date(2025, 1, 22)

    def test_daily_pattern_type_none(self):
        """Test that type='none' returns None."""
        pattern = RecurrencePattern(type="none")
        current = datetime.date(2025, 1, 15)
        result = calculate_next_occurrence(current, pattern)
        assert result is None

    def test_daily_pattern_invalid_type(self):
        """Test that invalid recurrence type raises ValueError."""
        pattern = RecurrencePattern(type="invalid")
        current = datetime.date(2025, 1, 15)
        with pytest.raises(ValueError, match="Unknown recurrence type"):
            calculate_next_occurrence(current, pattern)
