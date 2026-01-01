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


class TestCalcWeekly:
    """Test cases for weekly recurrence calculations."""

    def test_calc_weekly_same_day_next_week(self):
        """Test weekly recurrence on same weekday (Monday to Monday)."""
        # Monday 2025-01-06 -> next Monday 2025-01-13
        current = datetime.date(2025, 1, 6)
        result = _calc_weekly(current, 1, [0])  # 0 = Monday
        assert result == datetime.date(2025, 1, 13)

    def test_calc_weekly_next_day_same_week(self):
        """Test weekly recurrence to later day in same week."""
        # Monday 2025-01-06 -> Wednesday 2025-01-08
        current = datetime.date(2025, 1, 6)
        result = _calc_weekly(current, 1, [2])  # 2 = Wednesday
        assert result == datetime.date(2025, 1, 8)

    def test_calc_weekly_multiple_days_next_in_week(self):
        """Test weekly recurrence with multiple weekdays - next is in same week."""
        # Monday 2025-01-06, pattern Mon/Wed/Fri -> Wednesday 2025-01-08
        current = datetime.date(2025, 1, 6)
        result = _calc_weekly(current, 1, [0, 2, 4])  # Mon/Wed/Fri
        assert result == datetime.date(2025, 1, 8)

    def test_calc_weekly_multiple_days_wrap_to_next_week(self):
        """Test weekly recurrence with multiple weekdays - wraps to next week."""
        # Friday 2025-01-10, pattern Mon/Wed/Fri -> Monday 2025-01-13
        current = datetime.date(2025, 1, 10)
        result = _calc_weekly(current, 1, [0, 2, 4])  # Mon/Wed/Fri
        assert result == datetime.date(2025, 1, 13)

    def test_calc_weekly_interval_two_weeks(self):
        """Test weekly recurrence with 2-week interval."""
        # Monday 2025-01-06 -> Monday 2025-01-20 (2 weeks later)
        current = datetime.date(2025, 1, 6)
        result = _calc_weekly(current, 2, [0])  # Every 2 weeks on Monday
        assert result == datetime.date(2025, 1, 20)

    def test_calc_weekly_crosses_month_boundary(self):
        """Test weekly recurrence crossing month boundary."""
        # Monday 2025-01-27 -> Monday 2025-02-03
        current = datetime.date(2025, 1, 27)
        result = _calc_weekly(current, 1, [0])
        assert result == datetime.date(2025, 2, 3)

    # Additional tests for T021: single day, multiple days, interval weeks
    def test_calc_weekly_single_day_various_weekdays(self):
        """Test weekly recurrence with single day on various weekdays."""
        # Test each day of the week
        test_cases = [
            (0, datetime.date(2025, 1, 6), datetime.date(2025, 1, 13)),  # Monday to next Monday
            (1, datetime.date(2025, 1, 6), datetime.date(2025, 1, 7)),   # Monday to Tuesday
            (2, datetime.date(2025, 1, 6), datetime.date(2025, 1, 8)),   # Monday to Wednesday
            (3, datetime.date(2025, 1, 6), datetime.date(2025, 1, 9)),   # Monday to Thursday
            (4, datetime.date(2025, 1, 6), datetime.date(2025, 1, 10)),  # Monday to Friday
            (5, datetime.date(2025, 1, 6), datetime.date(2025, 1, 11)),  # Monday to Saturday
            (6, datetime.date(2025, 1, 6), datetime.date(2025, 1, 12)),  # Monday to Sunday
        ]

        for weekday, current, expected in test_cases:
            result = _calc_weekly(current, 1, [weekday])
            assert result == expected

    def test_calc_weekly_multiple_days_various_combinations(self):
        """Test weekly recurrence with multiple days in various combinations."""
        # Monday and Wednesday
        current = datetime.date(2025, 1, 6)  # Monday
        result = _calc_weekly(current, 1, [0, 2])  # Mon/Wed
        assert result == datetime.date(2025, 1, 8)  # Next is Wednesday

        # Monday, Wednesday, Friday
        current = datetime.date(2025, 1, 8)  # Wednesday
        result = _calc_weekly(current, 1, [0, 2, 4])  # Mon/Wed/Fri
        assert result == datetime.date(2025, 1, 10)  # Next is Friday

        # Weekend pattern (Saturday, Sunday)
        current = datetime.date(2025, 1, 10)  # Friday
        result = _calc_weekly(current, 1, [5, 6])  # Sat/Sun
        assert result == datetime.date(2025, 1, 11)  # Next is Saturday

        # Non-sequential weekdays
        current = datetime.date(2025, 1, 6)  # Monday
        result = _calc_weekly(current, 1, [1, 3, 5])  # Tue/Thu/Sat
        assert result == datetime.date(2025, 1, 7)  # Next is Tuesday

    def test_calc_weekly_interval_weeks_various_intervals(self):
        """Test weekly recurrence with various interval weeks."""
        # 3-week interval
        current = datetime.date(2025, 1, 6)  # Monday
        result = _calc_weekly(current, 3, [0])  # Every 3 weeks on Monday
        assert result == datetime.date(2025, 1, 27)  # Monday 3 weeks later

        # 4-week interval
        current = datetime.date(2025, 1, 6)  # Monday
        result = _calc_weekly(current, 4, [0])  # Every 4 weeks on Monday
        assert result == datetime.date(2025, 2, 3)  # Monday 4 weeks later

        # 1-week interval with multiple days
        current = datetime.date(2025, 1, 6)  # Monday
        result = _calc_weekly(current, 1, [0, 1, 2])  # Mon/Tue/Wed
        assert result == datetime.date(2025, 1, 7)  # Next is Tuesday

    def test_calc_weekly_edge_cases(self):
        """Test weekly recurrence edge cases."""
        # Last day of year - Dec 31, 2025 is Tuesday (weekday 2)
        # Next Tuesday with interval 1 should be 7 days later
        current = datetime.date(2025, 12, 31)  # Tuesday
        result = _calc_weekly(current, 1, [2])  # Next Tuesday
        assert result == datetime.date(2026, 1, 7)  # Next Tuesday (7 days later)

        # Across year boundary with interval
        current = datetime.date(2025, 12, 30)  # Tuesday
        result = _calc_weekly(current, 2, [1])  # Next Tuesday in 2 weeks
        assert result == datetime.date(2026, 1, 13)

        # Multiple days, crossing week boundary
        current = datetime.date(2025, 1, 10)  # Friday
        result = _calc_weekly(current, 1, [0, 1, 2])  # Mon/Tue/Wed
        assert result == datetime.date(2025, 1, 13)  # Next Monday


