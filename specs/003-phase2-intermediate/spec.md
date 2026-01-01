# Feature Specification: Phase II - Intermediate Level

**Feature Branch**: `003-phase2-intermediate`
**Created**: 2025-12-30
**Status**: Draft
**Input**: User description: "Create spec for Phase II - Intermediate Level... (detailed features provided)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Task Metadata & Persistence (Priority: P1)

As a user, I want my tasks to track priority, tags, and timestamps so that I can organize my work more effectively.

**Why this priority**: Foundational for all other Phase II features (filtering, sorting, searching).

**Independent Test**: Can be tested by adding a task with priority and tags, then verifying the stored metadata includes these fields and correctly generated timestamps.

**Acceptance Scenarios**:

1. **Given** an empty task list, **When** I run `add "Buy milk" "Grocery store" --priority high --tags shopping`, **Then** a task is created with ID 1, priority "high", tags ["shopping"], and current timestamps.
2. **Given** task 1 exists, **When** I run `update 1 --priority medium`, **Then** the priority changes to "medium" and `updated_at` is refreshed.

---

### User Story 2 - Search & Filtering (Priority: P2)

As a user, I want to quickly find specific tasks by keyword or attributes like priority and tags.

**Why this priority**: Essential for productivity when the task list grows.

**Independent Test**: Can be tested by running `search` or `list --filter` commands and verifying that only the expected matching tasks are displayed.

**Acceptance Scenarios**:

1. **Given** tasks with various priorities and tags, **When** I run `list --filter-priority high --filter-tag work`, **Then** only tasks matching BOTH criteria are shown.
2. **Given** a task with title "Project Meeting", **When** I run `search "meeting"`, **Then** the "Project Meeting" task is displayed regardless of case.

---

### User Story 3 - Sorting & Organization (Priority: P3)

As a user, I want to view my tasks in a specific order (e.g., by priority or creation date) to help me decide what to work on next.

**Why this priority**: Enhances usability but depends on the existence of the metadata (P1).

**Independent Test**: Can be tested by listing tasks with different sort flags and verifying the output order matches the requested logic.

**Acceptance Scenarios**:

1. **Given** multiple tasks, **When** I run `list --sort priority --order desc`, **Then** tasks are listed from "high" to "low" priority.
2. **Given** multiple tasks, **When** I run `list --sort created_at --order asc`, **Then** tasks are listed from oldest to newest.

---

### Edge Cases

- **Empty Search Results**: How does the system handle a search or filter that returns no results? (Expected: Display a "No matching tasks found" message).
- **Invalid Tags/Priority**: What happens if a user provides an unsupported priority (e.g., "urgent") or empty tags? (Expected: Validation error via `validation_agent`).
- **Mixed Case Search**: Does searching "MEETING" find "meeting"? (Expected: Yes, search MUST be case-insensitive).
- **Multiple Identical Tags**: Does adding duplicate tags to a task result in duplicates in the list? (Expected: System should deduplicate tags).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support three priority levels: `high`, `medium`, `low`, with `medium` as default.
- **FR-002**: System MUST allow multiple tags per task.
- **FR-003**: System MUST automatically generate `created_at` and `updated_at` timestamps for every task.
- **FR-004**: System MUST support case-insensitive keyword search across title AND description.
- **FR-005**: System MUST allow combining multiple filters (status, priority, tags).
- **FR-006**: System MUST support sorting by `priority`, `created_at`, and `title`.
- **FR-007**: System MUST maintain full backward compatibility with Phase I tasks (providing default values if migration is needed).
- **FR-008**: System MUST support listing all unique tags currently in use across all tasks.

### Key Entities

- **Task**:
  - `id`: Unique integer identifier.
  - `title`: String task name.
  - `description`: Optional string details.
  - `completed`: Boolean status.
  - `priority`: Enum (high, medium, low).
  - `tags`: List of strings.
  - `created_at`: ISO 8601 UTC timestamp.
  - `updated_at`: ISO 8601 UTC timestamp.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can filter a list of 100 tasks by two criteria (e.g., priority and tag) in under 1 second.
- **SC-002**: 100% of tasks created or updated have valid ISO timestamps.
- **SC-003**: Keyword search returns correct results for partial matches in both title and description.
- **SC-004**: Sorting by priority correctly follows the logical order (High > Medium > Low) rather than alphabetical order.
- **SC-005**: System refuses invalid priority values with a descriptive error message 100% of the time.
