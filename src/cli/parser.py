#!/usr/bin/env python3
"""CLI argument parser for the todo application.

Provides command-line interface for managing tasks with the following commands:
- add: Add a new task
- list: List all tasks
- update: Update a task
- delete: Delete a task
- complete: Mark a task as complete
- uncomplete: Mark a task as incomplete
"""

import argparse
import sys
from typing import Any

from src.cli.menu import run_interactive_menu

from src.lib.colors import colorize_priority, colorize_status
from src.lib.errors import (
    TaskNotFoundError,
    TaskStateError,
    ValidationError,
    handle_error,
)
from src.services.task_service import get_service
from src.services.validation import (
    validate_description,
    validate_task_id,
    validate_task_input,
)


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser.

    Returns:
        Configured ArgumentParser for the todo CLI.
    """
    parser = argparse.ArgumentParser(
        prog="todo",
        description="A console-based todo application with CRUD operations",
        epilog="Use 'todo <command> --help' to get help for a specific command.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="commands",
        description="Available commands",
        metavar="<command>",
    )

    # === add command ===
    parser_add = subparsers.add_parser(
        "add",
        help="Add a new task",
        description="Add a new task with a title and description.",
    )
    parser_add.add_argument("title", help="Task title (1-200 characters)")
    parser_add.add_argument("description", help="Task description (1-1000 characters)")
    parser_add.add_argument(
        "--priority",
        choices=["high", "medium", "low"],
        default="medium",
        help="Task priority (default: medium)",
    )
    parser_add.add_argument(
        "--tags",
        nargs="*",
        default=[],
        help="Task tags/categories (space-separated)",
    )
    parser_add.add_argument(
        "--due",
        help="Due date for the task (e.g., 'tomorrow', '2024-12-25', 'next Monday 2pm')",
    )
    parser_add.add_argument(
        "--remind",
        type=int,
        help="Set reminder minutes before due date (e.g., 60 for 1 hour before)",
    )

    # === list command ===
    parser_list = subparsers.add_parser(
        "list",
        help="List all tasks",
        description="List all tasks with their completion status.",
    )
    parser_list.add_argument(
        "--filter-priority",
        choices=["high", "medium", "low"],
        help="Filter tasks by priority",
    )
    parser_list.add_argument(
        "--filter-tag",
        help="Filter tasks by tag",
    )
    parser_list.add_argument(
        "--filter-status",
        choices=["complete", "incomplete"],
        help="Filter tasks by completion status",
    )
    parser_list.add_argument(
        "--search",
        help="Search tasks by keyword in title/description",
    )
    parser_list.add_argument(
        "--sort",
        choices=["priority", "created_at", "updated_at", "title", "id", "due_date"],
        help="Sort tasks by field",
    )
    parser_list.add_argument(
        "--order",
        choices=["asc", "desc"],
        default="asc",
        help="Sort order (default: asc)",
    )
    parser_list.add_argument(
        "--filter-overdue",
        action="store_true",
        help="Show only overdue tasks",
    )
    parser_list.add_argument(
        "--filter-upcoming",
        action="store_true",
        help="Show only upcoming tasks (due within 24 hours)",
    )
    parser_list.add_argument(
        "--filter-date-range",
        nargs=2,
        metavar=("START_DATE", "END_DATE"),
        help="Filter tasks by date range (e.g., --filter-date-range '2024-01-01' '2024-12-31')",
    )

    # === update command ===
    parser_update = subparsers.add_parser(
        "update",
        help="Update a task",
        description="Update a task's title, description, priority, and/or tags.",
    )
    parser_update.add_argument("id", type=int, help="Task ID to update")
    parser_update.add_argument("title", nargs="?", help="New title (1-200 characters)")
    parser_update.add_argument("description", nargs="?", help="New description (1-1000 characters)")
    parser_update.add_argument(
        "--priority",
        choices=["high", "medium", "low"],
        help="Update task priority",
    )
    parser_update.add_argument(
        "--tags",
        nargs="*",
        help="Update task tags (space-separated)",
    )
    parser_update.add_argument(
        "--due",
        help="Update due date for the task (e.g., 'tomorrow', '2024-12-25', 'next Monday 2pm')",
    )
    parser_update.add_argument(
        "--remind",
        type=int,
        help="Update reminder minutes before due date (e.g., 60 for 1 hour before)",
    )

    # === delete command ===
    parser_delete = subparsers.add_parser(
        "delete",
        help="Delete a task",
        description="Delete a task by its ID.",
    )
    parser_delete.add_argument("id", type=int, help="Task ID to delete")

    # === complete command ===
    parser_complete = subparsers.add_parser(
        "complete",
        help="Mark a task as complete",
        description="Mark a task as complete by its ID.",
    )
    parser_complete.add_argument("id", type=int, help="Task ID to complete")

    # === uncomplete command ===
    parser_uncomplete = subparsers.add_parser(
        "uncomplete",
        help="Mark a task as incomplete",
        description="Mark a task as incomplete by its ID.",
    )
    parser_uncomplete.add_argument("id", type=int, help="Task ID to mark incomplete")

    return parser


def cmd_add(args: argparse.Namespace) -> int:
    """Handle the 'add' command.

    Args:
        args: Parsed arguments containing title, description, priority, and tags.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_input(args.title, args.description)
        service = get_service()
        # Handle due date and reminders
        due_date = None
        reminders = None

        if args.due:
            from src.lib.date_parser import parse_date
            parsed_date = parse_date(args.due)
            if parsed_date:
                # Convert to ISO format for storage
                due_date = parsed_date.isoformat()

        if args.remind:
            # Create reminder configuration
            reminders = [{
                "time_before": args.remind,
                "type": "custom",
                "sent": False
            }]

        task_id = service.create_task(
            args.title,
            args.description,
            priority=args.priority,
            tags=args.tags,
            due_date=due_date,
            reminders=reminders,
        )
        tags_str = f" [tags: {', '.join(args.tags)}]" if args.tags else ""
        print(f"Added task {task_id}: {args.title} (priority: {args.priority}){tags_str}")
        return 0
    except (ValidationError, TaskNotFoundError) as e:
        print(handle_error(e, "add_task"), file=sys.stderr)
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """Handle the 'list' command with filtering, searching, and sorting.

    Args:
        args: Parsed arguments for filtering, searching, and sorting.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        service = get_service()
        storage = service._storage
        tasks = service.list_tasks()

        # Apply filters
        if args.filter_priority:
            tasks = storage.filter_by_priority(tasks, args.filter_priority)
        if args.filter_tag:
            tasks = storage.filter_by_tag(tasks, args.filter_tag)
        if args.filter_status:
            completed = args.filter_status == "complete"
            tasks = storage.filter_by_status(tasks, completed)
        if args.search:
            tasks = storage.search(tasks, args.search)
        if args.filter_overdue:
            tasks = service.filter_overdue_tasks()
        elif args.filter_upcoming:
            tasks = service.filter_upcoming_tasks()
        elif args.filter_date_range:
            start_date, end_date = args.filter_date_range
            tasks = storage.filter_by_date_range(tasks, start_date, end_date)

        # Apply sorting
        if args.sort:
            if args.sort == "due_date":
                descending = args.order == "desc"
                tasks = service.sort_tasks_by_due_date(descending)
            else:
                tasks = storage.sort(tasks, args.sort, args.order)

        # Display sort information if sorting is active
        if args.sort:
            sort_name_map = {
                "priority": "Priority",
                "created_at": "Created Date",
                "updated_at": "Updated Date",
                "title": "Title",
                "id": "ID",
                "due_date": "Due Date"
            }
            sort_name = sort_name_map.get(args.sort, args.sort)
            sort_direction = "Descending" if args.order == "desc" else "Ascending"
            print(f"Sorted by: {sort_name} ({sort_direction})")

        if not tasks:
            print("No tasks found.")
            return 0

        # Print header
        print(f"{'ID':<3} | {'Status':<8} | {'Priority':<8} | {'Due Date':<15} | Tags | Title")
        print("---+----------+----------+---------------+------+------")

        from src.lib.date_parser import format_due_date, is_overdue, is_upcoming
        from src.lib.colors import colorize_due_date_status

        for task in tasks:
            status = colorize_status(task.completed)
            priority_colored = colorize_priority(task.priority)
            tags_str = ", ".join(task.tags) if task.tags else "-"

            # Format due date display
            due_date_str = "-"
            if task.due_date:
                try:
                    from datetime import datetime
                    due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                    formatted_date = format_due_date(due_datetime)

                    # Determine if task is overdue or upcoming for color coding
                    is_task_overdue = is_overdue(due_datetime) if not task.completed else False
                    is_task_upcoming = is_upcoming(due_datetime) and not is_task_overdue and not task.completed

                    # Color code the due date based on status
                    due_date_str = colorize_due_date_status(formatted_date, is_task_overdue, is_task_upcoming)
                except ValueError:
                    due_date_str = "Invalid Date"

            # Note: Status and priority are colored, but padding is adjusted for ANSI codes
            print(f"{task.id:<3} | {status:<8} | {priority_colored:<8} | {due_date_str:<15} | {tags_str:<4} | {task.title}")

        return 0
    except Exception as e:
        print(handle_error(e, "list_tasks"), file=sys.stderr)
        return 1


def cmd_update(args: argparse.Namespace) -> int:
    """Handle the 'update' command.

    Args:
        args: Parsed arguments containing id, optional title, description, priority, and tags.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_id(args.id)

        # Validate title and description if provided
        if args.title and args.description:
            validate_task_input(args.title, args.description)

        service = get_service()
        # Handle due date and reminders
        due_date = None
        reminders = None

        if args.due:
            from src.lib.date_parser import parse_date
            parsed_date = parse_date(args.due)
            if parsed_date:
                # Convert to ISO format for storage
                due_date = parsed_date.isoformat()

        if args.remind:
            # Create reminder configuration
            reminders = [{
                "time_before": args.remind,
                "type": "custom",
                "sent": False
            }]

        task = service.update_task(
            args.id,
            title=args.title,
            description=args.description,
            priority=args.priority,
            tags=args.tags,
            due_date=due_date if args.due is not None else None,
            reminders=reminders if args.remind is not None else None,
        )
        print(f"Updated task {task.id}: {task.title}")
        return 0
    except (ValidationError, TaskNotFoundError) as e:
        print(handle_error(e, "update_task"), file=sys.stderr)
        return 1