class TestCalculateNextOccurrenceWeekly:
    """Test cases for calculate_next_occurrence with weekly patterns."""

    def test_weekly_pattern_single_day(self):
        """Test weekly pattern with single weekday."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[1])  # Tuesday
        current = datetime.date(2025, 1, 6)  # Monday
        result = calculate_next_occurrence(current, pattern)
        assert result == datetime.date(2025, 1, 7)  # Tuesday

    def test_weekly_pattern_multiple_days(self):
        """Test weekly pattern with multiple weekdays."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 2, 4])  # Mon/Wed/Fri
        current = datetime.date(2025, 1, 8)  # Wednesday
        result = calculate_next_occurrence(current, pattern)
        assert result == datetime.date(2025, 1, 10)  # Friday

    def test_weekly_pattern_interval_two(self):
        """Test weekly pattern with 2-week interval."""
        pattern = RecurrencePattern(type="weekly", interval=2, weekdays=[0])  # Every 2 weeks on Monday
        current = datetime.date(2025, 1, 6)  # Monday
        result = calculate_next_occurrence(current, pattern)
        assert result == datetime.date(2025, 1, 20)  # Monday 2 weeks later

    def test_weekly_pattern_missing_weekdays_raises_error(self):
        """Test that weekly pattern without weekdays raises ValueError."""
        pattern = RecurrencePattern(type="weekly", interval=1)  # Missing weekdays
        current = datetime.date(2025, 1, 6)
        with pytest.raises(ValueError, match="Weekly recurrence requires weekdays"):
            calculate_next_occurrence(current, pattern)


