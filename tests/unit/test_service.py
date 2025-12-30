"""Tests for the TaskService class."""

import pytest

from src.services.task_service import TaskService
from src.services.task_storage import TaskStorage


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
