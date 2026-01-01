"""Tests for the TaskService class."""

import datetime
import pytest

from src.services.task_service import TaskService
from src.services.task_storage import TaskStorage
from src.models.task import RecurrencePattern


class TestTaskServiceCreate:
    """Test cases for TaskService.create_task()."""

    def test_create_task_returns_new_id(self) -> None:
        """Test that create_task returns a unique auto-incremented ID."""
        service = TaskService()

        task_id = service.create_task("Buy milk", "Get 2% from store")

        assert isinstance(task_id, int)
        assert task_id == 1

    def test_create_multiple_tasks_increments_ids(self) -> None:
        """Test that multiple tasks get sequential IDs."""
        service = TaskService()

        id1 = service.create_task("Task 1", "Description 1")
        id2 = service.create_task("Task 2", "Description 2")
        id3 = service.create_task("Task 3", "Description 3")

        assert id1 == 1
        assert id2 == 2
        assert id3 == 3

    def test_create_task_stores_correct_data(self) -> None:
        """Test that created task has correct data."""
        service = TaskService()

        task_id = service.create_task("Buy milk", "Get 2% from store")
        task = service.get_task(task_id)

        assert task.id == task_id
        assert task.title == "Buy milk"
        assert task.description == "Get 2% from store"
        assert task.completed is False

    def test_create_task_with_empty_title_fails(self) -> None:
        """Test that creating a task with empty title raises error."""
        service = TaskService()

        with pytest.raises(Exception):
            service.create_task("", "Valid description")

    def test_create_task_with_whitespace_title_fails(self) -> None:
        """Test that creating a task with whitespace-only title raises error."""
        service = TaskService()

        with pytest.raises(Exception):
            service.create_task("   ", "Valid description")


class TestTaskServiceList:
    """Test cases for TaskService.list_tasks()."""

    def test_list_empty_returns_empty_list(self) -> None:
        """Test that listing tasks when empty returns empty list."""
        service = TaskService()

        tasks = service.list_tasks()

        assert tasks == []

    def test_list_returns_tasks_sorted_by_id(self) -> None:
        """Test that list returns tasks sorted by ID ascending."""
        service = TaskService()

        id2 = service.create_task("Task 2", "Desc 2")
        id1 = service.create_task("Task 1", "Desc 1")
        id3 = service.create_task("Task 3", "Desc 3")

        tasks = service.list_tasks()

        assert len(tasks) == 3
        assert tasks[0].id == 1
        assert tasks[1].id == 2
        assert tasks[2].id == 3


class TestTaskServiceGet:
    """Test cases for TaskService.get_task()."""

    def test_get_existing_task_returns_task(self) -> None:
        """Test that getting an existing task returns the task."""
        service = TaskService()
        created_id = service.create_task("Test", "Description")

        task = service.get_task(created_id)

        assert task.id == created_id
        assert task.title == "Test"

    def test_get_nonexistent_task_raises_error(self) -> None:
        """Test that getting a non-existent task raises TaskNotFoundError."""
        service = TaskService()

        with pytest.raises(Exception):
            service.get_task(999)


class TestTaskServiceUpdate:
    """Test cases for TaskService.update_task()."""

    def test_update_task_title(self) -> None:
        """Test updating only the title."""
        service = TaskService()
        task_id = service.create_task("Old title", "Description")

        updated = service.update_task(task_id, title="New title")

        assert updated.title == "New title"
        assert updated.description == "Description"

    def test_update_task_description(self) -> None:
        """Test updating only the description."""
        service = TaskService()
        task_id = service.create_task("Title", "Old description")

        updated = service.update_task(task_id, description="New description")

        assert updated.title == "Title"
        assert updated.description == "New description"

    def test_update_both_title_and_description(self) -> None:
        """Test updating both title and description."""
        service = TaskService()
        task_id = service.create_task("Old title", "Old description")

        updated = service.update_task(
            task_id, title="New title", description="New description"
        )

        assert updated.title == "New title"
        assert updated.description == "New description"

    def test_update_nonexistent_task_raises_error(self) -> None:
        """Test that updating a non-existent task raises error."""
        service = TaskService()

        with pytest.raises(Exception):
            service.update_task(999, title="New title")


