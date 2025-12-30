# Quickstart: Interactive CLI Menu

## Running the Interactive Menu

```bash
# Enter interactive menu mode (no arguments)
uv run todo

# Or with Python directly
python -m src.cli.parser
```

## Menu Navigation

```
================================
    TODO APP - MAIN MENU
================================
1. Add Task
2. View All Tasks
3. Update Task
4. Delete Task
5. Mark Task Complete
6. Mark Task Incomplete
7. Exit
================================
Enter your choice (1-7):
```

## Usage Examples

### Adding a Task via Menu

```
Enter your choice (1-7): 1
Enter task title: Buy milk
Enter task description: Get 2% from store
Added task 1: Buy milk

Press Enter to continue...
```

### Viewing All Tasks

```
Enter your choice (1-7): 2
ID  | Status   | Title
---+----------+------
1   | [ ]      | Buy milk
2   | [ ]      | Call mom

Press Enter to continue...
```

### Completing a Task

```
Enter your choice (1-7): 5
Enter task ID to complete: 1
Completed task 1: Buy milk

Press Enter to continue...
```

### Exiting

```
Enter your choice (1-7): 7
# Program exits with code 0
```

## Running Tests

```bash
# Run all tests including menu tests
uv run pytest

# Run only menu tests
uv run pytest tests/unit/test_menu.py
uv run pytest tests/integration/test_menu.py

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing
```

## Backward Compatibility

The command-line argument mode still works:

```bash
uv run todo add "Buy milk" "Get 2% from store"
uv run todo list
uv run todo complete 1
uv run todo delete 1
```

Both modes share the same underlying TaskService, so data persists between invocations within the same session.
