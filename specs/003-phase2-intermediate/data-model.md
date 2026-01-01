# Data Model: Phase II - Intermediate Level

## Entities

### Task (Updated)

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `id` | `int` | Unique identifier | Auto-increment, Positive |
| `title` | `str` | Task summary | 1-200 chars, Non-empty |
| `description` | `str` | Detailed info | Optional |
| `completed` | `bool` | Status | Default: False |
| `priority` | `str` | Priority level | Must be: high, medium, low. Default: medium |
| `tags` | `list[str]`| Category labels | List of alphanumeric strings |
| `created_at` | `str` | ISO UTC timestamp | Read-only after creation |
| `updated_at` | `str` | ISO UTC timestamp | Auto-refreshed on update |

## Invariants & Principles
- **Backwards Compatibility**: Tasks from Phase I that lack Phase II metadata MUST be initialized with:
  - `priority`: "medium"
  - `tags`: []
  - `created_at`: Creation/Load time
  - `updated_at`: Creation/Load time
- **Unique Tags**: Tags are stored as a set/list of unique strings (no duplicates per task).
- **Logical Priority**: Sort order is High (3) > Medium (2) > Low (1).
