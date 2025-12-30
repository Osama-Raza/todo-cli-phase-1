# Implementation Plan: Basic Todo CLI

**Branch**: `001-basic-todo` | **Date**: 2025-12-29 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-basic-todo/spec.md`

## Summary

A console-based todo application with CRUD operations for task management. The application allows users to add, list, update, delete, and mark tasks as complete/incomplete. Built with Python 3.13+, using UV for package management and in-memory storage. The implementation follows AI-first development principles with reusable subagents and skills for validation, CLI parsing, and testing.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: argparse (stdlib), dataclasses (stdlib), datetime (stdlib)
**Storage**: In-memory Python dictionary (tasks indexed by ID)
**Testing**: pytest
**Target Platform**: Linux/macOS/Windows console
**Project Type**: Single CLI application
**Performance Goals**: Sub-second response for all operations
**Constraints**: No external database, data lost on exit, must use UV package manager
**Scale/Scope**: Single user, local storage

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status |
|-----------|-------------|--------|
| I. AI-First Development | All code via Claude Code only | ✅ All code generated through agent workflow |
| II. Clean Architecture | Models, services, CLI separated | ✅ src/models/, src/services/, src/cli/ |
| III. Type Safety | Type hints + docstrings on all public APIs | ✅ Enforced in implementation |
| IV. Test-First Development | TDD for every feature | ✅ Tests before implementation |
| V. Reusable Intelligence | 3 subagents + 2 skills | ✅ validation-agent, cli-parser-agent, test-generator-agent, error-handling-skill, data-operations-skill |
| VI. Tech Stack Compliance | Python 3.13+, UV, in-memory | ✅ Confirmed |

## Project Structure

### Documentation (this feature)

```text
specs/001-basic-todo/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code

```text
src/
├── models/
│   └── task.py          # Task entity with dataclass
├── services/
│   ├── task_service.py  # CRUD operations (data-operations-skill)
│   └── validation.py    # Input validation (validation-agent)
├── cli/
│   └── parser.py        # CLI argument parsing (cli-parser-agent)
└── lib/
    └── errors.py        # Error handling (error-handling-skill)

tests/
├── unit/
│   ├── test_task.py
│   ├── test_service.py
│   └── test_validation.py
└── integration/
    └── test_cli.py      # CLI end-to-end tests (test-generator-agent)
```

**Structure Decision**: Single project CLI application with clean separation of models (data), services (business logic), and CLI (interface). This aligns with the constitution's clean architecture principle and enables independent testability.

## Phase 0: Research & Decisions

### Research Findings

**Decision**: Use Python's built-in argparse module for CLI parsing
**Rationale**: argparse is part of the standard library, requires no dependencies, supports subcommands natively, and is well-documented. This aligns with the constitution's tech stack compliance.
**Alternatives considered**: click (external dependency), typer (requires rich), manual parsing

**Decision**: Use Python dataclass for Task entity
**Rationale**: dataclass provides automatic __init__, __repr__, and supports type hints natively. Simplifies the model layer while maintaining type safety.
**Alternatives considered**: Pydantic (overkill for in-memory), NamedTuple (immutable), plain dict (no type safety)

**Decision**: Use dictionary-based in-memory storage with auto-incrementing ID
**Rationale**: O(1) lookup by ID, simple implementation, aligns with spec requirements
**Alternatives considered**: List (O(n) lookup), list of dicts (no type safety)

### Subagents and Skills Design

#### validation-agent
**Purpose**: Validates input data and business rules for all operations
**Location**: `src/services/validation.py`
**Responsibilities**:
- Validate task title (non-empty, max 200 chars)
- Validate task description (non-empty, max 1000 chars)
- Validate task ID exists before operations
- Validate status transitions (e.g., can't complete already complete task)

#### cli-parser-agent
**Purpose**: Handles command-line argument parsing using argparse
**Location**: `src/cli/parser.py`
**Responsibilities**:
- Parse `add` command with title and description args
- Parse `list` command (no args)
- Parse `update` command with ID, title, description
- Parse `delete` command with ID
- Parse `complete` command with ID
- Parse `uncomplete` command with ID

#### test-generator-agent
**Purpose**: Generates tests for implemented features
**Location**: `tests/integration/test_cli.py`
**Responsibilities**:
- Generate unit tests for Task model
- Generate unit tests for TaskService CRUD operations
- Generate integration tests for CLI commands
- Generate edge case tests (invalid IDs, empty inputs)

#### error-handling-skill
**Purpose**: Consistent error handling across all components
**Location**: `src/lib/errors.py`
**Responsibilities**:
- Define custom exception classes (TaskNotFoundError, ValidationError)
- Provide error message formatting
- Handle graceful exits with appropriate exit codes

#### data-operations-skill
**Purpose**: Standardized CRUD operations for in-memory storage
**Location**: `src/services/task_service.py`
**Responsibilities**:
- Create task (add new task with auto-increment ID)
- Read all tasks (return sorted list)
- Read single task by ID
- Update task (title, description)
- Delete task by ID
- Toggle completion status

## Phase 1: Design Artifacts

### Data Model

See `data-model.md` for detailed entity design.

### Contracts

See `contracts/` directory for CLI command specifications.

### Quickstart Guide

See `quickstart.md` for development setup instructions.

## Complexity Tracking

> N/A - No constitution violations detected. The design follows all principles.

## Next Steps

Run `/sp.tasks` to generate implementation tasks based on this plan.
