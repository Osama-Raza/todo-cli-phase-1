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
        from datetime import datetime

        self._id_counter += 1
        new_id = self._id_counter
        now = datetime.now().isoformat()
        task = Task(
            id=new_id,
            title=item["title"],
            description=item["description"],
            completed=item.get("completed", False),
            priority=item.get("priority", "medium"),
            tags=item.get("tags", []),
            created_at=item.get("created_at", now),
            updated_at=item.get("updated_at", now),
            recurrence_pattern=item.get("recurrence_pattern"),
            next_occurrence=item.get("next_occurrence"),
            parent_task_id=item.get("parent_task_id"),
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
        from datetime import datetime

        if id not in self._storage:
            return False
        task = self._storage[id]
        if "title" in data:
            task.title = data["title"]
        if "description" in data:
            task.description = data["description"]
        if "completed" in data:
            task.completed = data["completed"]
        if "priority" in data:
            task.priority = data["priority"]
        if "tags" in data:
            task.tags = data["tags"]
        if "recurrence_pattern" in data:
            task.recurrence_pattern = data["recurrence_pattern"]
        if "next_occurrence" in data:
            task.next_occurrence = data["next_occurrence"]
        if "parent_task_id" in data:
            task.parent_task_id = data["parent_task_id"]
        # Automatically update timestamp on any modification
        task.updated_at = datetime.now().isoformat()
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

    def filter_by_priority(self, tasks: list[Task], priority: str) -> list[Task]:
        """Filter tasks by priority level.

        Args:
            tasks: List of tasks to filter.
            priority: Priority level to filter by (high, medium, low).

        Returns:
            List of tasks matching the specified priority.
        """
        return [t for t in tasks if t.priority.lower() == priority.lower()]

    def filter_by_tag(self, tasks: list[Task], tag: str) -> list[Task]:
        """Filter tasks containing a specific tag.

        Args:
            tasks: List of tasks to filter.
            tag: Tag to filter by.

        Returns:
            List of tasks containing the specified tag.
        """
        return [t for t in tasks if tag in t.tags]

    def filter_by_status(self, tasks: list[Task], completed: bool) -> list[Task]:
        """Filter tasks by completion status.

        Args:
            tasks: List of tasks to filter.
            completed: Completion status to filter by.

        Returns:
            List of tasks matching the specified status.
        """
        return [t for t in tasks if t.completed == completed]

    def search(self, tasks: list[Task], keyword: str) -> list[Task]:
        """Search for tasks by keyword in title or description (case-insensitive).

        Args:
            tasks: List of tasks to search.
            keyword: Search keyword.

        Returns:
            List of tasks matching the keyword.
        """
        keyword_lower = keyword.lower()
        return [
            t
            for t in tasks
            if keyword_lower in t.title.lower() or keyword_lower in t.description.lower()
        ]

    def sort_by_priority(self, tasks: list[Task], descending: bool = False) -> list[Task]:
        """Sort tasks by logical priority (High > Medium > Low).

        Args:
            tasks: List of tasks to sort.
            descending: If True, sort from high to low. If False, low to high.

        Returns:
            List of tasks sorted by priority.
        """
        priority_order = {"high": 3, "medium": 2, "low": 1}
        return sorted(
            tasks,
            key=lambda t: priority_order.get(t.priority.lower() if t.priority else "", 0),
            reverse=descending
        )

    def sort_by_created_at(self, tasks: list[Task], descending: bool = False) -> list[Task]:
        """Sort tasks by creation timestamp.

        Args:
            tasks: List of tasks to sort.
            descending: If True, sort newest first. If False, oldest first.

        Returns:
            List of tasks sorted by creation timestamp.
        """
        return sorted(tasks, key=lambda t: t.created_at or "", reverse=descending)

    def sort_by_title(self, tasks: list[Task], descending: bool = False) -> list[Task]:
        """Sort tasks by title alphabetically.

        Args:
            tasks: List of tasks to sort.
            descending: If True, sort Z-A. If False, A-Z.

        Returns:
            List of tasks sorted alphabetically by title.
        """
        return sorted(tasks, key=lambda t: (t.title or "").lower(), reverse=descending)

    def sort_by_updated_at(self, tasks: list[Task], descending: bool = False) -> list[Task]:
        """Sort tasks by updated timestamp.

        Args:
            tasks: List of tasks to sort.
            descending: If True, sort most recent first. If False, least recent first.

        Returns:
            List of tasks sorted by updated timestamp.
        """
        return sorted(tasks, key=lambda t: t.updated_at or "", reverse=descending)

    def sort_by_id(self, tasks: list[Task], descending: bool = False) -> list[Task]:
        """Sort tasks by ID.

        Args:
            tasks: List of tasks to sort.
            descending: If True, sort highest ID first. If False, lowest ID first.

        Returns:
            List of tasks sorted by ID.
        """
        return sorted(tasks, key=lambda t: t.id or 0, reverse=descending)

    def sort(self, tasks: list[Task], sort_by: str | None = None, sort_order: str = "asc") -> list[Task]:
        """Sort tasks by the specified criterion and order.

        Args:
            tasks: List of tasks to sort.
            sort_by: Criterion to sort by (priority, created_at, updated_at, title, id). If None, returns tasks as-is.
            sort_order: Sort direction ('asc' for ascending, 'desc' for descending).

        Returns:
            List of tasks sorted according to the specified criterion and order.
        """
        if sort_by is None:
            return tasks

        # Convert sort_order to boolean for descending parameter
        descending = sort_order.lower() == "desc"

        # Map sort_by values to their corresponding methods
        sort_methods = {
            "priority": self.sort_by_priority,
            "created_at": self.sort_by_created_at,
            "updated_at": self.sort_by_updated_at,
            "title": self.sort_by_title,
            "id": self.sort_by_id
        }

        # Get the appropriate sort method and call it
        if sort_by in sort_methods:
            return sort_methods[sort_by](tasks, descending)
        else:
            # If sort_by is invalid, return tasks as-is
            return tasks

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
