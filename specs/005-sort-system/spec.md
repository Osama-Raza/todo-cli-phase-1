# Feature Specification: Multi-Criteria Task Sorting

**Feature Branch**: `005-sort-system`
**Created**: 2025-12-30
**Status**: Draft
**Input**: User description: "Create spec for Phase 2C - Sort System: Multi-Criteria Sorting with support for priority, created_at, updated_at, title, and id sorting"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Basic Sort Selection (Priority: P1)

As a user, I want to sort my tasks by a single criterion (priority, date, title, or ID), so that I can view my tasks in the most useful order for my current needs.

**Why this priority**: Core sorting functionality - enables users to organize tasks by any criterion. This is the MVP that delivers immediate value.

**Independent Test**: Can be tested by running list command with --sort flag and verifying tasks appear in the correct order. Works independently without filtering or search.

**Acceptance Scenarios**:

1. **Given** I have multiple tasks with different priorities, **When** I sort by priority descending, **Then** high priority tasks appear first, followed by medium, then low
2. **Given** I have tasks created at different times, **When** I sort by created_at ascending, **Then** oldest tasks appear first
3. **Given** I have tasks with various titles, **When** I sort by title ascending, **Then** tasks appear in alphabetical order (A→Z)
4. **Given** I have tasks with different IDs, **When** I sort by ID ascending (default), **Then** tasks appear in numerical ID order

---

### User Story 2 - Interactive Menu Sort Persistence (Priority: P2)

As a user in the interactive menu, I want my sort preference to persist across menu views, so that I don't have to re-apply sorting every time I view my tasks.

**Why this priority**: Enhances interactive menu UX by maintaining sort state during the session, reducing repetitive actions.

**Independent Test**: Can be tested by setting a sort option in the interactive menu, then performing other actions (add, update, complete) and verifying the sort remains active when viewing tasks again.

**Acceptance Scenarios**:

1. **Given** I'm in the interactive menu and have set sort to "priority descending", **When** I add a new task and view all tasks, **Then** the list is still sorted by priority descending
2. **Given** I have active filters and sorting, **When** I view tasks, **Then** filters are applied first, then sorting is applied to the filtered results
3. **Given** I have active sorting, **When** I select "Clear Sort", **Then** tasks return to default ID ascending order

---

### User Story 3 - Sort Direction Control (Priority: P3)

As a user, I want to control whether sorting is ascending or descending, so that I can view data in the order that makes most sense (e.g., newest first vs oldest first).

**Why this priority**: Adds flexibility to sorting - users often want to see both "top priorities" and "lowest priorities" depending on context.

**Independent Test**: Can be tested by applying the same sort criterion with different orders (asc/desc) and verifying the task list reverses correctly.

**Acceptance Scenarios**:

1. **Given** I have tasks sorted by priority descending (high→medium→low), **When** I change to priority ascending, **Then** tasks are reordered to low→medium→high
2. **Given** I have tasks sorted by created_at ascending (oldest→newest), **When** I change to created_at descending, **Then** newest tasks appear first
3. **Given** I'm viewing the CLI with --sort title --order desc, **When** I run the command, **Then** tasks appear in reverse alphabetical order (Z→A)

---

### Edge Cases

- **Empty task list**: When no tasks exist, sorting should not cause errors
- **Equal values**: When multiple tasks have the same sort value (e.g., same priority), maintain stable sort using ID as secondary sort
- **Missing data**: If a field is None/empty, treat it as lowest priority in sort order
- **Combined with filters**: Sorting should work on filtered results - sort only applies to tasks that pass filter criteria
- **Invalid sort criterion**: If user specifies an invalid sort field, show error message listing valid options
- **CLI vs Menu**: Both interfaces should support sorting with consistent behavior

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support sorting tasks by the following criteria: priority, created_at, updated_at, title, id
- **FR-002**: System MUST support both ascending and descending sort order for all sort criteria
- **FR-003**: System MUST use ID ascending as the default sort order when no sort is specified
- **FR-004**: System MUST apply sorting to filtered and searched results (sort happens after filtering)
- **FR-005**: Interactive menu MUST persist sort preference throughout the session until explicitly changed or cleared
- **FR-006**: System MUST display the current sort criterion and direction above the task list when non-default sort is active
- **FR-007**: System MUST provide a "Clear Sort" option in the interactive menu to return to default ID sorting
- **FR-008**: CLI MUST accept --sort and --order flags to specify sorting preferences
- **FR-009**: System MUST use stable sorting (maintain relative order for equal values using ID as tiebreaker)
- **FR-010**: System MUST handle edge cases gracefully (empty list, missing values, invalid criteria)

### Key Entities

- **SortState** (New): Represents the current sorting configuration
  - `sort_by`: The criterion to sort by (priority, created_at, updated_at, title, id)
  - `sort_order`: The direction (ascending or descending)
  - Session-scoped for interactive menu, command-scoped for CLI

- **Task** (Existing): Already has all required fields for sorting
  - `id`: Unique identifier (integer)
  - `priority`: Priority level (high, medium, low)
  - `created_at`: ISO 8601 timestamp string
  - `updated_at`: ISO 8601 timestamp string
  - `title`: Task title (string)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can sort tasks by any of the 5 criteria (priority, created_at, updated_at, title, id) in both CLI and interactive menu
- **SC-002**: Sort preferences persist throughout an interactive menu session (tested by viewing tasks multiple times)
- **SC-003**: Sorting applies correctly to filtered results (100% of filter+sort combinations produce correct order)
- **SC-004**: Users can identify active sort criteria by viewing the display above the task list
- **SC-005**: Default behavior (ID ascending) is maintained when no sort is specified, ensuring backward compatibility
- **SC-006**: All edge cases (empty lists, equal values, missing data) are handled without errors or crashes
