# Implementation Plan: Interactive Menu Search & Filter

**Branch**: `004-menu-search-filter` | **Date**: 2025-12-30 | **Spec**: [specs/004-menu-search-filter/spec.md](spec.md)
**Input**: Feature specification from `/specs/004-menu-search-filter/spec.md`

## Summary
Enhance the interactive menu with search and filter capabilities by adding menu options, implementing session-based filter state management, and displaying active filters. This leverages the search/filter backend already implemented in Phase 2A.

## Technical Context

**Language/Version**: Python 3.13
**Primary Dependencies**: UV (package manager), readchar (menu navigation)
**Storage**: In-memory (reusing existing TaskStorage methods)
**Testing**: Pytest
**Target Platform**: CLI/Interactive
**Project Type**: Single project
**Performance Goals**: Instant filter application (<100ms)
**Constraints**: Maintain existing menu navigation UX, reuse Phase 2A backend
**Scale/Scope**: Interactive menu enhancement (UI-only changes)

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
specs/004-menu-search-filter/
├── spec.md              # Requirements
├── plan.md              # This file
├── research.md          # State management decisions
├── data-model.md        # FilterState entity
└── tasks.md             # Implementation tasks
```

### Source Code (repository root)

```text
src/
├── cli/
│   └── menu.py          # Add FilterState, new handlers, update view
└── services/
    └── task_storage.py  # Already has search/filter methods (no changes)

tests/
├── integration/
│   └── test_menu_filters.py  # New test file
└── unit/
    └── test_menu.py     # Extend existing tests
```

**Structure Decision**: Single project structure. Only `menu.py` needs updates—all backend methods already exist from Phase 2A.

## Implementation Strategy

### Phase 1: FilterState Infrastructure
- Create `FilterState` dataclass in `menu.py`
- Initialize global filter state at menu start
- Create `format_active_filters()` helper function

### Phase 2: Menu Options
- Add "Search Tasks" menu option → prompts for keyword
- Add "Filter Tasks" menu option → sub-menu for priority/status/tag
- Add "Clear Filters" menu option → resets FilterState

### Phase 3: View Integration
- Update `handle_view_tasks()` to apply active filters
- Display active filters above task list
- Show "No tasks match criteria" for empty results

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
