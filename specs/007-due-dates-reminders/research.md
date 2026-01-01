# Research: Task Due Dates and Notification Reminders

## Overview
Research and analysis for implementing due date functionality and notification reminders in the task management system. This document covers technical decisions, architectural considerations, and implementation approaches.

## Current State Analysis
- **Task Model**: Already includes `due_date`, `reminders`, and `reminder_sent` fields
- **Reminder Service**: Basic reminder service exists with notification functionality
- **Date Parser**: Date parsing utilities exist with natural language support
- **CLI Integration**: Parser and menu components need enhancement for due date functionality

## Technical Decisions

### 1. Date Storage Format
**Decision**: Use ISO 8601 format for storing due dates in UTC timezone
**Rationale**: Consistent with existing created_at/updated_at fields, timezone-safe, widely supported
**Alternatives considered**:
- Unix timestamp - harder to read/debug
- Local timezone - problematic for multi-timezone scenarios

### 2. Reminder Configuration Structure
**Decision**: Use dictionary-based reminder configuration with time_before and sent tracking
**Rationale**: Flexible, allows for additional metadata like sent timestamps
**Structure**:
```python
{
    "time_before": int,      # minutes before due date
    "type": str,            # "predefined" or "custom"
    "sent": bool,           # whether reminder was sent
    "sent_at": str,         # ISO timestamp when sent (if sent)
    "created_at": str       # ISO timestamp when reminder was created
}
```

### 3. Notification System
**Decision**: Use plyer library for cross-platform system notifications
**Rationale**: Cross-platform compatibility, simple integration
**Alternatives considered**:
- platform-specific solutions - more complex maintenance
- email notifications - overkill for local CLI app

### 4. Date Parsing Strategy
**Decision**: Use dateutil.parser as primary parser with fallback to manual formats
**Rationale**: Handles natural language dates effectively while maintaining format compatibility
**Alternatives considered**:
- Custom parser - reinventing the wheel
- Multiple parsing libraries - dependency bloat

### 5. Timezone Handling
**Decision**: Store all dates in UTC, convert for display based on local timezone
**Rationale**: Consistent with industry standards, handles timezone changes properly
**Implementation**: Use pytz for timezone conversions

## Implementation Gaps Identified
1. **Menu Integration**: Need to add due date prompts to CLI menu
2. **Validation**: Need to add due date and reminder validation
3. **Display Logic**: Need to implement visual indicators for due dates
4. **Filtering/Sorting**: Need to add due date based filtering and sorting
5. **CLI Parsing**: Need to extend parser for due date and reminder flags

## Risk Analysis
1. **Timezone Complexity**: Potential issues with DST transitions
2. **Notification Reliability**: System notifications may not work on all platforms
3. **Performance**: Due date checks could impact performance with large task lists
4. **User Experience**: Complex reminder configuration may confuse users

## Dependencies
- `dateutil` - for natural language date parsing
- `plyer` - for cross-platform notifications
- `pytz` - for timezone handling
- `pytest` - for testing