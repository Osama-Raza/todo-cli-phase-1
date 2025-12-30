"""Error handling skill for the todo CLI application.

Provides standardized error handling with consistent formatting and logging.
"""

import logging
import sys
from datetime import datetime
from typing import Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


class TodoError(Exception):
    """Base exception for todo CLI errors."""

    def __init__(self, message: str, error_code: str = "") -> None:
        """Initialize the error with message and optional error code.

        Args:
            message: The error message describing what went wrong.
            error_code: Optional error code for categorization.
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code


class TaskNotFoundError(TodoError):
    """Raised when a task with the given ID does not exist."""

    def __init__(self, task_id: int) -> None:
        """Initialize with the task ID that was not found.

        Args:
            task_id: The ID of the task that was not found.
        """
        message = f"Task {task_id} not found"
        super().__init__(message, "TASK_NOT_FOUND")
        self.task_id = task_id


class ValidationError(TodoError):
    """Raised when input validation fails."""

    def __init__(self, field: str, reason: str) -> None:
        """Initialize with field name and validation reason.

        Args:
            field: The name of the field that failed validation.
            reason: The reason why validation failed.
        """
        message = f"{field}: {reason}"
        super().__init__(message, "VALIDATION_ERROR")
        self.field = field
        self.reason = reason


class DuplicateTaskError(TodoError):
    """Raised when attempting to create a duplicate task."""


class TaskStateError(TodoError):
    """Raised when an operation is invalid for the task's current state."""

    def __init__(self, task_id: int, current_state: str, operation: str) -> None:
        """Initialize with task ID, current state, and attempted operation.

        Args:
            task_id: The ID of the task.
            current_state: The current state of the task (e.g., "complete").
            operation: The operation that was attempted (e.g., "complete").
        """
        message = f"Task {task_id} is already {current_state}"
        super().__init__(message, "TASK_STATE_ERROR")
        self.task_id = task_id
        self.current_state = current_state
        self.operation = operation


def format_error_message(message: str, error_code: str = "") -> str:
    """Format an error message with consistent styling and optional error code.

    Args:
        message: The error message to format.
        error_code: Optional error code to include.

    Returns:
        Formatted error message in "✗ Error: [message]" format.
    """
    formatted = f"✗ Error: {message}"
    if error_code:
        formatted += f" [{error_code}]"
    return formatted


def handle_error(error: Exception, context: str) -> str:
    """Handle an exception by formatting, logging, and returning a user-friendly message.

    Args:
        error: The exception or error object to handle.
        context: Context information about where/why the error occurred.

    Returns:
        A user-friendly error message for display.
    """
    log_error(error, context)
    if isinstance(error, TodoError):
        return format_error_message(error.message, error.error_code)
    return format_error_message(str(error))


def log_error(error: Exception, context: str) -> None:
    """Log an error to stderr with timestamp and context.

    Args:
        error: The exception or error object to log.
        context: Context information about where the error occurred.
    """
    timestamp = datetime.now().isoformat()
    error_type = type(error).__name__
    error_message = str(error)

    log_entry = (
        f"ERROR | Context: {context} | "
        f"Type: {error_type} | Message: {error_message}"
    )

    if isinstance(error, TodoError) and hasattr(error, "error_code"):
        log_entry += f" | Code: {error.error_code}"

    logger.error(log_entry)


def exit_with_error(message: str, error_code: int = 1) -> None:
    """Print error message and exit with the given code.

    Args:
        message: The error message to display.
        error_code: The exit code (default: 1).
    """
    print(format_error_message(message), file=sys.stderr)
    sys.exit(error_code)
