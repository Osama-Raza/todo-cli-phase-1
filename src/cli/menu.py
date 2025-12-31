"""Interactive CLI menu for the todo application.

Provides a keyboard-driven menu interface for task management.
"""

import readchar
import sys
from dataclasses import dataclass
from typing import Callable

from src.lib.colors import colorize_priority, colorize_status
from src.lib.errors import TaskNotFoundError, TaskStateError, ValidationError, handle_error
from src.services.task_service import get_service
from src.services.validation import validate_task_id, validate_task_input
from src.models.task import RecurrencePattern


@dataclass
class FilterState:
    """Session state for active search, filter, and sort criteria.

    Attributes:
        search_keyword: Keyword for searching task titles and descriptions
        filter_priority: Priority level filter (high/medium/low)
        filter_tag: Tag name filter
        filter_status: Completion status filter (True=complete, False=incomplete)
        sort_by: Sort criterion (priority, created_at, updated_at, title, id)
        sort_order: Sort direction (asc or desc)
    """
    search_keyword: str | None = None
    filter_priority: str | None = None
    filter_tag: str | None = None
    filter_status: bool | None = None
    sort_by: str | None = None
    sort_order: str = "asc"


# Module-level filter state for current menu session
filter_state: FilterState | None = None


def format_active_filters() -> str:
    """Format active filters into human-readable string.

    Returns:
        Human-readable string of active filters, or empty string if none active.
    """
    if filter_state is None:
        return ""

    filters = []
    if filter_state.search_keyword:
        filters.append(f"Search='{filter_state.search_keyword}'")
    if filter_state.filter_priority:
        filters.append(f"Priority={filter_state.filter_priority}")
    if filter_state.filter_tag:
        filters.append(f"Tag={filter_state.filter_tag}")
    if filter_state.filter_status is not None:
        status_str = "complete" if filter_state.filter_status else "incomplete"
        filters.append(f"Status={status_str}")

    if filters:
        return "Active Filters: " + ", ".join(filters)
    return ""


def initialize_filter_state() -> None:
    """Initialize or reset filter state to default (no filters or sorts active).

    This function is called at menu start and when clearing filters.
    """
    global filter_state
    filter_state = FilterState()


def format_active_sort() -> str:
    """Format active sort into human-readable string.

    Returns:
        Human-readable string of active sort, or empty string if no sort active.
    """
    if filter_state is None or filter_state.sort_by is None:
        return ""

    # Map sort_by values to readable names
    sort_names = {
        "priority": "Priority",
        "created_at": "Created Date",
        "updated_at": "Updated Date",
        "title": "Title",
        "id": "ID"
    }

    sort_name = sort_names.get(filter_state.sort_by, filter_state.sort_by)
    sort_direction = "Ascending" if filter_state.sort_order == "asc" else "Descending"

    return f"Active Sort: {sort_name} ({sort_direction})"


def handle_set_sort() -> None:
    """Handle Set Sort menu option.

    Displays a sub-menu for selecting sort criterion and order.
    Updates the filter state based on user selection.
    """
    print("\n--- SET SORT ---")
    print("Select sort criterion:")
    print("1. Sort by Priority")
    print("2. Sort by Created Date")
    print("3. Sort by Updated Date")
    print("4. Sort by Title")
    print("5. Sort by ID")
    print("6. Toggle Sort Direction (change current sort to opposite direction)")
    print("7. Cancel")

    choice = input("\nEnter your choice (1-7): ").strip()

    global filter_state
    if filter_state is None:
        filter_state = FilterState()

    sort_options = {
        "1": "priority",
        "2": "created_at",
        "3": "updated_at",
        "4": "title",
        "5": "id"
    }

    if choice in sort_options:
        selected_sort = sort_options[choice]

        # Ask for sort order
        print(f"\nSelect sort order for {selected_sort}:")
        print("1. Ascending (A-Z, oldest first, low priority first)")
        print("2. Descending (Z-A, newest first, high priority first)")

        order_choice = input("Enter your choice (1-2): ").strip()

        if order_choice == "1":
            sort_order = "asc"
        elif order_choice == "2":
            sort_order = "desc"
        else:
            print("\nInvalid choice. Sort not applied.")
            wait_for_enter()
            return

        # Apply the sort settings
        filter_state.sort_by = selected_sort
        filter_state.sort_order = sort_order

        sort_names = {
            "priority": "Priority",
            "created_at": "Created Date",
            "updated_at": "Updated Date",
            "title": "Title",
            "id": "ID"
        }

        sort_name = sort_names.get(selected_sort, selected_sort)
        direction_name = "Ascending" if sort_order == "asc" else "Descending"

        print(f"\nSort applied: {sort_name} ({direction_name})")
        print("View tasks to see sorted results.")

    elif choice == "6":
        # Toggle sort direction for current sort
        if filter_state.sort_by is not None:
            # Switch the current sort order
            if filter_state.sort_order == "asc":
                filter_state.sort_order = "desc"
            else:
                filter_state.sort_order = "asc"

            sort_names = {
                "priority": "Priority",
                "created_at": "Created Date",
                "updated_at": "Updated Date",
                "title": "Title",
                "id": "ID"
            }

            current_sort = filter_state.sort_by
            sort_name = sort_names.get(current_sort, current_sort)
            direction_name = "Ascending" if filter_state.sort_order == "asc" else "Descending"

            print(f"\nSort direction toggled: {sort_name} ({direction_name})")
            print("View tasks to see sorted results.")
        else:
            print("\nNo sort is currently active. Please set a sort first.")

    elif choice == "7":
        print("\nSort cancelled.")
    else:
        print("\nInvalid choice. Sort not applied.")

    wait_for_enter()


