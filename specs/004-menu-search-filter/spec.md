# Feature Specification: Interactive Menu Search & Filter

**Feature Branch**: `004-menu-search-filter`
**Created**: 2025-12-30
**Status**: Draft
**Input**: User description: "Interactive menu enhancements for search and filter with state persistence"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Interactive Search & Filter Menu (Priority: P1)

As a user using the interactive menu, I want to search and filter tasks without exiting to the command line, so that I can quickly find specific tasks in a user-friendly way.

**Why this priority**: Core enhancement to make existing search/filter features accessible in interactive mode.

**Independent Test**: Can be tested by launching the interactive menu, selecting search/filter options, and verifying that filtered results are displayed correctly.

**Acceptance Scenarios**:

1. **Given** the interactive menu is open, **When** I select "Search Tasks" and enter "meeting", **Then** only tasks containing "meeting" in title or description are displayed.
2. **Given** the interactive menu is open, **When** I select "Filter Tasks" and choose priority "high", **Then** only high-priority tasks are displayed.
3. **Given** I have applied a filter, **When** I navigate to "View All Tasks", **Then** the filter remains active and is shown above the task list.

---

### User Story 2 - Filter State Visibility (Priority: P2)

As a user, I want to see which filters are currently active, so that I understand why certain tasks are or aren't being displayed.

**Why this priority**: Enhances user experience by providing transparency about the current view state.

**Independent Test**: Can be tested by applying filters and verifying that active filter indicators appear above the task list.

**Acceptance Scenarios**:

1. **Given** I have filtered by priority "high" and tag "work", **When** I view tasks, **Then** a header displays "Active Filters: Priority=high, Tag=work".
2. **Given** no filters are active, **When** I view tasks, **Then** no filter header is shown.

---

### User Story 3 - Clear Filters (Priority: P3)

As a user, I want to easily clear all active filters, so that I can quickly return to viewing all tasks.

**Why this priority**: Quality-of-life improvement for filter management.

**Independent Test**: Can be tested by applying filters, selecting "Clear Filters", and verifying all tasks are shown.

**Acceptance Scenarios**:

1. **Given** multiple filters are active, **When** I select "Clear All Filters", **Then** all filters are removed and all tasks are displayed.

---

### Edge Cases

- **No Matching Results**: When search/filter returns no tasks, display "No tasks match your search/filter criteria."
- **Invalid Filter Values**: If user enters an invalid priority or tag, show validation error without crashing.
- **Empty Search**: If user enters empty search keyword, treat as no filter.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Interactive menu MUST provide a "Search Tasks" option that prompts for a keyword.
- **FR-002**: Interactive menu MUST provide a "Filter Tasks" option with sub-menu for priority, status, and tags.
- **FR-003**: System MUST persist filter state throughout the interactive menu session (until cleared or app exits).
- **FR-004**: System MUST display active filters above the task list when viewing tasks.
- **FR-005**: Interactive menu MUST provide a "Clear Filters" option to reset all active filters.
- **FR-006**: Search and filters MUST use the existing backend methods from `task_storage.py`.

### Key Entities

- **FilterState**: Session state object that tracks:
  - `search_keyword`: Optional string for keyword search
  - `filter_priority`: Optional priority level
  - `filter_tag`: Optional tag name
  - `filter_status`: Optional completion status

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can search and filter tasks from the interactive menu without using command-line flags.
- **SC-002**: Active filters remain applied across multiple "View Tasks" selections within the same menu session.
- **SC-003**: Users can identify which filters are active by viewing the displayed filter state.
- **SC-004**: Users can clear all filters with a single menu selection.
