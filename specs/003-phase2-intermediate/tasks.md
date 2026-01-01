# Tasks: Phase II - Intermediate Level (Phase 2A: Priorities)

**Input**: Design documents from `/specs/003-phase2-intermediate/`
**Prerequisites**: plan.md, spec.md, data-model.md

**Organization**: Tasks follow the Priority-First strategy: Model → Validation → Storage → CLI → Menu → Testing.

## Phase 1: Setup

- [x] T001 Verify project environment and existing Phase I code paths

## Phase 2: Foundational (Metadata & Timestamps)

- [x] T002 Update `Task` model with `priority`, `created_at`, and `updated_at` in `src/models/task.py`
- [x] T003 Implement automatic timestamp generation in `src/models/task.py`
- [x] T004 Ensure backward compatibility for existing tasks in `src/services/task_storage.py`

## Phase 3: User Story 1 - Priority System (Priority: P1)

**Goal**: Implement logical priority (High, Medium, Low) across the application.

### Tests for User Story 1
- [ ] T005 [P] [US1] Create unit tests for priority validation in `tests/unit/test_validation.py`
- [ ] T006 [P] [US1] Create unit tests for priority persistence in `tests/unit/test_storage.py`

### Implementation for User Story 1
- [x] T007 [US1] Extend validation to validate priority values in `src/services/validation.py`
- [x] T008 [US1] Update task_service and task_storage to persist and retrieve priority
- [x] T009 [P] [US1] Extend CLI parser to parse `--priority` and `--tags` flags in `src/cli/parser.py`
- [x] T010 [US1] Update CLI add/update/list handlers in `src/cli/parser.py`
- [x] T011 [US1] Update `menu.py` interactive handlers for priority and tags input in `src/cli/menu.py`
- [x] T012 [P] [US1] Add color coding for priorities in CLI output in `src/lib/colors.py`
- [x] T013 [US1] Implement filter by priority in `src/services/task_storage.py`
- [x] T014 [US1] Implement sort by priority (logical order) in `src/services/task_storage.py`

## Phase 4: Polish

- [ ] T015 Update documentation with new priority flags and sorting/filtering options
- [ ] T016 [P] Run all tests and verify SC-004 (Logical Priority Sort) passes

---

## Dependencies & Execution Order

1. **Foundational (Phase 2)**: MUST be complete before US1 (Phase 3).
2. **Implementation Order**: T007 (Validation) → T008 (Storage) → T010 (CLI).
3. **Menu Update**: T011 depends on T007 and T010.
4. **Sort/Filter**: T013/T014 depend on T008.

## Parallel Execution Examples

```bash
# Run validation and storage tests in parallel
Task: "Create unit tests for priority validation in tests/unit/test_validation.py"
Task: "Create unit tests for priority persistence in tests/unit/test_storage.py"

# Independent CLI extensions
Task: "Extend cli_parser_agent to parse --priority flag in src/agents/cli_parser_agent.py"
Task: "Add color coding for priorities in CLI output in src/cli/view.py"
```
