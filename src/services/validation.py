"""Input validation for the todo CLI application.

Validates task titles, descriptions, priorities, tags, and other user inputs.
"""

from src.lib.errors import ValidationError
from src.models.task import RecurrencePattern

# Validation constants
TITLE_MIN_LENGTH = 1
TITLE_MAX_LENGTH = 200
DESCRIPTION_MIN_LENGTH = 1
DESCRIPTION_MAX_LENGTH = 1000
VALID_PRIORITIES = {"high", "medium", "low"}


def validate_title(title: str) -> None:
    """Validate a task title.

    Args:
        title: The title to validate.

    Raises:
        ValidationError: If the title is invalid.
    """
    if not isinstance(title, str):
        raise ValidationError("title", "must be a string")

    stripped = title.strip()
    if len(stripped) < TITLE_MIN_LENGTH:
        raise ValidationError("title", f"must be at least {TITLE_MIN_LENGTH} character(s)")

    if len(title) > TITLE_MAX_LENGTH:
        raise ValidationError("title", f"must be at most {TITLE_MAX_LENGTH} characters")


def validate_description(description: str) -> None:
    """Validate a task description.

    Args:
        description: The description to validate.

    Raises:
        ValidationError: If the description is invalid.
    """
    if not isinstance(description, str):
        raise ValidationError("description", "must be a string")

    if len(description) < DESCRIPTION_MIN_LENGTH:
        raise ValidationError("description", f"must be at least {DESCRIPTION_MIN_LENGTH} character(s)")

    if len(description) > DESCRIPTION_MAX_LENGTH:
        raise ValidationError("description", f"must be at most {DESCRIPTION_MAX_LENGTH} characters")


def validate_task_input(title: str, description: str) -> None:
    """Validate both title and description together.

    Args:
        title: The task title to validate.
        description: The task description to validate.

    Raises:
        ValidationError: If either title or description is invalid.
    """
    validate_title(title)
    validate_description(description)


def validate_task_id(task_id: int) -> None:
    """Validate a task ID.

    Args:
        task_id: The task ID to validate.

    Raises:
        ValidationError: If the task ID is invalid.
    """
    if not isinstance(task_id, int):
        raise ValidationError("id", "must be an integer")

    if task_id < 1:
        raise ValidationError("id", "must be a positive integer")


def validate_priority(priority: str) -> None:
    """Validate a task priority.

    Args:
        priority: The priority level to validate (high, medium, low).

    Raises:
        ValidationError: If the priority is invalid.
    """
    if not isinstance(priority, str):
        raise ValidationError("priority", "must be a string")

    if priority.lower() not in VALID_PRIORITIES:
        raise ValidationError("priority", f"must be one of: {', '.join(sorted(VALID_PRIORITIES))}")


def validate_tags(tags: list[str]) -> None:
    """Validate a list of task tags.

    Args:
        tags: The list of tags to validate.

    Raises:
        ValidationError: If the tags are invalid.
    """
    if not isinstance(tags, list):
        raise ValidationError("tags", "must be a list")

    for tag in tags:
        if not isinstance(tag, str):
            raise ValidationError("tags", "all tags must be strings")
        if not tag.strip():
            raise ValidationError("tags", "tags cannot be empty strings")


