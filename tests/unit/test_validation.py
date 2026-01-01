"""Unit tests for validation module."""

import pytest

from src.lib.errors import ValidationError
from src.services.validation import validate_recurrence_pattern
from src.models.task import RecurrencePattern


class TestValidateDailyRecurrence:
    """Test cases for validating daily recurrence patterns."""

    def test_validate_daily_interval_one(self):
        """Test that daily pattern with interval 1 is valid."""
        pattern = RecurrencePattern(type="daily", interval=1)
        # Should not raise exception
        validate_recurrence_pattern(pattern)

    def test_validate_daily_interval_seven(self):
        """Test that daily pattern with interval 7 is valid."""
        pattern = RecurrencePattern(type="daily", interval=7)
        # Should not raise exception
        validate_recurrence_pattern(pattern)

    def test_validate_daily_zero_interval_fails(self):
        """Test that daily pattern with interval 0 raises ValidationError."""
        pattern = RecurrencePattern(type="daily", interval=0)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)
        assert "positive integer" in str(exc_info.value)

    def test_validate_daily_negative_interval_fails(self):
        """Test that daily pattern with negative interval raises ValidationError."""
        pattern = RecurrencePattern(type="daily", interval=-1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)

    def test_validate_type_none(self):
        """Test that type='none' is valid."""
        pattern = RecurrencePattern(type="none")
        # Should not raise exception
        validate_recurrence_pattern(pattern)

    def test_validate_invalid_type_fails(self):
        """Test that invalid recurrence type raises ValidationError."""
        pattern = RecurrencePattern(type="invalid")
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "type" in str(exc_info.value)


class TestValidateWeeklyRecurrence:
    """Test cases for validating weekly recurrence patterns."""

    def test_validate_weekly_single_weekday(self):
        """Test that weekly pattern with one weekday is valid."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0])
        validate_recurrence_pattern(pattern)

    def test_validate_weekly_multiple_weekdays(self):
        """Test that weekly pattern with multiple weekdays is valid."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 2, 4])
        validate_recurrence_pattern(pattern)

    def test_validate_weekly_missing_weekdays_fails(self):
        """Test that weekly pattern without weekdays raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "weekdays" in str(exc_info.value)

    def test_validate_weekly_invalid_weekday_fails(self):
        """Test that weekly pattern with invalid weekday (>6) raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 7])
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "weekdays" in str(exc_info.value)

    def test_validate_weekly_negative_weekday_fails(self):
        """Test that weekly pattern with negative weekday raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, -1])
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "weekdays" in str(exc_info.value)

    def test_validate_weekly_duplicate_weekdays(self):
        """Test that weekly pattern with duplicate weekdays is valid."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 2, 0])
        validate_recurrence_pattern(pattern)

    def test_validate_weekly_all_weekdays(self):
        """Test that weekly pattern with all weekdays (0-6) is valid."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 1, 2, 3, 4, 5, 6])
        validate_recurrence_pattern(pattern)

    def test_validate_weekly_zero_interval_fails(self):
        """Test that weekly pattern with zero interval raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=0, weekdays=[0])
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)

    def test_validate_weekly_negative_interval_fails(self):
        """Test that weekly pattern with negative interval raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=-1, weekdays=[0])
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)

    def test_validate_weekly_empty_weekdays_list_fails(self):
        """Test that weekly pattern with empty weekdays list raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[])
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "weekdays" in str(exc_info.value)

    def test_validate_weekly_non_list_weekdays_fails(self):
        """Test that weekly pattern with non-list weekdays raises ValidationError."""
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays="monday")
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "weekdays" in str(exc_info.value)


class TestValidateMonthlyRecurrence:
    """Test cases for validating monthly recurrence patterns."""

    def test_validate_monthly_day_15(self):
        """Test that monthly pattern with day 15 is valid."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=15)
        validate_recurrence_pattern(pattern)

    def test_validate_monthly_last_day(self):
        """Test that monthly pattern with day -1 (last day) is valid."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=-1)
        validate_recurrence_pattern(pattern)

    def test_validate_monthly_missing_day_fails(self):
        """Test that monthly pattern without day_of_month raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_month" in str(exc_info.value)

    def test_validate_monthly_invalid_day_fails(self):
        """Test that monthly pattern with invalid day (>31) raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=32)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_month" in str(exc_info.value)


class TestValidateYearlyRecurrence:
    """Test cases for validating yearly recurrence patterns."""

    def test_validate_yearly_january_1st(self):
        """Test that yearly pattern for January 1st is valid."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=1, day_of_year=1)
        validate_recurrence_pattern(pattern)

    def test_validate_yearly_december_31st(self):
        """Test that yearly pattern for December 31st is valid."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=12, day_of_year=31)
        validate_recurrence_pattern(pattern)

    def test_validate_yearly_missing_month_fails(self):
        """Test that yearly pattern without month raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, day_of_year=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "month" in str(exc_info.value)

    def test_validate_yearly_missing_day_fails(self):
        """Test that yearly pattern without day_of_year raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_year" in str(exc_info.value)

    def test_validate_yearly_invalid_month_fails(self):
        """Test that yearly pattern with invalid month (>12) raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=13, day_of_year=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "month" in str(exc_info.value)


class TestValidateMonthlyRecurrenceExtended:
    """Additional test cases for validating monthly recurrence patterns."""

    def test_validate_monthly_zero_interval_fails(self):
        """Test that monthly pattern with zero interval raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=0, day_of_month=15)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)
        assert "positive integer" in str(exc_info.value)

    def test_validate_monthly_negative_interval_fails(self):
        """Test that monthly pattern with negative interval raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=-1, day_of_month=15)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)

    def test_validate_monthly_invalid_day_fails(self):
        """Test that monthly pattern with invalid day (>31) raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=32)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_month" in str(exc_info.value)

    def test_validate_monthly_negative_day_invalid_fails(self):
        """Test that monthly pattern with invalid negative day raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=-2)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_month" in str(exc_info.value)

    def test_validate_monthly_zero_day_fails(self):
        """Test that monthly pattern with day 0 raises ValidationError."""
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=0)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_month" in str(exc_info.value)


class TestValidateYearlyRecurrenceExtended:
    """Additional test cases for validating yearly recurrence patterns."""

    def test_validate_yearly_zero_interval_fails(self):
        """Test that yearly pattern with zero interval raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=0, month=1, day_of_year=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)
        assert "positive integer" in str(exc_info.value)

    def test_validate_yearly_negative_interval_fails(self):
        """Test that yearly pattern with negative interval raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=-1, month=1, day_of_year=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "interval" in str(exc_info.value)

    def test_validate_yearly_invalid_day_fails(self):
        """Test that yearly pattern with invalid day (>31) raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=1, day_of_year=32)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_year" in str(exc_info.value)

    def test_validate_yearly_zero_day_fails(self):
        """Test that yearly pattern with day 0 raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=1, day_of_year=0)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "day_of_year" in str(exc_info.value)

    def test_validate_yearly_invalid_month_zero_fails(self):
        """Test that yearly pattern with month 0 raises ValidationError."""
        pattern = RecurrencePattern(type="yearly", interval=1, month=0, day_of_year=1)
        with pytest.raises(ValidationError) as exc_info:
            validate_recurrence_pattern(pattern)
        assert "month" in str(exc_info.value)
