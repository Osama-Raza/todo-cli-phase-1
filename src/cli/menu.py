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
from src.lib.date_parser import format_due_date, get_relative_time, is_overdue, is_upcoming, get_overdue_status_function, get_upcoming_status_function
from src.lib.colors import Colors


@dataclass
class FilterState:
    """Session state for active search, filter, and sort criteria.

    Attributes:
        search_keyword: Keyword for searching task titles and descriptions
        filter_priority: Priority level filter (high/medium/low)
        filter_tag: Tag name filter
        filter_status: Completion status filter (True=complete, False=incomplete)
        filter_due_date_status: Due date status filter (overdue, upcoming, no_due_date, date_range)
        filter_start_date: Start date for date range filtering
        filter_end_date: End date for date range filtering
        sort_by: Sort criterion (priority, created_at, updated_at, title, id)
        sort_order: Sort direction (asc or desc)
    """
    search_keyword: str | None = None
    filter_priority: str | None = None
    filter_tag: str | None = None
    filter_status: bool | None = None
    filter_due_date_status: str | None = None  # "overdue", "upcoming", "no_due_date", "date_range"
    filter_start_date: str | None = None  # ISO format date string
    filter_end_date: str | None = None  # ISO format date string
    sort_by: str | None = None
    sort_order: str = "asc"


# Module-level filter state for current menu session
filter_state: FilterState | None = None


def format_recurrence_display(pattern: RecurrencePattern | None) -> str:
    """Format recurrence pattern for display.

    Args:
        pattern: The recurrence pattern to format, or None for no recurrence.

    Returns:
        Human-readable string describing the recurrence pattern.
    """
    if not pattern or pattern.type == "none":
        return ""

    if pattern.type == "daily":
        interval = pattern.interval or 1
        if interval == 1:
            return "Repeats daily"
        else:
            return f"Repeats every {interval} days"

    elif pattern.type == "weekly":
        if not pattern.weekdays:
            return "Repeats weekly"

        weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        weekday_str = "/".join([weekday_names[day] for day in pattern.weekdays if 0 <= day <= 6])
        interval = pattern.interval or 1

        if interval == 1:
            return f"Repeats {weekday_str}"
        else:
            return f"Repeats every {interval} weeks on {weekday_str}"

    elif pattern.type == "monthly":
        if pattern.day_of_month is None:
            return "Repeats monthly"

        if pattern.day_of_month == -1:
            return "Repeats monthly on last day"
        else:
            interval = pattern.interval or 1
            if interval == 1:
                return f"Repeats monthly on day {pattern.day_of_month}"
            else:
                return f"Repeats every {interval} months on day {pattern.day_of_month}"

    elif pattern.type == "yearly":
        if pattern.month is None or pattern.day_of_year is None:
            return "Repeats yearly"

        interval = pattern.interval or 1
        month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        if interval == 1:
            return f"Repeats yearly on {month_names[pattern.month]} {pattern.day_of_year}"
        else:
            return f"Repeats every {interval} years on {month_names[pattern.month]} {pattern.day_of_year}"

    return "Repeats periodically"