class TestCalcMonthly:
    """Test cases for monthly recurrence calculations."""

    def test_calc_monthly_same_day_next_month(self):
        """Test monthly recurrence on same day next month."""
        current = datetime.date(2025, 1, 15)
        result = _calc_monthly(current, 1, 15)
        assert result == datetime.date(2025, 2, 15)

    def test_calc_monthly_with_interval(self):
        """Test monthly recurrence with interval > 1."""
        current = datetime.date(2025, 1, 15)
        result = _calc_monthly(current, 3, 15)  # Every 3 months
        assert result == datetime.date(2025, 4, 15)

    def test_calc_monthly_month_end_handling(self):
        """Test monthly recurrence with month-end adjustment."""
        # Jan 31 -> Feb should go to Feb 28 (not cause error)
        current = datetime.date(2025, 1, 31)
        result = _calc_monthly(current, 1, 31)
        assert result == datetime.date(2025, 2, 28)  # Feb only has 28 days in 2025

    def test_calc_monthly_month_end_with_30th(self):
        """Test monthly recurrence when target day doesn't exist."""
        # Mar 31 -> Apr should go to Apr 30 (Apr only has 30 days)
        current = datetime.date(2025, 3, 31)
        result = _calc_monthly(current, 1, 31)
        assert result == datetime.date(2025, 4, 30)

    def test_calc_monthly_last_day_of_month(self):
        """Test monthly recurrence for last day of month."""
        current = datetime.date(2025, 1, 15)  # Jan 15
        result = _calc_monthly(current, 1, -1)  # Next month's last day
        assert result == datetime.date(2025, 2, 28)  # Feb 28 (last day of Feb 2025)

    def test_calc_monthly_last_day_february(self):
        """Test monthly recurrence for last day in February (non-leap year)."""
        current = datetime.date(2025, 2, 15)  # Feb 15, 2025
        result = _calc_monthly(current, 1, -1)  # Next month's last day
        assert result == datetime.date(2025, 3, 31)  # Mar 31 (last day of Mar 2025)

    def test_calc_monthly_last_day_february_leap_year(self):
        """Test monthly recurrence for last day in February (leap year)."""
        current = datetime.date(2024, 1, 15)  # Jan 15, 2024 (leap year)
        result = _calc_monthly(current, 1, -1)  # Next month's last day
        assert result == datetime.date(2024, 2, 29)  # Feb 29 (last day of Feb 2024, leap year)

        # Test going from Feb 15 in leap year to next month's last day
        current = datetime.date(2024, 2, 15)  # Feb 15, 2024 (leap year)
        result = _calc_monthly(current, 1, -1)  # Next month's last day
        assert result == datetime.date(2024, 3, 31)  # Mar 31 (last day of Mar 2024)

    def test_calc_monthly_crosses_year_boundary(self):
        """Test monthly recurrence crossing year boundary."""
        current = datetime.date(2025, 12, 15)
        result = _calc_monthly(current, 1, 15)
        assert result == datetime.date(2026, 1, 15)

    def test_calc_monthly_multiple_intervals_cross_year(self):
        """Test monthly recurrence with multiple intervals crossing year."""
        current = datetime.date(2025, 11, 15)
        result = _calc_monthly(current, 3, 15)  # Every 3 months
        assert result == datetime.date(2026, 2, 15)

    def test_calc_monthly_specific_edge_cases(self):
        """Test specific monthly edge cases."""
        # May 31 to June (only 30 days)
        current = datetime.date(2025, 5, 31)
        result = _calc_monthly(current, 1, 31)
        assert result == datetime.date(2025, 6, 30)  # Adjusted to last day of June

        # May 30 to June (both have 30+ days)
        current = datetime.date(2025, 5, 30)
        result = _calc_monthly(current, 1, 30)
        assert result == datetime.date(2025, 6, 30)


class TestCalcYearly:
    """Test cases for yearly recurrence calculations."""

    def test_calc_yearly_same_date_next_year(self):
        """Test yearly recurrence on same date next year."""
        current = datetime.date(2025, 6, 15)
        result = _calc_yearly(current, 1, 6, 15)
        assert result == datetime.date(2026, 6, 15)

    def test_calc_yearly_with_interval(self):
        """Test yearly recurrence with interval > 1."""
        current = datetime.date(2025, 6, 15)
        result = _calc_yearly(current, 2, 6, 15)  # Every 2 years
        assert result == datetime.date(2027, 6, 15)

    def test_calc_yearly_leap_year_feb29_to_non_leap(self):
        """Test yearly recurrence from leap year Feb 29 to non-leap year."""
        current = datetime.date(2024, 2, 29)  # Leap year
        result = _calc_yearly(current, 1, 2, 29)  # Next year (2025, not a leap year)
        assert result == datetime.date(2025, 2, 28)  # Feb 28 instead of Feb 29

    def test_calc_yearly_leap_year_feb29_multiple_years(self):
        """Test yearly recurrence from leap year Feb 29 with multiple years."""
        current = datetime.date(2024, 2, 29)  # Leap year
        result = _calc_yearly(current, 4, 2, 29)  # 4 years later (2028, leap year)
        assert result == datetime.date(2028, 2, 29)  # Feb 29 since 2028 is also a leap year

    def test_calc_yearly_cross_century_boundary(self):
        """Test yearly recurrence crossing century boundary."""
        current = datetime.date(2099, 6, 15)
        result = _calc_yearly(current, 1, 6, 15)
        assert result == datetime.date(2100, 6, 15)

    def test_calc_yearly_cross_millennium_boundary(self):
        """Test yearly recurrence crossing millennium boundary."""
        current = datetime.date(2999, 6, 15)
        result = _calc_yearly(current, 1, 6, 15)
        assert result == datetime.date(3000, 6, 15)
