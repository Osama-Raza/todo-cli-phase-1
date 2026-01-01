"""Task entity model for the todo CLI application."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class RecurrencePattern:
    """Represents a recurrence schedule configuration for a task.

    Attributes:
        type: Recurrence type ("daily", "weekly", "monthly", "yearly", "none")
        interval: Recurrence interval (every N days/weeks/months/years, default: 1)
        weekdays: For weekly recurrence - list of weekday numbers (0=Mon through 6=Sun)
        day_of_month: For monthly recurrence - day number (1-31) or -1 for "last day"
        month: For yearly recurrence - month number (1-12)
        day_of_year: For yearly recurrence - day number within the month
    """

    type: str
    interval: int = 1
    weekdays: Optional[list[int]] = None
    day_of_month: Optional[int] = None
    month: Optional[int] = None
    day_of_year: Optional[int] = None


@dataclass
class Task:
    """Represents a single todo item.

    Attributes:
        id: Unique identifier (assigned by service layer on creation)
        title: Short descriptive text for the task (1-200 characters)
        description: Detailed information about the task (1-1000 characters)
        completed: Boolean indicating if the task is done (default: False)
        priority: Priority level (high, medium, low - default: medium)
        tags: List of category labels for organization (default: empty list)
        created_at: ISO 8601 UTC timestamp when the task was created (auto-set)
        updated_at: ISO 8601 UTC timestamp when the task was last modified (auto-set)
        due_date: ISO 8601 UTC timestamp when the task is due (default: None)
        reminders: List of reminder configurations (time offsets before due date, default: empty list)
        reminder_sent: List of ISO timestamps of sent reminders (default: empty list)
        recurrence_pattern: Recurrence schedule configuration (None for one-time tasks)
        next_occurrence: ISO 8601 date of next scheduled instance (calculated field)
        parent_task_id: ID of original recurring task for tracking task chains
    """

    title: str
    description: str
    completed: bool = False
    priority: str = "medium"
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    due_date: Optional[str] = None
    reminders: list[dict] = field(default_factory=list)
    reminder_sent: list[str] = field(default_factory=list)
    recurrence_pattern: Optional[RecurrencePattern] = None
    next_occurrence: Optional[str] = None
    parent_task_id: Optional[int] = None
    id: Optional[int] = None
