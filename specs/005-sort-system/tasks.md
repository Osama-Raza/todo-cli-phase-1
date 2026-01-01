---

description: "Task list for multi-criteria task sorting implementation"
---

# Tasks: Multi-Criteria Task Sorting

**Input**: Design documents from `/specs/005-sort-system/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md

**Tests**: Tests are NOT explicitly requested in the feature specification, so test tasks are EXCLUDED from this task list per the template guidelines.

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

**Purpose**: Extend FilterState with sorting fields and create helper functions

- [X] T001 Extend FilterState dataclass in src/cli/menu.py by adding sort_by (str | None = None) and sort_order (str = "asc") fields
- [X] T002 Update initialize_filter_state() in src/cli/menu.py to initialize sort_by=None and sort_order="asc"
- [X] T003 Create format_active_sort() helper function in src/cli/menu.py that returns human-readable sort display string or empty string if no sort active

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core sorting infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Add sort() method to TaskStorage in src/services/task_storage.py with parameters: tasks, sort_by, sort_order
- [X] T005 [P] Implement priority sort key function in TaskStorage.sort() using numeric mapping (high=3, medium=2, low=1)
- [X] T006 [P] Implement created_at sort key function in TaskStorage.sort() using ISO string comparison
- [X] T007 [P] Implement updated_at sort key function in TaskStorage.sort() using ISO string comparison
- [X] T008 [P] Implement title sort key function in TaskStorage.sort() using case-insensitive comparison
- [X] T009 [P] Implement id sort key function in TaskStorage.sort() using numeric comparison
- [X] T010 Add key function mapping logic in TaskStorage.sort() to dispatch to correct key function based on sort_by parameter
- [X] T011 Add reverse parameter handling in TaskStorage.sort() based on sort_order (asc=False, desc=True)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Basic Sort Selection (Priority: P1) 🎯 MVP

**Goal**: Enable users to sort tasks by any criterion with ascending/descending order in CLI and see sorted results

**Independent Test**: Run `python cli.py list --sort priority --order desc` and verify high priority tasks appear first. Test all 5 sort criteria with both orders.

### Implementation for User Story 1

- [X] T012 [P] [US1] Add --sort argument to list command parser in src/cli/parser.py with choices=[priority, created_at, updated_at, title, id]
- [X] T013 [P] [US1] Add --order argument to list command parser in src/cli/parser.py with choices=[asc, desc] default=asc
- [X] T014 [US1] Update handle_list() in src/cli/parser.py to apply sorting using TaskStorage.sort() when --sort flag is present
- [X] T015 [US1] Add sort display logic in handle_list() in src/cli/parser.py to show "Sorted by: [criterion] ([direction])" when non-default sort is active

**Checkpoint**: At this point, User Story 1 should be fully functional - CLI users can sort tasks by any criterion with any order

---

## Phase 4: User Story 2 - Interactive Menu Sort Persistence (Priority: P2)

**Goal**: Add interactive menu sort options that persist throughout the session and integrate with existing filters

**Independent Test**: Launch interactive menu, select "Sort Tasks", choose criterion and order, perform other operations (add/update), view tasks again and verify sort persists.

### Implementation for User Story 2

- [X] T016 [US2] Create handle_set_sort() function in src/cli/menu.py with sub-menu for sort criterion selection (priority, created_at, updated_at, title, id)
- [X] T017 [US2] Add order selection (ascending/descending) to handle_set_sort() sub-menu in src/cli/menu.py
- [X] T018 [US2] Add "Sort Tasks" menu option to MENU_OPTIONS list in src/cli/menu.py with handler=handle_set_sort
- [X] T019 [US2] Update handle_view_tasks() in src/cli/menu.py to apply sorting after filters using TaskStorage.sort() when sort_by is set
- [X] T020 [US2] Update handle_view_tasks() in src/cli/menu.py to display active sort criteria using format_active_sort() above task list

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - CLI and menu both support sorting with menu persistence

---

## Phase 5: User Story 3 - Sort Direction Control (Priority: P3)

**Goal**: Allow users to easily change sort direction and clear sorting to return to default

**Independent Test**: In menu or CLI, apply same sort criterion with different orders and verify task list reverses correctly. Clear sort and verify default ID ascending order.

### Implementation for User Story 3

- [X] T021 [US3] Create handle_clear_sort() function in src/cli/menu.py that resets sort_by to None and sort_order to "asc" with confirmation message
- [X] T022 [US3] Add "Clear Sort" menu option to MENU_OPTIONS list in src/cli/menu.py with handler=handle_clear_sort
- [X] T023 [US3] Add toggle/change direction option in handle_set_sort() menu in src/cli/menu.py to allow switching asc↔desc without re-selecting criterion

**Checkpoint**: All user stories should now be independently functional - complete sort/direction/clear workflow

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T024 Add input validation in handle_set_sort() in src/cli/menu.py for invalid sort choices with user-friendly error messages
- [X] T025 Handle None/missing values in all sort key functions in src/services/task_storage.py using default values (0, "", etc.)
- [X] T026 Add stable sort verification by ensuring ID order is preserved for equal sort values in src/services/task_storage.py
- [X] T027 Test combined filter+search+sort pipeline by verifying correct order of operations in handle_view_tasks() and handle_list()
- [X] T028 Add docstrings to all new functions (handle_set_sort, handle_clear_sort, format_active_sort, TaskStorage.sort) following existing style
- [X] T029 Update format_active_filters() and format_active_sort() display logic in src/cli/menu.py to show both filter and sort on separate lines when both active
- [X] T030 Test edge cases: empty list sorting, invalid sort criteria, missing field values, combined operations

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Depends on User Story 1 (needs TaskStorage.sort() and CLI --sort flags to exist)
  - User Story 3 (P3): Depends on User Story 2 (needs handle_set_sort() to exist for adding toggle)
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Depends on User Story 1 T014 being complete (needs TaskStorage.sort() method)
- **User Story 3 (P3)**: Depends on User Story 2 T016-T017 being complete (needs handle_set_sort() to add toggle)

### Within Each User Story

- **User Story 1**: T012 and T013 can run in parallel [P], then T014 (needs args), then T015
- **User Story 2**: T016 and T017 sequential (order selection in same function), T018 after handlers, T019-T020 sequential (same function)
- **User Story 3**: T021 and T023 can be done in parallel [P], then T022

### Parallel Opportunities

- **Phase 1 Setup**: All three tasks are sequential (modify same FilterState)
- **Phase 2 Foundational**: T005-T009 can run in parallel [P] (different key functions), T004 first (method structure), T010-T011 after (dispatch logic)
- **User Story 1**: T012 and T013 can run in parallel (different args in parser)
- **User Story 3**: T021 and T023 are independent functions (can parallel)

---

## Parallel Example: User Story 1

```bash
# Launch CLI parser updates in parallel:
Task: "Add --sort argument to list command parser"
Task: "Add --order argument to list command parser"