def cmd_delete(args: argparse.Namespace) -> int:
    """Handle the 'delete' command.

    Args:
        args: Parsed arguments containing the task ID.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_id(args.id)
        service = get_service()
        service.delete_task(args.id)
        print(f"Deleted task {args.id}")
        return 0
    except (ValidationError, TaskNotFoundError) as e:
        print(handle_error(e, "delete_task"), file=sys.stderr)
        return 1


def cmd_complete(args: argparse.Namespace) -> int:
    """Handle the 'complete' command.

    Args:
        args: Parsed arguments containing the task ID.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_id(args.id)
        service = get_service()
        task = service.complete_task(args.id)
        print(f"Completed task {task.id}: {task.title}")
        return 0
    except (ValidationError, TaskNotFoundError, TaskStateError) as e:
        print(handle_error(e, "complete_task"), file=sys.stderr)
        return 1


def cmd_uncomplete(args: argparse.Namespace) -> int:
    """Handle the 'uncomplete' command.

    Args:
        args: Parsed arguments containing the task ID.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_id(args.id)
        service = get_service()
        task = service.uncomplete_task(args.id)
        print(f"Marked task {task.id} as incomplete: {task.title}")
        return 0
    except (ValidationError, TaskNotFoundError, TaskStateError) as e:
        print(handle_error(e, "uncomplete_task"), file=sys.stderr)
        return 1


COMMAND_HANDLERS: dict[str, Any] = {
    "add": cmd_add,
    "list": cmd_list,
    "update": cmd_update,
    "delete": cmd_delete,
    "complete": cmd_complete,
    "uncomplete": cmd_uncomplete,
}


def main() -> int:
    """Main entry point for the todo CLI.

    Parses arguments and dispatches to appropriate command handler.
    When no arguments are provided, enters interactive menu mode.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        # No command provided - enter interactive menu mode
        return run_interactive_menu()

    handler = COMMAND_HANDLERS.get(args.command)
    if handler is None:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1

    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