class TestTaskServiceDelete:
    """Test cases for TaskService.delete_task()."""

    def test_delete_existing_task_returns_true(self) -> None:
        """Test that deleting an existing task returns True."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")

        result = service.delete_task(task_id)

        assert result is True

    def test_delete_removes_task_from_storage(self) -> None:
        """Test that deleted task is no longer accessible."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")

        service.delete_task(task_id)

        assert service.list_tasks() == []

    def test_delete_nonexistent_task_raises_error(self) -> None:
        """Test that deleting a non-existent task raises error."""
        service = TaskService()

        with pytest.raises(Exception):
            service.delete_task(999)


class TestTaskServiceComplete:
    """Test cases for TaskService.complete_task() and uncomplete_task()."""

    def test_complete_task(self) -> None:
        """Test marking a task as complete."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")

        task = service.complete_task(task_id)

        assert task.completed is True

    def test_complete_already_complete_task_raises_error(self) -> None:
        """Test that completing an already complete task raises error."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")
        service.complete_task(task_id)

        with pytest.raises(Exception):
            service.complete_task(task_id)

    def test_uncomplete_task(self) -> None:
        """Test marking a complete task as incomplete."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")
        service.complete_task(task_id)

        task = service.uncomplete_task(task_id)

        assert task.completed is False

    def test_uncomplete_already_incomplete_task_raises_error(self) -> None:
        """Test that uncompleting an incomplete task raises error."""
        service = TaskService()
        task_id = service.create_task("Test", "Description")

        with pytest.raises(Exception):
            service.uncomplete_task(task_id)


class TestTaskServiceTaskCount:
    """Test cases for TaskService.task_count property."""

    def test_empty_service_has_zero_count(self) -> None:
        """Test that empty service has task_count of 0."""
        service = TaskService()

        assert service.task_count == 0

    def test_count_increases_with_tasks(self) -> None:
        """Test that task_count increases as tasks are added."""
        service = TaskService()

        service.create_task("Task 1", "Desc 1")
        assert service.task_count == 1

        service.create_task("Task 2", "Desc 2")
        assert service.task_count == 2

        service.create_task("Task 3", "Desc 3")
        assert service.task_count == 3

    def test_count_decreases_when_tasks_deleted(self) -> None:
        """Test that task_count decreases when tasks are deleted."""
        service = TaskService()
        id1 = service.create_task("Task 1", "Desc 1")
        service.create_task("Task 2", "Desc 2")

        service.delete_task(id1)

        assert service.task_count == 1


class TestTaskServiceDailyRecurrence:
    """Test cases for daily recurrence generation on task completion."""

    def test_daily_recurrence_generation(self) -> None:
        """Test that completing a daily recurring task creates next instance."""
        service = TaskService()

        # Create daily recurring task
        pattern = RecurrencePattern(type="daily", interval=1)
        task_id = service.create_task("Daily standup", "Team sync")

        # Set recurrence pattern
        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        completed_task = service.complete_task(task_id)

        # Verify original task is completed
        assert completed_task.completed is True

        # Verify new instance was created
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 2

        # Find the new instance (should be uncompleted)
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Daily standup"
        assert new_task.description == "Team sync"
        assert new_task.recurrence_pattern.type == "daily"
        assert new_task.parent_task_id == task_id

    def test_daily_recurrence_every_three_days(self) -> None:
        """Test daily recurrence with interval of 3 days."""
        service = TaskService()

        # Create task with 3-day recurrence
        pattern = RecurrencePattern(type="daily", interval=3)
        task_id = service.create_task("Review code", "Check PRs")

        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance has correct next_occurrence (3 days from now)
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]

        today = datetime.date.today()
        expected_date = today + datetime.timedelta(days=3)
        assert new_task.next_occurrence == expected_date.isoformat()

    def test_non_recurring_task_no_generation(self) -> None:
        """Test that completing a non-recurring task doesn't create new instance."""
        service = TaskService()

        # Create regular task (no recurrence)
        task_id = service.create_task("One-time task", "Do this once")

        # Complete the task
        service.complete_task(task_id)

        # Verify no new instance created
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 1
        assert all_tasks[0].completed is True


