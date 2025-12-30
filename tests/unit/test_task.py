"""Tests for the Task model."""

from datetime import datetime

import pytest

from src.models.task import Task


class TestTaskModel:
    """Test cases for the Task dataclass."""

    def test_task_creation_with_required_fields(self) -> None:
        """Test creating a task with only required fields."""
        task = Task(title="Buy milk", description="Get 2% from store")

        assert task.title == "Buy milk"
        assert task.description == "Get 2% from store"
        assert task.completed is False
        assert task.id is None
        assert isinstance(task.created_at, datetime)

    def test_task_creation_with_all_fields(self) -> None:
        """Test creating a task with all fields specified."""
        created_at = datetime(2025, 1, 15, 10, 30, 0)
        task = Task(
            id=1,
            title="Test task",
            description="Test description",
            completed=True,
            created_at=created_at,
        )

        assert task.id == 1
        assert task.title == "Test task"
        assert task.description == "Test description"
        assert task.completed is True
        assert task.created_at == created_at

    def test_task_default_completed_is_false(self) -> None:
        """Test that completed defaults to False."""
        task = Task(title="Test", description="Desc")
        assert task.completed is False

    def test_task_default_id_is_none(self) -> None:
        """Test that id defaults to None."""
        task = Task(title="Test", description="Desc")
        assert task.id is None

    def test_task_with_custom_id(self) -> None:
        """Test that id can be set to a custom value."""
        task = Task(id=42, title="Test", description="Desc")
        assert task.id == 42

    def test_task_repr(self) -> None:
        """Test Task repr output."""
        task = Task(id=1, title="Test", description="Desc")
        repr_output = repr(task)

        assert "Task" in repr_output
        assert "id=1" in repr_output
        assert "title='Test'" in repr_output

    def test_task_equality(self) -> None:
        """Test Task equality comparison."""
        created_at = datetime(2025, 1, 15, 10, 30, 0)
        task1 = Task(id=1, title="Test", description="Desc", created_at=created_at)
        task2 = Task(id=1, title="Test", description="Desc", created_at=created_at)

        # Two tasks with same values should be equal
        assert task1 == task2

    def test_task_inequality_different_id(self) -> None:
        """Test Task inequality with different IDs."""
        created_at = datetime(2025, 1, 15, 10, 30, 0)
        task1 = Task(id=1, title="Test", description="Desc", created_at=created_at)
        task2 = Task(id=2, title="Test", description="Desc", created_at=created_at)

        assert task1 != task2

    def test_task_inequality_different_title(self) -> None:
        """Test Task inequality with different titles."""
        created_at = datetime(2025, 1, 15, 10, 30, 0)
        task1 = Task(id=1, title="Test1", description="Desc", created_at=created_at)
        task2 = Task(id=1, title="Test2", description="Desc", created_at=created_at)

        assert task1 != task2

    def test_task_immutability_of_id(self) -> None:
        """Test that id can be modified after creation (it's not truly immutable)."""
        task = Task(title="Test", description="Desc")
        assert task.id is None

        # id is mutable in dataclass (not frozen)
        task.id = 99
        assert task.id == 99
