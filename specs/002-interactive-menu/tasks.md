# Tasks: Interactive CLI Menu

**Input**: Design documents from `/specs/002-interactive-menu/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, quickstart.md
**Clarifications Resolved**: Menu uses arrow key navigation with readchar library; Task ID input via typing

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Dependencies)

**Purpose**: Add required dependencies for interactive menu

- [ ] T001 Add readchar dependency via `uv add readchar` for cross-platform arrow key detection

---

## Phase 2: Foundational (Mode Detection)

**Purpose**: Core infrastructure that enables interactive menu mode

**CRITICAL**: Must complete before user story implementation

- [ ] T002 [P] Modify main() in `src/cli/parser.py` to detect no-arguments state and route to interactive menu
- [ ] T003 [P] Create `src/cli/menu.py` with run_interactive_menu() main loop function
- [ ] T004 [P] Implement show_menu() function in `src/cli/menu.py` with visual selection indicator

**Checkpoint**: Foundation ready - menu can display, arrow keys work

---

## Phase 3: User Story 1 - Interactive Menu Display (Priority: P1) 🎯 MVP

**Goal**: Users see interactive menu with arrow key navigation when running `todo` without arguments

**Independent Test**: Run `uv run todo` and verify menu displays with 7 options, arrow keys navigate, Enter selects

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T005 [P] [US1] Unit test for show_menu() in `tests/unit/test_menu.py` (visual indicator, option rendering)
- [ ] T006 [P] [US1] Unit test for run_interactive_menu() in `tests/unit/test_menu.py` (loop starts, Ctrl+C handling)

### Implementation for User Story 1

- [ ] T007 [US1] Implement get_keypress() in `src/cli/menu.py` using readchar for arrow key detection
- [ ] T008 [US1] Implement handle_keypress() in `src/cli/menu.py` with up/down navigation and wrapping
- [ ] T009 [US1] Implement wait_for_enter() in `src/cli/menu.py` for pause functionality

**Checkpoint**: At this point, User Story 1 should be fully functional - menu displays and navigates with arrow keys

---

## Phase 4: User Story 2 - Menu-Driven Add Task (Priority: P1)

**Goal**: Users can add tasks through the interactive menu by typing title and description

**Independent Test**: Select "Add Task", type title/description, verify task appears in list

### Tests for User Story 2

- [ ] T010 [P] [US2] Unit test for handle_add_task() in `tests/unit/test_menu.py` (validation, success message)
- [ ] T011 [P] [US2] Integration test for add workflow in `tests/integration/test_menu.py` (full add flow)

### Implementation for User Story 2

- [ ] T012 [US2] Implement handle_add_task() in `src/cli/menu.py` with title/description prompts
- [ ] T013 [US2] Add input validation for title (1-200 chars) and description (1-1000 chars) in menu

**Checkpoint**: User Story 2 complete - tasks can be added via menu

---

## Phase 5: User Story 3 - Menu-Driven View Tasks (Priority: P1)

**Goal**: Users can view all tasks through the interactive menu

**Independent Test**: Select "View All Tasks", verify tasks display with ID, status, and title

### Tests for User Story 3

- [ ] T014 [P] [US3] Unit test for handle_view_tasks() in `tests/unit/test_menu.py` (empty state, table format)
- [ ] T015 [P] [US3] Integration test for view workflow in `tests/integration/test_menu.py` (view with/without tasks)

### Implementation for User Story 3

- [ ] T016 [US3] Implement handle_view_tasks() in `src/cli/menu.py` reusing existing list formatting

**Checkpoint**: User Story 3 complete - tasks can be viewed via menu

---

## Phase 6: User Story 4 - Menu-Driven Task Operations (Priority: P2)

**Goal**: Users can update, delete, and mark tasks complete/incomplete through the menu

**Independent Test**: Select each operation, type task ID, verify state change

### Tests for User Story 4

- [ ] T017 [P] [US4] Unit test for handle_update_task() in `tests/unit/test_menu.py` (ID input, validation)
- [ ] T018 [P] [US4] Unit test for handle_delete_task() in `tests/unit/test_menu.py` (removal, error handling)
- [ ] T019 [P] [US4] Unit test for handle_complete/uncomplete in `tests/unit/test_menu.py` (status toggle)

### Implementation for User Story 4

- [ ] T020 [US4] Implement handle_update_task() in `src/cli/menu.py` with ID and new values prompts
- [ ] T021 [US4] Implement handle_delete_task() in `src/cli/menu.py` with ID prompt and confirmation
- [ ] T022 [US4] Implement handle_complete_task() in `src/cli/menu.py` with ID prompt
- [ ] T023 [US4] Implement handle_uncomplete_task() in `src/cli/menu.py` with ID prompt

**Checkpoint**: User Story 4 complete - all task operations work via menu

---

## Phase 7: User Story 5 - Menu Exit (Priority: P1)

**Goal**: Users can exit the menu cleanly with exit code 0

**Independent Test**: Select "Exit" or press Ctrl+C, verify program exits with code 0

### Tests for User Story 5

- [ ] T024 [P] [US5] Test exit behavior in `tests/unit/test_menu.py` (exit code 0, Ctrl+C handling)

### Implementation for User Story 5

- [ ] T025 [US5] Implement exit logic in run_interactive_menu() returning 0 on option 7 or Ctrl+C

**Checkpoint**: User Story 5 complete - clean exit works

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements and validation

- [ ] T026 Run all tests via `uv run pytest --cov=src --cov-report=term-missing` and fix failures
- [ ] T027 [P] Add docstrings and type hints to all public functions in `src/cli/menu.py`
- [ ] T028 Update README.md with interactive menu usage examples
- [ ] T029 Validate quickstart.md commands work end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-7)**: All depend on Foundational phase completion
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies - **MVP base**
- **User Story 2 (P1)**: Can start after Foundational - Depends on US1 (needs menu display)
- **User Story 3 (P1)**: Can start after Foundational - Depends on US1 (needs menu display)
- **User Story 4 (P2)**: Can start after Foundational - Depends on US1, US2 (needs menu + add)
- **User Story 5 (P1)**: Can start after Foundational - Depends on US1 (needs menu loop)

### Within Each User Story

- Tests written before implementation
- Menu display functions before operation handlers
- Story complete before moving to polish

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, US1-US3 can start in parallel
- Tests for a user story marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Unit test for show_menu() in tests/unit/test_menu.py"
Task: "Unit test for run_interactive_menu() in tests/unit/test_menu.py"

# Launch all implementations for User Story 1 together:
Task: "Implement get_keypress() in src/cli/menu.py using readchar"
Task: "Implement show_menu() in src/cli/menu.py with visual indicator"
Task: "Implement handle_keypress() in src/cli/menu.py with navigation"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (add readchar)
2. Complete Phase 2: Foundational (menu display, mode detection)
3. Complete Phase 3: User Story 1 (menu navigation)
4. **STOP and VALIDATE**: Test menu display and navigation independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (menu display + navigation) → Test independently
3. Add User Story 2 (add task) → Test independently
4. Add User Story 3 (view tasks) → Test independently
5. Add User Story 4 (update/delete/complete) → Test independently
6. Add User Story 5 (exit) → Test independently
7. Add Polish → Final release

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (navigation)
   - Developer B: User Story 2 (add task)
   - Developer C: User Story 3 (view tasks)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- New dependency: readchar library for cross-platform arrow key detection
