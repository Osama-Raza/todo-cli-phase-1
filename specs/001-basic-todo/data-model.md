# Data Model: Basic Todo CLI

## Task Entity

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Task:
    """Represents a single todo item."""
    title: str
    description: str
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    id: Optional[int] = None  # Assigned by service layer
```

## Field Specifications

| Field | Type | Constraints | Validation |
|-------|------|-------------|------------|
| `id` | Optional[int] | Auto-incremented, unique | Assigned by service |
| `title` | str | 1-200 characters | Non-empty, max length |
| `description` | str | 1-1000 characters | Non-empty, max length |
| `completed` | bool | Default: False | Toggle via complete/uncomplete |
| `created_at` | datetime | Auto-set on creation | Immutable |

## Storage Schema

```python
# In-memory storage (TaskService)
tasks: dict[int, Task] = {
    # id -> Task mapping for O(1) lookup
}
next_id: int = 1  # Auto-increment counter
```

## Relationships

- **Single entity**: Task (no foreign keys, no relationships)
- **Storage**: Dictionary indexed by task ID

## Validation Rules

### Create Task
- Title must be non-empty
- Title must not exceed 200 characters
- Description must be non-empty
- Description must not exceed 1000 characters

### Update Task
- All create validations apply
- Task must exist (by ID)

### Delete Task
- Task must exist (by ID)

### Toggle Completion
- Task must exist (by ID)
- No other constraints
