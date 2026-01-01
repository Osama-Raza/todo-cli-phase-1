# Data Model: Interactive Menu Search & Filter

## Entities

### FilterState (New)

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `search_keyword` | `str \| None` | Keyword for search filtering | None |
| `filter_priority` | `str \| None` | Priority level filter (high/medium/low) | None |
| `filter_tag` | `str \| None` | Tag name filter | None |
| `filter_status` | `bool \| None` | Completion status filter | None |

## Invariants & Principles

- **Session Scope**: FilterState exists only during an interactive menu session. When the menu exits, state is lost.
- **Default State**: All filter fields start as `None` (no filters active).
- **Immutability**: Create a new FilterState instance or update fields—do not share state across sessions.
- **Reuse Backend**: FilterState is UI-only. All actual filtering uses existing `TaskStorage` methods.

## State Transitions

```
[Menu Start] → FilterState(all None)
[User sets filter] → FilterState updated
[View Tasks] → Apply active filters from FilterState
[Clear Filters] → FilterState reset to all None
[Menu Exit] → FilterState destroyed
```
