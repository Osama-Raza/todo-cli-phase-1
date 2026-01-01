"""ANSI color codes for terminal output.

Provides simple color formatting for CLI display with automatic fallback
for terminals that don't support colors.
"""

import sys


# ANSI color codes
class Colors:
    """ANSI escape codes for terminal colors."""

    # Priority colors
    HIGH = "\033[91m"  # Bright Red
    MEDIUM = "\033[93m"  # Bright Yellow
    LOW = "\033[92m"  # Bright Green

    # Status colors
    COMPLETE = "\033[90m"  # Gray
    INCOMPLETE = "\033[97m"  # White

    # Due date status colors
    OVERDUE = "\033[91m"  # Bright Red
    UPCOMING = "\033[93m"  # Bright Yellow
    FUTURE = "\033[92m"  # Bright Green

    # Reset
    RESET = "\033[0m"

    # Bold
    BOLD = "\033[1m"


def colorize(text: str, color: str) -> str:
    """Apply color to text with automatic fallback.

    Args:
        text: Text to colorize.
        color: Color code from Colors class.

    Returns:
        Colored text if terminal supports it, plain text otherwise.
    """
    # Check if output is a terminal (not redirected to file)
    if hasattr(sys.stdout, "isatty") and sys.stdout.isatty():
        return f"{color}{text}{Colors.RESET}"
    return text


def priority_color(priority: str) -> str:
    """Get the color code for a given priority level.

    Args:
        priority: Priority level (high, medium, low).

    Returns:
        Corresponding color code.
    """
    priority_lower = priority.lower()
    if priority_lower == "high":
        return Colors.HIGH
    elif priority_lower == "medium":
        return Colors.MEDIUM
    elif priority_lower == "low":
        return Colors.LOW
    return Colors.RESET


def colorize_priority(priority: str) -> str:
    """Colorize a priority string.

    Args:
        priority: Priority level (high, medium, low).

    Returns:
        Colored priority string.
    """
    color = priority_color(priority)
    return colorize(priority, color)


def colorize_status(completed: bool) -> str:
    """Colorize a task status indicator.

    Args:
        completed: Whether the task is completed.

    Returns:
        Colored status string.
    """
    status = "[x]" if completed else "[ ]"
    color = Colors.COMPLETE if completed else Colors.INCOMPLETE
    return colorize(status, color)


def due_date_status_color(is_overdue: bool, is_upcoming: bool) -> str:
    """Get the color code for a given due date status.

    Args:
        is_overdue: Whether the task is overdue.
        is_upcoming: Whether the task is upcoming.

    Returns:
        Corresponding color code.
    """
    if is_overdue:
        return Colors.OVERDUE
    elif is_upcoming:
        return Colors.UPCOMING
    else:
        # Future due date or no due date
        return Colors.FUTURE


def colorize_due_date_status(text: str, is_overdue: bool, is_upcoming: bool) -> str:
    """Colorize a due date status indicator.

    Args:
        text: Text to colorize.
        is_overdue: Whether the task is overdue.
        is_upcoming: Whether the task is upcoming.

    Returns:
        Colored due date status string.
    """
    color = due_date_status_color(is_overdue, is_upcoming)
    return colorize(text, color)
