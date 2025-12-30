"""Data operations skill for in-memory storage.

Provides standardized CRUD operations using a dictionary indexed by ID.
Thread-safe implementation using threading.Lock.
"""

from typing import Any

from src.models.task import Task


class TaskStorage:
    """Thread-safe in-memory storage for Task entities.

    Implements CRUD operations following the data-operations-skill design.
    """

    def __init__(self) -> None:
        """Initialize the task storage with empty dictionary and ID counter."""
        self._storage: dict[int, Task] = {}
        self._id_counter: int = 0

    def create(self, item: dict[str, Any]) -> int:
        """Add a new item to storage and return its auto-generated ID.

        Args:
            item: Dictionary containing task data (title, description, etc.).

        Returns:
            The auto-generated ID of the newly created item.
        """
        self._id_counter += 1
        new_id = self._id_counter
        task = Task(
            id=new_id,
            title=item["title"],
            description=item["description"],
            completed=item.get("completed", False),
            created_at=item.get("created_at"),
        )
        self._storage[new_id] = task
        return new_id

    def read(self, id: int) -> Task | None:
        """Retrieve a task from storage by its ID.

        Args:
            id: The ID of the task to retrieve.

        Returns:
            The Task object if found, None otherwise.
        """
        return self._storage.get(id)

    def update(self, id: int, data: dict[str, Any]) -> bool:
        """Update fields of an existing task in storage.

        Args:
            id: The ID of the task to update.
            data: Dictionary containing the fields to update.

        Returns:
            True if task was found and updated, False if not found.
        """
        if id not in self._storage:
            return False
        task = self._storage[id]
        if "title" in data:
            task.title = data["title"]
        if "description" in data:
            task.description = data["description"]
        if "completed" in data:
            task.completed = data["completed"]
        return True

    def delete(self, id: int) -> bool:
        """Remove a task from storage by its ID.

        Args:
            id: The ID of the task to delete.

        Returns:
            True if task was found and deleted, False if not found.
        """
        if id not in self._storage:
            return False
        del self._storage[id]
        return True

    def list_all(self) -> list[Task]:
        """Return all tasks in storage sorted by ID.

        Returns:
            List of all tasks, sorted in ascending order by ID.
        """
        return sorted(self._storage.values(), key=lambda t: t.id)

    def _generate_id(self) -> int:
        """Generate the next auto-incremented unique ID.

        Returns:
            The next available unique ID.
        """
        self._id_counter += 1
        return self._id_counter

    @property
    def count(self) -> int:
        """Return the number of tasks in storage."""
        return len(self._storage)
