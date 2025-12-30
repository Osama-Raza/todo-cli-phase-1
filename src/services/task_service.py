"""Task service for CRUD operations on tasks.

Provides high-level business logic for task management operations.
Wraps the data-operations-skill (TaskStorage) for storage operations.
"""

from typing import Any

from src.lib.errors import TaskNotFoundError, TaskStateError, TodoError, ValidationError
from src.models.task import Task
from src.services.task_storage import TaskStorage
from src.services.validation import validate_task_input


class TaskService:
    """Service class for task CRUD operations.

    Provides high-level methods for managing tasks with proper error handling.
    All methods raise appropriate exceptions that are caught by the CLI layer.
    """

    def __init__(self, storage: TaskStorage | None = None) -> None:
        """Initialize the task service with optional storage.

        Args:
            storage: Optional TaskStorage instance (creates new if not provided).
        """
        self._storage = storage if storage is not None else TaskStorage()

    def create_task(self, title: str, description: str) -> int:
        """Create a new task with the given title and description.

        Args:
            title: The task title (1-200 characters).
            description: The task description (1-1000 characters).

        Returns:
            The auto-generated ID of the new task.

        Raises:
            ValidationError: If title or description fails validation.
        """
        validate_task_input(title, description)
        data = {
            "title": title,
            "description": description,
            "completed": False,
        }
        return self._storage.create(data)

    def get_task(self, task_id: int) -> Task:
        """Retrieve a task by its ID.

        Args:
            task_id: The ID of the task to retrieve.

        Returns:
            The Task object.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
        """
        task = self._storage.read(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def list_tasks(self) -> list[Task]:
        """Retrieve all tasks sorted by ID.

        Returns:
            List of all tasks in ascending order by ID.
        """
        return self._storage.list_all()

    def update_task(self, task_id: int, title: str | None = None, description: str | None = None) -> Task:
        """Update a task's title and/or description.

        Args:
            task_id: The ID of the task to update.
            title: New title (optional, only updates if provided).
            description: New description (optional, only updates if provided).

        Returns:
            The updated Task object.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
        """
        data: dict[str, Any] = {}
        if title is not None:
            data["title"] = title
        if description is not None:
            data["description"] = description

        success = self._storage.update(task_id, data)
        if not success:
            raise TaskNotFoundError(task_id)

        return self.get_task(task_id)

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by its ID.

        Args:
            task_id: The ID of the task to delete.

        Returns:
            True if the task was deleted.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
        """
        success = self._storage.delete(task_id)
        if not success:
            raise TaskNotFoundError(task_id)
        return True

    def complete_task(self, task_id: int) -> Task:
        """Mark a task as complete.

        Args:
            task_id: The ID of the task to complete.

        Returns:
            The updated Task object.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
            TaskStateError: If the task is already complete.
        """
        task = self.get_task(task_id)
        if task.completed:
            raise TaskStateError(task_id, "complete", "complete")

        success = self._storage.update(task_id, {"completed": True})
        if not success:
            raise TaskNotFoundError(task_id)

        return self.get_task(task_id)

    def uncomplete_task(self, task_id: int) -> Task:
        """Mark a task as incomplete.

        Args:
            task_id: The ID of the task to mark incomplete.

        Returns:
            The updated Task object.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
            TaskStateError: If the task is already incomplete.
        """
        task = self.get_task(task_id)
        if not task.completed:
            raise TaskStateError(task_id, "incomplete", "uncomplete")

        success = self._storage.update(task_id, {"completed": False})
        if not success:
            raise TaskNotFoundError(task_id)

        return self.get_task(task_id)

    @property
    def task_count(self) -> int:
        """Return the number of tasks in storage."""
        return self._storage.count


# Global service instance for CLI use
_service: TaskService | None = None


def get_service() -> TaskService:
    """Get or create the global TaskService instance.

    Returns:
        The global TaskService instance.
    """
    global _service
    if _service is None:
        _service = TaskService()
    return _service


def reset_service() -> None:
    """Reset the global service (useful for testing)."""
    global _service
    _service = None