class TestTaskServiceMonthlyYearlyRecurrence:
    """Test cases for monthly and yearly recurrence generation on task completion."""

    def test_monthly_recurrence_generation(self) -> None:
        """Test that completing a monthly recurring task creates next instance."""
        service = TaskService()

        # Create monthly recurring task (1st of every month)
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=1)
        task_id = service.create_task("Monthly report", "Submit monthly report")

        # Set recurrence pattern
        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        completed_task = service.complete_task(task_id)

        # Verify original task is completed
        assert completed_task.completed is True

        # Verify new instance was created
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 2

        # Find the new instance (should be uncompleted)
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Monthly report"
        assert new_task.description == "Submit monthly report"
        assert new_task.recurrence_pattern.type == "monthly"
        assert new_task.recurrence_pattern.interval == 1
        assert new_task.recurrence_pattern.day_of_month == 1
        assert new_task.parent_task_id == task_id

    def test_monthly_recurrence_last_day(self) -> None:
        """Test monthly recurrence for last day of month."""
        service = TaskService()

        # Create task recurring on last day of month
        pattern = RecurrencePattern(type="monthly", interval=1, day_of_month=-1)  # Last day
        task_id = service.create_task("Month-end task", "Complete by month end")

        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance was created
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Month-end task"
        assert new_task.recurrence_pattern.type == "monthly"
        assert new_task.recurrence_pattern.day_of_month == -1

    def test_yearly_recurrence_generation(self) -> None:
        """Test that completing a yearly recurring task creates next instance."""
        service = TaskService()

        # Create yearly recurring task (Jan 1st every year)
        pattern = RecurrencePattern(type="yearly", interval=1, month=1, day_of_year=1)
        task_id = service.create_task("Annual review", "Yearly performance review")

        # Set recurrence pattern
        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance was created
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Annual review"
        assert new_task.recurrence_pattern.type == "yearly"
        assert new_task.recurrence_pattern.interval == 1
        assert new_task.recurrence_pattern.month == 1
        assert new_task.recurrence_pattern.day_of_year == 1

    def test_yearly_recurrence_leap_year_handling(self) -> None:
        """Test yearly recurrence with leap year Feb 29 handling."""
        service = TaskService()

        # Create task recurring on Feb 29 (will be adjusted in non-leap years)
        pattern = RecurrencePattern(type="yearly", interval=1, month=2, day_of_year=29)
        task_id = service.create_task("Leap year task", "Do this only in leap years")

        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance was created
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Leap year task"
        assert new_task.recurrence_pattern.type == "yearly"
        assert new_task.recurrence_pattern.month == 2
        assert new_task.recurrence_pattern.day_of_year == 29


