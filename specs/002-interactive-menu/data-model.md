# Data Model: Interactive CLI Menu

No new data model entities required. The interactive menu uses existing entities:

- **Task**: Existing entity with id, title, description, completed, created_at
- **TaskService**: Existing service providing CRUD operations

The menu interacts with these existing components through the TaskService API.

## Validation Rules (Menu Input)

### Menu Choice
Arrow Key Navigation:
- Up Arrow (↑): Move selection up (with wrapping: option 1 → option 7)
- Down Arrow (↓): Move selection down (with wrapping: option 7 → option 1)
- Enter key: Execute currently selected option
- Visual indicator (→ or ►): Shows current selection
- Non-arrow keys: Ignored (no error, just no action)

Technical Requirements:
- Use 'readchar' library for cross-platform arrow key detection
- Add readchar to project dependencies (uv add readchar)
- Implement selection state tracking (current_index variable)
- Re-render menu on each arrow key press with updated highlight
- Handle key codes: UP (\x1b[A), DOWN (\x1b[B), ENTER (\r or \n)

Menu Display Pattern:
  → 1. Add Task          ← (selected)
    2. View All Tasks
    3. Update Task

    
### Task ID Input
- Must be a positive integer
- Must exist in task storage
- Reuses existing `validate_task_id()` function

### Task Title Input (via menu)
- Must be 1-200 characters (after strip)
- Reuses existing `validate_title()` function

### Task Description Input (via menu)
- Must be 1-1000 characters (after strip)
- Reuses existing `validate_description()` function

## Menu State

The menu is stateless - each operation is independent and uses the TaskService singleton for data persistence.
