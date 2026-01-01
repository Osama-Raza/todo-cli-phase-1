# Data Model: Task Due Dates and Notification Reminders

## Overview
This document defines the data model enhancements for implementing due date functionality and notification reminders in the task management system.

## Enhanced Task Entity

### Fields

#### Core Fields (existing)
- **id**: `Optional[int]` - Unique identifier assigned by service layer on creation
- **title**: `str` - Short descriptive text for the task (1-200 characters)
- **description**: `str` - Detailed information about the task (1-1000 characters)
- **completed**: `bool` - Boolean indicating if the task is done (default: False)
- **priority**: `str` - Priority level (high, medium, low - default: medium)
- **tags**: `list[str]` - List of category labels for organization (default: empty list)
- **created_at**: `str` - ISO 8601 UTC timestamp when the task was created (auto-set)
- **updated_at**: `str` - ISO 8601 UTC timestamp when the task was last modified (auto-set)

#### New Due Date Fields
- **due_date**: `Optional[str]` - ISO 8601 UTC timestamp when the task is due (default: None)
  - Format: "YYYY-MM-DDTHH:MM:SS.ssssss+HH:MM" or similar ISO format
  - Null when no due date is set
  - Used for overdue/upcoming status calculations

- **reminders**: `list[dict]` - List of reminder configurations (default: empty list)
  - Each dict contains:
    - `time_before`: `int` - Number of minutes before due date to send reminder
    - `type`: `str` - Type of reminder ("predefined" or "custom")
    - `sent`: `bool` - Whether this reminder has been sent (default: False)
    - `sent_at`: `Optional[str]` - ISO timestamp when reminder was sent (if sent)
    - `created_at`: `str` - ISO timestamp when reminder was created

- **reminder_sent**: `list[str]` - List of ISO timestamps of sent reminders (default: empty list)
  - Tracks all reminder timestamps that have been sent for this task
  - Prevents duplicate notifications

#### Recurring Task Fields (existing)
- **recurrence_pattern**: `Optional[RecurrencePattern]` - Recurrence schedule configuration (None for one-time tasks)
- **next_occurrence**: `Optional[str]` - ISO 8601 date of next scheduled instance (calculated field)
- **parent_task_id**: `Optional[int]` - ID of original recurring task for tracking task chains

## RecurrencePattern Entity (existing)

### Fields
- **type**: `str` - Recurrence type ("daily", "weekly", "monthly", "yearly", "none")
- **interval**: `int` - Recurrence interval (every N days/weeks/months/years, default: 1)
- **weekdays**: `Optional[list[int]]` - For weekly recurrence - list of weekday numbers (0=Mon through 6=Sun)
- **day_of_month**: `Optional[int]` - For monthly recurrence - day number (1-31) or -1 for "last day"
- **month**: `Optional[int]` - For yearly recurrence - month number (1-12)
- **day_of_year**: `Optional[int]` - For yearly recurrence - day number within the month

## Due Date Status Categories

### Overdue Status
- A task is **overdue** if: `due_date` exists AND `due_date` < current time AND `completed` is False

### Upcoming Status
- A task is **upcoming** if: `due_date` exists AND current time <= `due_date` <= (current time + 24 hours)

### Normal Status
- A task is **normal** if: `due_date` exists AND `due_date` > (current time + 24 hours)

### No Due Date Status
- A task has **no due date** if: `due_date` is None

## Validation Rules

### Due Date Validation
1. If `due_date` is not None, it must be a valid ISO 8601 datetime string
2. `due_date` can be in the past (for tracking overdue tasks)
3. If `due_date` is set, it should be timezone-aware (preferably UTC)

### Reminder Validation
1. Each reminder in `reminders` list must have:
   - `time_before` as a positive integer (minutes before due date)
   - `type` as either "predefined" or "custom"
   - `sent` as a boolean
2. `time_before` values must be less than the time between task creation and due date
3. Multiple reminders are allowed for the same task

### Data Integrity Constraints
1. When a task is marked as completed, all pending reminders are cancelled
2. When `due_date` is updated, reminder status should be reset appropriately
3. `created_at` and `updated_at` must be ISO 8601 format timestamps
4. `reminder_sent` entries must be ISO 8601 format timestamps

## State Transitions

### Due Date State Changes
- No Due Date → Has Due Date: When due date is first set
- Has Due Date → No Due Date: When due date is removed
- Due Date Updated: When due date is changed (may affect reminder schedule)

### Reminder State Changes
- Reminder Created: Added to `reminders` list with `sent: False`
- Reminder Sent: `sent` changed to True, timestamp added to `reminder_sent`
- Reminder Reset: When due date is updated, `sent` may be reset to False

## Relationships
- Task (1) → (0..n) Reminders: One task can have multiple reminder configurations
- Task (1) → (0..1) RecurrencePattern: One task can have one recurrence pattern