class TestTaskServiceRecurrenceManagement:
    """Test cases for managing recurrence patterns."""

    def test_edit_recurrence_pattern(self) -> None:
        """Test editing a task's recurrence pattern from one type to another."""
        service = TaskService()

        # Create a daily recurring task
        daily_pattern = RecurrencePattern(type="daily", interval=1)
        task_id = service.create_task("Daily task", "Do every day")
        task = service.get_task(task_id)
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=daily_pattern)

        # Verify it's daily
        task = service.get_task(task_id)
        assert task.recurrence_pattern.type == "daily"
        assert task.recurrence_pattern.interval == 1

        # Change to weekly
        weekly_pattern = RecurrencePattern(type="weekly", interval=2, weekdays=[0, 2])  # Mon/Wed every 2 weeks
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=weekly_pattern)

        # Verify it's now weekly
        updated_task = service.get_task(task_id)
        assert updated_task.recurrence_pattern.type == "weekly"
        assert updated_task.recurrence_pattern.interval == 2
        assert updated_task.recurrence_pattern.weekdays == [0, 2]

        # Complete the task and verify weekly pattern is used
        service.complete_task(task_id)
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.recurrence_pattern.type == "weekly"
        assert new_task.recurrence_pattern.interval == 2
        assert new_task.recurrence_pattern.weekdays == [0, 2]

    def test_remove_recurrence_pattern(self) -> None:
        """Test removing recurrence pattern from a recurring task."""
        service = TaskService()

        # Create a daily recurring task
        daily_pattern = RecurrencePattern(type="daily", interval=1)
        task_id = service.create_task("Daily task", "Do every day")
        task = service.get_task(task_id)
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=daily_pattern)

        # Verify it has recurrence
        task = service.get_task(task_id)
        assert task.recurrence_pattern.type == "daily"

        # Remove recurrence pattern
        no_pattern = RecurrencePattern(type="none")
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=no_pattern)

        # Verify recurrence is removed
        updated_task = service.get_task(task_id)
        assert updated_task.recurrence_pattern.type == "none"

        # Complete the task and verify no new instance is created
        service.complete_task(task_id)
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 1  # Only the original task, no new one created
        assert all_tasks[0].completed is True

    def test_stop_recurrence_no_generation(self) -> None:
        """Test that stopping recurrence prevents future instance generation."""
        service = TaskService()

        # Create a recurring task
        pattern = RecurrencePattern(type="daily", interval=1)
        task_id = service.create_task("Recurring task", "Do every day")
        task = service.get_task(task_id)
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=pattern)

        # Verify it has recurrence
        task = service.get_task(task_id)
        assert task.recurrence_pattern.type == "daily"

        # Stop recurrence by setting to "none"
        stop_pattern = RecurrencePattern(type="none")
        service.update_task(task_id, title=task.title, description=task.description,
                          recurrence_pattern=stop_pattern)

        # Verify recurrence is stopped
        updated_task = service.get_task(task_id)
        assert updated_task.recurrence_pattern.type == "none"

        # Complete the task and verify no new instance is created
        service.complete_task(task_id)
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 1  # Only original task, no new instance created
        assert all_tasks[0].completed is True


class TestTaskServiceWeeklyRecurrence:
    """Test cases for weekly recurrence generation on task completion."""

    def test_weekly_recurrence_generation_single_day(self) -> None:
        """Test that completing a weekly recurring task creates next instance."""
        service = TaskService()

        # Create weekly recurring task (every Monday)
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0])  # Monday
        task_id = service.create_task("Weekly meeting", "Team sync")

        # Set recurrence pattern
        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        completed_task = service.complete_task(task_id)

        # Verify original task is completed
        assert completed_task.completed is True

        # Verify new instance was created
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 2

        # Find the new instance (should be uncompleted)
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Weekly meeting"
        assert new_task.description == "Team sync"
        assert new_task.recurrence_pattern.type == "weekly"
        assert new_task.recurrence_pattern.interval == 1
        assert new_task.recurrence_pattern.weekdays == [0]
        assert new_task.parent_task_id == task_id

    def test_weekly_recurrence_generation_multiple_days(self) -> None:
        """Test weekly recurrence with multiple days in week."""
        service = TaskService()

        # Create task with multiple weekly occurrences (Mon/Wed/Fri)
        pattern = RecurrencePattern(type="weekly", interval=1, weekdays=[0, 2, 4])  # Mon/Wed/Fri
        task_id = service.create_task("Gym workout", "Cardio and strength training")

        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance was created
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Gym workout"
        assert new_task.recurrence_pattern.type == "weekly"
        assert new_task.recurrence_pattern.weekdays == [0, 2, 4]

    def test_weekly_recurrence_interval_two_weeks(self) -> None:
        """Test weekly recurrence with 2-week interval."""
        service = TaskService()

        # Create task that repeats every 2 weeks on Monday
        pattern = RecurrencePattern(type="weekly", interval=2, weekdays=[0])  # Every 2 weeks on Monday
        task_id = service.create_task("Bi-weekly report", "Submit progress report")

        task = service.get_task(task_id)
        service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            recurrence_pattern=pattern
        )

        # Complete the task
        service.complete_task(task_id)

        # Verify new instance was created with correct interval
        all_tasks = service.list_tasks()
        new_task = [t for t in all_tasks if not t.completed][0]
        assert new_task.title == "Bi-weekly report"
        assert new_task.recurrence_pattern.interval == 2
        assert new_task.recurrence_pattern.weekdays == [0]
