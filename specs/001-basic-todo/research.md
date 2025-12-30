# Research: Basic Todo CLI

## CLI Framework Decision

**Decision**: Use Python's built-in argparse module
**Rationale**: argparse is part of the standard library, requires no external dependencies, supports subcommands natively, and is well-documented. This aligns with the constitution's tech stack compliance (Python 3.13+, no external database).
**Alternatives considered**:
- `click`: Popular external library, but adds dependency
- `typer`: Requires `rich` for good output, adds dependencies
- `argparse`: Standard library, zero dependencies, sufficient for this use case

## Data Model Decision

**Decision**: Use Python dataclass for Task entity
**Rationale**: dataclass provides automatic `__init__`, `__repr__`, and `__eq__` methods while supporting type hints natively. Simplifies the model layer while maintaining type safety required by constitution Principle III.
**Alternatives considered**:
- `Pydantic`: Overkill for in-memory storage, adds dependency
- `NamedTuple`: Immutable, less flexible for updates
- `Plain dict`: No type safety, violates constitution Principle III

## Storage Decision

**Decision**: Dictionary-based in-memory storage with auto-incrementing ID
**Rationale**: O(1) lookup by ID, simple implementation, aligns with spec requirements and constitution Principle VI (in-memory storage).
**Alternatives considered**:
- List-based storage: O(n) lookup by ID, rejected for performance
- List of dicts: No type safety, violates Principle III

## Subagent and Skill Architecture

### validation-agent
- **Type**: Subagent
- **Location**: `src/services/validation.py`
- **Dependencies**: None (uses Python stdlib)
- **Validation rules**:
  - Title: non-empty, 1-200 characters
  - Description: non-empty, 1-1000 characters
  - ID: must exist in storage

### cli-parser-agent
- **Type**: Subagent
- **Location**: `src/cli/parser.py`
- **Dependencies**: argparse (stdlib)
- **Commands**: add, list, update, delete, complete, uncomplete

### test-generator-agent
- **Type**: Subagent
- **Location**: `tests/integration/test_cli.py`
- **Dependencies**: pytest
- **Generates**: Unit tests, integration tests, edge case tests

### error-handling-skill
- **Type**: Skill
- **Location**: `src/lib/errors.py`
- **Exception types**: TaskNotFoundError, ValidationError
- **Features**: Error message formatting, exit codes

### data-operations-skill
- **Type**: Skill
- **Location**: `src/services/task_service.py`
- **Operations**: create, read (all, by ID), update, delete, toggle status
- **Storage**: In-memory dictionary with auto-incrementing ID

## Testing Strategy

Per constitution Principle IV (Test-First Development):
1. **Unit tests**: Task model, validation functions, service operations
2. **Integration tests**: CLI command end-to-end tests
3. **Edge case tests**: Invalid IDs, empty inputs, boundary conditions

## Code Quality Standards

Per constitution Principles II and III:
- Type hints on all public functions
- Google-style docstrings on all public classes and functions
- Functions under 50 lines where possible
- Single responsibility per class
