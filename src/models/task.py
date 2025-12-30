"""Task entity model for the todo CLI application."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    """Represents a single todo item.

    Attributes:
        id: Unique identifier (assigned by service layer on creation)
        title: Short descriptive text for the task (1-200 characters)
        description: Detailed information about the task (1-1000 characters)
        completed: Boolean indicating if the task is done (default: False)
        created_at: Timestamp when the task was created (auto-set)
    """

    title: str
    description: str
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None
