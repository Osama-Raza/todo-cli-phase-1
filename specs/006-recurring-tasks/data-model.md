# Data Model: Recurring Tasks System

## Entities

### RecurrencePattern (New)

Represents a recurrence schedule configuration for a task.

| Field | Type | Description | Default | Required For |
|-------|------|-------------|---------|--------------|
| `type` | `str` | Recurrence type: "daily", "weekly", "monthly", "yearly", "none" | "none" | All |
| `interval` | `int` | Recurrence interval (every N days/weeks/months/years) | 1 | All types except "none" |
| `weekdays` | `list[int] \| None` | Weekday numbers (0=Mon, 6=Sun) | None | Weekly only |
| `day_of_month` | `int \| None` | Day of month (1-31, or -1 for last day) | None | Monthly only |
| `month` | `int \| None` | Month number (1-12) | None | Yearly only |
| `day_of_year` | `int \| None` | Day within month for yearly | None | Yearly only |

**Valid Combinations:**
- **type="none"**: No other fields needed (one-time task)
- **type="daily"**: Requires `interval` only
- **type="weekly"**: Requires `interval` and `weekdays` (list with at least 1 day)
- **type="monthly"**: Requires `interval` and `day_of_month` (1-31 or -1)
- **type="yearly"**: Requires `interval`, `month` (1-12), and `day_of_year` (1-31)

### Task (Extended from existing)

| Field | Type | Description | Default | Notes |
|-------|------|-------------|---------|-------|
| **Existing Fields** |
| `id` | `int` | Unique identifier | Auto-assigned | - |
| `title` | `str` | Task title | Required | - |
| `description` | `str` | Task description | Required | - |
| `completed` | `bool` | Completion status | False | - |
| `priority` | `str` | Priority level | "medium" | - |
| `tags` | `list[str]` | Category labels | [] | - |
| `created_at` | `str` | ISO 8601 creation timestamp | Auto-generated | - |
| `updated_at` | `str` | ISO 8601 update timestamp | Auto-generated | - |
| **New Recurring Fields** |
| **`recurrence_pattern`** | **`RecurrencePattern \| None`** | **Recurrence configuration** | **None** | **None = one-time task** |
| **`next_occurrence`** | **`str \| None`** | **ISO 8601 date of next instance** | **None** | **Calculated field** |
| **`parent_task_id`** | **`int \| None`** | **ID of original recurring task** | **None** | **Optional tracking** |

## Invariants & Principles

### Recurrence Behavior

**One-Time Tasks (Default):**
- When `recurrence_pattern` is None, task behaves as before
- Completing task does not generate new instance
- This preserves backward compatibility with all existing tasks

**Recurring Tasks:**
- When `recurrence_pattern` is set, task is recurring
- `next_occurrence` is calculated based on pattern + current date
- Completing task generates new instance and updates `next_occurrence`

**Next Instance Generation Rules:**
1. New task gets same title, description, priority, tags
2. New task has `completed=False`
3. New task has fresh `created_at` and `updated_at` timestamps
4. New task has same `recurrence_pattern`
5. New task has calculated `next_occurrence` for its future iteration
6. New task has `parent_task_id` set to original task's ID (optional tracking)

**Completion Workflow:**
```
[User marks task complete]
  ↓
[Check if recurrence_pattern exists]
  ↓ Yes
[Calculate next_occurrence from pattern]
  ↓
[Clone task with new dates, completed=False]
  ↓
[Store new task instance]
  ↓
[Mark original task as complete]
```

### Date Calculation Rules

**Daily Recurrence:**
```
next_occurrence = current_date + interval days
Example: interval=3 → +3 days from today
```

**Weekly Recurrence:**
```
Find next occurrence of target weekday
Add interval weeks
Example: weekdays=[0,2,4] (Mon/Wed/Fri), interval=1
  - If today is Monday → next is Wednesday
  - If today is Friday → next is Monday (+1 week)
Example: weekdays=[1] (Tuesday), interval=2
  - Next Tuesday, then +2 weeks from that Tuesday
```

