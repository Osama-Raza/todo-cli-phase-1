# Implementation Plan: Recurring Tasks System

**Branch**: `006-recurring-tasks` | **Date**: 2025-12-31 | **Spec**: [specs/006-recurring-tasks/spec.md](spec.md)
**Input**: Feature specification from `/specs/006-recurring-tasks/spec.md`

## Summary
Implement automatic task recurrence system supporting daily, weekly, monthly, and yearly patterns. When recurring tasks are completed, the system automatically generates the next instance with calculated due dates. Includes comprehensive edge case handling for month-end dates, leap years, and multiple weekday patterns.

## Technical Context

**Language/Version**: Python 3.13
**Primary Dependencies**: UV (package manager), python-dateutil (for relativedelta), readchar (menu navigation)
**Storage**: In-memory (extending existing TaskStorage)
**Testing**: Pytest (with dedicated recurrence calculation tests)
**Target Platform**: CLI/Interactive
**Project Type**: Single project
**Performance Goals**: Instance generation <1ms, date calculations <1ms
**Constraints**: Maintain backward compatibility (all existing tasks default to non-recurring), no background processes
**Scale/Scope**: Single-user CLI application with automatic task generation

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
specs/006-recurring-tasks/
├── spec.md              # Requirements
├── plan.md              # This file
├── research.md          # Recurrence implementation decisions
├── data-model.md        # RecurrencePattern and Task extensions
└── tasks.md             # Implementation tasks (not yet created)
```

### Source Code (repository root)

```text
src/
├── models/
│   └── task.py          # Extend with recurrence_pattern, next_occurrence, parent_task_id
├── services/
│   ├── task_storage.py  # Update create/update to handle recurrence fields
│   ├── task_service.py  # Modify complete_task() for instance generation
│   └── validation.py    # Add validate_recurrence_pattern()
├── lib/
│   └── recurrence_engine.py  # NEW - Date calculation module
└── cli/
    ├── menu.py          # Add recurrence prompts, display indicator
    └── parser.py        # Add --recurrence flags (optional for MVP)

tests/
├── unit/
│   ├── test_recurrence_engine.py  # NEW - Comprehensive date calc tests
│   ├── test_task_service.py       # Extend for recurrence generation
│   └── test_validation.py         # Extend for recurrence validation
└── integration/
    └── test_recurring_tasks.py    # NEW - End-to-end recurrence tests
```

**Structure Decision**: Single project structure. New `recurrence_engine.py` module for date calculations. Extend existing Task model and services.

## Implementation Strategy

### Phase 1: Data Model & Storage
- Create RecurrencePattern dataclass in `src/models/task.py`
- Extend Task dataclass with `recurrence_pattern`, `next_occurrence`, `parent_task_id` fields (all default to None)
- Update TaskStorage.create() in `src/services/task_storage.py` to handle new fields
- Update TaskStorage.update() to handle recurrence field updates
- Ensure backward compatibility: existing tasks auto-get None values

### Phase 2: Recurrence Calculation Engine
- Create `src/lib/recurrence_engine.py` module
- Implement `calculate_next_occurrence(current_date, recurrence_pattern)` main function
- Implement helper for daily: `_calc_daily(current_date, interval)`
- Implement helper for weekly: `_calc_weekly(current_date, interval, weekdays)`
- Implement helper for monthly: `_calc_monthly(current_date, interval, day_of_month)`
- Implement helper for yearly: `_calc_yearly(current_date, interval, month, day)`
- Handle edge cases: month-end adjustment, leap years, invalid dates
- Add comprehensive unit tests for all patterns and edge cases

### Phase 3: Validation
- Add `validate_recurrence_pattern(pattern: RecurrencePattern)` to `src/services/validation.py`
- Validate type is in valid set
- Validate interval >= 1
- Validate weekdays (0-6, non-empty list) for weekly
- Validate day_of_month (1-31 or -1) for monthly
- Validate month (1-12) and day (1-31) for yearly
- Add validation tests

### Phase 4: Task Generation on Completion
- Modify `complete_task()` in `src/services/task_service.py`
- After marking task complete, check if recurrence_pattern exists
- If recurring: calculate next_occurrence using recurrence_engine
- Clone task: same title/description/priority/tags, fresh timestamps, completed=False
- Set parent_task_id to original task ID
- Create new task via storage.create()
- Return both completed task and new instance info

### Phase 5: Interactive Menu Updates
- Update `handle_add_task()` in `src/cli/menu.py` with recurrence prompts
- Update `handle_update_task()` to allow editing recurrence
- Create `handle_stop_recurrence()` to remove recurrence from task
- Display recurring indicator (🔄) in `handle_view_tasks()`
- Show next_occurrence date in task list (new column or inline)

### Phase 6: Display & Filtering
- Add recurring indicator (🔄) to task display formatting
- Add next_occurrence column to task list output
- Add `--filter-recurring` flag to CLI (optional, enhances MVP)
- Add filter option in interactive menu for recurring tasks only
- Add sort by next_occurrence (leverages existing sort infrastructure)

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| New dependency (python-dateutil) | Robust month/year arithmetic with edge cases | Manual date math is error-prone for month-end/leap years |

**Justification**: python-dateutil.relativedelta handles complex date arithmetic correctly (e.g., "add 1 month to Jan 31" → Feb 28/29). Manual implementation would require extensive edge case handling and testing. This is a lightweight, well-tested library (standard in Python ecosystem).