def handle_clear_sort() -> None:
    """Handle Clear Sort menu option.

    Resets all sort criteria to default (no sort active).
    """
    print("\n--- CLEAR SORT ---")

    global filter_state
    if filter_state is None:
        filter_state = FilterState()

    # Reset sort fields to default values
    filter_state.sort_by = None
    filter_state.sort_order = "asc"

    print("Sort has been cleared.")
    print("View tasks to see all tasks in default order (ID ascending).")
    wait_for_enter()


def handle_search_tasks() -> None:
    """Handle Search Tasks menu option.

    Prompts user for a search keyword and updates the filter state.
    The search will be applied the next time tasks are viewed.
    """
    print("\n--- SEARCH TASKS ---")
    keyword = input("Enter search keyword (searches title and description): ").strip()

    if keyword:
        global filter_state
        if filter_state is None:
            filter_state = FilterState()
        filter_state.search_keyword = keyword
        print(f"\nSearch filter applied: '{keyword}'")
        print("View tasks to see filtered results.")
    else:
        print("\nNo keyword entered. Search not applied.")

    wait_for_enter()


def handle_filter_tasks() -> None:
    """Handle Filter Tasks menu option.

    Displays a sub-menu for filtering by priority, status, or tag.
    Updates the filter state based on user selection.
    """
    print("\n--- FILTER TASKS ---")
    print("Select filter type:")
    print("1. Filter by Priority")
    print("2. Filter by Status")
    print("3. Filter by Tag")
    print("4. Cancel")

    choice = input("\nEnter your choice (1-4): ").strip()

    global filter_state
    if filter_state is None:
        filter_state = FilterState()

    if choice == "1":
        # Filter by priority
        print("\nSelect priority:")
        print("1. High")
        print("2. Medium")
        print("3. Low")
        priority_choice = input("Enter your choice (1-3): ").strip()

        priority_map = {"1": "high", "2": "medium", "3": "low"}
        if priority_choice in priority_map:
            filter_state.filter_priority = priority_map[priority_choice]
            print(f"\nPriority filter applied: {filter_state.filter_priority}")
            print("View tasks to see filtered results.")
        else:
            print("\nInvalid choice. Filter not applied.")

    elif choice == "2":
        # Filter by status
        print("\nSelect status:")
        print("1. Complete")
        print("2. Incomplete")
        status_choice = input("Enter your choice (1-2): ").strip()

        if status_choice == "1":
            filter_state.filter_status = True
            print("\nStatus filter applied: complete")
            print("View tasks to see filtered results.")
        elif status_choice == "2":
            filter_state.filter_status = False
            print("\nStatus filter applied: incomplete")
            print("View tasks to see filtered results.")
        else:
            print("\nInvalid choice. Filter not applied.")

    elif choice == "3":
        # Filter by tag
        tag = input("\nEnter tag name to filter by: ").strip()
        if tag:
            filter_state.filter_tag = tag
            print(f"\nTag filter applied: {tag}")
            print("View tasks to see filtered results.")
        else:
            print("\nNo tag entered. Filter not applied.")

    elif choice == "4":
        print("\nFilter cancelled.")

    else:
        print("\nInvalid choice. Filter not applied.")

    wait_for_enter()


def handle_clear_filters() -> None:
    """Handle Clear All Filters menu option.

    Resets all active filters to default state (no filters active).
    """
    print("\n--- CLEAR ALL FILTERS ---")
    initialize_filter_state()
    print("All filters have been cleared.")
    print("View tasks to see all tasks.")
    wait_for_enter()


