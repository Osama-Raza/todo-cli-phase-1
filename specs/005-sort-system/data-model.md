# Data Model: Multi-Criteria Task Sorting

## Entities

### FilterState (Extended from Phase 2B)

**Decision**: Extend the existing FilterState dataclass to include sorting fields rather than create a separate SortState class.

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `search_keyword` | `str \| None` | Keyword for search filtering (existing) | None |
| `filter_priority` | `str \| None` | Priority level filter (existing) | None |
| `filter_tag` | `str \| None` | Tag name filter (existing) | None |
| `filter_status` | `bool \| None` | Completion status filter (existing) | None |
| **`sort_by`** | **`str \| None`** | **Sort criterion (priority, created_at, updated_at, title, id)** | **None** |
| **`sort_order`** | **`str`** | **Sort direction (asc or desc)** | **"asc"** |

**New Fields Rationale:**
- `sort_by`: Determines which field to sort by. None means default (ID ascending)
- `sort_order`: Controls ascending vs descending. Defaults to "asc" for intuitive behavior

**Valid Values:**
- `sort_by`: "priority" | "created_at" | "updated_at" | "title" | "id" | None
- `sort_order`: "asc" | "desc"

## Invariants & Principles

### Sort Behavior

**Default Sort (No sort specified):**
- When `sort_by` is None, tasks are displayed in ID ascending order
- This preserves backward compatibility with existing behavior

**Sort Priority:**
- Sorting always happens AFTER filtering and searching
- Pipeline: tasks → filter → search → sort
- Only tasks that pass filters are sorted

**Stable Sorting:**
- Python's built-in sorted() is stable (maintains relative order for equal values)
- Since tasks are stored in ID order, ID acts as automatic tiebreaker
- No explicit secondary sort needed

**Edge Case Handling:**
- **Empty list**: Sorting empty list returns empty list (no error)
- **None/missing values**: Treated as lowest priority in sort
  - Priority: unmapped values → 0 (sorts before low=1)
  - Strings: None → "" (sorts before "A")
  - Timestamps: None → "" (sorts before any valid date)

### State Management

**Session Scope (Interactive Menu):**
- Sort state persists throughout menu session
- Cleared only when:
  - User selects "Clear Sort" option
  - Menu exits (state destroyed)
- Survives other operations (add, update, delete, complete)

**Command Scope (CLI):**
- Sort applied once per command
- State not persisted between CLI invocations

### Integration with Filters

**Combined State:**
FilterState now holds both filtering AND sorting preferences:
```python
# Example: Filter by high priority, then sort by created date descending
filter_state = FilterState(
    filter_priority="high",    # Filter criteria
    sort_by="created_at",       # Sort criterion
    sort_order="desc"           # Sort direction
)
```

**Application Order:**
1. Apply search filter (if search_keyword set)
2. Apply priority filter (if filter_priority set)
3. Apply tag filter (if filter_tag set)
4. Apply status filter (if filter_status set)
5. Apply sorting (if sort_by set)

## State Transitions

```
[Menu Start] → FilterState(all None, sort_order="asc")

[User sets sort] → sort_by updated, sort_order set

[View Tasks] →
    tasks = get_all_tasks()
    tasks = apply_filters(tasks)  # existing
    tasks = apply_search(tasks)   # existing
    tasks = apply_sort(tasks)     # NEW

[Clear Sort] → sort_by=None, sort_order="asc"

[Menu Exit] → FilterState destroyed
```

## Sort Key Mappings

### Priority Sorting
```python
priority_map = {
    "high": 3,
    "medium": 2,
    "low": 1,
    None: 0  # Missing priority sorts first
}
# Sort: sorted(tasks, key=lambda t: priority_map.get(t.priority.lower(), 0), reverse=(order=="desc"))
```

### Timestamp Sorting
```python
# ISO 8601 strings sort correctly lexicographically
# Sort: sorted(tasks, key=lambda t: t.created_at or "", reverse=(order=="desc"))
```

### Title Sorting
```python
# Case-insensitive alphabetical
# Sort: sorted(tasks, key=lambda t: (t.title or "").lower(), reverse=(order=="desc"))
```

### ID Sorting
```python
# Direct numeric comparison
# Sort: sorted(tasks, key=lambda t: t.id or 0, reverse=(order=="desc"))
```

## Display Format

When sort is active (sort_by is not None), display above task list:

```
Active Sort: [Criterion] ([Direction])
```

Examples:
- `Active Sort: Priority (Descending)`
- `Active Sort: Created Date (Ascending)`
- `Active Sort: Title (Ascending)`

When combined with filters:
```
Active Filters: Priority=high, Tag=work
Active Sort: Created Date (Descending)
```
