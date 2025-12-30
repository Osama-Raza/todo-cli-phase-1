"""Input validation for the todo CLI application.

Validates task titles, descriptions, and other user inputs.
"""

from src.lib.errors import ValidationError

# Validation constants
TITLE_MIN_LENGTH = 1
TITLE_MAX_LENGTH = 200
DESCRIPTION_MIN_LENGTH = 1
DESCRIPTION_MAX_LENGTH = 1000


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
