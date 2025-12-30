# CLI Command Contracts

## add

**Command**: `add "title" "description"`

**Arguments**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| title | string | Yes | Task title (1-200 chars) |
| description | string | Yes | Task description (1-1000 chars) |

**Output**:
- Success: "Added task {id}: {title}"
- Error: "Error: {validation message}"

---

## list

**Command**: `list`

**Arguments**: None

**Output**:
```
ID | Status | Title
---+--------+------
1  | [ ]    | Buy milk
2  | [x]    | Call mom
```

When empty: "No tasks found. Add your first task with 'todo add \"title\" \"description\"'"

---

## update

**Command**: `update <id> "title" "description"`

**Arguments**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | Yes | Task ID to update |
| title | string | Yes | New title (1-200 chars) |
| description | string | Yes | New description (1-1000 chars) |

**Output**:
- Success: "Updated task {id}: {title}"
- Error: "Error: Task {id} not found"
- Error: "Error: {validation message}"

---

## delete

**Command**: `delete <id>`

**Arguments**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | Yes | Task ID to delete |

**Output**:
- Success: "Deleted task {id}"
- Error: "Error: Task {id} not found"

---

## complete

**Command**: `complete <id>`

**Arguments**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | Yes | Task ID to complete |

**Output**:
- Success: "Completed task {id}: {title}"
- Error: "Error: Task {id} not found"
- Error: "Error: Task {id} is already complete"

---

## uncomplete

**Command**: `uncomplete <id>`

**Arguments**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id | integer | Yes | Task ID to mark incomplete |

**Output**:
- Success: "Marked task {id} as incomplete: {title}"
- Error: "Error: Task {id} not found"
- Error: "Error: Task {id} is not complete"
