"""Interactive CLI menu for the todo application.

Provides a keyboard-driven menu interface for task management.
"""

import readchar
import sys
from typing import Callable

from src.lib.errors import TaskNotFoundError, TaskStateError, ValidationError, handle_error
from src.services.task_service import get_service
from src.services.validation import validate_task_id, validate_task_input


def handle_add_task() -> None:
    """Handle Add Task menu option.

    Prompts user for title and description, validates input,
    and creates a new task.
    """
    print("\n--- ADD NEW TASK ---")
    title = input("Enter title: ").strip()
    description = input("Enter description: ").strip()

    try:
        validate_task_input(title, description)
        service = get_service()
        task_id = service.create_task(title, description)
        print(f"\nSuccess: Added task {task_id}: {title}")
    except ValidationError as e:
        print(f"\nError: {handle_error(e, 'add_task')}", file=sys.stderr)

    wait_for_enter()



def handle_view_tasks() -> None:
    """Handle View All Tasks menu option."""
    print("\n--- YOUR TASKS ---")
    try:
        service = get_service()
        tasks = service.list_tasks()

        if not tasks:
            print("No tasks found.")
        else:
            # Reusing the formatting logic from parser.py/cmd_list
            print(f"{'ID':<3} | {'Status':<8} | Title")
            print("---+----------+------")

            for task in tasks:
                status = "[x]" if task.completed else "[ ]"
                print(f"{task.id:<3} | {status:<8} | {task.title}")
    except Exception as e:
        print(f"\nError: {handle_error(e, 'view_tasks')}", file=sys.stderr)

    wait_for_enter()



def handle_update_task() -> None:
    """Handle Update Task menu option."""
    print("\n--- UPDATE TASK ---")
    try:
        task_id_str = input("Enter task ID to update: ").strip()
        if not task_id_str.isdigit():
            raise ValidationError("id", "must be a number")
        task_id = int(task_id_str)
        validate_task_id(task_id)

        # Get existing task for current values
        service = get_service()
        task = service.get_task(task_id)
        print(f"Current Title: {task.title}")
        print(f"Current Description: {task.description}")

        title = input("Enter new title (leave blank to keep current): ").strip()
        if not title:
            title = task.title

        description = input("Enter new description (leave blank to keep current): ").strip()
        if not description:
            description = task.description

        validate_task_input(title, description)
        updated_task = service.update_task(task_id, title, description)
        print(f"\nSuccess: Updated task {updated_task.id}")

    except (ValidationError, TaskNotFoundError) as e:
        print(f"\nError: {handle_error(e, 'update_task')}", file=sys.stderr)
    except Exception as e:
        print(f"\nError: {handle_error(e, 'update_task')}", file=sys.stderr)

    wait_for_enter()



def handle_delete_task() -> None:
    """Handle Delete Task menu option."""
    print("\n--- DELETE TASK ---")
    try:
        task_id_str = input("Enter task ID to delete: ").strip()
        if not task_id_str.isdigit():
            raise ValidationError("id", "must be a number")
        task_id = int(task_id_str)
        validate_task_id(task_id)

        service = get_service()
        # Verify task exists before asking for confirmation
        task = service.get_task(task_id)

        confirm = input(f"Are you sure you want to delete task {task_id}: '{task.title}'? (y/n): ").strip().lower()
        if confirm == 'y':
            service.delete_task(task_id)
            print(f"\nSuccess: Deleted task {task_id}")
        else:
            print("\nDeletion cancelled.")

    except (ValidationError, TaskNotFoundError) as e:
        print(f"\nError: {handle_error(e, 'delete_task')}", file=sys.stderr)

    wait_for_enter()



def handle_complete_task() -> None:
    """Handle Mark Task Complete menu option."""
    print("\n--- MARK TASK COMPLETE ---")
    try:
        task_id_str = input("Enter task ID to complete: ").strip()
        if not task_id_str.isdigit():
            raise ValidationError("id", "must be a number")
        task_id = int(task_id_str)
        validate_task_id(task_id)

        service = get_service()
        task = service.complete_task(task_id)
        print(f"\nSuccess: Completed task {task.id}")

    except (ValidationError, TaskNotFoundError, TaskStateError) as e:
        print(f"\nError: {handle_error(e, 'complete_task')}", file=sys.stderr)

    wait_for_enter()


