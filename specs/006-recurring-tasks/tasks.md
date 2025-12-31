---

description: "Task list for recurring tasks system implementation"
---

# Tasks: Recurring Tasks System

**Input**: Design documents from `/specs/006-recurring-tasks/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md

**Tests**: Tests ARE required per Constitution Principle IV (Test-First Development). Tests will be written FIRST and must FAIL before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths assume single project structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install dependencies and create RecurrencePattern dataclass

- [X] T001 Install python-dateutil dependency using UV package manager (run: uv add python-dateutil)
- [X] T002 Create RecurrencePattern dataclass in src/models/task.py with fields: type, interval, weekdays, day_of_month, month, day_of_year
- [X] T003 Extend Task dataclass in src/models/task.py with fields: recurrence_pattern (RecurrencePattern | None = None), next_occurrence (str | None = None), parent_task_id (int | None = None)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core recurrence calculation engine that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create src/lib/recurrence_engine.py module with import datetime, calendar, dateutil.relativedelta
- [X] T005 [P] Implement _calc_daily(current_date, interval) helper function in src/lib/recurrence_engine.py that returns current_date + timedelta(days=interval)
- [X] T006 [P] Implement _calc_weekly(current_date, interval, weekdays) helper function in src/lib/recurrence_engine.py that finds next occurrence of target weekday + interval weeks
- [X] T007 [P] Implement _calc_monthly(current_date, interval, day_of_month) helper function in src/lib/recurrence_engine.py using relativedelta with month-end handling
- [X] T008 [P] Implement _calc_yearly(current_date, interval, month, day) helper function in src/lib/recurrence_engine.py using relativedelta with leap year handling
- [X] T009 Implement calculate_next_occurrence(current_date, recurrence_pattern) main function in src/lib/recurrence_engine.py that dispatches to appropriate helper based on pattern.type
- [X] T010 Add validate_recurrence_pattern(pattern) function in src/services/validation.py with type-specific validation rules
- [X] T011 Update TaskStorage.create() in src/services/task_storage.py to handle recurrence_pattern, next_occurrence, parent_task_id fields
- [X] T012 Update TaskStorage.update() in src/services/task_storage.py to handle recurrence field updates

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Basic Daily Recurrence (Priority: P1) 🎯 MVP

**Goal**: Enable daily recurring tasks that auto-generate next instance on completion

**Independent Test**: Create task with "Every 1 day" recurrence, complete it, verify new instance created for tomorrow with same title/description

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T013 [P] [US1] Create test_recurrence_engine.py in tests/unit/ with test cases for daily calculations (1 day, 3 days, edge cases)
- [X] T014 [P] [US1] Add test_daily_recurrence_generation() to tests/unit/test_task_service.py that verifies next instance creation on completion
- [X] T015 [P] [US1] Add test_validate_daily_recurrence() to tests/unit/test_validation.py for daily pattern validation

### Implementation for User Story 1

- [X] T016 [US1] Modify complete_task() in src/services/task_service.py to check for recurrence_pattern after marking complete
- [X] T017 [US1] Add next instance generation logic in complete_task() in src/services/task_service.py: calculate next_occurrence, clone task, create via storage
- [X] T018 [US1] Update handle_add_task() in src/cli/menu.py to prompt for daily recurrence (yes/no, interval)
- [X] T019 [US1] Add recurring indicator (🔄) to task display in handle_view_tasks() in src/cli/menu.py for tasks with recurrence_pattern
- [X] T020 [US1] Add next_occurrence column to task list display in handle_view_tasks() in src/cli/menu.py

**Checkpoint**: At this point, User Story 1 should be fully functional - daily recurring tasks work end-to-end ✅

---

## Phase 4: User Story 2 - Weekly and Custom Interval Recurrence (Priority: P2)

**Goal**: Extend recurrence to support weekly patterns with specific weekdays and custom intervals

**Independent Test**: Create task with "Every Monday" recurrence, complete it, verify next Monday instance created. Test "Every Mon/Wed/Fri" multi-day pattern.

### Tests for User Story 2

- [ ] T021 [P] [US2] Add test cases for weekly calculations to tests/unit/test_recurrence_engine.py (single day, multiple days, interval weeks)
- [ ] T022 [P] [US2] Add test_weekly_recurrence_generation() to tests/unit/test_task_service.py
- [ ] T023 [P] [US2] Add test_validate_weekly_recurrence() to tests/unit/test_validation.py for weekday validation

### Implementation for User Story 2

- [ ] T024 [US2] Update handle_add_task() in src/cli/menu.py to add weekly recurrence prompts (weekday selection, interval)
- [ ] T025 [US2] Update handle_update_task() in src/cli/menu.py to allow editing recurrence pattern with weekly options
- [ ] T026 [US2] Add helper function format_recurrence_display() in src/cli/menu.py to show "Repeats every Monday" or "Repeats Mon/Wed/Fri"

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - daily and weekly recurrence functional

---

## Phase 5: User Story 3 - Monthly and Yearly Recurrence (Priority: P3)

**Goal**: Add monthly and yearly recurrence patterns for long-term recurring tasks

**Independent Test**: Create monthly task "1st of every month", complete it, verify next month instance. Create yearly task "January 1st", verify next year instance.

### Tests for User Story 3

- [ ] T027 [P] [US3] Add test cases for monthly calculations to tests/unit/test_recurrence_engine.py (specific day, last day, month-end edge cases)
- [ ] T028 [P] [US3] Add test cases for yearly calculations to tests/unit/test_recurrence_engine.py (regular date, leap year Feb 29)
- [ ] T029 [P] [US3] Add test_monthly_yearly_generation() to tests/unit/test_task_service.py
- [ ] T030 [P] [US3] Add test_validate_monthly_yearly_recurrence() to tests/unit/test_validation.py

### Implementation for User Story 3

- [ ] T031 [US3] Update handle_add_task() in src/cli/menu.py to add monthly recurrence prompts (day of month or last day)
- [ ] T032 [US3] Update handle_add_task() in src/cli/menu.py to add yearly recurrence prompts (month and day selection)
- [ ] T033 [US3] Update format_recurrence_display() in src/cli/menu.py to show monthly/yearly patterns

**Checkpoint**: All recurrence types (daily, weekly, monthly, yearly) should now be functional

---

## Phase 6: User Story 4 - Manage Recurrence Patterns (Priority: P4)

**Goal**: Allow users to edit or remove recurrence from existing tasks

**Independent Test**: Edit task's recurrence from daily to weekly, complete it, verify weekly pattern used. Remove recurrence, complete task, verify no new instance.

### Tests for User Story 4

- [ ] T034 [P] [US4] Add test_edit_recurrence_pattern() to tests/unit/test_task_service.py
- [ ] T035 [P] [US4] Add test_remove_recurrence_pattern() to tests/unit/test_task_service.py
- [ ] T036 [P] [US4] Add test_stop_recurrence_no_generation() to tests/unit/test_task_service.py

### Implementation for User Story 4

- [ ] T037 [US4] Enhance handle_update_task() in src/cli/menu.py to fully support editing all recurrence fields
- [ ] T038 [US4] Create handle_stop_recurrence() function in src/cli/menu.py that sets recurrence_pattern to None and next_occurrence to None
- [ ] T039 [US4] Add "Stop Recurrence" menu option to MENU_OPTIONS in src/cli/menu.py with handler=handle_stop_recurrence

**Checkpoint**: All user stories should now be independently functional - complete recurrence management

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T040 [P] Create integration test file tests/integration/test_recurring_tasks.py with end-to-end scenarios for all recurrence types
- [ ] T041 Add error handling in complete_task() in src/services/task_service.py for recurrence calculation failures
- [ ] T042 Add docstrings to all new functions in src/lib/recurrence_engine.py following Google style
- [ ] T043 Add docstrings to validate_recurrence_pattern() and new menu functions following existing style
- [ ] T044 Add filter by recurring tasks in handle_filter_tasks() in src/cli/menu.py as new filter option
- [ ] T045 Add --filter-recurring flag to list command parser in src/cli/parser.py (optional CLI enhancement)
- [ ] T046 Add sort by next_occurrence support by extending TaskStorage.sort() in src/services/task_storage.py
- [ ] T047 Test all edge cases: leap years, month-end dates, multiple weekdays, duplicate prevention, early completion

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Can start after Foundational - Extends US1 but independently testable
  - User Story 3 (P3): Can start after Foundational - Extends recurrence types, independently testable
  - User Story 4 (P4): Depends on US1-US3 (needs all recurrence types to be editable)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent from US1
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent from US1/US2
- **User Story 4 (P4)**: Depends on US1 T016-T017 completion (needs recurrence generation logic to test editing)

### Within Each User Story

- **User Story 1**: Tests (T013-T015) in parallel [P], then implementation T016-T017 (sequential - same service), then menu updates T018-T020
- **User Story 2**: Tests (T021-T023) in parallel [P], then implementation T024-T026
- **User Story 3**: Tests (T027-T030) in parallel [P], then implementation T031-T033
- **User Story 4**: Tests (T034-T036) in parallel [P], then implementation T037-T039

### Parallel Opportunities

- **Phase 1 Setup**: T002 and T003 can run in parallel after T001 (both modify task.py but different sections)
- **Phase 2 Foundational**: T005-T008 (4 helper functions) can run in parallel [P], then T009 (dispatcher), then T010 (validation), then T011-T012 (storage)
- **All Test Tasks**: Within each user story, all test tasks are parallelizable [P]
- **User Stories**: US1, US2, US3 can all run in parallel after Foundational (independent recurrence types)

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Create test_recurrence_engine.py with daily test cases"
Task: "Add test_daily_recurrence_generation() to test_task_service.py"
Task: "Add test_validate_daily_recurrence() to test_validation.py"

# Then implement sequentially:
Task: "Modify complete_task() to check for recurrence_pattern"
Task: "Add next instance generation logic in complete_task()"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T012) - CRITICAL
3. Complete Phase 3: User Story 1 (T013-T020)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP = daily recurrence!)
3. Add User Story 2 → Test independently → Deploy/Demo (+ weekly)
4. Add User Story 3 → Test independently → Deploy/Demo (+ monthly/yearly)
5. Add User Story 4 → Test independently → Deploy/Demo (+ management)
6. Polish phase → Final refinements
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T012)
2. Once Foundational is done:
   - Developer A: User Story 1 (T013-T020)
   - Developer B: User Story 2 (T021-T026) - parallel with A
   - Developer C: User Story 3 (T027-T033) - parallel with A & B
3. After US1-US3 complete:
   - Developer D: User Story 4 (T034-T039)
4. All developers: Polish phase together

---

## Notes

- [P] tasks = different files or independent functions, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- TDD approach: Tests written and FAILING before implementation
- New module: src/lib/recurrence_engine.py for date calculations
- Dependency: python-dateutil required for robust date arithmetic
- Backward compatible: all new Task fields default to None
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, breaking existing task functionality

---

## Task Summary

- **Total Tasks**: 47
- **Setup Phase**: 3 tasks
- **Foundational Phase**: 9 tasks
- **User Story 1 (Daily)**: 8 tasks (3 tests + 5 implementation)
- **User Story 2 (Weekly)**: 6 tasks (3 tests + 3 implementation)
- **User Story 3 (Monthly/Yearly)**: 7 tasks (4 tests + 3 implementation)
- **User Story 4 (Management)**: 6 tasks (3 tests + 3 implementation)
- **Polish Phase**: 8 tasks
- **Parallel Opportunities**: 19 tasks marked [P]
- **MVP Scope**: Phases 1-3 (20 tasks) = Daily recurring tasks with auto-generation