def handle_add_task() -> None:
    """Handle Add Task menu option.

    Prompts user for title, description, priority, tags, and optional daily recurrence,
    validates input, and creates a new task.
    """
    print("\n--- ADD NEW TASK ---")
    title = input("Enter title: ").strip()
    description = input("Enter description: ").strip()
    priority = input("Enter priority (high/medium/low) [default: medium]: ").strip().lower()
    if priority not in ["high", "medium", "low"]:
        priority = "medium"
    tags_input = input("Enter tags (comma-separated, or leave blank): ").strip()
    tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()] if tags_input else []

    # Prompt for daily recurrence
    recurrence_pattern = None
    recurrence_input = input("Make this task recurring daily? (yes/no) [default: no]: ").strip().lower()
    if recurrence_input in ["yes", "y"]:
        interval_input = input("Repeat every how many days? [default: 1]: ").strip()
        try:
            interval = int(interval_input) if interval_input else 1
            if interval < 1:
                print("Warning: Interval must be at least 1. Using default (1 day).")
                interval = 1
            recurrence_pattern = RecurrencePattern(type="daily", interval=interval)
            print(f"✓ Task will recur every {interval} day(s)")
        except ValueError:
            print("Warning: Invalid interval. Task will not recur.")

    try:
        validate_task_input(title, description)
        service = get_service()
        task_id = service.create_task(title, description, priority=priority, tags=tags)

        # Set recurrence pattern if specified
        if recurrence_pattern:
            service.update_task(task_id, title=title, description=description,
                              recurrence_pattern=recurrence_pattern)

        tags_str = f" [tags: {', '.join(tags)}]" if tags else ""
        recur_str = f" (repeats every {recurrence_pattern.interval} day(s))" if recurrence_pattern else ""
        print(f"\nSuccess: Added task {task_id}: {title} (priority: {priority}){tags_str}{recur_str}")
    except ValidationError as e:
        print(f"\nError: {handle_error(e, 'add_task')}", file=sys.stderr)

    wait_for_enter()



def handle_view_tasks() -> None:
    """Handle View All Tasks menu option.

    Applies any active filters from filter_state before displaying tasks.
    Displays active filter state above the task list if filters are applied.
    """
    print("\n--- YOUR TASKS ---")
    try:
        service = get_service()
        tasks = service.list_tasks()

        # Track if filters are active
        filters_active = False

        # Apply active filters if any
        if filter_state is not None:
            storage = service._storage

            # Apply search filter
            if filter_state.search_keyword:
                tasks = storage.search(tasks, filter_state.search_keyword)
                filters_active = True

            # Apply priority filter
            if filter_state.filter_priority:
                tasks = storage.filter_by_priority(tasks, filter_state.filter_priority)
                filters_active = True

            # Apply tag filter
            if filter_state.filter_tag:
                tasks = storage.filter_by_tag(tasks, filter_state.filter_tag)
                filters_active = True

            # Apply status filter
            if filter_state.filter_status is not None:
                tasks = storage.filter_by_status(tasks, filter_state.filter_status)
                filters_active = True

        # Apply sorting if active
        if filter_state is not None and filter_state.sort_by is not None:
            storage = service._storage
            tasks = storage.sort(tasks, filter_state.sort_by, filter_state.sort_order)
            filters_active = True  # Count sort as an active filter operation

        # Display active filters if any
        filter_display = format_active_filters()
        if filter_display:
            print(f"\n{filter_display}\n")

        # Display active sort if any
        sort_display = format_active_sort()
        if sort_display:
            print(f"\n{sort_display}\n")

        if not tasks:
            if filters_active:
                print("No tasks match your search/filter/sort criteria.")
            else:
                print("No tasks found.")
        else:
            # Updated formatting with priority, tags, recurring indicator, and next occurrence
            print(f"{'ID':<3} | {'':<2} | {'Status':<8} | {'Priority':<8} | {'Next Due':<10} | Tags | Title")
            print("---+----+----------+----------+------------+------+------")

            for task in tasks:
                status = colorize_status(task.completed)
                priority_colored = colorize_priority(task.priority)
                tags_str = ", ".join(task.tags) if task.tags else "-"

                # Add recurring indicator
                recur_indicator = "🔄" if task.recurrence_pattern and task.recurrence_pattern.type != "none" else "  "

                # Format next_occurrence date
                next_due = ""
                if task.next_occurrence:
                    # Show just the date part (YYYY-MM-DD)
                    next_due = task.next_occurrence[:10]
                elif task.recurrence_pattern and task.recurrence_pattern.type != "none":
                    next_due = "-"
                else:
                    next_due = "-"

                print(f"{task.id:<3} | {recur_indicator} | {status:<8} | {priority_colored:<8} | {next_due:<10} | {tags_str:<4} | {task.title}")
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
        print(f"Current Priority: {task.priority}")
        print(f"Current Tags: {', '.join(task.tags) if task.tags else 'None'}")

        title = input("Enter new title (leave blank to keep current): ").strip()
        if not title:
            title = None

        description = input("Enter new description (leave blank to keep current): ").strip()
        if not description:
            description = None

        priority_input = input("Enter new priority (high/medium/low, leave blank to keep current): ").strip().lower()
        priority = None
        if priority_input and priority_input in ["high", "medium", "low"]:
            priority = priority_input

        tags_input = input("Enter new tags (comma-separated, leave blank to keep current): ").strip()
        tags = None
        if tags_input:
            tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()]

        updated_task = service.update_task(task_id, title=title, description=description, priority=priority, tags=tags)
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
    {"label": "Search Tasks", "handler": handle_search_tasks},
    {"label": "Filter Tasks", "handler": handle_filter_tasks},
    {"label": "Sort Tasks", "handler": handle_set_sort},
    {"label": "Clear Sort", "handler": handle_clear_sort},
    {"label": "Clear All Filters", "handler": handle_clear_filters},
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
    # Initialize filter state at menu start
    initialize_filter_state()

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