**Monthly Recurrence:**
```
Add interval months
Set day to day_of_month (or last day if -1)
Handle edge cases (e.g., Jan 31 + 1 month → Feb 28/29)
Example: day_of_month=15, interval=1 → 15th of next month
Example: day_of_month=-1, interval=1 → Last day of next month
```

**Yearly Recurrence:**
```
Add interval years
Set month and day
Handle leap year edge case (Feb 29 → Feb 28 in non-leap years)
Example: month=1, day_of_year=1, interval=1 → January 1st next year
Example: month=2, day_of_year=29, interval=1 → Feb 29 or 28 depending on leap year
```

### Edge Case Handling

**Month-End Dates:**
- If day_of_month=31 but next month has 30 days → Use day 30
- If day_of_month=31 but next month has 28/29 days → Use day 28/29
- Strategy: `min(day_of_month, calendar.monthrange(year, month)[1])`

**Leap Years:**
- If yearly recurrence on Feb 29 → Adjust to Feb 28 in non-leap years
- Strategy: Check `calendar.isleap(year)` before setting Feb 29

**Multiple Weekdays:**
- For weekly recurrence with multiple days (e.g., Mon/Wed/Fri)
- Find nearest future weekday from the list
- Example: Complete on Monday → next is Wednesday (same week)
- Example: Complete on Friday → next is Monday (next week)

**Early Completion:**
- If task completed before next_occurrence date
- Still calculate next instance from the pattern, not from early completion
- Maintains regular schedule (e.g., "every Monday" stays on Mondays)

**Duplicate Prevention:**
- Track completion state to avoid generating duplicate instances
- Use transaction-like logic: mark complete → generate next → save

## Findings

**Existing Infrastructure:**
- Task dataclass supports nested objects (can add RecurrencePattern)
- TaskStorage create() handles complex Task objects
- task_service.complete_task() is perfect injection point
- Validation framework ready for new validation rules

**Implementation Complexity:**
- **Medium**: RecurrencePattern dataclass with validation
- **Medium**: Date calculation engine (4 recurrence types)
- **High**: Edge case handling (month-end, leap years, weekdays)
- **Low**: Task model updates (add 3 fields with defaults)
- **Medium**: UI updates (menu prompts, display indicators)

**Dependencies:**
- `python-dateutil`: For relativedelta (robust month/year addition)
- Standard library `datetime`, `calendar` for date operations
- No database or background task dependencies

**Performance:**
- Date calculations: <1ms per task
- Task cloning: O(1) operation
- No impact on non-recurring tasks

## Implementation Notes

**Backward Compatibility:**
All existing tasks get default values:
```python
recurrence_pattern: None  # One-time task
next_occurrence: None     # Not applicable
parent_task_id: None      # Not part of chain
```

**Validation Rules:**
- type MUST be in ["daily", "weekly", "monthly", "yearly", "none"]
- interval MUST be positive integer (>= 1)
- weekdays MUST be list of 0-6 (for weekly type)
- day_of_month MUST be 1-31 or -1 (for monthly type)
- month MUST be 1-12 (for yearly type)
- day_of_year MUST be 1-31 (for yearly type)
- Invalid combinations MUST raise ValidationError

**Display Formatting:**
```
Task List:
ID  | 🔄 | Status | Priority | Next Due  | Title
1   | 🔄 | [ ]    | high     | 2025-01-01| Daily standup
2   |    | [ ]    | medium   | -         | One-time task
```

**Recurrence Description Examples (for UI):**
- Daily: "Repeats every 1 day" or "Repeats every 3 days"
- Weekly: "Repeats every Monday" or "Repeats Mon/Wed/Fri"
- Monthly: "Repeats on 15th of every month" or "Last day of every month"
- Yearly: "Repeats on January 1st" or "Repeats on December 25th"