def handle_uncomplete_task() -> None:
    """Handle Mark Task Incomplete menu option."""
    print("\n--- MARK TASK INCOMPLETE ---")
    try:
        task_id_str = input("Enter task ID to mark incomplete: ").strip()
        if not task_id_str.isdigit():
            raise ValidationError("id", "must be a number")
        task_id = int(task_id_str)
        validate_task_id(task_id)

        service = get_service()
        task = service.uncomplete_task(task_id)
        print(f"\nSuccess: Marked task {task.id} as incomplete")

    except (ValidationError, TaskNotFoundError, TaskStateError) as e:
        print(f"\nError: {handle_error(e, 'uncomplete_task')}", file=sys.stderr)

    wait_for_enter()



def handle_exit() -> None:
    """Handle Exit menu option."""
    print("Goodbye!")
    raise SystemExit(0)


# Menu options with display labels and handler functions
MENU_OPTIONS: list[dict[str, str | Callable[[], None]]] = [
    {"label": "Add Task", "handler": handle_add_task},
    {"label": "View All Tasks", "handler": handle_view_tasks},
    {"label": "Update Task", "handler": handle_update_task},
    {"label": "Delete Task", "handler": handle_delete_task},
    {"label": "Mark Task Complete", "handler": handle_complete_task},
    {"label": "Mark Task Incomplete", "handler": handle_uncomplete_task},
    {"label": "Exit", "handler": handle_exit},
]


def run_interactive_menu() -> int:
    """Run the interactive menu loop.

    Displays the main menu and handles user input until exit.

    Returns:
        Exit code (0 for success).
    """
    current_selection = 0
    num_options = len(MENU_OPTIONS)

    try:
        while True:
            show_menu(current_selection)

            key = get_keypress()

            handled, new_selection = handle_keypress(key, current_selection, num_options)

            if handled:
                if new_selection is not None:
                    current_selection = new_selection
            else:
                # Key was not handled (e.g., non-navigation key)
                pass

    except KeyboardInterrupt:
        print("\nExiting...")
        return 0

    return 0


def show_menu(selected_index: int) -> None:
    """Display the main menu with visual selection indicator.

    Args:
        selected_index: Index of the currently selected option (0-based).
    """
    # Clear screen for clean menu display
    import os
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 40)
    print("    TODO APP - MAIN MENU")
    print("=" * 40)

    for i, option in enumerate(MENU_OPTIONS):
        indicator = "->" if i == selected_index else "  "
        print(f"{indicator} {i + 1}. {option['label']}")

    print("=" * 40)
    print("Use arrow keys (up/down) to navigate, Enter to select")


def get_keypress() -> str:
    """Read a single keypress from the user.

    Uses readchar for cross-platform arrow key detection.

    Returns:
        The key pressed as a string.
    """
    return readchar.readkey()


def handle_keypress(
    key: str, current_selection: int, num_options: int
) -> tuple[bool, int | None]:
    """Handle a keypress for menu navigation.

    Args:
        key: The key that was pressed.
        current_selection: Current menu selection index (0-based).
        num_options: Total number of menu options.

    Returns:
        Tuple of (was_handled, new_selection). If key was handled and
        navigation occurred, new_selection contains the new index.
        If Enter was pressed, new_selection is None.
    """
    if key == readchar.key.UP:
        # Wrap from 0 to last option
        new_selection = (current_selection - 1) % num_options
        return True, new_selection
    elif key == readchar.key.DOWN:
        # Wrap from last to 0
        new_selection = (current_selection + 1) % num_options
        return True, new_selection
    elif key in (readchar.key.ENTER, "\r", "\n"):
        # Enter pressed - execute selected option
        handler = MENU_OPTIONS[current_selection]["handler"]
        if callable(handler):
            handler()
        return True, None

    # Unhandled key
    return False, None


def wait_for_enter() -> None:
    """Wait for user to press Enter before continuing."""
    input("\nPress Enter to continue...")