# Then update handler sequentially:
Task: "Update handle_list() to apply sorting"
Task: "Add sort display logic in handle_list()"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T011) - CRITICAL
3. Complete Phase 3: User Story 1 (T012-T015)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Polish phase → Final refinements
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T011)
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T015)
3. After US1 complete:
   - Developer B: User Story 2 (T016-T020)
4. After US2 complete:
   - Developer C: User Story 3 (T021-T023)
5. All developers: Polish phase together

**Note**: US2 and US3 have dependencies on earlier stories, so parallel development is limited

---

## Notes

- [P] tasks = different files or independent functions, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- All sorting logic centralized in TaskStorage.sort() for reuse
- FilterState extended (not replaced) to maintain compatibility with Phase 2B filters
- Sort applies after filter/search pipeline for efficiency
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, breaking existing filter/search functionality

---

## Task Summary

- **Total Tasks**: 30
- **Setup Phase**: 3 tasks
- **Foundational Phase**: 8 tasks
- **User Story 1**: 4 tasks
- **User Story 2**: 5 tasks
- **User Story 3**: 3 tasks
- **Polish Phase**: 7 tasks
- **Parallel Opportunities**: 7 tasks marked [P]
- **MVP Scope**: Phases 1-3 (15 tasks) = CLI sorting with all 5 criteria
