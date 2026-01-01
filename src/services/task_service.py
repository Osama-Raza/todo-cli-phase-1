"""Task service for CRUD operations on tasks.

Provides high-level business logic for task management operations.
Wraps the data-operations-skill (TaskStorage) for storage operations.
"""

import datetime
from typing import Any

from src.lib.errors import TaskNotFoundError, TaskStateError, TodoError, ValidationError
from src.models.task import Task, RecurrencePattern
from src.services.task_storage import TaskStorage
from src.services.validation import validate_task_input, validate_priority, validate_tags, validate_due_date, validate_reminder_values
from src.lib.recurrence_engine import calculate_next_occurrence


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

    def create_task(
        self,
        title: str,
        description: str,
        priority: str = "medium",
        tags: list[str] | None = None,
        due_date: str | None = None,
        reminders: list[dict] | None = None,
    ) -> int:
        """Create a new task with the given title and description.

        Args:
            title: The task title (1-200 characters).
            description: The task description (1-1000 characters).
            priority: Priority level (high, medium, low - default: medium).
            tags: List of category labels (default: empty list).
            due_date: Due date in ISO format (default: None).
            reminders: List of reminder configurations (default: None).

        Returns:
            The auto-generated ID of the new task.

        Raises:
            ValidationError: If title, description, priority, tags, due_date, or reminders fail validation.
        """
        validate_task_input(title, description)
        validate_priority(priority)
        if tags is None:
            tags = []
        validate_tags(tags)
        validate_due_date(due_date)
        validate_reminder_values(reminders)

        data = {
            "title": title,
            "description": description,
            "completed": False,
            "priority": priority.lower(),
            "tags": tags,
        }

        # Add due date and reminder fields if provided
        if due_date is not None:
            data["due_date"] = due_date
        if reminders is not None:
            data["reminders"] = reminders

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

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        tags: list[str] | None = None,
        recurrence_pattern: RecurrencePattern | None = None,
        due_date: str | None = None,
        reminders: list[dict] | None = None,
    ) -> Task:
        """Update a task's title, description, priority, tags, due_date, reminders, and/or recurrence.

        Args:
            task_id: The ID of the task to update.
            title: New title (optional, only updates if provided).
            description: New description (optional, only updates if provided).
            priority: New priority level (optional, only updates if provided).
            tags: New tags list (optional, only updates if provided).
            recurrence_pattern: New recurrence pattern (optional, only updates if provided).
            due_date: New due date in ISO format (optional, only updates if provided).
            reminders: New list of reminder configurations (optional, only updates if provided).

        Returns:
            The updated Task object.

        Raises:
            TaskNotFoundError: If no task with the given ID exists.
            ValidationError: If any provided value fails validation.
        """
        data: dict[str, Any] = {}
        if title is not None:
            data["title"] = title
        if description is not None:
            data["description"] = description
        if priority is not None:
            validate_priority(priority)
            data["priority"] = priority.lower()
        if tags is not None:
            validate_tags(tags)
            data["tags"] = tags
        if due_date is not None:
            validate_due_date(due_date)
            data["due_date"] = due_date
        if reminders is not None:
            validate_reminder_values(reminders)
            data["reminders"] = reminders
        if recurrence_pattern is not None:
            data["recurrence_pattern"] = recurrence_pattern
            # Calculate next_occurrence if pattern is set
            if recurrence_pattern.type != "none":
                today = datetime.date.today()
                next_date = calculate_next_occurrence(today, recurrence_pattern)
                data["next_occurrence"] = next_date.isoformat() if next_date else None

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

        For recurring tasks, automatically creates the next instance with the same
        title, description, priority, and tags, but with updated dates.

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

        # Mark current task as complete
        success = self._storage.update(task_id, {"completed": True})
        if not success:
            raise TaskNotFoundError(task_id)

        # Check if task has recurrence pattern
        if task.recurrence_pattern and task.recurrence_pattern.type != "none":
            # Calculate next occurrence
            today = datetime.date.today()
            next_date = calculate_next_occurrence(today, task.recurrence_pattern)

            if next_date:
                # Clone task for next instance
                new_task_data = {
                    "title": task.title,
                    "description": task.description,
                    "priority": task.priority,
                    "tags": task.tags.copy() if task.tags else [],
                    "completed": False,
                    "recurrence_pattern": task.recurrence_pattern,
                    "next_occurrence": next_date.isoformat(),
                    "parent_task_id": task_id,
                }

                # Copy due date and reminder fields if they exist
                if hasattr(task, 'due_date') and task.due_date:
                    new_task_data["due_date"] = task.due_date
                if hasattr(task, 'reminders') and task.reminders:
                    new_task_data["reminders"] = task.reminders.copy()
                if hasattr(task, 'reminder_sent') and task.reminder_sent:
                    new_task_data["reminder_sent"] = task.reminder_sent.copy()

                # Create next instance
                self._storage.create(new_task_data)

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

    def filter_overdue_tasks(self) -> list[Task]:
        """Filter and return all overdue tasks.

        Returns:
            List of overdue tasks.
        """
        all_tasks = self.list_tasks()
        return self._storage.filter_overdue(all_tasks)

    def filter_upcoming_tasks(self, hours: int = 24) -> list[Task]:
        """Filter and return all upcoming tasks (due within specified hours).

        Args:
            hours: Number of hours to consider as 'upcoming' (default: 24).

        Returns:
            List of upcoming tasks.
        """
        all_tasks = self.list_tasks()
        return self._storage.filter_upcoming(all_tasks, hours)

    def filter_tasks_without_due_date(self) -> list[Task]:
        """Filter and return all tasks without a due date.

        Returns:
            List of tasks without due dates.
        """
        all_tasks = self.list_tasks()
        return self._storage.filter_no_due_date(all_tasks)

    def sort_tasks_by_due_date(self, descending: bool = False) -> list[Task]:
        """Sort all tasks by due date.

        Args:
            descending: If True, sort from latest to earliest due date. If False, earliest to latest.

        Returns:
            List of tasks sorted by due date.
        """
        all_tasks = self.list_tasks()
        return self._storage.sort_by_due_date(all_tasks, descending)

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
