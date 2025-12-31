# Research: Recurring Tasks System

## Summary
This research focuses on implementing a flexible recurring task system that supports daily, weekly, monthly, and yearly patterns with automatic next instance generation upon task completion.

## Key Decisions

### Decision 1: Recurrence Pattern Storage Model
- **Status**: Decided
- **Decision**: Create a RecurrencePattern dataclass with type-specific fields, stored as a nested object within the Task model
- **Rationale**: Dataclass provides type safety, clear structure, and easy serialization. Nested object keeps task-related data together while maintaining separation of concerns.
- **Alternatives Considered**:
  - Flat fields on Task (Rejected: Too many nullable fields, unclear which combinations are valid)
  - Separate RecurrencePattern table with foreign key (Rejected: Over-engineered for in-memory storage)
  - String-based pattern like cron (Rejected: Hard to validate, parse, and display to users)

### Decision 2: Date Calculation Library
- **Status**: Decided
- **Decision**: Use Python's built-in `datetime` and `dateutil.relativedelta` for date arithmetic
- **Rationale**: Standard library `datetime` handles most cases, `dateutil.relativedelta` cleanly handles "add 1 month" edge cases. Well-tested, no heavy dependencies.
- **Alternatives Considered**:
  - Manual date arithmetic (Rejected: Error-prone for month-end, leap years)
  - APScheduler or Celery (Rejected: Over-engineered, requires background tasks)
  - Custom date library (Rejected: Reinventing the wheel, high complexity)

### Decision 3: Next Instance Generation Strategy
- **Status**: Decided
- **Decision**: Generate next instance synchronously when marking task complete, using a "clone and modify" approach
- **Rationale**: Simple, immediate feedback, no background workers needed. User completes task → new instance created instantly.
- **Alternatives Considered**:
  - Background scheduler (Rejected: Requires daemon process, complex for CLI app)
  - Lazy generation on next view (Rejected: Delayed feedback, confusing UX)
  - Pre-generate future instances (Rejected: Clutters task list, wasteful)

### Decision 4: Weekday Representation
- **Status**: Decided
- **Decision**: Store weekdays as list of integers (0=Monday, 6=Sunday) following ISO 8601 standard
- **Rationale**: Consistent with Python's `datetime.weekday()` method, easy to compare and validate
- **Alternatives Considered**:
  - Strings like "Mon", "Tue" (Rejected: Requires mapping, prone to typos)
  - Bitmask like 0b1010100 (Rejected: Hard to read and debug)
  - Separate boolean fields (Rejected: 7 fields vs 1 list)

### Decision 5: Month-End and Leap Year Handling
- **Status**: Decided
- **Decision**: Use `dateutil.relativedelta` smart month addition. For invalid dates (e.g., Feb 31), adjust to last valid day of target month
- **Rationale**: `relativedelta` handles month boundaries correctly. Adjusting to month-end is intuitive for users (e.g., Jan 31 → Feb 28/29).
- **Alternatives Considered**:
  - Reject invalid patterns (Rejected: Poor UX, forces users to handle edge cases)
  - Always use 1st of month (Rejected: Loses user intent)
  - Skip invalid months (Rejected: Creates gaps in recurrence schedule)

### Decision 6: Recurrence Pattern Validation
- **Status**: Decided
- **Decision**: Validate patterns at creation/update time in validation.py, rejecting invalid combinations before storage
- **Rationale**: Fail fast - catch errors early before data corruption. Clear error messages guide users to fix issues.
- **Alternatives Considered**:
  - Lazy validation at runtime (Rejected: Creates bad data, harder to debug)
  - Permissive validation with warnings (Rejected: Allows invalid states)

### Decision 7: Display Format for Recurring Tasks
- **Status**: Decided
- **Decision**: Add 🔄 emoji indicator in task list view, show next_occurrence date in a new column
- **Rationale**: Emoji provides immediate visual cue. Dedicated column keeps information organized and scannable.
- **Alternatives Considered**:
  - Text like "[R]" (Rejected: Less visually distinctive than emoji)
  - Inline in title (Rejected: Clutters title, hard to parse)
  - Separate view for recurring tasks only (Rejected: Fragments user experience)

## Findings

**Existing Infrastructure:**
- Task model already has created_at, updated_at timestamps
- TaskStorage already handles complex Task objects
- task_service.complete_task() exists - perfect place to add recurrence logic
- CLI parser and menu already support optional task fields

**Implementation Complexity:**
- **Medium**: RecurrencePattern dataclass and validation logic
- **Medium**: Date calculation engine with edge case handling
- **Low**: Task model extension (just add fields with defaults)
- **Low**: Display updates (add column and emoji indicator)
- **Medium**: Menu/CLI prompts for recurrence configuration

**Dependencies Needed:**
- Add `python-dateutil` for robust date arithmetic (relativedelta)
- Consider adding `pytz` or use `zoneinfo` (Python 3.9+) for timezone handling

**Performance Considerations:**
- Date calculations are lightweight (<1ms for any pattern)
- No background processing needed (synchronous generation)
- In-memory storage handles RecurrencePattern efficiently

## Implementation Notes

**RecurrencePattern JSON Serialization:**
Since we're using in-memory storage, RecurrencePattern needs to be serializable. Dataclass with `asdict()` works well:

```python
@dataclass
class RecurrencePattern:
    type: str  # "daily" | "weekly" | "monthly" | "yearly" | "none"
    interval: int = 1
    weekdays: list[int] | None = None  # [0-6] for Mon-Sun
    day_of_month: int | None = None  # 1-31 or -1 for "last day"
    month: int | None = None  # 1-12 for yearly
    day_of_year: int | None = None  # Day within month for yearly
```

**Next Occurrence Calculation Examples:**
```python
# Daily: current_date + timedelta(days=interval)
# Weekly: Find next occurrence of weekday, add interval weeks
# Monthly: current_date + relativedelta(months=interval), adjust day
# Yearly: current_date + relativedelta(years=interval), set month/day
```

**Edge Case Strategy:**
- Feb 29 in non-leap year → Feb 28
- Day 31 in 30-day month → Day 30 (last day of month)
- Invalid weekday combinations → Validation error before save
- Interval < 1 → Validation error

**User Input Format (Menu):**
- Recurrence type dropdown
- Interval numeric input
- Conditional prompts based on type (weekdays for weekly, etc.)
- Clear examples shown to user
