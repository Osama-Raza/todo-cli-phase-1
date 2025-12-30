# Implementation Plan: Interactive CLI Menu

**Branch**: `002-interactive-menu` | **Date**: 2025-12-29 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/002-interactive-menu/spec.md`

## Summary

Add an interactive CLI menu interface to the existing todo-cli application. When users run `todo` without arguments, they will see a numbered menu with 7 options for task management. The existing command-line argument mode remains intact for users who prefer direct commands.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: argparse (stdlib), sys.stdin (stdlib)
**Storage**: In-memory Python dictionary (existing TaskService)
**Testing**: pytest
**Target Platform**: Linux/macOS/Windows console
**Project Type**: Single CLI application (extension)
**Performance Goals**: Sub-second response for all menu operations
**Constraints**: Must maintain backward compatibility with existing CLI arguments

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status |
|-----------|-------------|--------|
| I. AI-First Development | All code via Claude Code only | ✅ All code generated through agent workflow |
| II. Clean Architecture | Menu logic separated from command handlers | ✅ src/cli/menu.py (new file) |
| III. Type Safety | Type hints + docstrings on all public APIs | ✅ Enforced in implementation |
| IV. Test-First Development | TDD for every feature | ✅ Tests before implementation |
| V. Reusable Intelligence | Integration with existing skills/agents | ✅ error-handling-skill, validation-agent |
| VI. Tech Stack Compliance | Python 3.13+, UV, in-memory | ✅ Confirmed |

## Project Structure

### Documentation (this feature)

```text
specs/002-interactive-menu/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (if needed)
├── spec.md              # Feature specification
├── data-model.md        # Phase 1 output (if needed)
├── quickstart.md        # Phase 1 output (if needed)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (additions to existing)

```text
src/
├── cli/
│   ├── parser.py        # Existing - modified main() for mode detection
│   └── menu.py          # NEW - Interactive menu implementation
└── lib/
    └── errors.py        # Existing - error handling

tests/
├── unit/
│   └── test_menu.py     # NEW - Menu unit tests
└── integration/
    └── test_menu.py     # NEW - Menu integration tests
```

**Structure Decision**: Creating a separate `src/cli/menu.py` module keeps menu logic isolated from the existing CLI parser. This follows clean architecture principles and enables independent testability.

## Phase 0: Research & Decisions

### Decision: Mode Detection Strategy

**Choice**: Detect interactive mode when no arguments are provided
**Rationale**: argparse sets `args.command` to `None` when no subcommand is given. This provides a natural entry point for menu mode.

**Implementation approach**:
```python
def main() -> int:
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        # No arguments provided - enter interactive menu
        return run_interactive_menu()
    else:
        # Command provided - use existing CLI mode
        return handle_command(args)
```

### Decision: Menu Input Handling

**Choice**: Use `input()` for text input, no external dependencies
**Rationale**: Python's built-in `input()` function works cross-platform. No need for external libraries like `prompt_toolkit` for this scope.

**Alternative considered**: prompt_toolkit (richer input, adds dependency) - rejected to keep stack minimal.

### Decision: Menu Loop Structure

**Choice**: While loop with try/except for clean exit
**Rationale**: Simple, readable, and allows graceful Ctrl+C handling.

```python
def run_interactive_menu() -> int:
    try:
        current_selection = 0  # Index 0-6 for options 1-7
        menu_options = [
            "Add Task",
            "View All Tasks", 
            "Update Task",
            "Delete Task",
            "Mark Task Complete",
            "Mark Task Incomplete",
            "Exit"
        ]
        
        while True:
            show_menu(current_selection, menu_options)
            key = readchar.readkey()
            
            if key == readchar.key.UP:
                current_selection = (current_selection - 1) % len(menu_options)
            elif key == readchar.key.DOWN:
                current_selection = (current_selection + 1) % len(menu_options)
            elif key in [readchar.key.ENTER, '\r', '\n']:
                choice = current_selection + 1  # Convert to 1-7
                if choice == 7:
                    return 0
                handle_menu_choice(choice)
                wait_for_enter()
            # Ignore other keys
            
    except KeyboardInterrupt:
        print("\nExiting...")
        return 0


```

## Phase 1: Design Artifacts

### Menu Functions Design

#### show_menu() - Display the main menu
```python
def show_menu(selected_index: int, options: list[str]) -> None:
    clear_screen()  # Optional: os.system('clear' or 'cls')
    print("=" * 40)
    print("    TODO APP - MAIN MENU")
    print("=" * 40)
    
    for i, option in enumerate(options):
        indicator = "→" if i == selected_index else " "
        print(f"{indicator} {i+1}. {option}")
    
    print("=" * 40)
    print("Use ↑↓ arrows to navigate, Enter to select")
```




#### handle_menu_choice() - Dispatch to operations
```python
def handle_menu_choice(choice: int) -> bool:
    """Handle the selected menu option.

    Args:
        choice: Menu option number (1-7).

    Returns:
        True to continue menu, False to exit.
    """
    handlers = {
        1: handle_add_task,
        2: handle_view_tasks,
        3: handle_update_task,
        4: handle_delete_task,
        5: handle_complete_task,
        6: handle_uncomplete_task,
    }
    if choice in handlers:
        handlers[choice]()
    return True
```

#### wait_for_enter() - Pause between operations
```python
def wait_for_enter() -> None:
    """Wait for user to press Enter."""
    input("\nPress Enter to continue...")
```

### Data Model Extensions

No new entities required. Menu uses existing Task entity and TaskService.

### Contracts

The menu interface follows the existing CLI patterns:

| Menu Option | Operation | Existing Command |
|-------------|-----------|------------------|
| 1 | Add Task | `add "title" "desc"` |
| 2 | View All Tasks | `list` |
| 3 | Update Task | `update id "title" "desc"` |
| 4 | Delete Task | `delete id` |
| 5 | Mark Complete | `complete id` |
| 6 | Mark Incomplete | `uncomplete id` |
| 7 | Exit | (program exit) |

## Complexity Tracking

> N/A - No constitution violations detected. The design follows all principles.

## Next Steps

Run `/sp.tasks` to generate implementation tasks based on this plan.