def format_due_date_display(task) -> str:
    """Format due date for display with visual indicators.

    Args:
        task: The task object with due_date attribute.

    Returns:
        Human-readable string describing the due date with visual indicators.
    """
    if not task.due_date:
        return ""

    try:
        from datetime import datetime
        from src.lib.colors import colorize_due_date_status

        # Parse the due date
        due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00').replace('z', '+00:00'))

        # Determine if overdue or upcoming
        is_task_overdue = is_overdue(due_datetime)
        is_task_upcoming = is_upcoming(due_datetime, hours=24)

        # Format the due date display
        formatted_date = format_due_date(due_datetime)

        if is_task_overdue:
            return colorize_due_date_status(f"⚠️ Overdue: {formatted_date}", is_overdue=True, is_upcoming=False)
        elif is_task_upcoming:
            return colorize_due_date_status(f"📅 Due Soon: {formatted_date}", is_overdue=False, is_upcoming=True)
        else:
            return colorize_due_date_status(f"📅 {formatted_date}", is_overdue=False, is_upcoming=False)
    except (ValueError, TypeError):
        # If parsing fails, return the raw date string
        return f"📅 {task.due_date}"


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

    if filter_state.filter_due_date_status:
        due_date_status_map = {
            "overdue": "Overdue",
            "upcoming": "Upcoming (due in 24h)",
            "no_due_date": "No due date"
        }
        if filter_state.filter_due_date_status == "date_range":
            if filter_state.filter_start_date and filter_state.filter_end_date:
                filters.append(f"Date Range={filter_state.filter_start_date} to {filter_state.filter_end_date}")
        else:
            status_label = due_date_status_map.get(filter_state.filter_due_date_status, filter_state.filter_due_date_status)
            filters.append(f"Due Date Status={status_label}")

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
    global filter_state
    if filter_state is None:
        filter_state = FilterState()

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

    Displays a sub-menu for filtering by priority, status, tag, or due date status.
    Updates the filter state based on user selection.
    """
    global filter_state
    if filter_state is None:
        filter_state = FilterState()

    print("\n--- FILTER TASKS ---")
    print("Select filter type:")
    print("1. Filter by Priority")
    print("2. Filter by Status")
    print("3. Filter by Tag")
    print("4. Filter by Due Date Status")
    print("5. Cancel")

    choice = input("\nEnter your choice (1-5): ").strip()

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
        # Filter by due date status
        print("\nSelect due date filter:")
        print("1. Overdue tasks")
        print("2. Upcoming tasks (due within 24 hours)")
        print("3. Tasks with no due date")
        print("4. Tasks within date range")
        due_date_choice = input("Enter your choice (1-4): ").strip()

        if due_date_choice == "1":
            filter_state.filter_due_date_status = "overdue"
            print("\nDue date filter applied: overdue tasks")
            print("View tasks to see filtered results.")
        elif due_date_choice == "2":
            filter_state.filter_due_date_status = "upcoming"
            print("\nDue date filter applied: upcoming tasks")
            print("View tasks to see filtered results.")
        elif due_date_choice == "3":
            filter_state.filter_due_date_status = "no_due_date"
            print("\nDue date filter applied: tasks with no due date")
            print("View tasks to see filtered results.")
        elif due_date_choice == "4":
            # Filter by date range
            from src.lib.date_parser import parse_date
            start_date_input = input("Enter start date (e.g., '2025-01-01' or 'today'): ").strip()
            end_date_input = input("Enter end date (e.g., '2025-12-31' or 'next week'): ").strip()

            start_date = parse_date(start_date_input)
            end_date = parse_date(end_date_input)

            if start_date and end_date:
                # Store as ISO format strings for later processing
                filter_state.filter_due_date_status = "date_range"
                filter_state.filter_start_date = start_date.isoformat()
                filter_state.filter_end_date = end_date.isoformat()
                print(f"\nDate range filter applied: {start_date_input} to {end_date_input}")
                print("View tasks to see filtered results.")
            else:
                print("\nInvalid date format. Filter not applied.")
        else:
            print("\nInvalid choice. Filter not applied.")

    elif choice == "5":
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

    Prompts user for title, description, priority, tags, due date, reminders, and optional recurrence,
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

    # Prompt for due date
    due_date = None
    due_date_input = input("Set due date? (y/n) [default: n]: ").strip().lower()
    if due_date_input in ["y", "yes"]:
        from src.lib.date_parser import parse_date
        due_date_str = input("Enter due date (e.g., 'tomorrow', '2025-01-15', 'Jan 15 2025'): ").strip()
        parsed_date = parse_date(due_date_str)
        if parsed_date:
            due_date = parsed_date.isoformat()
            print(f"✓ Task will be due on {parsed_date.strftime('%b %d, %Y at %I:%M %p')}")
        else:
            print("Warning: Invalid date format. Task will not have a due date.")

    # Prompt for reminders
    reminders = []
    if due_date:
        reminder_input = input("Set reminders? (y/n) [default: n]: ").strip().lower()
        if reminder_input in ["y", "yes"]:
            print("Choose reminder type:")
            print("1. Predefined options")
            print("2. Custom time before due date")
            reminder_type = input("Enter choice (1-2) [default: 1]: ").strip()

            if reminder_type == "2":  # Custom
                try:
                    minutes_before = int(input("How many minutes before due date to remind? "))
                    if minutes_before > 0:
                        reminders.append({"time_before": minutes_before, "type": "custom"})
                        print(f"✓ Reminder set for {minutes_before} minutes before due date")
                    else:
                        print("Warning: Minutes must be positive. No reminder set.")
                except ValueError:
                    print("Warning: Invalid number. No reminder set.")
            else:  # Predefined options
                from src.services.reminder_service import ReminderService
                reminder_service = ReminderService()
                options = reminder_service.get_predefined_reminder_options()

                print("Select reminder times (comma-separated numbers):")
                for i, option in enumerate(options, 1):
                    print(f"{i}. {option['label']}")

                selected_indices = input("Enter choice(s) (e.g., '1,3,4'): ").strip()
                if selected_indices:
                    for idx_str in selected_indices.split(","):
                        try:
                            idx = int(idx_str.strip()) - 1
                            if 0 <= idx < len(options):
                                reminder_opt = options[idx]
                                reminders.append({"time_before": reminder_opt["time_before"], "type": "predefined"})
                                print(f"✓ Reminder set for {reminder_opt['label']} before due date")
                            else:
                                print(f"Warning: Invalid option {idx_str}. Skipping.")
                        except ValueError:
                            print(f"Warning: Invalid number {idx_str}. Skipping.")

    # Prompt for recurrence type
    recurrence_pattern = None
    recurrence_input = input("Make this task recurring? (daily/weekly/monthly/yearly/no) [default: no]: ").strip().lower()

    if recurrence_input in ["daily", "d"]:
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

    elif recurrence_input in ["weekly", "w"]:
        # Prompt for weekly interval
        interval_input = input("Repeat every how many weeks? [default: 1]: ").strip()
        try:
            interval = int(interval_input) if interval_input else 1
            if interval < 1:
                print("Warning: Interval must be at least 1. Using default (1 week).")
                interval = 1

            # Prompt for weekdays
            print("Enter weekdays for recurrence (comma-separated numbers, 0=Monday, 6=Sunday):")
            print("Examples: '0' (every Monday), '0,2,4' (Mon/Wed/Fri), '0,1,2,3,4' (Mon-Fri)")
            weekdays_input = input("Weekdays (0-6): ").strip()

            if weekdays_input:
                weekdays = []
                for day_str in weekdays_input.split(","):
                    day_str = day_str.strip()
                    try:
                        day = int(day_str)
                        if 0 <= day <= 6:
                            weekdays.append(day)
                        else:
                            print(f"Warning: Invalid weekday {day}, skipping...")
                    except ValueError:
                        print(f"Warning: Invalid weekday '{day_str}', skipping...")

                if weekdays:
                    recurrence_pattern = RecurrencePattern(type="weekly", interval=interval, weekdays=weekdays)
                    weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                    weekday_str = "/".join([weekday_names[day] for day in weekdays])
                    print(f"✓ Task will recur every {interval} week(s) on {weekday_str}")
                else:
                    print("Warning: No valid weekdays provided. Task will not recur.")
            else:
                print("Warning: No weekdays provided. Task will not recur.")
        except ValueError:
            print("Warning: Invalid interval. Task will not recur.")

    elif recurrence_input in ["monthly", "m"]:
        # Prompt for monthly interval
        interval_input = input("Repeat every how many months? [default: 1]: ").strip()
        try:
            interval = int(interval_input) if interval_input else 1
            if interval < 1:
                print("Warning: Interval must be at least 1. Using default (1 month).")
                interval = 1

            # Prompt for day of month
            day_input = input("Day of month (1-31, or -1 for last day of month): ").strip()
            try:
                day_of_month = int(day_input) if day_input else 1
                if day_of_month != -1 and (day_of_month < 1 or day_of_month > 31):
                    print("Warning: Invalid day. Using default (1st of month).")
                    day_of_month = 1

                recurrence_pattern = RecurrencePattern(type="monthly", interval=interval, day_of_month=day_of_month)
                if day_of_month == -1:
                    print(f"✓ Task will recur on the last day of every {interval} month(s)")
                else:
                    print(f"✓ Task will recur on day {day_of_month} of every {interval} month(s)")
            except ValueError:
                print("Warning: Invalid day. Task will not recur.")
        except ValueError:
            print("Warning: Invalid interval. Task will not recur.")

    elif recurrence_input in ["yearly", "y"]:
        # Prompt for yearly interval
        interval_input = input("Repeat every how many years? [default: 1]: ").strip()
        try:
            interval = int(interval_input) if interval_input else 1
            if interval < 1:
                print("Warning: Interval must be at least 1. Using default (1 year).")
                interval = 1

            # Prompt for month
            month_input = input("Month (1-12, 1=January, 12=December): ").strip()
            try:
                month = int(month_input) if month_input else 1
                if month < 1 or month > 12:
                    print("Warning: Invalid month. Using default (January).")
                    month = 1

                # Prompt for day of year
                day_input = input(f"Day of month in {['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][month]} (1-31): ").strip()
                try:
                    day_of_year = int(day_input) if day_input else 1
                    if day_of_year < 1 or day_of_year > 31:
                        print("Warning: Invalid day. Using default (1st).")
                        day_of_year = 1

                    recurrence_pattern = RecurrencePattern(type="yearly", interval=interval, month=month, day_of_year=day_of_year)
                    month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                    print(f"✓ Task will recur on {month_names[month]} {day_of_year} every {interval} year(s)")
                except ValueError:
                    print("Warning: Invalid day. Task will not recur.")
            except ValueError:
                print("Warning: Invalid month. Task will not recur.")
        except ValueError:
            print("Warning: Invalid interval. Task will not recur.")

    try:
        validate_task_input(title, description)
        service = get_service()

        # Create task with due date and reminders
        task_id = service.create_task(title, description, priority=priority, tags=tags,
                                    due_date=due_date, reminders=reminders)

        # Set recurrence pattern if specified
        if recurrence_pattern:
            updated_task = service.update_task(task_id, title=title, description=description,
                              recurrence_pattern=recurrence_pattern)

        tags_str = f" [tags: {', '.join(tags)}]" if tags else ""
        recur_str = ""
        if recurrence_pattern:
            if recurrence_pattern.type == "daily":
                recur_str = f" (repeats every {recurrence_pattern.interval} day(s))"
            elif recurrence_pattern.type == "weekly":
                weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                weekday_str = "/".join([weekday_names[day] for day in recurrence_pattern.weekdays])
                recur_str = f" (repeats every {recurrence_pattern.interval} week(s) on {weekday_str})"

        due_date_str = f" (Due: {due_date[:10]})" if due_date else ""
        reminder_str = f" (Reminders: {len(reminders)})" if reminders else ""

        print(f"\nSuccess: Added task {task_id}: {title} (priority: {priority}){due_date_str}{reminder_str}{tags_str}{recur_str}")
    except ValidationError as e:
        print(f"\nError: {handle_error(e, 'add_task')}", file=sys.stderr)

    wait_for_enter()



def handle_view_tasks() -> None:
    """Handle View All Tasks menu option.

    Applies any active filters from filter_state before displaying tasks.
    Displays active filter state above the task list if filters are applied.
    """
    global filter_state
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

        # Apply due date status filter if active
        if filter_state is not None and filter_state.filter_due_date_status:
            from datetime import datetime
            filtered_tasks = []

            for task in tasks:
                include_task = False

                if filter_state.filter_due_date_status == "overdue":
                    # Filter for overdue tasks
                    if task.due_date:
                        try:
                            due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                            if is_overdue(due_datetime) and not task.completed:
                                include_task = True
                        except ValueError:
                            # If parsing fails, skip this task
                            pass
                elif filter_state.filter_due_date_status == "upcoming":
                    # Filter for upcoming tasks (due within 24 hours)
                    if task.due_date:
                        try:
                            due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                            if is_upcoming(due_datetime, hours=24) and not task.completed:
                                include_task = True
                        except ValueError:
                            # If parsing fails, skip this task
                            pass
                elif filter_state.filter_due_date_status == "no_due_date":
                    # Filter for tasks with no due date
                    if not task.due_date:
                        include_task = True
                elif filter_state.filter_due_date_status == "date_range":
                    # Filter for tasks within date range
                    if task.due_date and filter_state.filter_start_date and filter_state.filter_end_date:
                        try:
                            task_due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                            start_datetime = datetime.fromisoformat(filter_state.filter_start_date.replace('Z', '+00:00'))
                            end_datetime = datetime.fromisoformat(filter_state.filter_end_date.replace('Z', '+00:00'))

                            if start_datetime <= task_due_datetime <= end_datetime:
                                include_task = True
                        except ValueError:
                            # If parsing fails, skip this task
                            pass

                if include_task:
                    filtered_tasks.append(task)

            tasks = filtered_tasks
            filters_active = True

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
            print(f"{'ID':<3} | {'':<2} | {'Status':<8} | {'Priority':<8} | {'Next Due':<10} | {'Due Date':<15} | Tags | Title")
            print("---+----+----------+----------+------------+---------------+------+------")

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

                # Format due date display with visual indicators
                due_date_str = ""
                if task.due_date:
                    from datetime import datetime
                    try:
                        due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                        is_task_overdue = is_overdue(due_datetime) and not task.completed
                        is_task_upcoming = is_upcoming(due_datetime, hours=24) and not is_task_overdue and not task.completed

                        # Use the colorize function for proper ANSI code handling
                        from src.lib.colors import colorize_due_date_status
                        formatted_date = due_datetime.strftime('%m-%d')

                        if is_task_overdue:
                            due_date_str = colorize_due_date_status(f"⚠️ {formatted_date} ⚠️", is_overdue=True, is_upcoming=False)
                        elif is_task_upcoming:
                            due_date_str = colorize_due_date_status(f"📅 {formatted_date} 📅", is_overdue=False, is_upcoming=True)
                        else:
                            due_date_str = colorize_due_date_status(f"📅 {formatted_date}", is_overdue=False, is_upcoming=False)
                    except ValueError:
                        # If parsing fails, show the raw date
                        due_date_str = f"📅 {task.due_date[:10]}"

                print(f"{task.id:<3} | {recur_indicator} | {status:<8} | {priority_colored:<8} | {next_due:<10} | {due_date_str:<15} | {tags_str:<4} | {task.title}")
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

        # Display current due date and reminders
        due_date_str = "None"
        if task.due_date:
            try:
                from datetime import datetime
                due_datetime = datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
                due_date_str = due_datetime.strftime('%b %d, %Y at %I:%M %p')
            except ValueError:
                due_date_str = task.due_date
        print(f"Current Due Date: {due_date_str}")

        reminders_str = f"{len(task.reminders)} reminder(s)" if task.reminders else "None"
        print(f"Current Reminders: {reminders_str}")

        # Display current recurrence pattern
        if task.recurrence_pattern and task.recurrence_pattern.type != "none":
            if task.recurrence_pattern.type == "daily":
                print(f"Current Recurrence: Daily, every {task.recurrence_pattern.interval} day(s)")
            elif task.recurrence_pattern.type == "weekly":
                weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                weekday_str = "/".join([weekday_names[day] for day in task.recurrence_pattern.weekdays])
                print(f"Current Recurrence: Weekly, every {task.recurrence_pattern.interval} week(s) on {weekday_str}")
        else:
            print("Current Recurrence: None")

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

        # Ask if user wants to update due date
        due_date = task.due_date  # Start with existing due date
        due_date_update = input("Update due date? (y/n/remove) [default: no]: ").strip().lower()
        if due_date_update in ["y", "yes"]:
            from src.lib.date_parser import parse_date
            due_date_str = input("Enter new due date (e.g., 'tomorrow', '2025-01-15', 'Jan 15 2025'): ").strip()
            parsed_date = parse_date(due_date_str)
            if parsed_date:
                due_date = parsed_date.isoformat()
                print(f"✓ Due date updated to {parsed_date.strftime('%b %d, %Y at %I:%M %p')}")
            else:
                print("Warning: Invalid date format. Keeping current due date.")
        elif due_date_update in ["remove", "r"]:
            due_date = None
            print("✓ Due date removed.")

        # Ask if user wants to update reminders
        reminders = task.reminders  # Start with existing reminders
        if due_date:  # Only allow reminder updates if there's a due date
            reminder_update = input("Update reminders? (y/n/remove) [default: no]: ").strip().lower()
            if reminder_update in ["y", "yes"]:
                print("Choose reminder type:")
                print("1. Predefined options")
                print("2. Custom time before due date")
                reminder_type = input("Enter choice (1-2) [default: 1]: ").strip()

                new_reminders = []
                if reminder_type == "2":  # Custom
                    try:
                        minutes_before = int(input("How many minutes before due date to remind? "))
                        if minutes_before > 0:
                            new_reminders.append({"time_before": minutes_before, "type": "custom", "sent": False})
                            print(f"✓ Reminder set for {minutes_before} minutes before due date")
                        else:
                            print("Warning: Minutes must be positive. Keeping current reminders.")
                    except ValueError:
                        print("Warning: Invalid number. Keeping current reminders.")
                else:  # Predefined options
                    from src.services.reminder_service import ReminderService
                    reminder_service = ReminderService()
                    options = reminder_service.get_predefined_reminder_options()

                    print("Select reminder times (comma-separated numbers):")
                    for i, option in enumerate(options, 1):
                        print(f"{i}. {option['label']}")

                    selected_indices = input("Enter choice(s) (e.g., '1,3,4'): ").strip()
                    if selected_indices:
                        for idx_str in selected_indices.split(","):
                            try:
                                idx = int(idx_str.strip()) - 1
                                if 0 <= idx < len(options):
                                    reminder_opt = options[idx]
                                    new_reminders.append({"time_before": reminder_opt["time_before"], "type": "predefined", "sent": False})
                                    print(f"✓ Reminder set for {reminder_opt['label']} before due date")
                                else:
                                    print(f"Warning: Invalid option {idx_str}. Skipping.")
                            except ValueError:
                                print(f"Warning: Invalid number {idx_str}. Skipping.")
                    else:
                        new_reminders = []  # No reminders selected

                if new_reminders or reminder_update == "remove":
                    reminders = new_reminders
                    print(f"✓ Reminders updated to {len(reminders)} reminder(s)")
            elif reminder_update in ["remove", "r"]:
                reminders = []
                print("✓ All reminders removed.")
        elif due_date_update not in ["remove", "r"]:  # Only show warning if due date isn't being removed
            print("Note: Task has no due date, so no reminders can be set.")

        # Ask if user wants to update recurrence pattern
        recurrence_update = input("Update recurrence pattern? (daily/weekly/monthly/yearly/remove/no) [default: no]: ").strip().lower()
        recurrence_pattern = task.recurrence_pattern  # Start with existing pattern

        if recurrence_update in ["daily", "d"]:
            interval_input = input("Repeat every how many days? [default: 1]: ").strip()
            try:
                interval = int(interval_input) if interval_input else 1
                if interval < 1:
                    print("Warning: Interval must be at least 1. Using default (1 day).")
                    interval = 1
                recurrence_pattern = RecurrencePattern(type="daily", interval=interval)
                print(f"✓ Task will recur daily every {interval} day(s)")
            except ValueError:
                print("Warning: Invalid interval. Keeping current recurrence pattern.")

        elif recurrence_update in ["weekly", "w"]:
            # Prompt for weekly interval
            interval_input = input("Repeat every how many weeks? [default: 1]: ").strip()
            try:
                interval = int(interval_input) if interval_input else 1
                if interval < 1:
                    print("Warning: Interval must be at least 1. Using default (1 week).")
                    interval = 1

                # Prompt for weekdays
                print("Enter weekdays for recurrence (comma-separated numbers, 0=Monday, 6=Sunday):")
                print("Examples: '0' (every Monday), '0,2,4' (Mon/Wed/Fri), '0,1,2,3,4' (Mon-Fri)")
                weekdays_input = input("Weekdays (0-6): ").strip()

                if weekdays_input:
                    weekdays = []
                    for day_str in weekdays_input.split(","):
                        day_str = day_str.strip()
                        try:
                            day = int(day_str)
                            if 0 <= day <= 6:
                                weekdays.append(day)
                            else:
                                print(f"Warning: Invalid weekday {day}, skipping...")
                        except ValueError:
                            print(f"Warning: Invalid weekday '{day_str}', skipping...")

                    if weekdays:
                        recurrence_pattern = RecurrencePattern(type="weekly", interval=interval, weekdays=weekdays)
                        weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                        weekday_str = "/".join([weekday_names[day] for day in weekdays])
                        print(f"✓ Task will recur every {interval} week(s) on {weekday_str}")
                    else:
                        print("Warning: No valid weekdays provided. Keeping current recurrence pattern.")
                else:
                    print("Warning: No weekdays provided. Keeping current recurrence pattern.")
            except ValueError:
                print("Warning: Invalid interval. Keeping current recurrence pattern.")

        elif recurrence_update in ["monthly", "m"]:
            # Prompt for monthly interval
            interval_input = input("Repeat every how many months? [default: 1]: ").strip()
            try:
                interval = int(interval_input) if interval_input else 1
                if interval < 1:
                    print("Warning: Interval must be at least 1. Using default (1 month).")
                    interval = 1

                # Prompt for day of month
                day_input = input("Day of month (1-31, or -1 for last day of month): ").strip()
                try:
                    day_of_month = int(day_input) if day_input else 1
                    if day_of_month != -1 and (day_of_month < 1 or day_of_month > 31):
                        print("Warning: Invalid day. Using default (1st of month).")
                        day_of_month = 1

                    recurrence_pattern = RecurrencePattern(type="monthly", interval=interval, day_of_month=day_of_month)
                    if day_of_month == -1:
                        print(f"✓ Task will recur on the last day of every {interval} month(s)")
                    else:
                        print(f"✓ Task will recur on day {day_of_month} of every {interval} month(s)")
                except ValueError:
                    print("Warning: Invalid day. Keeping current recurrence pattern.")
            except ValueError:
                print("Warning: Invalid interval. Keeping current recurrence pattern.")

        elif recurrence_update in ["yearly", "y"]:
            # Prompt for yearly interval
            interval_input = input("Repeat every how many years? [default: 1]: ").strip()
            try:
                interval = int(interval_input) if interval_input else 1
                if interval < 1:
                    print("Warning: Interval must be at least 1. Using default (1 year).")
                    interval = 1

                # Prompt for month
                month_input = input("Month (1-12, 1=January, 12=December): ").strip()
                try:
                    month = int(month_input) if month_input else 1
                    if month < 1 or month > 12:
                        print("Warning: Invalid month. Using default (January).")
                        month = 1

                    # Prompt for day of year
                    day_input = input(f"Day of month in {['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][month]} (1-31): ").strip()
                    try:
                        day_of_year = int(day_input) if day_input else 1
                        if day_of_year < 1 or day_of_year > 31:
                            print("Warning: Invalid day. Using default (1st).")
                            day_of_year = 1

                        recurrence_pattern = RecurrencePattern(type="yearly", interval=interval, month=month, day_of_year=day_of_year)
                        month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                        print(f"✓ Task will recur on {month_names[month]} {day_of_year} every {interval} year(s)")
                    except ValueError:
                        print("Warning: Invalid day. Keeping current recurrence pattern.")
                except ValueError:
                    print("Warning: Invalid month. Keeping current recurrence pattern.")
            except ValueError:
                print("Warning: Invalid interval. Keeping current recurrence pattern.")

        elif recurrence_update in ["remove", "r"]:
            # Remove recurrence pattern
            recurrence_pattern = RecurrencePattern(type="none")
            print("✓ Recurrence pattern removed.")

        updated_task = service.update_task(task_id, title=title, description=description, priority=priority, tags=tags,
                                        due_date=due_date, reminders=reminders, recurrence_pattern=recurrence_pattern)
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


def handle_check_reminders() -> None:
    """Handle Check Reminders menu option."""
    print("\n--- CHECK REMINDERS ---")
    try:
        service = get_service()
        tasks = service.list_tasks()

        from src.services.reminder_service import ReminderService
        reminder_service = ReminderService()

        stats = reminder_service.check_and_send_reminders(tasks)

        print(f"Checked {stats['checked_tasks']} tasks for reminders")
        print(f"Sent {stats['sent_reminders']} reminder notifications")
        if stats['errors'] > 0:
            print(f"Encountered {stats['errors']} errors during reminder checking")

        if stats['sent_reminders'] > 0:
            print("Reminder notifications have been sent for upcoming tasks.")
        else:
            print("No reminders were due at this time.")

    except Exception as e:
        print(f"\nError: {handle_error(e, 'check_reminders')}", file=sys.stderr)

    wait_for_enter()


def handle_stop_recurrence() -> None:
    """Handle Stop Recurrence menu option."""
    print("\n--- STOP TASK RECURRENCE ---")
    try:
        task_id_str = input("Enter task ID to stop recurrence for: ").strip()
        if not task_id_str.isdigit():
            raise ValidationError("id", "must be a number")
        task_id = int(task_id_str)
        validate_task_id(task_id)

        service = get_service()
        task = service.get_task(task_id)

        # Check if task currently has recurrence
        if not task.recurrence_pattern or task.recurrence_pattern.type == "none":
            print(f"\nTask {task_id} does not have recurrence enabled.")
            wait_for_enter()
            return

        # Update task to remove recurrence pattern
        stop_pattern = RecurrencePattern(type="none")
        updated_task = service.update_task(
            task_id,
            title=task.title,
            description=task.description,
            priority=task.priority,
            tags=task.tags,
            recurrence_pattern=stop_pattern
        )

        print(f"\nSuccess: Stopped recurrence for task {updated_task.id}")
        print(f"Task will no longer repeat after completion.")

    except (ValidationError, TaskNotFoundError) as e:
        print(f"\nError: {handle_error(e, 'stop_recurrence')}", file=sys.stderr)
    except Exception as e:
        print(f"\nError: {handle_error(e, 'stop_recurrence')}", file=sys.stderr)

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
    {"label": "Check Reminders", "handler": handle_check_reminders},
    {"label": "Stop Task Recurrence", "handler": handle_stop_recurrence},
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
