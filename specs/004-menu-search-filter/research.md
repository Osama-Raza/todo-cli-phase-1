# Research: Interactive Menu Search & Filter

## Summary
This research focuses on adding session-based filter state management to the interactive menu, leveraging the search and filter methods already implemented in Phase 2A.

## Key Decisions

### Decision 1: FilterState Management
- **Status**: Decided
- **Decision**: Use a module-level `FilterState` dataclass in `menu.py` to maintain session state across menu interactions.
- **Rationale**: Simple and effective for single-user CLI application. No need for complex state management libraries.
- **Alternatives Considered**:
  - Global dictionary (Rejected: Less type-safe and harder to reason about)
  - Pass state through all functions (Rejected: Too much refactoring of existing menu code)

### Decision 2: Filter Display Strategy
- **Status**: Decided
- **Decision**: Create a `format_active_filters()` helper function that builds a human-readable string of active filters, displayed above the task list.
- **Rationale**: Clear visual separation between filters and results. Easy to maintain.

### Decision 3: Menu Structure
- **Status**: Decided
- **Decision**: Add new menu options: "Search Tasks", "Filter Tasks", and "Clear Filters" to the existing `MENU_OPTIONS` list.
- **Rationale**: Integrates naturally with the existing arrow-key navigation system.

### Decision 4: Backend Integration
- **Status**: Decided
- **Decision**: Reuse all existing methods from `task_storage.py` (already implemented in Phase 2A). No new backend code needed.
- **Rationale**: Backend is complete; this is purely a UI enhancement.

## Findings
- All search/filter methods exist: `search()`, `filter_by_priority()`, `filter_by_tag()`, `filter_by_status()`
- Menu already has arrow-key navigation infrastructure
- Only need to add: FilterState dataclass, new menu handlers, and state-aware view logic
