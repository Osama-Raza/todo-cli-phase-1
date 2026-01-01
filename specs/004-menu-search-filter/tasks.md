---

description: "Task list for interactive menu search and filter enhancement"
---

# Tasks: Interactive Menu Search & Filter

**Input**: Design documents from `/specs/004-menu-search-filter/`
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

**Purpose**: Create FilterState infrastructure and helper functions

- [X] T001 Create FilterState dataclass at top of src/cli/menu.py with fields: search_keyword, filter_priority, filter_tag, filter_status (all Optional)
- [X] T002 Initialize module-level filter_state variable set to None at top of src/cli/menu.py
- [X] T003 Create format_active_filters() helper function in src/cli/menu.py that returns human-readable string of active filters or empty string if none

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create initialize_filter_state() function in src/cli/menu.py to reset filter_state to all None values
- [X] T005 Update run_interactive_menu() in src/cli/menu.py to call initialize_filter_state() at menu start

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Interactive Search & Filter Menu (Priority: P1) 🎯 MVP

**Goal**: Add interactive search and filter options to menu so users can filter tasks without exiting to command line

**Independent Test**: Launch interactive menu, select "Search Tasks" and enter keyword, verify only matching tasks are displayed. Select "Filter Tasks", choose priority, verify only tasks with that priority are displayed.

### Implementation for User Story 1

- [X] T006 [P] [US1] Create handle_search_tasks() function in src/cli/menu.py that prompts for keyword and updates filter_state.search_keyword
- [X] T007 [P] [US1] Create handle_filter_tasks() function in src/cli/menu.py with sub-menu for priority/status/tag selection and updates filter_state fields accordingly
- [X] T008 [US1] Add "Search Tasks" menu option to MENU_OPTIONS list in src/cli/menu.py with handler=handle_search_tasks
- [X] T009 [US1] Add "Filter Tasks" menu option to MENU_OPTIONS list in src/cli/menu.py with handler=handle_filter_tasks
- [X] T010 [US1] Update handle_view_tasks() in src/cli/menu.py to apply active filters using TaskStorage methods (search, filter_by_priority, filter_by_tag, filter_by_status)

**Checkpoint**: At this point, User Story 1 should be fully functional - users can search and filter tasks from the interactive menu

---

## Phase 4: User Story 2 - Filter State Visibility (Priority: P2)

**Goal**: Display active filters above task list so users understand which filters are applied

**Independent Test**: Apply filters (search + priority), select "View All Tasks", verify filter state header displays above task list showing "Active Filters: Search='keyword', Priority=high"

### Implementation for User Story 2

- [X] T011 [US2] Update handle_view_tasks() in src/cli/menu.py to call format_active_filters() and display result above task list if filters are active
- [X] T012 [US2] Add empty results message in handle_view_tasks() in src/cli/menu.py: "No tasks match your search/filter criteria" when filtered list is empty

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - users can search/filter and see which filters are active

---

## Phase 5: User Story 3 - Clear Filters (Priority: P3)

**Goal**: Allow users to easily clear all filters and return to viewing all tasks

**Independent Test**: Apply multiple filters, select "Clear All Filters" option, verify all tasks are displayed and no filter header is shown

### Implementation for User Story 3

- [X] T013 [US3] Create handle_clear_filters() function in src/cli/menu.py that calls initialize_filter_state() and displays confirmation message
- [X] T014 [US3] Add "Clear All Filters" menu option to MENU_OPTIONS list in src/cli/menu.py with handler=handle_clear_filters

**Checkpoint**: All user stories should now be independently functional - complete search/filter/clear workflow

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T015 Add input validation in handle_filter_tasks() in src/cli/menu.py for invalid priority/tag values with user-friendly error messages
- [X] T016 Handle empty search keyword in handle_search_tasks() in src/cli/menu.py by treating as no filter
- [X] T017 Add docstrings to all new functions in src/cli/menu.py following existing style
- [X] T018 Test edge cases: no tasks, no matching tasks, invalid filter inputs, empty search

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Depends on User Story 1 (T010 must be complete to add filter display)
  - User Story 3 (P3): Can start after Foundational - No dependencies on other stories
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Depends on User Story 1 T010 being complete (needs handle_view_tasks to apply filters before adding display)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- **User Story 1**: T006 and T007 can run in parallel [P], then T008-T009 in parallel, then T010 (needs handlers)
- **User Story 2**: Sequential - T011 depends on US1 T010, T012 depends on T011
- **User Story 3**: T013 before T014 (need handler before menu option)

### Parallel Opportunities

- **Phase 1 Setup**: All three tasks can run in parallel (T001, T002, T003 are independent)
- **Phase 2 Foundational**: T004 before T005 (sequential)
- **User Story 1**: T006 and T007 can run in parallel (different handlers)
- **User Story 1**: T008 and T009 can run in parallel (independent menu options)
- **User Story 3**: Can start in parallel with User Story 2 (no dependency between US2 and US3)

---

## Parallel Example: User Story 1

```bash
# Launch handler creation in parallel:
Task: "Create handle_search_tasks() function in src/cli/menu.py"
Task: "Create handle_filter_tasks() function in src/cli/menu.py"

# Then launch menu option additions in parallel:
Task: "Add 'Search Tasks' menu option to MENU_OPTIONS"
Task: "Add 'Filter Tasks' menu option to MENU_OPTIONS"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T005) - CRITICAL
3. Complete Phase 3: User Story 1 (T006-T010)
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

1. Team completes Setup + Foundational together (T001-T005)
2. Once Foundational is done:
   - Developer A: User Story 1 (T006-T010)
   - Developer B: User Story 3 (T013-T014) - can work in parallel with A
3. After US1 complete:
   - Developer C: User Story 2 (T011-T012)
4. All developers: Polish phase together

---

## Notes

- [P] tasks = different files or independent functions, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- All backend methods already exist from Phase 2A - this is UI-only enhancement
- Only one file modified: src/cli/menu.py
- FilterState is module-level and session-scoped (lost on exit)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, breaking existing menu functionality

---

## Task Summary

- **Total Tasks**: 18
- **Setup Phase**: 3 tasks
- **Foundational Phase**: 2 tasks
- **User Story 1**: 5 tasks
- **User Story 2**: 2 tasks
- **User Story 3**: 2 tasks
- **Polish Phase**: 4 tasks
- **Parallel Opportunities**: 6 tasks marked [P]
- **MVP Scope**: Phases 1-3 (10 tasks) = Search and filter from interactive menu
