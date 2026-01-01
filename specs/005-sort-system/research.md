# Research: Multi-Criteria Task Sorting

## Summary
This research focuses on implementing a flexible multi-criteria sorting system that integrates with existing filter/search functionality and supports both CLI and interactive menu interfaces.

## Key Decisions

### Decision 1: Sort Implementation Approach
- **Status**: Decided
- **Decision**: Use Python's built-in `sorted()` with custom key functions for each sort criterion, with stable sorting enabled by default
- **Rationale**: Python's `sorted()` is stable (preserves relative order for equal values), efficient (Timsort algorithm), and simple to use. Custom key functions allow flexible sorting logic for each criterion.
- **Alternatives Considered**:
  - Manual quicksort implementation (Rejected: Unnecessary complexity, Python's built-in is faster and tested)
  - Pandas DataFrame sorting (Rejected: Over-engineered for in-memory lists, adds heavy dependency)
  - SQL ORDER BY simulation (Rejected: Overkill for in-memory data)

### Decision 2: Sort State Management
- **Status**: Decided
- **Decision**: Reuse the FilterState pattern from Phase 2B - add `sort_by` and `sort_order` fields to the same state object
- **Rationale**: Sorting and filtering are complementary operations that should be managed together. Simplifies state management and follows DRY principle.
- **Alternatives Considered**:
  - Separate SortState class (Rejected: Creates duplicate state management logic)
  - Global sort variables (Rejected: Less clean, harder to test)
  - Pass sort params through all functions (Rejected: Increases function complexity)

### Decision 3: Priority Sorting Logic
- **Status**: Decided
- **Decision**: Map priority to numeric values (high=3, medium=2, low=1) for logical sorting, with reverse=True for descending
- **Rationale**: Numeric mapping enables consistent sort behavior and intuitive high→low ordering. Already implemented in Phase 2A sort_by_priority.
- **Alternatives Considered**:
  - Alphabetical priority sorting (Rejected: "high" < "low" alphabetically is counterintuitive)
  - Enum with __lt__ comparator (Rejected: More complex than simple numeric mapping)

### Decision 4: Timestamp Sorting Strategy
- **Status**: Decided
- **Decision**: Store timestamps as ISO 8601 strings, sort lexicographically (ISO strings are naturally sortable)
- **Rationale**: ISO 8601 format (YYYY-MM-DDTHH:MM:SS) sorts correctly as strings. Avoids datetime parsing overhead during sort operations.
- **Alternatives Considered**:
  - Parse to datetime objects for sorting (Rejected: Unnecessary overhead, ISO strings sort correctly)
  - Store as Unix timestamps (Rejected: Breaks human readability in data model)

### Decision 5: Stable Sort with ID Tiebreaker
- **Status**: Decided
- **Decision**: Use Python's stable sort, which automatically maintains insertion order for equal values. ID serves as natural tiebreaker since tasks are stored in ID order.
- **Rationale**: Stable sorting is built into Python's sorted(). Since tasks are stored in ID-ascending order in the list, stable sort naturally uses ID as secondary sort criterion.
- **Alternatives Considered**:
  - Explicit composite key (e.g., lambda task: (task.priority, task.id)) (Rejected: Unnecessary since stable sort achieves this)
  - Random tiebreaker (Rejected: Non-deterministic, poor UX)

### Decision 6: Sort Pipeline Integration
- **Status**: Decided
- **Decision**: Apply sorting as the final step after filtering and searching: `tasks → filter → search → sort`
- **Rationale**: Sorting only the final result set is more efficient than sorting then filtering. Matches user mental model (narrow down, then organize).
- **Alternatives Considered**:
  - Sort before filtering (Rejected: Wastes computation sorting tasks that will be filtered out)
  - Sort between filter and search (Rejected: Arbitrary, no benefit)

### Decision 7: Menu Integration Approach
- **Status**: Decided
- **Decision**: Add "Sort Tasks" menu option similar to "Filter Tasks" with sub-menu for criterion and order selection
- **Rationale**: Consistent with existing filter UI pattern. Users already understand the sub-menu navigation model.
- **Alternatives Considered**:
  - Separate menu options for each criterion (Rejected: Clutters menu, 10+ new options)
  - Inline sort widgets (Rejected: CLI doesn't support rich UI)
  - Keyboard shortcuts (Rejected: Complex to implement, discoverability issues)

## Findings

**Existing Infrastructure:**
- TaskStorage already has `sort_by_priority()` method from Phase 2A
- FilterState pattern from Phase 2B provides state management model
- handle_view_tasks() already applies filters, can extend to apply sorting
- CLI parser already handles optional flags (--filter, --search), can add --sort/--order

**Implementation Complexity:**
- **Low**: Sorting logic - Python built-in sorted() with key functions
- **Low**: State management - Extend existing FilterState dataclass
- **Medium**: Menu UI - New sub-menu similar to filter menu
- **Low**: CLI integration - Add flags to parser

**Performance Considerations:**
- In-memory sorting of small task lists (<10,000 tasks) is negligible (<1ms)
- Timsort is O(n log n) worst case, O(n) for nearly sorted data
- No caching needed - sort on demand is sufficient for this scale

## Implementation Notes

**Sort Key Functions:**
```python
# Priority: Map to numeric (already implemented in Phase 2A)
priority_map = {"high": 3, "medium": 2, "low": 1}
key=lambda t: priority_map.get(t.priority.lower(), 0)

# Timestamps: ISO 8601 strings sort correctly as-is
key=lambda t: t.created_at  # or t.updated_at

# Title: Case-insensitive alphabetical
key=lambda t: t.title.lower()

# ID: Direct numeric comparison
key=lambda t: t.id
```

**Reverse Logic:**
- ascending: reverse=False (default)
- descending: reverse=True

**Edge Cases Handled:**
- Empty list: sorted([]) returns []
- None values: Use get() with default 0 for priority, empty string "" for title
- Equal values: Stable sort maintains ID order automatically
