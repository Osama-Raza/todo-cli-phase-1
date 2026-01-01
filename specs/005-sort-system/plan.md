# Implementation Plan: Multi-Criteria Task Sorting

**Branch**: `005-sort-system` | **Date**: 2025-12-30 | **Spec**: [specs/005-sort-system/spec.md](spec.md)
**Input**: Feature specification from `/specs/005-sort-system/spec.md`

## Summary
Implement multi-criteria sorting for tasks with support for 5 sort criteria (priority, created_at, updated_at, title, id), both ascending and descending order, integrated with existing filter/search functionality. Sorting will reuse the FilterState pattern from Phase 2B and apply as the final step in the data pipeline.

## Technical Context

**Language/Version**: Python 3.13
**Primary Dependencies**: UV (package manager), readchar (menu navigation)
**Storage**: In-memory (reusing existing TaskStorage)
**Testing**: Pytest
**Target Platform**: CLI/Interactive
**Project Type**: Single project
**Performance Goals**: Sort operations <1ms for typical task lists (<10,000 items)
**Constraints**: Maintain backward compatibility (default ID ascending), integrate with existing filter/search pipeline
**Scale/Scope**: Single-user CLI application with interactive menu

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **AI-First**: Exclusive use of Claude Code? (Principle I)
- [x] **Clean Architecture**: Separation of concerns maintained? (Principle II)
- [x] **Data Integrity**: Phase II metadata (priority, tags, timestamps) included? (Principle VI)
- [x] **Backward Compatibility**: Phase I logic preserved? (Constraint)
- [x] **Intelligence Strategy**: Subagents/Skills leveraged? (Principle V)
- [x] **Quality**: Type hints & docstrings included? (Principle III)
- [x] **TDD**: Tests planned for failure-first development? (Principle IV)

## Project Structure

### Documentation (this feature)

```text
specs/005-sort-system/
├── spec.md              # Requirements
├── plan.md              # This file
├── research.md          # Sort implementation decisions
├── data-model.md        # FilterState extension with sort fields
└── tasks.md             # Implementation tasks (not yet created)
```

### Source Code (repository root)

```text
src/
├── cli/
│   ├── menu.py          # Extend FilterState, add handle_set_sort(), update handle_view_tasks()
│   └── parser.py        # Add --sort and --order flags
├── services/
│   └── task_storage.py  # Add sort() method with key functions
└── models/
    └── task.py          # No changes (already has all sort fields)

tests/
├── integration/
│   └── test_sorting.py  # New test file for sort scenarios
└── unit/
    ├── test_menu.py     # Extend for sort state management
    └── test_storage.py  # Extend for sort methods
```

**Structure Decision**: Single project structure. Only `menu.py`, `parser.py`, and `task_storage.py` need updates - all other infrastructure exists from Phase 2A/2B.

## Implementation Strategy

### Phase 1: Extend FilterState and Add Sort Backend
- Extend FilterState dataclass in `menu.py` with `sort_by` and `sort_order` fields
- Add `format_active_sort()` helper function (similar to `format_active_filters()`)
- Update `initialize_filter_state()` to include sort fields
- Add generic `sort()` method to TaskStorage with key function mapping
- Implement key functions for each sort criterion (priority, dates, title, id)

### Phase 2: Interactive Menu Integration
- Create `handle_set_sort()` function with sub-menu for criterion and order selection
- Add "Sort Tasks" menu option
- Add "Clear Sort" menu option (resets sort_by to None)
- Update `handle_view_tasks()` to apply sorting after filters/search
- Display active sort criteria using `format_active_sort()`

### Phase 3: CLI Integration
- Add `--sort` flag to list command parser (choices: priority, created_at, updated_at, title, id)
- Add `--order` flag to list command parser (choices: asc, desc)
- Update CLI list handler to apply sorting when flags present
- Ensure CLI and menu use same TaskStorage.sort() method for consistency

### Phase 4: Edge Cases and Polish
- Handle None/missing values in sort key functions
- Validate sort criteria (show error for invalid values)
- Test stable sorting behavior (ID as tiebreaker)
- Test combined filter+search+sort operations
- Update user documentation

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |

All changes follow existing patterns and maintain clean architecture.
