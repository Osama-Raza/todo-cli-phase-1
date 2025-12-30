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

    # === list command ===
    parser_list = subparsers.add_parser(
        "list",
        help="List all tasks",
        description="List all tasks with their completion status.",
    )

    # === update command ===
    parser_update = subparsers.add_parser(
        "update",
        help="Update a task",
        description="Update a task's title and/or description.",
    )
    parser_update.add_argument("id", type=int, help="Task ID to update")
    parser_update.add_argument("title", help="New title (1-200 characters)")
    parser_update.add_argument("description", help="New description (1-1000 characters)")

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
        args: Parsed arguments containing title and description.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_input(args.title, args.description)
        service = get_service()
        task_id = service.create_task(args.title, args.description)
        print(f"Added task {task_id}: {args.title}")
        return 0
    except (ValidationError, TaskNotFoundError) as e:
        print(handle_error(e, "add_task"), file=sys.stderr)
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """Handle the 'list' command.

    Args:
        args: Parsed arguments (no additional args needed).

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        service = get_service()
        tasks = service.list_tasks()

        if not tasks:
            print("No tasks found. Add your first task with 'todo add \"title\" \"description\"'")
            return 0

        # Print header
        print(f"{'ID':<3} | {'Status':<8} | Title")
        print("---+----------+------")

        for task in tasks:
            status = "[x]" if task.completed else "[ ]"
            print(f"{task.id:<3} | {status:<8} | {task.title}")

        return 0
    except Exception as e:
        print(handle_error(e, "list_tasks"), file=sys.stderr)
        return 1


def cmd_update(args: argparse.Namespace) -> int:
    """Handle the 'update' command.

    Args:
        args: Parsed arguments containing id, title, and description.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    try:
        validate_task_id(args.id)
        validate_task_input(args.title, args.description)
        service = get_service()
        task = service.update_task(args.id, args.title, args.description)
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