def validate_recurrence_pattern(pattern: RecurrencePattern) -> None:
    """Validate a recurrence pattern configuration.

    Args:
        pattern: The recurrence pattern to validate.

    Raises:
        ValidationError: If the recurrence pattern is invalid.
    """
    # Validate type
    valid_types = {"daily", "weekly", "monthly", "yearly", "none"}
    if pattern.type not in valid_types:
        raise ValidationError(
            "recurrence_pattern.type",
            f"must be one of: {', '.join(sorted(valid_types))}"
        )

    # Type "none" requires no other validation
    if pattern.type == "none":
        return

    # Validate interval
    if not isinstance(pattern.interval, int) or pattern.interval < 1:
        raise ValidationError(
            "recurrence_pattern.interval",
            "must be a positive integer (>= 1)"
        )

    # Type-specific validation
    if pattern.type == "weekly":
        if not pattern.weekdays or not isinstance(pattern.weekdays, list):
            raise ValidationError(
                "recurrence_pattern.weekdays",
                "must be a non-empty list for weekly recurrence"
            )
        for day in pattern.weekdays:
            if not isinstance(day, int) or day < 0 or day > 6:
                raise ValidationError(
                    "recurrence_pattern.weekdays",
                    "weekday values must be integers between 0 (Monday) and 6 (Sunday)"
                )

    if pattern.type == "monthly":
        if pattern.day_of_month is None:
            raise ValidationError(
                "recurrence_pattern.day_of_month",
                "is required for monthly recurrence"
            )
        if not isinstance(pattern.day_of_month, int):
            raise ValidationError(
                "recurrence_pattern.day_of_month",
                "must be an integer"
            )
        if pattern.day_of_month != -1 and (pattern.day_of_month < 1 or pattern.day_of_month > 31):
            raise ValidationError(
                "recurrence_pattern.day_of_month",
                "must be between 1 and 31, or -1 for last day of month"
            )

    if pattern.type == "yearly":
        if pattern.month is None:
            raise ValidationError(
                "recurrence_pattern.month",
                "is required for yearly recurrence"
            )
        if not isinstance(pattern.month, int) or pattern.month < 1 or pattern.month > 12:
            raise ValidationError(
                "recurrence_pattern.month",
                "must be an integer between 1 and 12"
            )

        if pattern.day_of_year is None:
            raise ValidationError(
                "recurrence_pattern.day_of_year",
                "is required for yearly recurrence"
            )
        if not isinstance(pattern.day_of_year, int) or pattern.day_of_year < 1 or pattern.day_of_year > 31:
            raise ValidationError(
                "recurrence_pattern.day_of_year",
                "must be an integer between 1 and 31"
            )


def validate_due_date(due_date: str | None) -> None:
    """Validate a due date string.

    Args:
        due_date: The due date string in ISO format or None.

    Raises:
        ValidationError: If the due date is invalid.
    """
    if due_date is None:
        return  # None is valid for optional due dates

    if not isinstance(due_date, str):
        raise ValidationError("due_date", "must be a string in ISO format or None")

    if not due_date.strip():
        raise ValidationError("due_date", "cannot be empty")

    # Try to parse the date to ensure it's valid
    try:
        from datetime import datetime
        datetime.fromisoformat(due_date.replace('Z', '+00:00').replace('z', '+00:00'))
    except (ValueError, TypeError):
        raise ValidationError("due_date", "must be a valid ISO format datetime string")


def validate_reminder_values(reminders: list[dict] | None) -> None:
    """Validate reminder configuration values.

    Args:
        reminders: List of reminder configurations or None.

    Raises:
        ValidationError: If the reminder values are invalid.
    """
    if reminders is None:
        return  # None is valid for optional reminders

    if not isinstance(reminders, list):
        raise ValidationError("reminders", "must be a list of reminder configurations or None")

    for i, reminder in enumerate(reminders):
        if not isinstance(reminder, dict):
            raise ValidationError(f"reminders[{i}]", "must be a dictionary")

        # Validate time_before field
        if "time_before" not in reminder:
            raise ValidationError(f"reminders[{i}]", "must contain 'time_before' field")

        time_before = reminder["time_before"]
        if not isinstance(time_before, int) or time_before <= 0:
            raise ValidationError(f"reminders[{i}].time_before", "must be a positive integer (minutes before due date)")

        # Validate type field if present
        reminder_type = reminder.get("type")
        if reminder_type is not None and not isinstance(reminder_type, str):
            raise ValidationError(f"reminders[{i}].type", "must be a string if provided")

        # Validate valid types if present
        if reminder_type is not None and reminder_type not in ["predefined", "custom"]:
            raise ValidationError(f"reminders[{i}].type", "must be either 'predefined' or 'custom'")
